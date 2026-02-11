from __future__ import annotations

import sys
from pathlib import Path

import typer

from .github import fetch_issue_or_pr
from .heuristics import label_for_score, score_text
from .templates import maintainer_reply

_APP_HELP = "Detect likely AI-slop in reports and draft a maintainer reply."
app = typer.Typer(add_completion=False, help=_APP_HELP)


@app.command()
def analyze(
    file: Path | None = typer.Option(None, "--file", "-f", help="Text file to analyze."),
    github_url: str | None = typer.Option(
        None, "--github-url", "-g", help="GitHub issue/PR URL."
    ),
    stdin: bool = typer.Option(False, "--stdin", help="Read text from stdin."),
    show_template: bool = typer.Option(
        True, "--template/--no-template", help="Print reply template."
    ),
):
    """Analyze text and print a slop-risk score + reasons."""

    sources = sum([file is not None, github_url is not None, stdin])
    if sources != 1:
        raise typer.BadParameter("Choose exactly one input: --file, --github-url, or --stdin")

    if file is not None:
        text = file.read_text(encoding="utf-8")
        title = str(file)
    elif github_url is not None:
        item = fetch_issue_or_pr(github_url)
        text = f"{item.title}\n\n{item.body}".strip()
        title = item.url
    else:
        text = sys.stdin.read()
        title = "stdin"

    result = score_text(text)
    label = label_for_score(result.score)

    typer.echo(f"Target: {title}")
    typer.echo(f"Slop score: {result.score} ({label})")
    typer.echo("Reasons:")
    for r in result.reasons:
        typer.echo(f"- {r}")

    if show_template:
        tpl = maintainer_reply(label, result.reasons)
        typer.echo("\n---\n")
        typer.echo(tpl.body.rstrip())


if __name__ == "__main__":
    app()
