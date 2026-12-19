#!/usr/bin/env python3
"""Push a file update directly to GitHub via the Contents REST API.

Designed for unattended scheduled runs using GITHUB_DAILY_PUSH_TOKEN
(proxy-swapped HTTP secret for api.github.com), avoiding interactive OAuth
git-push restrictions.
"""

import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

OWNER = "finefy980110"
REPO = "daily-ielts-reader"
BRANCH = "main"
API_BASE = f"https://api.github.com/repos/{OWNER}/{REPO}/contents"


def api_request(method: str, url: str, token: str, payload: dict | None = None) -> tuple[int, dict]:
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "daily-ielts-reader-updater",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError:
            parsed = {"raw": body}
        return exc.code, parsed


def main() -> int:
    parser = argparse.ArgumentParser(description="Commit and push a file via GitHub Contents API.")
    parser.add_argument(
        "--path",
        default="public/data/articles.json",
        help="Repository-relative file path to upload (default: public/data/articles.json)",
    )
    parser.add_argument(
        "--message",
        default="chore: update daily IELTS article",
        help="Commit message",
    )
    parser.add_argument(
        "--no-sync",
        action="store_true",
        help="Skip git fetch && git reset --hard origin/main after upload",
    )
    args = parser.parse_args()

    token = os.environ.get("GITHUB_DAILY_PUSH_TOKEN", "").strip()
    if not token:
        print("ERROR: GITHUB_DAILY_PUSH_TOKEN is not set.", file=sys.stderr)
        return 1

    repo_root = Path(__file__).resolve().parent.parent
    target_path = repo_root / args.path
    if not target_path.is_file():
        print(f"ERROR: File not found: {target_path}", file=sys.stderr)
        return 1

    raw_bytes = target_path.read_bytes()
    if args.path.endswith(".json"):
        json.loads(raw_bytes.decode("utf-8"))

    url = f"{API_BASE}/{args.path}"
    status, existing = api_request("GET", f"{url}?ref={BRANCH}", token)
    sha = None
    if status == 200:
        sha = existing.get("sha")
    elif status != 404:
        print(f"ERROR: Failed to fetch current file SHA (HTTP {status}): {existing}", file=sys.stderr)
        return 1

    payload = {
        "message": args.message,
        "content": base64.b64encode(raw_bytes).decode("ascii"),
        "branch": BRANCH,
    }
    if sha:
        payload["sha"] = sha

    put_status, result = api_request("PUT", url, token, payload)
    if put_status not in (200, 201):
        print(f"ERROR: GitHub API commit failed (HTTP {put_status}): {result}", file=sys.stderr)
        return 1

    commit_sha = result.get("commit", {}).get("sha", "")[:7]
    commit_url = result.get("commit", {}).get("html_url", "")
    print(f"Successfully committed {args.path} to {BRANCH}: {commit_sha} ({commit_url})")

    if not args.no_sync:
        subprocess.run(["git", "fetch", "origin"], cwd=repo_root, check=True)
        subprocess.run(["git", "reset", "--hard", f"origin/{BRANCH}"], cwd=repo_root, check=True)
        print(f"Local repository synced with origin/{BRANCH}.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
