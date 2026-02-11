from slopguard.heuristics import label_for_score, score_text


def test_empty_text():
    r = score_text("")
    assert r.score == 0


def test_ai_self_reference_scores_higher():
    txt = "As an AI language model, I cannot browse the internet. I hope this helps."
    r = score_text(txt)
    assert r.score >= 3
    assert label_for_score(r.score) in {"MEDIUM", "HIGH"}


def test_concrete_technical_text_scores_low():
    txt = """Bug in v1.2.3

Steps to reproduce:
1. run `slopguard analyze --stdin`
2. observe stack trace

Expected: exits 0
Actual: exits 1
Log: FileNotFoundError at line 42
"""
    r = score_text(txt)
    assert r.score <= 2
