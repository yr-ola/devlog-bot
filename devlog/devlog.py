#!/usr/bin/env python3
"""devlog: shared dev log in a Google Doc.

  devlog login                      one-time Google sign-in as the robot
  devlog check                      test connection + timing
  devlog read [--last N]            print plan + last N entries (default 15)
  devlog add --area backend --item "M1.3 Auth" "did X" "did Y"
  devlog add ... --done M1.3        log an entry AND tick the plan item (one request)
  devlog done M1.3                  tick a plan item: "☐ M1.3 ..." -> "☑ M1.3 ..."

Settings come from .env in this folder (see .env.example). The folder can live anywhere in a repo.
Auth: Application Default Credentials impersonating the robot account
(set up once with `devlog login`).
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import google.auth
import requests
from google.auth.transport.requests import Request


def load_env():
    """Read KEY=value lines from this folder's .env (already-set env vars win)."""
    env = Path(__file__).resolve().parent / ".env"
    try:
        lines = env.read_text(encoding="utf-8").splitlines()
    except OSError:
        return
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


load_env()
DOC_ID = os.environ.get("DEVLOG_DOC_ID", "")
ROBOT_EMAIL = os.environ.get("DEVLOG_ROBOT_EMAIL", "")
API = f"https://docs.googleapis.com/v1/documents/{DOC_ID}"
SCOPES = ["https://www.googleapis.com/auth/documents"]
CACHE = Path.home() / ".cache" / "devlog" / "token.json"
ENTRY = "▸ "  # every log entry starts with this
UNTICKED, TICKED = "☐", "☑"  # plan items look like "☐ M1 Some task"


def token():
    """Reuse a cached token (valid ~1h) so most calls make only one request."""
    try:
        c = json.loads(CACHE.read_text())
        if c["expires"] > time.time() + 60:
            return c["token"]
    except Exception:
        pass
    creds, _ = google.auth.default(scopes=SCOPES)
    creds.refresh(Request())
    expires = (creds.expiry.replace(tzinfo=dt.timezone.utc).timestamp()
               if creds.expiry else time.time() + 3000)
    try:  # best effort: sandboxed agents (e.g. Codex) may not be allowed to write here
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps({"token": creds.token, "expires": expires}))
        CACHE.chmod(0o600)
    except OSError:
        pass
    return creds.token


def headers():
    return {"Authorization": f"Bearer {token()}"}


def who():
    name = os.environ.get("DEVLOG_NAME")
    if not name:
        try:
            name = subprocess.run(["git", "config", "user.name"],
                                  capture_output=True, text=True).stdout.strip()
        except FileNotFoundError:
            pass
    return name or "unknown"


def doc_text():
    r = requests.get(API, headers=headers(), timeout=15,
                     params={"fields": "body/content/paragraph/elements/textRun/content"})
    r.raise_for_status()
    parts = []
    for block in r.json().get("body", {}).get("content", []):
        for el in block.get("paragraph", {}).get("elements", []):
            parts.append(el.get("textRun", {}).get("content", ""))
    return "".join(parts)


def cmd_login(a):
    """One-time sign-in: your Google account, acting as the robot."""
    gcloud = shutil.which("gcloud")
    if not gcloud:
        raise RuntimeError("gcloud not found. Install it first (see README.md in the devlog folder).")
    sys.exit(subprocess.run([gcloud, "auth", "application-default", "login",
                             f"--impersonate-service-account={ROBOT_EMAIL}"]).returncode)


def cmd_check(a):
    t0 = time.time()
    token()
    t1 = time.time()
    r = requests.get(API, headers=headers(), params={"fields": "title"}, timeout=15)
    r.raise_for_status()
    t2 = time.time()
    print(f"OK '{r.json()['title']}' as {who()} | token {t1 - t0:.2f}s | request {t2 - t1:.2f}s")


def cmd_read(a):
    lines = doc_text().splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(ENTRY)]
    if len(starts) <= a.last:
        print("\n".join(lines))
        return
    head, cut = lines[:starts[0]], starts[-a.last]
    print("\n".join(head + [f"... ({len(starts) - a.last} older entries hidden)"] + lines[cut:]))


def tick_request(item_id):
    # Trailing space so "M1" doesn't also tick "M10". replaceAllText is applied
    # by Google in one step, so it's safe while others edit the doc.
    return {"replaceAllText": {
        "containsText": {"text": f"{UNTICKED} {item_id} ", "matchCase": True},
        "replaceText": f"{TICKED} {item_id} "}}


def batch(reqs):
    r = requests.post(f"{API}:batchUpdate", headers=headers(), json={"requests": reqs}, timeout=15)
    r.raise_for_status()
    return r.json().get("replies", [])


def ticked(reply):
    return reply.get("replaceAllText", {}).get("occurrencesChanged", 0)


def cmd_done(a):
    if ticked(batch([tick_request(a.item_id)])[0]):
        print(f"ticked: {a.item_id}")
    else:
        print(f"devlog: no unticked plan item '{a.item_id}' (already ticked, or wrong ID?)", file=sys.stderr)
        sys.exit(1)


def cmd_add(a):
    stamp = dt.datetime.now().strftime("%d %b %Y %H:%M")
    header = " · ".join(x for x in [stamp, who(), a.agent, a.area, a.item] if x)
    text = f"\n{ENTRY}{header}" + "".join(f"\n    • {b}" for b in a.bullets) + "\n"
    reqs = [{"insertText": {"endOfSegmentLocation": {}, "text": text}}]
    if a.done:
        reqs.append(tick_request(a.done))
    replies = batch(reqs)
    print("logged:", header)
    if a.done:
        if ticked(replies[1]):
            print(f"ticked: {a.done}")
        else:
            print(f"devlog: entry logged, but no unticked plan item '{a.done}' found", file=sys.stderr)


def main():
    # Windows: when an agent captures output, Python defaults to cp1252 and
    # would crash printing ▸ ☐ ☑. Force UTF-8 everywhere.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except Exception:
            pass
    p = argparse.ArgumentParser(prog="devlog")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("login")
    sub.add_parser("check")
    r = sub.add_parser("read")
    r.add_argument("--last", type=int, default=15)
    ad = sub.add_parser("add")
    ad.add_argument("--area", required=True)
    ad.add_argument("--item", default="")
    ad.add_argument("--agent", default=os.environ.get("DEVLOG_AGENT", ""))
    ad.add_argument("--done", default="", help="plan item ID to tick, e.g. M1")
    ad.add_argument("bullets", nargs="+")
    dn = sub.add_parser("done")
    dn.add_argument("item_id", help="plan item ID, e.g. M1")
    a = p.parse_args()
    missing = "DEVLOG_ROBOT_EMAIL" if a.cmd == "login" and not ROBOT_EMAIL else \
              "DEVLOG_DOC_ID" if a.cmd != "login" and not DOC_ID else ""
    if missing:
        print(f"devlog: {missing} is not set. Copy .env.example to .env in the devlog folder and fill it in.", file=sys.stderr)
        sys.exit(1)
    try:
        {"login": cmd_login, "check": cmd_check, "read": cmd_read,
         "add": cmd_add, "done": cmd_done}[a.cmd](a)
    except Exception as e:
        print(f"devlog failed: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
