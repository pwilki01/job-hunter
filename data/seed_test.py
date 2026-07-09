"""Insert a sample pending_approval job for testing the dashboard. Safe to re-run."""
import json
import sqlite3
from pathlib import Path

con = sqlite3.connect(Path(__file__).parent / "jobs.db")
con.execute("DELETE FROM jobs WHERE dedupe_key = 'test'")
cur = con.execute(
    """INSERT INTO jobs (dedupe_key,title,company,location,remote,salary_min,salary_max,
       apply_url,ats,status,match_score,match_reasons)
       VALUES ('test','Principal Generative AI Engineer','Acme AI','Remote (US)',1,180000,220000,
       'https://boards.greenhouse.io/acmeai/jobs/123','greenhouse','pending_approval',94,?)""",
    (json.dumps({
        "strengths": ["Strong RAG match (Setup Expert)", "Azure OpenAI stack", "Multi-agent architecture"],
        "weaknesses": ["They want 3 years of LangGraph"],
        "evidence_ids": ["rag-setup-expert", "agents-orchestration", "eval-golden-dataset"],
    }),),
)
con.execute(
    "INSERT INTO answers (job_id,question,answer,evidence_ids) VALUES (?,?,?,?)",
    (cur.lastrowid,
     "Describe your experience with generative AI.",
     "I built Setup Expert, a production RAG assistant on Azure OpenAI and Azure AI Search...",
     json.dumps(["rag-setup-expert", "rag-hybrid-retrieval"])),
)
con.commit()
print("seeded test job id", cur.lastrowid)
