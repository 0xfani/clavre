"""One pinned Markdown claim. Only the two baseline scores come from the note."""

from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import re
from typing import Literal

from pydantic import BaseModel

from box_probe import EXPECTED, NAME, SIZE
from .replay import CLAIM, NOTE_ID, historical_replay

FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / NOTE_ID
ROW = re.compile(r"- (XLNet|RoBERTa) v(\d+), table (\d+): (\d+\.\d+)%")


class AnalysisBlocked(Exception):
    """Only fixed diagnostic codes may leave the backend."""


class Verdict(BaseModel, extra="forbid", strict=True):
    original_leader: Literal["roberta_v1", "xlnet_v1", "tie"]
    revised_leader: Literal["roberta_v1", "xlnet_v2", "tie"]
    claim_holds_for: Literal["v1_only", "v2_only", "both", "neither"]


def analyze_fixture() -> dict:
    try:
        with FIXTURE.open("rb") as stream:
            raw = stream.read(SIZE + 1)
    except OSError:
        raise AnalysisBlocked("fixture_unavailable") from None
    return analyze_note(raw)


def analyze_note(raw: bytes, *, source="local_fixture") -> dict:
    if NOTE_ID != NAME or len(raw) != SIZE or sha256(raw).hexdigest() != EXPECTED:
        raise AnalysisBlocked("fixture_mismatch")

    lines = raw.decode("utf-8").splitlines()
    quotes = [(n, line) for n, line in enumerate(lines, 1) if line == CLAIM]
    rows = [match.groups() for line in lines if (match := ROW.fullmatch(line))]
    replay = historical_replay()
    first, second = replay["xlnet"]
    baseline = [("XLNet", first), ("RoBERTa", replay["roberta"])]
    if len(quotes) != 1 or rows != [
        (name, str(row["version"]), str(row["table"]), row["score_pct"])
        for name, row in baseline
    ]:
        raise AnalysisBlocked("baseline_mismatch")

    line_number, quote = quotes[0]
    x1, r1 = (Decimal(row[3]) for row in rows)
    x2 = Decimal(second["score_pct"])
    support = {(True, False): "v1_only", (False, True): "v2_only",
               (True, True): "both", (False, False): "neither"}
    verdict = Verdict(
        original_leader="roberta_v1" if r1 > x1 else "tie" if r1 == x1 else "xlnet_v1",
        revised_leader="roberta_v1" if r1 > x2 else "tie" if r1 == x2 else "xlnet_v2",
        claim_holds_for=support[r1 > x1, r1 > x2],
    )
    return {
        **replay, "claim": quote, "note_id": NOTE_ID, "source": source,
        "claim_line": line_number, "bytes": len(raw), "sha256": EXPECTED,
        "xlnet_delta_pp": format(x2 - x1, "+.1f"), "local_verdict": verdict.model_dump(),
    }
