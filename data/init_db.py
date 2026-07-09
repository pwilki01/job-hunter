"""Initialize (or re-apply) the job-hunter tracker database from schema.sql."""
import sqlite3
from pathlib import Path

here = Path(__file__).parent
con = sqlite3.connect(here / "jobs.db")
con.executescript((here / "schema.sql").read_text(encoding="utf-8"))
con.commit()
names = [r[0] for r in con.execute(
    "SELECT name FROM sqlite_master WHERE type IN ('table','view') AND name NOT LIKE 'sqlite_%' ORDER BY name"
)]
print("objects:", ", ".join(names))
