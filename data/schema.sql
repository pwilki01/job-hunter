-- Job Hunter tracker schema (SQLite)
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS jobs (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    -- dedupe key: lower(company) || '|' || lower(title) || '|' || location
    dedupe_key      TEXT NOT NULL UNIQUE,
    title           TEXT NOT NULL,
    company         TEXT NOT NULL,
    location        TEXT,
    remote          INTEGER DEFAULT 0,          -- 0/1
    salary_min      INTEGER,
    salary_max      INTEGER,
    currency        TEXT DEFAULT 'USD',
    discovery_url   TEXT,                       -- where the scout found it (may be LinkedIn/Indeed)
    apply_url       TEXT,                       -- company ATS / career-site URL (the only place we apply)
    ats             TEXT,                       -- workday | greenhouse | lever | ashby | other
    description     TEXT,                       -- full posting text
    posted_at       TEXT,                       -- ISO date if known
    found_at        TEXT NOT NULL DEFAULT (datetime('now')),
    -- pipeline status
    status          TEXT NOT NULL DEFAULT 'new'
                    CHECK (status IN ('new','scored','archived','preparing',
                                      'pending_approval','approved','skipped',
                                      'applied','interview','offer','rejected',
                                      'withdrawn','follow_up')),
    match_score     INTEGER,                    -- 0-100
    match_reasons   TEXT,                       -- JSON: {"strengths":[...],"weaknesses":[...],"evidence_ids":[...]}
    notes           TEXT
);

CREATE TABLE IF NOT EXISTS applications (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id              INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    resume_path         TEXT,                   -- tailored resume file
    cover_letter_path   TEXT,
    prepared_at         TEXT DEFAULT (datetime('now')),
    approved_at         TEXT,
    approved_via        TEXT,                   -- telegram | dashboard | chat
    submitted_at        TEXT,
    submission_method   TEXT,                   -- browser-automation | manual
    confirmation        TEXT                    -- confirmation number / screenshot path
);

CREATE TABLE IF NOT EXISTS answers (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id        INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    question      TEXT NOT NULL,
    answer        TEXT NOT NULL,
    evidence_ids  TEXT NOT NULL,   -- JSON array of career-profile evidence ids backing this answer
    approved      INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS status_history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id      INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,
    from_status TEXT,
    to_status   TEXT NOT NULL,
    changed_at  TEXT NOT NULL DEFAULT (datetime('now')),
    actor       TEXT,              -- skill name or 'phillip'
    detail      TEXT
);

CREATE TABLE IF NOT EXISTS recruiter_messages (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id      INTEGER REFERENCES jobs(id) ON DELETE SET NULL,
    direction   TEXT NOT NULL CHECK (direction IN ('inbound','outbound')),
    channel     TEXT,              -- email | linkedin | phone
    body        TEXT,
    drafted_by  TEXT,              -- 'recruiter-response' when agent-drafted
    sent        INTEGER DEFAULT 0, -- outbound drafts require approval before sending
    created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_jobs_status  ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_score   ON jobs(match_score);
CREATE INDEX IF NOT EXISTS idx_hist_job     ON status_history(job_id);
CREATE INDEX IF NOT EXISTS idx_answers_job  ON answers(job_id);

-- Convenience view for the daily report and dashboard
CREATE VIEW IF NOT EXISTS v_pipeline AS
SELECT
    j.id, j.title, j.company, j.location, j.remote,
    j.salary_min, j.salary_max, j.status, j.match_score,
    j.apply_url, j.found_at,
    a.submitted_at, a.confirmation
FROM jobs j
LEFT JOIN applications a ON a.job_id = j.id
ORDER BY
    CASE j.status
        WHEN 'pending_approval' THEN 0
        WHEN 'approved'         THEN 1
        WHEN 'preparing'        THEN 2
        WHEN 'interview'        THEN 3
        WHEN 'follow_up'        THEN 4
        WHEN 'applied'          THEN 5
        ELSE 9
    END,
    j.match_score DESC;
