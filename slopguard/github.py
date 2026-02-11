from __future__ import annotations

import json
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class GitHubItem:
    url: str
    title: str
    body: str
    author: str | None = None


def _run_gh(args: list[str]) -> str:
    p = subprocess.run(
        ["gh", *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return p.stdout


def fetch_issue_or_pr(url: str) -> GitHubItem:
    """Fetch a GitHub issue/PR body via `gh api`.

    Requires: gh auth already configured.
    """

    # Accept URLs like:
    # https://github.com/OWNER/REPO/issues/123
    # https://github.com/OWNER/REPO/pull/123
    parts = url.strip().split("/")
    if len(parts) < 7 or parts[2] != "github.com":
        raise ValueError("Expected a GitHub URL like https://github.com/<owner>/<repo>/issues/<n>")

    owner, repo, kind, number = parts[3], parts[4], parts[5], parts[6]
    if kind not in {"issues", "pull"}:
        raise ValueError("URL must contain /issues/<n> or /pull/<n>")

    endpoint = f"repos/{owner}/{repo}/{kind}/{number}"
    raw = _run_gh(["api", endpoint])
    data = json.loads(raw)

    title = data.get("title") or ""
    body = data.get("body") or ""
    user = (data.get("user") or {}).get("login")
    return GitHubItem(url=url, title=title, body=body, author=user)
