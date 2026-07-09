---
name: recruiter-response
description: >
  Draft replies to recruiter outreach and follow-up messages. Use when Phillip
  forwards a recruiter message, or when the tracker flags stale applications
  needing follow-up. Drafts only — never sends anything itself.
---

# Recruiter Response

Draft messages; Phillip sends them (or explicitly approves sending).

## Procedure

1. Read config.yaml; stop if `enabled: false`.
2. Log inbound messages to `recruiter_messages` (direction `inbound`), linked
   to the job row when identifiable.
3. Classify: interview request, screening questions, rejection, cold outreach,
   comp discussion, status ping.
4. Draft a reply grounded in career-profile.yaml (same evidence rule as
   application-answer — no invented experience):
   - Interview request: accept, offer 2-3 concrete availability windows
     (ask Phillip for his calendar if unknown — do not guess).
   - Screening questions: answer via **application-answer** rules.
   - Comp: state the range derived from `preferences.min_base_salary_usd`;
     if unset, deflect gracefully ("depends on total comp and scope").
   - Cold outreach for a poor-fit role: polite decline, note what would be a
     fit (target_roles).
   - Rejection: brief thanks + door-open line; update job status to `rejected`.
5. Store the draft in `recruiter_messages` (direction `outbound`, `sent = 0`,
   `drafted_by = 'recruiter-response'`) and show it to Phillip.

## Tone

Professional, warm, brief (under 120 words unless answering technical
questions). First person, no corporate filler, no AI-sounding cadence.

## Hard rules

- Never send anything. `sent` flips to 1 only after Phillip confirms he sent
  it or explicitly tells the agent to send it through a connected channel.
- Never negotiate final compensation autonomously.
- Never share the resume file with an unverified third party without asking.
