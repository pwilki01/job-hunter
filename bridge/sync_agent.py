"""Outbound-only sync agent for Job Hunter.

Pushes dashboard-visible data to pw-website and pulls approve/skip commands.
No inbound ports on your PC — only HTTPS out to your Azure site.

Configure via environment variables (see bridge/.env.example) or bridge/config.local.yaml.

Run:  powershell -File bridge/run-sync.ps1
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent
DB = WORKSPACE / "data" / "jobs.db"
DEFAULT_SITE = "https://phillipwilkins.azurewebsites.net"
POLL_SECONDS = int(os.getenv("JOB_HUNTER_SYNC_INTERVAL", "60"))


def _config() -> tuple[str, str]:
    site = os.getenv("JOB_HUNTER_SITE_URL", DEFAULT_SITE).rstrip("/")
    token = os.getenv("JOB_HUNTER_SYNC_TOKEN", "").strip()
    if not token:
        print("ERROR: JOB_HUNTER_SYNC_TOKEN is not set.", file=sys.stderr)
        print("Copy bridge/.env.example to bridge/.env.local and fill in the token from Azure.", file=sys.stderr)
        sys.exit(1)
    return site, token


def _request(site: str, token: str, method: str, path: str, body=None):
    url = f"{site}{path}"
    data = None
    headers = {"Authorization": f"Bearer {token}"}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        detail = e.read().decode()
        raise RuntimeError(f"{method} {path} -> {e.code}: {detail}") from e


def _query(sql, args=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, args)]
    finally:
        con.close()


def _execute(sql_and_args):
    con = sqlite3.connect(DB)
    try:
        for sql, args in sql_and_args:
            con.execute(sql, args)
        con.commit()
    finally:
        con.close()


def _set_status(job_id: int, to_status: str, detail: str):
    rows = _query("SELECT status FROM jobs WHERE id = ?", (job_id,))
    if not rows:
        return False
    _execute([
        ("UPDATE jobs SET status = ? WHERE id = ?", (to_status, job_id)),
        (
            "INSERT INTO status_history (job_id, from_status, to_status, actor, detail) VALUES (?,?,?,?,?)",
            (job_id, rows[0]["status"], to_status, "phillip", detail),
        ),
    ])
    return True


def _export_jobs() -> list[dict]:
    rows = _query("SELECT * FROM v_pipeline")
    jobs = []
    for row in rows:
        job_id = row["id"]
        extra = _query(
            "SELECT match_reasons, apply_url FROM jobs WHERE id = ?",
            (job_id,),
        )
        answers = _query(
            "SELECT id, question, answer, evidence_ids, approved FROM answers WHERE job_id = ?",
            (job_id,),
        )
        jobs.append({
            "id": job_id,
            "title": row["title"],
            "company": row["company"],
            "location": row.get("location"),
            "remote": row.get("remote") or 0,
            "salary_min": row.get("salary_min"),
            "salary_max": row.get("salary_max"),
            "status": row["status"],
            "match_score": row.get("match_score"),
            "match_reasons": extra[0]["match_reasons"] if extra else None,
            "apply_url": extra[0]["apply_url"] if extra else None,
            "found_at": row.get("found_at"),
            "submitted_at": row.get("submitted_at"),
            "confirmation": row.get("confirmation"),
            "answers": answers,
        })
    return jobs


def _pull_commands(site: str, token: str) -> int:
    commands = _request(site, token, "GET", "/api/job-hunter/sync/commands")
    applied = 0
    for cmd in commands:
        action = cmd["action"]
        job_id = cmd["job_id"]
        if action == "approve":
            ok = _set_status(job_id, "approved", "approved via web dashboard (sync)")
        elif action == "skip":
            ok = _set_status(job_id, "skipped", "skipped via web dashboard (sync)")
        else:
            ok = False
        if ok:
            applied += 1
            print(f"Applied {action} for job {job_id} (cmd {cmd['id']})")
        _request(site, token, "POST", f"/api/job-hunter/sync/commands/{cmd['id']}/ack")
    return applied


def _push_jobs(site: str, token: str) -> int:
    jobs = _export_jobs()
    result = _request(site, token, "POST", "/api/job-hunter/sync/push", {"jobs": jobs})
    return result.get("jobs", len(jobs))


def main():
    if not DB.exists():
        print(f"ERROR: database not found at {DB}", file=sys.stderr)
        sys.exit(1)
    site, token = _config()
    print(f"Job Hunter sync agent -> {site}  (every {POLL_SECONDS}s, Ctrl+C to stop)")
    while True:
        try:
            n_cmd = _pull_commands(site, token)
            n_jobs = _push_jobs(site, token)
            print(f"Synced {n_jobs} jobs" + (f", applied {n_cmd} command(s)" if n_cmd else ""))
        except Exception as e:
            print(f"Sync error: {e}", file=sys.stderr)
        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
