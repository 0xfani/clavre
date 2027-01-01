"""Single-owner local demo. All mutable state belongs to one server process."""

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Annotated, Any, Literal
from uuid import uuid4

from mcp.server import MCPServer
from mcp.server.mcpserver import (
    AcceptedElicitation, CancelledElicitation, Context, DeclinedElicitation, Elicit, Resolve,
)
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field, StrictBool

from .claim import AnalysisBlocked, analyze_fixture
from .fortytwo import LaserBlueOnce
from .replay import CLAIM, NOTE_ID, historical_replay


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def result(status: str, **data) -> dict[str, Any]:
    return {"mode": "local_demo", "status": status, "time_utc": now(), **data}


def blocked(code: str, reason: str) -> dict[str, Any]:
    return result("blocked", code=code, reason=reason)


def supports_form(ctx: Context) -> bool:
    caps = ctx.client_capabilities
    return bool(caps and caps.elicitation and caps.elicitation.form is not None)


def unexpected_arguments(ctx: Context, allowed: set[str]) -> bool:
    supplied = ctx.request_context.params.get("arguments") or {}
    return bool(supplied.keys() - allowed)


WATCH_ARGUMENTS = {"phase", "note_id", "proposal_id"}


class ConfirmDemo(BaseModel):
    confirm: StrictBool = Field(description="Start this temporary local demo watch.")


Answer = AcceptedElicitation[ConfirmDemo] | CancelledElicitation | DeclinedElicitation | None


@dataclass
class Demo:
    proposal: str | None = None
    watch: str | None = None
    finding: str | None = None
    checked: str | None = None
    decision_request: str | None = None

    def active(self, watch_id: str) -> bool:
        return self.watch is not None and self.watch == watch_id


