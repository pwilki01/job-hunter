# Job Hunter — OpenClaw Semi-Automated Job Application System

A portable OpenClaw workspace that finds, scores, tailors, and tracks job
applications for Phillip Wilkins. **Nothing is ever submitted without explicit
approval.**

## Pipeline

```text
job-scout ──> job-match ──> (score >= 80) ──> resume-tailor + application-answer
                  │                                        │
                  └─ score < 80: archived                  ▼
                                              pending_approval (Telegram + dashboard)
                                                           │
                                        approve ──> job-apply (company ATS only)
                                                           │
                                              application-tracker (data/jobs.db)
                                                           │
                                              daily 8pm report to Telegram
```

## Layout

| Path | Purpose |
| --- | --- |
| `profile/career-profile.yaml` | Evidence store. Every claim in every application must map here. **Review the TODOs.** |
| `resume/base-resume.md` | Base resume the tailor works from. **Replace the placeholder.** |
| `skills/*/SKILL.md` | The 7 agent skills (scout, match, tailor, answer, apply, tracker, recruiter-response) |
| `data/schema.sql` | SQLite schema |
| `data/jobs.db` | The tracker database |
| `dashboard/index.html` | Local dashboard (pipeline view + pending approvals) |
| `dashboard/serve.ps1` | Serves the dashboard + a JSON export of jobs.db at http://localhost:8787 |
| `bridge/sync_agent.py` | Outbound sync to pw-website (pipeline replica + approve/skip commands) |
| `bridge/run-sync.ps1` | Starts the sync agent (reads `bridge/.env.local`) |
| `cron/setup-cron.ps1` | Registers the 4 OpenClaw cron jobs |
| `config.yaml` | Workspace settings (thresholds, schedules, kill switch) |

## Hard rules (enforced in every SKILL.md)

1. **Never invent experience.** Answers cite evidence IDs from `career-profile.yaml`.
2. **Approval gate.** `job-apply` only runs on jobs whose status is `approved`.
3. **No LinkedIn/Indeed automation.** Those sites are discovery-only; applications go through the company ATS or career site.
4. **No CAPTCHA/anti-bot circumvention.** The agent stops and reports so Phillip can take over.
5. **Kill switch.** Set `enabled: false` in `config.yaml` and all skills no-op.

## Setup

1. OpenClaw installed and gateway running (`openclaw gateway status`).
2. Skills are consumed from this folder via the OpenClaw workspace skills dir
   (symlink/junction `skills/*` into `~/.openclaw/workspace/skills/`, or copy).
3. Initialize the DB: `sqlite3 data/jobs.db ".read data/schema.sql"`
   (or `python -c "import sqlite3;sqlite3.connect('data/jobs.db').executescript(open('data/schema.sql').read())"`).
4. Register schedules: `powershell -File cron/setup-cron.ps1`.
5. Dashboard: `powershell -File dashboard/serve.ps1` then open http://localhost:8787.
6. **Web dashboard (optional):** copy `bridge/.env.example` → `bridge/.env.local`, set
   `JOB_HUNTER_SYNC_TOKEN` to match Azure App Service, then
   `powershell -File bridge/run-sync.ps1`. View at
   https://phillipwilkins.azurewebsites.net/apps/job-hunter/ (Entra + IP guarded).
7. Telegram: `openclaw channels add --channel telegram --token <bot token from @BotFather>`,
   then DM the bot and set yourself as owner
   (`openclaw config set commands.ownerAllowFrom '["telegram:<your id>"]'`).

## Web sync security

The sync agent only **calls out** to your Azure site — nothing inbound on your PC.
It pushes dashboard-visible fields only (no full job descriptions, career profile,
or resume files). Sync endpoints require `JOB_HUNTER_SYNC_TOKEN`; the web UI
requires Entra ID + your IP allowlist like every other `/apps` route.

## Moving this workspace

Everything here is plain files + one SQLite DB. Copy the folder, re-run steps
2–4 on the new machine, done.

## Approving applications

When a job scores >= 80 and materials are prepared, you get a Telegram card and
a dashboard entry. Reply in Telegram (or tell the agent in any channel):

- `apply <job id>` — agent fills the full application on the company ATS, then
  (in the default `assisted` submission_mode) leaves the browser open on the
  review page for you to inspect and click Submit yourself. Set
  `submission_mode: auto` in config.yaml if you ever want it to submit for you.
- `skip <job id>` — archived with reason
- `edit <job id>` — agent shows the prepared answers for revision first
