"""Opt-in private stdio MCP server for the bound Box note."""
import asyncio
import json
from time import monotonic
from typing import Annotated, Literal, Any
from uuid import uuid4

from mcp.server import MCPServer
from mcp.server.mcpserver import AcceptedElicitation, Context, Elicit, Resolve
from pydantic import BaseModel, StrictBool

from .claim import AnalysisBlocked
from .replay import CLAIM, NOTE_ID, historical_replay
from .server import WATCH_ARGUMENTS, supports_form, unexpected_arguments, now


class Consent(BaseModel):
    confirm: StrictBool


def result(status, **fields):
    return dict(mode="private_box", time_utc=now(), status=status, **fields)


def blocked(code):
    return result("blocked", code=code)


def create_box_server(monitor, allow_export=False):
    server = MCPServer("Clavre", version="0.2.0", log_level="WARNING",
                       instructions="One bound Box demo note. Read-only. Historical evidence. "
                       "Monitoring and any companion creation require separate owner confirmation.")
    proposal = {}

    @server.tool()
    async def clavre_status(ctx: Context, watch_id: str | None = None) -> dict[str, Any]:
        """Show persistent state. Schedules are managed externally by Fly."""
        state = monitor.status()
        if watch_id is not None and watch_id != state["watch_id"]:
            return blocked("unknown_watch")
        return result("ready", **state, persistence="sqlite", box_enabled=True,
                      uploads_enabled=allow_export, client_form_support=supports_form(ctx),
                      scheduler="external", fortytwo_mode="off")

    @server.tool()
    async def clavre_verify(ctx: Context, example: Literal["xlnet-mnli-m","transformer-v1-v7","transformer-v5-v7"],
                            note_id: Literal["demo-xlnet.md"] | None = None,
                            watch_id: str | None = None) -> dict[str, Any]:
        """No IDs replays public evidence. note_id reads Box. watch_id checks an active watch."""
        if unexpected_arguments(ctx, {"example","note_id","watch_id"}) or (
                note_id is not None and watch_id is not None):
            return blocked("unsupported_request")
        if example.startswith("transformer-"):
            if watch_id is not None or note_id is not None:
                return blocked("unsupported_request")
            from .transformer import compare
            with monitor.tx() as db:
                db.execute("CREATE TABLE IF NOT EXISTS reviews(key TEXT PRIMARY KEY, request TEXT)")
                reviewed={row[0] for row in db.execute("SELECT key FROM reviews")}
            report=compare(1 if example=="transformer-v1-v7" else 5,reviewed)
            return result(**report)
        try:
            if watch_id is not None:
                return result(**await asyncio.to_thread(monitor.tick, watch_id, "manual"))
            if note_id is not None:
                _, evidence = await asyncio.to_thread(monitor.snapshot)
                return result(**evidence)
            return result(**historical_replay())
        except AnalysisBlocked as exc:
            return blocked(str(exc))

    def valid(pid):
        return bool(pid and pid == proposal.get("id") and monotonic() < proposal["until"])

    def ask(ctx: Context, phase: str, proposal_id: str | None) -> Elicit[Consent] | None:
        if (phase == "confirm" and valid(proposal_id) and supports_form(ctx)
                and not unexpected_arguments(ctx, WATCH_ARGUMENTS)):
            return Elicit(f"Monitor {NOTE_ID} from Box? {CLAIM} Allow scheduled read-only "
                          "checks against historical evidence until stopped. No uploads.", Consent)
        return None

    from mcp.server.mcpserver import CancelledElicitation, DeclinedElicitation
    Answer = AcceptedElicitation[Consent] | DeclinedElicitation | CancelledElicitation | None

    @server.tool()
    async def clavre_watch(ctx: Context, phase: Literal["prepare","confirm"],
                           answer: Annotated[Answer, Resolve(ask)],
                           note_id: Literal["demo-xlnet.md"] = NOTE_ID,
                           proposal_id: str | None = None) -> dict[str, Any]:
        """Preview a Box baseline. Activate only after an owner form and a second version check."""
        if unexpected_arguments(ctx, WATCH_ARGUMENTS):
            return blocked("unsupported_request")
        if monitor.active():
            return blocked("already_active")
        try:
            if phase == "prepare":
                proposal.clear()
                version, evidence = await asyncio.to_thread(monitor.snapshot)
                proposal.update(id=uuid4().hex, version=version, until=monotonic()+600)
                return result("needs_confirmation", proposal_id=proposal["id"], note_id=note_id,
                              baseline=CLAIM, source=evidence["source"], sha256=evidence["sha256"],
                              version_pinned=True, schedule="external")
            if not valid(proposal_id):
                return blocked("stale_proposal")
            version = proposal["version"]
            proposal.clear()
            if not (supports_form(ctx) and isinstance(answer, AcceptedElicitation)
                    and answer.data and answer.data.confirm is True):
                return blocked("not_confirmed")
            wid = await asyncio.to_thread(monitor.start, version)
            return result("active", watch_id=wid, schedule="external")
        except AnalysisBlocked as exc:
            return blocked(str(exc))

    @server.tool()
    async def clavre_changes(watch_id: str) -> dict[str, Any]:
        """Read the last successful evidence with the latest check error, if any."""
        row = monitor.active()
        if not row or row["id"] != watch_id:
            return blocked("unknown_watch")
        items = []
        if row["finding"]:
            items.append(dict(finding_id=row["finding"], revision=1,
                              decision=(row["decision"] if row["decision"] in ("exported","exporting")
                                        else "keep_original" if row["decision"] else "pending"),
                              evidence=json.loads(row["evidence"])))
        return result("ok", findings=items, last_error=row["error"], last_success_utc=row["last_success"])

    def ask_save(ctx: Context, finding_id: str, revision: int, request_id: str,
                 decision: str) -> Elicit[Consent] | None:
        if not allow_export or decision!="save_companion" or revision!=1 or not supports_form(ctx):
            return None
        row=monitor.active()
        if (row and row["finding"]==finding_id and not row["decision"] and not row["error"]
                and not unexpected_arguments(ctx, {"finding_id","revision","request_id","decision"})):
            from .export import draft
            return Elicit("Create Clavre-XLNet-review.md alongside demo-xlnet.md in Box? "
                          "No overwrite or sharing.\n"+draft().decode(), Consent)
        return None

    @server.tool()
    async def clavre_approve(ctx: Context, finding_id: str, revision: int, request_id: str,
                             answer: Annotated[Answer, Resolve(ask_save)],
                             decision: Literal["keep_original","save_companion"]) -> dict[str, Any]:
        """Keep the original or create one owner-confirmed companion in export mode."""
        if unexpected_arguments(ctx, {"finding_id","revision","request_id","decision"}):
            return blocked("unsupported_request")
        if decision=="save_companion" and allow_export:
            from .export import save
            row=monitor.active()
            if revision!=1 or not row or not finding_id or row["finding"]!=finding_id:
                return blocked("invalid_review")
            if row["decision"]!="exported" and not (supports_form(ctx) and
                    isinstance(answer,AcceptedElicitation) and answer.data and answer.data.confirm is True):
                return blocked("not_confirmed")
            try:
                return result(await asyncio.to_thread(save,monitor,finding_id,request_id))
            except AnalysisBlocked as exc:
                return blocked(str(exc))
        if finding_id.startswith("1706.03762:") and decision=="keep_original":
            from .transformer import compare
            if (finding_id not in {x["key"] for x in compare().get("findings",[])}
                    or not request_id.strip() or len(request_id)>128 or revision!=1):
                return blocked("invalid_review")
            with monitor.tx() as db:
                db.execute("CREATE TABLE IF NOT EXISTS reviews(key TEXT PRIMARY KEY, request TEXT)")
                db.execute("INSERT OR IGNORE INTO reviews VALUES(?,?)",(finding_id,request_id))
            return result("recorded", decision=decision)
        if request_id in ("exported","exporting"):
            return blocked("invalid_review")
        if decision != "keep_original":
            return blocked("uploads_disabled")
        if (revision != 1 or not request_id.strip() or len(request_id)>128
                or not monitor.decide(finding_id, request_id)):
            return blocked("invalid_review")
        return result("recorded", decision=decision, finding_id=finding_id)

    @server.tool()
    async def clavre_unwatch(watch_id: str, confirm: StrictBool) -> dict[str, Any]:
        """Stop future checks for this watch."""
        if not confirm or not monitor.stop(watch_id):
            return blocked("invalid_stop")
        return result("stopped", watch_id=watch_id)

    return server