def create_server(*, box_reader=None, laser: LaserBlueOnce | None = None) -> MCPServer:
    if box_reader is not None and laser is not None:
        raise ValueError("Box and model tests must run separately.")
    live = laser is not None and laser.mode == "live_once"
    server = MCPServer(
        "Clavre", version="0.1.0", log_level="WARNING",
        instructions=("Read-only test. Use clavre_watch prepare once to read the fixed Box fixture. "
                      "No monitoring, writes, schedules or uploads." if box_reader else
            "One paid Laser Blue comparison of the pinned synthetic claim and three scores. "
            "Use clavre_verify with demo-xlnet.md once. No Box access." if live else
            "Local, single-owner test using only the built-in XLNet historical example. "
            "No uploads, live checks or schedules. State resets when the process ends."
        ),
    )
    demo = Demo()
    read = ToolAnnotations(read_only_hint=True, open_world_hint=False)
    local = ToolAnnotations(destructive_hint=False, open_world_hint=False)

    @server.tool(annotations=read)
    async def clavre_status(ctx: Context, watch_id: str | None = None) -> dict[str, Any]:
        """Report local watch state, client capabilities and offline limitations."""
        if watch_id is not None and not demo.active(watch_id):
            return blocked("unknown_watch", "No such active demo watch.")
        return result(
            "ready", watch_id=demo.watch, persistence="memory",
            last_replay_utc=demo.checked, last_live_check_utc=None, next_check_utc=None,
            pending=int(bool(demo.finding and not demo.decision_request)),
            client_form_support=supports_form(ctx),
            box_enabled=box_reader is not None, uploads_enabled=False, scheduler_enabled=False,
            fortytwo_mode=laser.mode if laser else "off",
            fortytwo_attempted=laser.attempted if laser else False,
        )

    @server.tool(annotations=ToolAnnotations(destructive_hint=False, open_world_hint=live))
    async def clavre_verify(
        ctx: Context, example: Literal["xlnet-mnli-m"],
        watch_id: str | None = None,
        note_id: Literal["demo-xlnet.md"] | None = None,
    ) -> dict[str, Any]:
        """Replay XLNet vs RoBERTa. With note_id, check the pinned note using the server's mode."""
        # The SDK discards extra arguments by default. Never silently answer
        # requests for a different paper or split with the demo observations.
        if unexpected_arguments(ctx, {"example", "watch_id", "note_id"}):
            return blocked("unsupported_request", "Only the built-in XLNet replay is available.")
        if note_id is not None:
            if watch_id is not None or box_reader is not None:
                return blocked("unsupported_request", "Fixture analysis runs separately from Box and watches.")
            try:
                analysis = analyze_fixture()
                model = await laser.compare(analysis) if laser else None
            except AnalysisBlocked as error:
                return blocked(str(error), "Claim analysis stopped. No automatic retry.")
            return result(**analysis, fortytwo=model)
        if watch_id is not None:
            if not demo.active(watch_id):
                return blocked("unknown_watch", "No such active demo watch.")
            demo.checked = now()
            demo.finding = demo.finding or uuid4().hex
        return result(**historical_replay(), watch_id=watch_id,
                      finding_id=demo.finding if watch_id else None)

    # The SDK negotiates an input-required response or a legacy form. The
    # confirmation is not part of the tool arguments exposed to the model.
    def ask_owner(ctx: Context, phase: str, proposal_id: str | None) -> Elicit[ConfirmDemo] | None:
        if phase != "confirm" or not proposal_id or proposal_id != demo.proposal:
            return None
        if unexpected_arguments(ctx, WATCH_ARGUMENTS) or not supports_form(ctx):
            return None
        return Elicit(
            f"Start a temporary watch on {NOTE_ID}? {CLAIM} "
            "Checks are manual. No files are read or written.", ConfirmDemo,
        )

    @server.tool(annotations=local)
    async def clavre_watch(
        ctx: Context, phase: Literal["prepare", "confirm"],
        answer: Annotated[Answer, Resolve(ask_owner)],
        note_id: Literal["demo-xlnet.md"] = NOTE_ID,
        proposal_id: str | None = None,
    ) -> dict[str, Any]:
        """Prepare the bound note. Box test mode permits one read and never activates a watch."""
        if unexpected_arguments(ctx, WATCH_ARGUMENTS):
            return blocked("unsupported_request", "Only phase, note_id and proposal_id are allowed.")
        if laser is not None:
            return blocked("read_only", "Analysis mode does not start a watch.")
        if box_reader is not None:
            if phase != "prepare" or proposal_id is not None:
                return blocked("read_only", "Box test mode does not start a watch.")
            snapshot = await box_reader()
            if snapshot["status"] != "matched":
                return blocked(snapshot["reason"], "Box read did not complete.")
            return result("read_only", source="sprites_box", note_id=note_id, schedule=None,
                          markdown=snapshot["markdown"], version_pinned=True)
        if demo.watch:
            return blocked("already_active", "Stop the active demo watch first.")
        if phase == "prepare":
            demo.proposal = uuid4().hex
            return result("needs_confirmation", proposal_id=demo.proposal,
                          note_id=note_id, baseline=CLAIM, schedule=None)
        if not proposal_id or proposal_id != demo.proposal:
            return blocked("stale_proposal", "Prepare a new demo watch.")
        if not supports_form(ctx) or answer is None:
            return blocked("form_unavailable", "The client must support MCP form elicitation.")
        demo.proposal = None
        if not isinstance(answer, AcceptedElicitation) or not answer.data or answer.data.confirm is not True:
            return blocked("not_confirmed", "No watch was started.")
        demo.watch = uuid4().hex
        return result("active", watch_id=demo.watch, schedule=None, next_action="clavre_verify")

    @server.tool(annotations=read)
    async def clavre_changes(watch_id: str) -> dict[str, Any]:
        """Read the current demo finding without changing the review decision."""
        if not demo.active(watch_id):
            return blocked("unknown_watch", "No such active demo watch.")
        findings = []
        if demo.finding:
            findings.append({
                "finding_id": demo.finding, "revision": 1,
                "decision": "keep_original" if demo.decision_request else "pending",
                "evidence": historical_replay(),
            })
        return result("ok", watch_id=watch_id, findings=findings)

    @server.tool(annotations=local)
    async def clavre_approve(
        finding_id: str, revision: int, request_id: str,
        decision: Literal["keep_original", "save_companion"],
    ) -> dict[str, Any]:
        """Record keep_original locally. Saving a companion is disabled in local mode."""
        if decision == "save_companion":
            return blocked("uploads_disabled", "This demo cannot save or upload files.")
        if not request_id.strip() or not demo.finding or finding_id != demo.finding or revision != 1:
            return blocked("invalid_review", "Check the pending finding, revision and request ID.")
        if demo.decision_request and demo.decision_request != request_id:
            return blocked("already_decided", "The original has already been kept.")
        demo.decision_request = request_id
        return result("recorded", finding_id=finding_id, decision=decision, request_id=request_id)

    @server.tool(annotations=ToolAnnotations(destructive_hint=True, open_world_hint=False))
    async def clavre_unwatch(watch_id: str, confirm: StrictBool) -> dict[str, Any]:
        """Stop a confirmed local demo watch and clear its temporary review state."""
        nonlocal demo
        if not confirm or not demo.active(watch_id):
            return blocked("invalid_stop", "Confirm an active demo watch ID.")
        demo = Demo()
        return result("stopped", watch_id=watch_id)

    return server
