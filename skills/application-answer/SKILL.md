---
name: application-answer
description: >
  Draft answers to application/screening questions (e.g. "Describe your
  experience with generative AI"), grounded ONLY in the career profile
  evidence store. Use during application prep or live form-filling.
---

# Application Answer

Write truthful, specific answers to application questions.

## The one rule that matters

**Every claim in every answer must map to an evidence id in
`C:\Users\pwilk\job-hunter\profile\career-profile.yaml`.** If no evidence item
supports an answer, say less or answer honestly that the experience is
adjacent. Never invent projects, employers, metrics, or years of experience.

## Procedure

1. Read config.yaml; stop if `enabled: false`.
2. For each question:
   - Select 1-3 relevant evidence ids.
   - Draft a 3-6 sentence answer that is concrete (systems built, tools used,
     outcomes) and mirrors the question's vocabulary.
   - Style: first person, confident, zero filler ("passionate", "synergy"),
     no em-dash-heavy AI cadence, reads like a person typing quickly but well.
3. Store each answer in the `answers` table with its `evidence_ids` JSON array
   and `approved = 0`.
4. Standard questions:
   - Salary expectation: use `preferences.min_base_salary_usd` as the floor;
     give a range, or "flexible depending on total comp" if the floor is unset.
   - Work authorization / relocation: answer from `candidate` fields; if blank,
     mark the answer `NEEDS PHILLIP` and do not guess.
   - "Why this company": ground it in the posting text and public company
     info gathered during scouting; never fake personal history with the company.
5. Diversity/veteran/disability self-identification questions: always leave as
   `NEEDS PHILLIP` — the agent never answers these.

## Output

The drafted Q&A list with evidence ids per answer, flagging any `NEEDS PHILLIP`
items. These go into the approval card.
