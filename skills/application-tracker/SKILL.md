---
name: application-tracker
description: >
  Read/update the job-hunter SQLite tracker and produce pipeline reports. Use
  for any status change, the daily 8pm report, "what's in my pipeline",
  approvals ("apply/skip/edit <job id>"), and follow-up reminders.
---

# Application Tracker

Own all writes to `C:\Users\pwilk\job-hunter\data\jobs.db`.

## Conventions

- Every status change writes BOTH the `jobs.status` update and a
  `status_history` row (from_status, to_status, actor, detail).
- Valid statuses: new, scored, archived, preparing, pending_approval,
  approved, skipped, applied, interview, offer, rejected, withdrawn, follow_up.
- Use parameterized queries via python sqlite3; the DB is WAL-mode so
  concurrent reads (dashboard) are fine.

## Handling Phillip's approval replies

When Phillip says (in any channel) `apply N` / `skip N` / `edit N`:

- `apply N`: verify current status is `pending_approval`, set `approved`,
  set `applications.approved_at/approved_via`, then invoke **job-apply**.
- `skip N`: set `skipped` with his stated reason in detail.
- `edit N`: send him the prepared answers + tailored resume paths; apply his
  edits to the `answers` rows / resume file; keep status `pending_approval`
  until he says apply.
- Anything ambiguous: ask, don't guess.

## Approval card format (sent when a job reaches pending_approval)

```text
🔥 {score}% MATCH — {title}
Company: {company} · {location}{ · salary if known}

Why: {top 3 strengths, one line each}
Weakness: {top weakness}

Prepared: tailored resume, {n} answers{, m NEED PHILLIP}
Reply: apply {id} · edit {id} · skip {id}
Dashboard: http://localhost:8787
```

## Daily report (20:00 job)

Query `v_pipeline` and send to Telegram:

1. Pending approvals (id, title, company, score) — the action items, first.
2. Today: found / prepared / applied counts.
3. Active: interviews, follow-ups due (applied > 7 days ago with no response
   → suggest moving to `follow_up`).
4. Totals by status.

Keep it under ~25 lines. No report spam: if literally nothing changed and
nothing is pending, say exactly that in one line.

## Follow-ups

When asked, list jobs in `applied` older than 7 days without status change and
draft (via **recruiter-response**) a short follow-up note for each — drafts
only, never auto-send.
