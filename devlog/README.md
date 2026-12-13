# Dev log setup

Our AI agents (Claude Code, Codex, Cursor) share one Google Doc as the team's
dev log. Before a task, an agent reads the doc: the plan plus recent work. After
the task, it adds an entry saying who did what, and ticks the plan item if it
finished one. Every agent follows the same rules, which live in `AGENTS.md`.

Each call to the doc takes about 1 second. An agent makes two calls per task.

- **Settings:** the doc ID and the robot account email go in a private `.env`
  file, which is never committed. Ask your team admin for the two values.
- **No passwords or key files are shared.** You sign in once with your own
  Google account, and the script then writes to the doc as the robot.

Works on **Mac** and **Windows**. Every step below has both versions. On
Windows, use **PowerShell**.

Everything lives in this one `devlog/` folder, and it works at any level of
a repo. This guide assumes it sits at the repo's top level. If it lives
somewhere else, such as `tools/devlog/`, use that path wherever you see
`devlog/` below.

---

## Adding devlog to a repo (once, by the admin)

1. **Copy this whole `devlog/` folder** into the repo, at any level, for
   example `devlog/` or `tools/devlog/`. Don't copy `.env` or `.venv/`: they're
   private to each machine, and the folder's own `.gitignore` keeps them out
   of git.
2. **Paste the agent rules.** Copy everything in `AGENTS_SNIPPET.md` into the
   repo's top-level `AGENTS.md`, creating it if needed. If the repo already has
   an `AGENTS.md`, add the snippet as a new section and keep what's there.
   If you put the folder somewhere other than `devlog/`, find and replace
   `devlog/devlog` and `devlog\devlog.cmd` in the pasted text with your path.
3. **Make Claude Code read the rules.** Make sure the top-level `CLAUDE.md`
   contains the line `@AGENTS.md`. Create the file if it doesn't exist.
4. **Optional, for Claude Code:** in `.claude/settings.json`, add
   `"Bash(devlog/devlog:*)"` to `permissions.allow` (with your path), so it
   doesn't ask before every log call.
5. Commit, then have everyone follow "Teammate setup" below.

---

## Teammate setup (about 10 minutes, once per machine)

### 1. Get access
Send your team admin the Google email you'll sign in with. Wait until they
confirm you've been added (see "Admin: adding a teammate" below), and ask them
for the two `.env` values.

### 2. Make sure you have Python and Git

**Mac:** you almost certainly have both already. Check:
```bash
python3 --version && git --version
```

**Windows (PowerShell):** check:
```powershell
py --version; git --version
```
If either is missing, install it, then **close and reopen PowerShell**:
```powershell
winget install -e --id Python.Python.3.12
```
```powershell
winget install -e --id Git.Git
```

### 3. Install the Google Cloud CLI (gcloud)

**Mac:**
```bash
brew install --cask google-cloud-sdk
```

**Windows (PowerShell):**
```powershell
winget install -e --id Google.CloudSDK
```
No winget? Download the installer from https://cloud.google.com/sdk/docs/install
and click through it with the default options.

**Then, on both:** close and reopen your terminal, and check:
```bash
gcloud --version
```

### 4. Install the script and add your settings
Run these from the **repo's top folder**.

**Mac:**
```bash
python3 -m venv devlog/.venv && devlog/.venv/bin/pip install -r devlog/requirements.txt
```
```bash
cp devlog/.env.example devlog/.env
```

**Windows (PowerShell):**
```powershell
py -m venv devlog\.venv; devlog\.venv\Scripts\pip install -r devlog\requirements.txt
```
```powershell
copy devlog\.env.example devlog\.env
```

Then open `devlog/.env` in any text editor and fill in the two values from step 1:
```
DEVLOG_DOC_ID=<the doc ID>
DEVLOG_ROBOT_EMAIL=<the robot account email>
```

### 5. Sign in once, acting as the robot

**Mac:**
```bash
devlog/devlog login
```

**Windows (PowerShell):**
```powershell
.\devlog\devlog.cmd login
```

A browser opens. Sign in with **the same email you sent in step 1** and allow
access. The terminal should say `Credentials saved to file`.

### 6. Set your name
Entries show your git name. Make sure it's one the team will recognise. Same
command on both:
```bash
git config --global user.name "Your Name"
```

### 7. Test it

**Mac:**
```bash
devlog/devlog check
```

**Windows (PowerShell):**
```powershell
.\devlog\devlog.cmd check
```

You should see something like:
```
OK 'Team Dev Log' as Your Name | token 2.80s | request 0.90s
```
Done. If you see an error, check Troubleshooting below.

---

## Using it with your agent

You don't need to tell the agent anything. It reads the rules in `AGENTS.md`
automatically, including which command to use on Windows.

