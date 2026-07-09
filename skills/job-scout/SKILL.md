---
name: job-scout
description: >
  Find new AI/ML/Data job postings matching Phillip's target roles. Use when
  asked to scan for jobs, when a scheduled job scan fires, or when told to
  "find jobs". Discovery only — this skill never applies to anything.
---

# Job Scout

Find new job postings and record them in the tracker with status `new`.

## Before anything

1. Read `C:\Users\pwilk\job-hunter\config.yaml`. If `enabled: false`, stop and
   report "job-hunter disabled".
2. Read `search_queries`, `discovery.boards`, and `limits.max_new_jobs_per_scan`.

## Procedure

1. For each search query, search the configured boards plus general web search
   for postings from the last 3 days. Prioritize: remote AI/ML roles, the
   target titles in `profile/career-profile.yaml`, and postings with visible
   salary.
2. For every candidate posting, find the company's OWN posting (career site or
   ATS page — Workday, Greenhouse, Lever, Ashby, iCIMS, SmartRecruiters).
   LinkedIn and Indeed URLs may be stored only in `discovery_url`; the
   `apply_url` must always be first-party. If no first-party posting exists,
   still record the job but leave `apply_url` NULL and note it.
3. Extract: title, company, location, remote flag, salary range (if shown),
   full description text, posted date, ATS type.
4. Dedupe: compute `dedupe_key = lower(company)|lower(title)|lower(location)`
   and skip anything already in the `jobs` table
   (`C:\Users\pwilk\job-hunter\data\jobs.db`).
5. Insert new rows with status `new` and log a `status_history` row
   (actor `job-scout`). Stop at `max_new_jobs_per_scan`.
6. After inserting, invoke the **job-match** skill on the new rows.

## Hard rules

- Aggregators (LinkedIn, Indeed, ZipRecruiter, Glassdoor) are DISCOVERY ONLY.
  Never apply, save, message, or take any account action on them — no Easy
  Apply, no Indeed Apply, no 1-Click Apply.
- Indeed: Phillip's signed-in browser session may be used to READ listings,
  saved jobs, and alerts (browse and extract only). Do not click apply, do not
  change account state, keep request pace human (one page at a time, no rapid
  pagination loops).
- LinkedIn: public listing pages only. Never automate while signed in —
  LinkedIn aggressively bans accounts for this.
- ZipRecruiter / Glassdoor: read public pages; Glassdoor is also useful for
  salary and company research when scoring.
- NEVER apply, message recruiters, or fill any form. Scout only.
- If a site blocks you (CAPTCHA, login wall), skip it and move on — do not
  attempt to bypass.

## Output

Report: N found, M new after dedupe, list of new jobs (title — company —
score pending), any boards that were skipped and why.
