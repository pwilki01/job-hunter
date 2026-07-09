---
name: resume-tailor
description: >
  Produce a job-specific resume and talking points from the base resume. Use
  for jobs in status "preparing", or when asked to tailor a resume for a
  specific posting.
---

# Resume Tailor

Create a tailored resume + talking points for a specific job.

## Inputs

- `C:\Users\pwilk\job-hunter\resume\base-resume.md` (canonical resume)
- `C:\Users\pwilk\job-hunter\profile\career-profile.yaml` (evidence store)
- The job's `description` from the tracker DB

## Procedure

1. Read config.yaml; stop if `enabled: false`.
2. Identify the posting's top 5-8 requirements (must-haves first).
3. Produce `data/tailored/<job_id>-resume.md`:
   - Reorder bullets/sections so the most relevant evidence leads.
   - Rewrite the summary to mirror the posting's language where truthful.
   - Trim content irrelevant to this role.
   - Keep to ~1-2 pages of markdown.
4. Produce `data/tailored/<job_id>-talking-points.md`: 5 bullets mapping the
   role's needs to evidence ids, plus 2 honest gaps with mitigation lines.
5. Update `applications` row (`resume_path`), then invoke
   **application-answer** for any screening questions visible on the apply
   page, and finally move the job to `pending_approval` via
   **application-tracker**.

## Hard rules — tailoring is NOT fabricating

- Never add employers, titles, dates, degrees, certifications, or skills that
  are not in the base resume or career profile.
- Never inflate scope ("led a team" when the profile doesn't say so).
- Emphasis, ordering, phrasing, and omission are allowed. Invention is not.
- If the posting demands something Phillip lacks, leave it unaddressed in the
  resume and flag it in talking points as a gap — do not paper over it.