| Agent | Extra setup |
|---|---|
| **Claude Code** | None, if the admin added the allow rule (step 4 of "Adding devlog to a repo"). Otherwise it asks before each log call. On Windows it uses Git Bash, which runs `devlog/devlog` too. |
| **Codex** | Usually none. If the devlog command fails with a network or connection error, approve the command when Codex asks. To stop being asked, add the two lines below to Codex's config file: `~/.codex/config.toml` on Mac, `%USERPROFILE%\.codex\config.toml` on Windows. Note that this turns on network access for all Codex commands. |
| **Cursor** | None. Allow the devlog command the first time it asks. |

Codex config lines:
```toml
[sandbox_workspace_write]
network_access = true
```

To check it's working, ask your agent: *"What has been done so far on this
project?"* It should read the dev log and summarise it.

---

## Commands
Agents run these. You can too.

| What | Mac / Git Bash | Windows (PowerShell) |
|---|---|---|
| Read plan + last 15 entries | `devlog/devlog read` | `.\devlog\devlog.cmd read` |
| Add an entry | `devlog/devlog add --area backend --item "M2 Health check" "what changed" "Next: ..."` | `.\devlog\devlog.cmd add --area backend --item "M2 Health check" "what changed" "Next: ..."` |
| Add an entry **and** tick M2 | `devlog/devlog add ... --done M2` | `.\devlog\devlog.cmd add ... --done M2` |
| Just tick M2 | `devlog/devlog done M2` | `.\devlog\devlog.cmd done M2` |
| Test connection and speed | `devlog/devlog check` | `.\devlog\devlog.cmd check` |

`read --last N` shows more or fewer entries. `add --agent "Codex"` records
which tool did the work.

## Writing the plan (humans only)
The PLAN at the top of the doc is written **by people, by hand**. Agents only
tick items. Use exactly this format, with a space after the ID:
```
☐ M3 Login page: email + password, no social login yet
```
- Copy-paste the `☐` character. Don't use Google Docs' built-in checklist
  button, because the script can't tick those.
- Keep IDs unique (M1, M2, M3 …), so ticking `M1` never touches `M10`.
- If you ask an agent for something that isn't on the plan, it will check with
  you before writing code. That's on purpose. Add the item to the plan, or tell
  it to go ahead.

---

## Troubleshooting

| You see | Fix |
|---|---|
| `command not found: gcloud` (Mac) | Open a new terminal window. Still missing? Run `echo 'source "$(brew --prefix)/share/google-cloud-sdk/path.zsh.inc"' >> ~/.zshrc && source ~/.zshrc` |
| `gcloud is not recognized` (Windows) | Close and reopen PowerShell. Still missing? Reinstall with the installer from the link in step 3, keeping "Add to PATH" ticked. |
| `py is not recognized` / `python is not recognized` (Windows) | Install Python (step 2), then reopen PowerShell. |
| `DEVLOG_DOC_ID is not set` / `DEVLOG_ROBOT_EMAIL is not set` | `devlog/.env` is missing or empty. Redo step 4: copy `devlog/.env.example` to `devlog/.env`, then fill in both values. |
| `Permission 'iam.serviceAccounts.getAccessToken' denied` | You haven't been added yet, or you signed in with a different email from the one you sent. Access can take a couple of minutes after being granted. |
| `Reauthentication failed` / `invalid_grant` | Your sign-in expired. Run step 5 again (`devlog login`). |
| `403 ... does not have permission` on the doc | The doc isn't shared with the robot account as Editor. Tell your team admin. |
| `No such file ... .venv` / `The system cannot find the path specified` | You skipped step 4, or ran it outside the repo folder. |
| `/bin/sh^M: bad interpreter` (Git Bash) | Git changed the shortcut's line endings. In the repo folder, run `rm devlog/devlog && git checkout -- devlog/devlog` to restore it with the right endings. |
| `devlog: no unticked plan item 'M2'` | It's already ticked, or the ID or format in the plan is wrong (see "Writing the plan"). |
| The agent skipped reading or logging | Tell it: "Follow AGENTS.md." Then tell your team admin so the rules can be tightened. |

---

## Admin: adding a teammate
1. Open Google Cloud console → your project → **IAM & Admin →
   Service Accounts → devlog-bot → Principals with access → Grant access**.
2. Enter the teammate's email, choose the role **Service Account Token Creator**,
   and click **Save**.
3. Share the dev log doc with the teammate as **Editor**, so they can read it and
   edit the plan by hand.

**Removing someone:** remove their role on `devlog-bot`, and remove them from the
doc. No keys need rotating.

## Good to know
- The script saves a short-lived login token in your home folder
  (`~/.cache/devlog/`, or `C:\Users\<you>\.cache\devlog\` on Windows) for up to
  1 hour, so later calls are faster. It expires on its own.
- Google Docs' version history shows "devlog-bot" for every agent edit. Who did
  what is in each entry, taken from your git name.
- Several people and agents can write at the same time. Entries are added to
  the end of the doc, and ticks happen in one step on Google's side, so nothing
  gets overwritten.
