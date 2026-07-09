---
name: job-match
description: >
  Score a job posting 0-100 against Phillip's career profile. Use after
  job-scout records new jobs, or when asked "how well do I match this job".
---

# Job Match

Score jobs in status `new` against `C:\Users\pwilk\job-hunter\profile\career-profile.yaml`.

## Before anything

Read `C:\Users\pwilk\job-hunter\config.yaml`. If `enabled: false`, stop.
Note `matching.approval_threshold` (default 80) and `matching.archive_below`
(default 50), plus `limits.max_prepared_per_day`.

## Scoring rubric (0-100)

| Component | Max | How |
| --- | --- | --- |
| Role/title fit | 20 | Exact target-role match 20; adjacent (e.g. "ML Engineer") 12; stretch 5 |
| Skills overlap | 30 | Fraction of the posting's required skills present in `skills` |
| Evidence strength | 25 | Required experience areas backed by concrete `experience_evidence` items (RAG, agents, evaluation, Azure) |
| Seniority fit | 10 | Level matches (Senior/Principal); over/under-leveled loses points |
| Logistics | 10 | Remote/location matches `preferences`; salary at/above floor |
| Freshness | 5 | Posted <= 3 days ago 5; <= 7 days 3; older 0 |

Penalties: hard requirement Phillip clearly lacks (e.g. "must have PhD",
security clearance) — cap at 60 and record it in weaknesses. Any
`preferences.dealbreakers` hit — score 0 and archive.

## Procedure

1. For each job in status `new`: score with the rubric. Be honest — inflated
   scores waste the approval queue.
2. Write `match_score` and `match_reasons` as JSON:
   `{"strengths": [...], "weaknesses": [...], "evidence_ids": [...]}` where
   `evidence_ids` are the career-profile items supporting the strengths.
3. Update status and log to `status_history` (actor `job-match`):
   - score >= approval_threshold → status `preparing`, then invoke
     **resume-tailor** (respect `max_prepared_per_day`; overflow stays
     `scored` and is picked up next scan)
   - archive_below <= score < approval_threshold → status `scored`
   - score < archive_below → status `archived`

## Hard rules

- Every strength MUST cite an evidence id that exists in career-profile.yaml.
- Never claim a skill absent from the profile just to raise a score.

## Output

Table: title — company — score — top strength — top weakness — new status.
