# slopguard (Daily App 2026-02-11)

## Trend / why now
Open-source maintainers are reporting a wave of **low-quality, AI-generated “AI-slop”** (issues, PRs, and vulnerability reports) that wastes triage time.

Signals seen today/this week across sources:
- OSSF discussion about “AI-slop” best practices for maintainers.
- Industry coverage noting maintainers are overwhelmed by AI-generated submissions.

## Problem
Maintainers need a fast way to **spot likely low-signal reports** and respond consistently with a request for reproducible details.

## Solution
`slopguard` is a tiny CLI that:
1) Scores a report using conservative heuristics (not a classifier)
2) Explains the reasons behind the score
3) Drafts a maintainer-friendly reply requesting concrete reproduction details

## Core features
- Analyze text from a file, stdin, or a GitHub issue/PR URL (via `gh api`)
- Slop-risk score + reason list
- Auto-generated response template you can paste into the thread

## Scope cuts (intentionally NOT built)
- No ML model / no LLM calls
- No auto-closing issues or GitHub automation
- No database, web UI, or hosted service

## How to run
Prereqs: Python 3.10+

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .

# analyze a file
slopguard analyze --file path/to/report.txt

# analyze stdin
cat report.txt | slopguard analyze --stdin

# analyze a GitHub issue/PR (requires gh auth)
slopguard analyze --github-url https://github.com/OWNER/REPO/issues/123
```

## How to test
```bash
pip install -U pytest ruff
ruff check .
pytest -q
```
