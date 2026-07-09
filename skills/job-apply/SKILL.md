---
name: job-apply
description: >
  Submit an APPROVED application through the company's ATS using browser
  automation. Use ONLY when a job's status is "approved" (Phillip explicitly
  said apply). Never for discovery or preparation.
---

# Job Apply

Fill and submit an application on the company's own apply page.

## Preconditions — check ALL, refuse if any fail

1. `config.yaml` `enabled: true`.
2. The job's status in the tracker DB is exactly `approved` (approval logged
   in `status_history` by Phillip via Telegram/dashboard/chat). If it is
   `pending_approval` or anything else: STOP and report. There are no
   exceptions, including "Phillip probably meant yes".
3. `applications.submitted_at` for today across all jobs is below
   `limits.max_submissions_per_day`.
4. `apply_url` is a first-party ATS/career page (Workday, Greenhouse, Lever,
   Ashby, iCIMS, SmartRecruiters, or the company's own site). NEVER submit
   through LinkedIn Easy Apply, Indeed Apply, or ZipRecruiter 1-Click Apply —
   their terms prohibit automation, even when Phillip is signed in. If
   `apply_url` points at an aggregator (linkedin.com, indeed.com,
   ziprecruiter.com, glassdoor.com), stop and report.

## Procedure

1. Open `apply_url` in the persistent browser profile (named profile so ATS
   logins survive across runs).
2. Take a snapshot, map the form fields.
3. Fill from: `candidate` block in career-profile.yaml (contact info),
   tailored resume file (`applications.resume_path` — upload it; if the ATS
   requires PDF/DOCX and no tailored one exists, upload
   `C:\Users\pwilk\OneDrive\Resumes\Phillip_Wilkins_Resume_AI_Solutions_GenAI.pdf`),
   stored `answers` rows for this job.
4. If the form asks a question with no stored answer: pause, invoke
   **application-answer** to draft one, and if it's marked `NEEDS PHILLIP`,
   abort the submission and message Phillip instead.
5. Screenshot the fully filled review page and save it under
   `data/tailored/<job_id>-review.png`.
6. Check `submission_mode` in config.yaml:
   - **assisted** (default): DO NOT click submit. Leave the filled form open
     in the browser tab (headed, not headless), and message Phillip:
     "Application for <title> at <company> is filled and ready — review the
     open browser tab and click Submit. Reply 'submitted <id>' when done, or
     tell me what to change." Set the job's notes to `awaiting_manual_submit`.
     When Phillip confirms, record `submission_method = 'assisted-manual'`
     and continue at step 7. If he requests changes, edit the form fields and
     hand back again.
   - **auto**: click submit, screenshot the confirmation as
     `data/tailored/<job_id>-confirmation.png`, record the confirmation
     number, `submission_method = 'browser-automation'`.
7. Update tracker via **application-tracker**: status `applied`,
   `submitted_at`, confirmation details.
8. Message Phillip with the outcome.

## When blocked — stop, never bypass

- CAPTCHA / bot check: stop, screenshot, set the job's notes, message Phillip
  with the URL so he can finish manually. Do not retry or attempt bypass.
- Login/account required: if the browser profile has no session, message
  Phillip to log in once in the named profile; do not create accounts with
  guessed credentials.
- Multi-step assessments (HackerRank, personality tests): never attempt them;
  hand off to Phillip.

## Output

Success: confirmation + screenshots. Failure/handoff: exact URL, what blocked
it, and what Phillip needs to do.
