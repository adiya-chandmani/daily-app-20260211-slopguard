from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReplyTemplate:
    title: str
    body: str


def maintainer_reply(score_label: str, reasons: list[str]) -> ReplyTemplate:
    bullets = "\n".join([f"- {r}" for r in reasons])

    body = f"""Thanks for the report — we’re happy to take a look.

Before we can act on this, please provide concrete, verifiable details:

1) Exact affected version/commit
2) Clear steps to reproduce (copy/paste)
3) Expected vs actual behavior
4) Logs / stack traces / screenshots if applicable
5) If this is security-related: a minimal PoC and impact assessment

Our triage notes (automated heuristics; may be wrong):
- Slop-risk: {score_label}
{bullets}

If you can share the above details, we’ll re-triage quickly.
If not, we may close as “needs more info”.
"""

    return ReplyTemplate(title="Request for reproducible details", body=body)
