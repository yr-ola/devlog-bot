# devlog-bot

A shared dev log for teams whose AI coding agents (Claude Code, Codex, Cursor)
work on the same codebase.

Every agent reads one Google Doc before a task, to see the plan and what
everyone has done. After the task it adds a short, specific entry saying who did
what, and ticks the plan item if it finished one. Several people and agents can
write at the same time without conflicts, and each call takes about a second.

## What's in this repo

```
devlog/            ← the tool: copy this folder into any repo, at any level
AGENTS.md          ← the agent rules, as they look once pasted into a repo
CLAUDE.md          ← makes Claude Code read AGENTS.md
.claude/           ← lets Claude Code run devlog without asking each time
```

This repo is set up the way a real repo would use devlog, so you can try it
here first.

## Get started

Read [`devlog/README.md`](devlog/README.md). It covers:

- **Adding devlog to your repo:** copy one folder and paste one section of rules.
- **Setting up each teammate:** about 10 minutes, on Mac or Windows.
- **The Google Cloud side:** a robot (service account) account that writes to
  the doc. Nobody shares a key file: each person signs in with their own Google
  account.
