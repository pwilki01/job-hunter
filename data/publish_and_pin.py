"""Secret scan, publish job-hunter, update pins on pwilki01 GitHub profile."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"
GRAPHQL = "https://api.github.com/graphql"

# Patterns that must not appear in tracked files (real secrets, not placeholders)
BAD_PATTERNS = [
    re.compile(r"sk-or-v1-[a-zA-Z0-9]{20,}"),
    re.compile(r"ghp_[a-zA-Z0-9]{36}"),
    re.compile(r"gho_[a-zA-Z0-9]{36}"),
    re.compile(r"ghu_[a-zA-Z0-9]{36}"),
    re.compile(r"ghs_[a-zA-Z0-9]{36}"),
    re.compile(r"ghr_[a-zA-Z0-9]{36}"),
    re.compile(r"xox[baprs]-[a-zA-Z0-9-]{10,}"),
]

# Placeholder-only lines are OK
PLACEHOLDER_OK = re.compile(
    r"REPLACE_ME|REPLACE_WITH|test-sync-token-secret|sk-or-\.\.\.|example\.com",
    re.I,
)

PIN_REPOS = [
    "pw-website",
    "job-hunter",
    "fl-studio-plugin-organizer",
]

SKIP_SCAN = {
    ".git",
    "__pycache__",
    "venv",
    ".venv",
    "node_modules",
}


def log(msg: str) -> None:
    print(msg, flush=True)


def token() -> str:
    tok = os.environ.get("GH_TOK", "").strip()
    if tok:
        return tok
    # Git Credential Manager (Windows)
    try:
        proc = subprocess.run(
            ["git", "credential", "fill"],
            input="protocol=https\nhost=github.com\n\n",
            capture_output=True,
            text=True,
            timeout=15,
        )
        for line in proc.stdout.splitlines():
            if line.startswith("password="):
                return line.split("=", 1)[1].strip()
    except Exception:
        pass
    log("ERROR: No GitHub token. Set GH_TOK or sign in via Git Credential Manager.")
    sys.exit(1)


def api(method: str, path: str, body=None, *, graphql: bool = False):
    tok = token()
    url = (GRAPHQL if graphql else API) + ("" if graphql else path)
    headers = {
        "Authorization": f"Bearer {tok}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "pw-publish",
    }
    if graphql:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    else:
        data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            return r.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read()
        try:
            payload = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            payload = {"message": raw.decode(errors="replace")}
        return e.code, payload


def tracked_files() -> list[Path]:
    """Files that would be committed (respects .gitignore)."""
    proc = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--others", "--exclude-standard", "-c"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        # not a repo yet — walk with gitignore manually
        ignore = ROOT / ".gitignore"
        patterns = ignore.read_text(encoding="utf-8").splitlines() if ignore.exists() else []
        out = []
        for p in ROOT.rglob("*"):
            if not p.is_file():
                continue
            rel = p.relative_to(ROOT).as_posix()
            if any(part in SKIP_SCAN for part in p.parts):
                continue
            skip = False
            for pat in patterns:
                pat = pat.strip()
                if not pat or pat.startswith("#"):
                    continue
                if pat.endswith("/") and rel.startswith(pat):
                    skip = True
                    break
                if "*" in pat:
                    import fnmatch

                    if fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(p.name, pat):
                        skip = True
                        break
                elif rel == pat or rel.endswith("/" + pat):
                    skip = True
                    break
            if not skip:
                out.append(p)
        return out
    return [ROOT / line for line in proc.stdout.splitlines() if line.strip()]


def scan_secrets() -> list[str]:
    issues = []
    for path in tracked_files():
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel == "data/publish_and_pin.py":
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if PLACEHOLDER_OK.search(line):
                continue
            for pat in BAD_PATTERNS:
                if pat.search(line):
                    issues.append(f"{rel}:{i}: {pat.pattern}")
    return issues


def ensure_git_repo():
    if not (ROOT / ".git").exists():
        subprocess.run(["git", "-C", str(ROOT), "init"], check=True)
        subprocess.run(["git", "-C", str(ROOT), "branch", "-M", "main"], check=True)
    subprocess.run(["git", "-C", str(ROOT), "add", "-A"], check=True)
    status = subprocess.run(
        ["git", "-C", str(ROOT), "status", "--porcelain"],
        capture_output=True,
        text=True,
        check=True,
    )
    if status.stdout.strip():
        subprocess.run(
            [
                "git",
                "-C",
                str(ROOT),
                "commit",
                "-m",
                "Initial public release: OpenClaw job-hunter workspace with approval gates",
            ],
            check=True,
        )
        log("Committed job-hunter")
    else:
        log("job-hunter: nothing new to commit")


def ensure_remote_repo():
    code, repo = api("GET", "/repos/pwilki01/job-hunter")
    if code == 200:
        log("GitHub repo job-hunter already exists")
        return
    code, resp = api(
        "POST",
        "/user/repos",
        {
            "name": "job-hunter",
            "description": (
                "OpenClaw multi-agent job search workspace: scout, match, tailor, "
                "human-in-the-loop approval, SQLite tracker"
            ),
            "private": False,
            "auto_init": False,
        },
    )
    if code not in (200, 201):
        log(f"Failed to create repo: {code} {resp}")
        sys.exit(1)
    log("Created public repo pwilki01/job-hunter")


def push_repo():
    remote = subprocess.run(
        ["git", "-C", str(ROOT), "remote", "get-url", "origin"],
        capture_output=True,
        text=True,
    )
    if remote.returncode != 0:
        subprocess.run(
            [
                "git",
                "-C",
                str(ROOT),
                "remote",
                "add",
                "origin",
                "https://github.com/pwilki01/job-hunter.git",
            ],
            check=True,
        )
    subprocess.run(["git", "-C", str(ROOT), "push", "-u", "origin", "main"], check=True)
    log("Pushed job-hunter to GitHub")


def repo_node_id(name: str) -> str:
    code, data = api("GET", f"/repos/pwilki01/{name}")
    if code != 200:
        log(f"Cannot resolve repo {name}: {code} {data}")
        sys.exit(1)
    return data["node_id"]


def user_node_id() -> str:
    code, data = api("GET", "/user")
    if code != 200:
        log(f"Cannot resolve user: {code} {data}")
        sys.exit(1)
    return data["node_id"]


def set_pins():
    owner_id = user_node_id()
    pinned = [{"id": repo_node_id(n), "type": "REPOSITORY"} for n in PIN_REPOS]
    query = """
    mutation($input: ChangePinnedItemsInput!) {
      changePinnedItems(input: $input) {
        owner { ... on User { login pinnedItems(first: 6) {
          nodes { ... on Repository { name } }
        }}}}
      }
    }
    """
    code, resp = api(
        "POST",
        "",
        {"query": query, "variables": {"input": {"ownerId": owner_id, "pinnedItems": pinned}}},
        graphql=True,
    )
    if code != 200 or resp.get("errors"):
        log(f"Pin mutation failed: {code} {resp}")
        sys.exit(1)
    nodes = (
        resp.get("data", {})
        .get("changePinnedItems", {})
        .get("owner", {})
        .get("pinnedItems", {})
        .get("nodes", [])
    )
    log("Pinned: " + ", ".join(n["name"] for n in nodes))


def ensure_public(name: str):
    code, data = api("GET", f"/repos/pwilki01/{name}")
    if code != 200:
        return
    if not data.get("private"):
        log(f"{name}: already public")
        return
    code, resp = api("PATCH", f"/repos/pwilki01/{name}", {"private": False})
    if code == 200:
        log(f"{name}: made public")
    else:
        log(f"{name}: could not make public: {code} {resp}")


def main():
    log("=== Secret scan (job-hunter) ===")
    issues = scan_secrets()
    if issues:
        log("BLOCKED — secrets found:")
        for i in issues:
            log(f"  {i}")
        sys.exit(1)
    log("No real API keys/tokens in tracked files.")

    log("\n=== Publish job-hunter ===")
    ensure_git_repo()
    ensure_remote_repo()
    push_repo()

    log("\n=== Ensure repos public ===")
    for name in PIN_REPOS:
        ensure_public(name)

    log("\n=== Update profile pins ===")
    set_pins()
    log("\nDone. Profile pins: " + ", ".join(PIN_REPOS))


if __name__ == "__main__":
    main()
