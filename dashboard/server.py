"""Job Hunter dashboard server.

Serves dashboard/index.html plus a read-only JSON API over data/jobs.db,
and accepts approve/skip actions which are written to the DB the same way
the application-tracker skill writes them.

Run: python server.py  (or dashboard/serve.ps1) then open http://localhost:8787
"""
import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).parent
DB = HERE.parent / "data" / "jobs.db"
PORT = 8787


def query(sql, args=()):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute(sql, args)]
    finally:
        con.close()


def execute(sql_and_args):
    con = sqlite3.connect(DB)
    try:
        for sql, args in sql_and_args:
            con.execute(sql, args)
        con.commit()
    finally:
        con.close()


def set_status(job_id, to_status, detail):
    rows = query("SELECT status FROM jobs WHERE id = ?", (job_id,))
    if not rows:
        return {"error": f"job {job_id} not found"}
    execute([
        ("UPDATE jobs SET status = ? WHERE id = ?", (to_status, job_id)),
        ("INSERT INTO status_history (job_id, from_status, to_status, actor, detail) VALUES (?,?,?,?,?)",
         (job_id, rows[0]["status"], to_status, "phillip", detail)),
    ])
    return {"ok": True, "job_id": job_id, "status": to_status}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif path == "/api/pipeline":
            self._send(200, query("SELECT * FROM v_pipeline"))
        elif path == "/api/counts":
            self._send(200, query("SELECT status, COUNT(*) AS n FROM jobs GROUP BY status"))
        elif path.startswith("/api/job/"):
            job_id = path.rsplit("/", 1)[-1]
            job = query("SELECT * FROM jobs WHERE id = ?", (job_id,))
            if not job:
                self._send(404, {"error": "not found"})
                return
            job[0]["answers"] = query("SELECT question, answer, evidence_ids, approved FROM answers WHERE job_id = ?", (job_id,))
            job[0]["history"] = query("SELECT from_status, to_status, changed_at, actor, detail FROM status_history WHERE job_id = ? ORDER BY changed_at", (job_id,))
            self._send(200, job[0])
        else:
            self._send(404, {"error": "not found"})

    def do_POST(self):
        path = urlparse(self.path).path
        parts = path.strip("/").split("/")  # api/approve/<id> | api/skip/<id>
        if len(parts) == 3 and parts[0] == "api" and parts[1] in ("approve", "skip"):
            job_id = int(parts[2])
            if parts[1] == "approve":
                result = set_status(job_id, "approved", "approved via dashboard")
            else:
                result = set_status(job_id, "skipped", "skipped via dashboard")
            self._send(200 if "ok" in result else 404, result)
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"Job Hunter dashboard: http://localhost:{PORT}  (db: {DB})")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
