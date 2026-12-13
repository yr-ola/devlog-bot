# Agent rules

## Shared dev log (required)

The team keeps one shared dev log in a Google Doc. It is the shared context for
everyone: backend, frontend and ML. Read and write it only with `devlog/devlog`.
On Windows in PowerShell or Command Prompt, use `devlog\devlog.cmd` with the
same arguments. Git Bash uses `devlog/devlog`.

### Before starting a task
1. Run `devlog/devlog read`.
2. Check the PLAN at the top and the recent entries. If the task is not on the
   plan, conflicts with it, or someone already did it or is doing it, tell the
   user before writing any code.

### After finishing a task (before you report it done or commit)
Run one command:

```
devlog/devlog add --area <backend|frontend|ml> --item "<plan item or short task name>" --agent "<Claude Code|Codex|Cursor>" "<what changed>" "<what changed>" "Next: <next step or blocker>"
```

- If the task finished a PLAN item, add `--done <ID>` (e.g. `--done M1`) to
  the same command. It ticks that item (☐ → ☑) in the plan. Only tick an item
  that is fully finished and checked. To tick without a new entry, run
  `devlog/devlog done <ID>`.
- Set `--area` from the part of the codebase you changed, for example
  `backend`, `frontend` or `ml`. Use the top-level folder name if it's unclear.
- One entry per finished task, not one per edit.
- If `devlog/devlog` fails, retry once at most. Then finish the task and tell
  the user the log was not updated.
- Never edit the Google Doc any other way.

### How to write the entry
The log is the team's development context: teammates and other agents read it
to know exactly what changed. Write plain sentences, but be specific.

- Use 2–5 bullets. Each one is a full, plain sentence, ideally under 25 words.
- Be specific: name the exact thing you changed (endpoint, function, file,
  table, model, setting or value) and what it does now. A teammate should be
  able to find the work and use it without asking you.
- Keep it short: one change per bullet, no background or narration. Leave out
  steps that didn't change anything.
- Write it as a sentence, not shorthand. No arrows (→ ->), symbols (+ & ;) or
  chains of jargon. Put exact names in `backticks` inside the sentence.
- Mention anything a teammate must act on: a new endpoint or field, a changed
  response, a new environment variable, a migration to run.
- End with what's next, or what is blocked and who it's waiting on. If nothing
  is next, leave that bullet out.
- Be honest: say if something is untested, half done or a workaround.

Too terse (shorthand):
```
"Added /auth/refresh + token rotation; updated middleware -> 401 on expiry"
```

Too vague:
```
"Improved the login flow so users stay logged in longer."
```

Good (plain and specific):
```
"Added `POST /auth/refresh`, which returns a new access token when given a valid refresh token."
"Refresh tokens now rotate: each one works once, and the old one is revoked in the `refresh_tokens` table."
"Expired access tokens now return 401 with `{\"error\": \"token_expired\"}` instead of a 500."
"Next: the frontend should call `/auth/refresh` when it gets `token_expired`, then retry. Waiting on the frontend team."
```
