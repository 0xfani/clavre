"""Pinned observations for one historical example. No live paper downloads."""

from decimal import Decimal

NOTE_ID = "demo-xlnet.md"
CLAIM = "RoBERTa v1 leads XLNet v1 on MNLI-m development accuracy."


def observation(paper: str, version: int, table: int, page: int, score: str) -> dict:
    return {
        "arxiv": paper, "version": version, "table": table, "page": page,
        "score_pct": score, "url": f"https://arxiv.org/pdf/{paper}v{version}#page={page}",
    }


def historical_replay() -> dict:
    reference = observation("1907.11692", 1, 5, 8, "90.2")
    results = [
        observation("1906.08237", 1, 4, 10, "89.8"),
        observation("1906.08237", 2, 5, 8, "90.8"),
    ]
    margins = [Decimal(row["score_pct"]) - Decimal(reference["score_pct"]) for row in results]
    for row, margin in zip(results, margins):
        row["margin_pp"] = format(margin, "+.1f")
    return {
        "status": "context_changed",
        "evidence_type": "historical_replay",
        "metric": "MNLI-m development accuracy, single model",
        "claim": CLAIM,
        "roberta": reference,
        "xlnet": results,
        "ranking_changed": margins[0] * margins[1] < 0,
        "impact": (
            f"RoBERTa led XLNet v1 by {abs(margins[0])} percentage points. "
            f"XLNet v2 leads RoBERTa by {margins[1]} percentage points. "
            "Training settings changed. Review the comparison before revising the note."
        ),
    }
