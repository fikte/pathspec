#!/usr/bin/env python3
"""Sync GitHub Issue reactions (+1 / heart) into themes/index.json for Pathspec."""

import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

REPO = os.environ.get("GITHUB_REPOSITORY", "fikte/pathspec")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
INDEX_FILE = pathlib.Path("themes/index.json")
LABEL_NAME = "theme-rating"


def gh_request(method: str, path: str, payload: dict | None = None):
    url = f"https://api.github.com{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "pathspec-theme-sync",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def ensure_label():
    try:
        gh_request("GET", f"/repos/{REPO}/labels/{LABEL_NAME}")
    except urllib.error.HTTPError as err:
        if err.code == 404:
            gh_request(
                "POST",
                f"/repos/{REPO}/labels",
                {
                    "name": LABEL_NAME,
                    "color": "0969DA",
                    "description": "Community theme upvote thread for Pathspec",
                },
            )
        else:
            raise


def list_rating_issues() -> dict[str, dict]:
    by_id: dict[str, dict] = {}
    page = 1
    while True:
        issues = gh_request(
            "GET",
            f"/repos/{REPO}/issues?labels={LABEL_NAME}&state=all&per_page=100&page={page}",
        )
        if not issues:
            break
        for issue in issues:
            if "pull_request" in issue:
                continue
            title = issue.get("title", "")
            # Format: "Theme: <Name> (<id>)"
            if "(" in title and title.endswith(")"):
                theme_id = title.rsplit("(", 1)[1][:-1].strip().lower()
                if theme_id:
                    by_id[theme_id] = issue
        if len(issues) < 100:
            break
        page += 1
    return by_id


def main() -> int:
    if not INDEX_FILE.exists():
        print("themes/index.json not found; run validate_and_index.py --build-index first.", file=sys.stderr)
        return 1
    if not TOKEN:
        print("GITHUB_TOKEN is required to sync reactions.", file=sys.stderr)
        return 1

    payload = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    themes = payload.get("themes", [])

    ensure_label()
    existing = list_rating_issues()

    for theme in themes:
        tid = theme["id"]
        issue = existing.get(tid)
        if issue is None:
            issue = gh_request(
                "POST",
                f"/repos/{REPO}/issues",
                {
                    "title": f"Theme: {theme['name']} ({tid})",
                    "body": (
                        f"React with 👍 or ❤️ on this issue to upvote **{theme['name']}** "
                        f"by `{theme['author']}` in Pathspec's Community Themes gallery.\n\n"
                        f"- Appearance: `{theme['appearance']}`\n"
                        f"- Background: `{theme['background']}` · Accent: `{theme['accent']}`"
                    ),
                    "labels": [LABEL_NAME],
                },
            )
            existing[tid] = issue
            print(f"Created rating issue #{issue['number']} for {tid}")

        reactions = issue.get("reactions", {}) or {}
        votes = int(reactions.get("+1", 0)) + int(reactions.get("heart", 0))
        theme["votes"] = votes
        theme["issueNumber"] = int(issue["number"])

    payload["themes"] = themes
    INDEX_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Synced ratings for {len(themes)} theme(s) into {INDEX_FILE}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
