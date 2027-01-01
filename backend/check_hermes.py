"""Test the installed Hermes CLI and its MCP client with a temporary profile."""

import argparse
import asyncio
from contextlib import nullcontext
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile
from threading import Thread
from time import monotonic, sleep

import httpx
import uvicorn

from clavre_mcp.__main__ import HOST, local_app
from clavre_mcp.claim import AnalysisBlocked
from clavre_mcp.fortytwo import LaserBlueOnce, MODEL, valid_key

TOOLS = {"clavre_" + name for name in ("verify", "watch", "status", "changes", "approve", "unwatch")}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


async def interactive_watch(call, connection, report) -> None:
    """Allow only the installed Hermes consent prompt to supply the answer."""
    prepared = await call("watch", phase="prepare")
    require(prepared["status"] == "needs_confirmation" and prepared["schedule"] is None,
            "Expected a manual demo proposal")
    report("Catatan contoh: " + prepared["note_id"])
    report("Jika disetujui, tes menjalankan satu replay dan membaca temuan lalu berhenti.")
    report("Tidak ada unggahan, akses Box, panggilan model, atau jadwal.")
    report("Menunggu keputusan di prompt Hermes. [o] sekali atau [d] tolak, lalu Enter.")
    answer = await call("watch", phase="confirm", proposal_id=prepared["proposal_id"])
    counters = connection._elicitation.metrics
    require(counters["requests"] == 1, "Hermes did not receive one confirmation request")
    if answer.get("code") == "not_confirmed":
        require((await call("status"))["watch_id"] is None, "Unexpected watch after refusal")
        report("Tidak ada persetujuan. Tidak ada pemantauan atau replay.")
        return
    require(answer["status"] == "active" and counters["accepted"] == 1,
            "Hermes did not confirm this proposal")
    report("Hermes: satu konfirmasi diterima. Pemantauan sementara aktif.")
    wid = answer["watch_id"]
    try:
        require(answer["schedule"] is None, "Unexpected schedule")
        require((await call("changes", watch_id=wid))["findings"] == [], "Unexpected old finding")
        data = await call("verify", example="xlnet-mnli-m", watch_id=wid)
        margins = [row["margin_pp"] for row in data["xlnet"]]
        require(data["evidence_type"] == "historical_replay" and data["status"] == "context_changed"
                and margins == ["-0.4", "+0.6"] and data["ranking_changed"], "Replay mismatch")
        report("Replay historis MNLI-m: XLNet 89,8 → 90,8. RoBERTa 90,2.")
        report("Margin: −0,4 → +0,6 poin persentase. Kondisi pelatihan berbeda.")
        findings = (await call("changes", watch_id=wid))["findings"]
        require(len(findings) == 1 and findings[0]["finding_id"] == data["finding_id"]
                and findings[0]["decision"] == "pending", "Review mismatch")
        state = await call("status", watch_id=wid)
        require(state["pending"] == 1 and state["last_live_check_utc"] is None
                and state["next_check_utc"] is None, "Unexpected live state")
        report("Satu temuan terbaca. Belum ada keputusan untuk mengubah catatan.")
    finally:
        stopped = await call("unwatch", watch_id=wid, confirm=True)
        require(stopped["status"] == "stopped", "Local stop failed")
    state = await call("status")
    require(state["watch_id"] is None and state["pending"] == 0, "Temporary state still exists")
    report("Pemantauan berhenti. Tidak ada temuan tersisa atau perubahan file.")


async def check_claim(call, mode: str, report) -> None:
    from box_probe import EXPECTED, NAME, SIZE

    report(f"Hermes → clavre_verify · {NAME} · local fixture · Fortytwo {mode}")
    data = await call("verify", example="xlnet-mnli-m", note_id=NAME)
    if data["status"] == "blocked":
        report("Blocked: " + data["code"])
        raise RuntimeError("Analysis blocked")
    require(data["source"] == "local_fixture" and data["note_id"] == NAME
            and data["sha256"] == EXPECTED and data["bytes"] == SIZE
            and data["claim_line"] == 5, "Wrong fixture")
    require(data["status"] == "context_changed" and data["ranking_changed"]
            and data["evidence_type"] == "historical_replay"
            and data["roberta"]["score_pct"] == "90.2"
            and [row["score_pct"] for row in data["xlnet"]] == ["89.8", "90.8"]
            and [row["margin_pp"] for row in data["xlnet"]] == ["-0.4", "+0.6"]
            and data["xlnet_delta_pp"] == "+1.0", "Historical evidence mismatch")
    require(data["local_verdict"] == {
        "original_leader": "roberta_v1", "revised_leader": "xlnet_v2",
        "claim_holds_for": "v1_only",
    }, "Local verdict mismatch")
    report(f"SHA-256 matched ({SIZE} bytes). Claim located on line {data['claim_line']}.")
    report("Local MNLI-m dev, single model · XLNet v1 89.8%, v2 90.8%, RoBERTa v1 90.2%.")
    report("Local margins (XLNet minus RoBERTa) -0.4 to +0.6 pp. XLNet gain +1.0 pp.")
    report("Historical replay · context_changed · ranking_changed. Training settings differ.")
    model = data["fortytwo"]
    require(model["model"] == MODEL and model["mode"] == mode
            and model["verdict"] == data["local_verdict"], "Model result mismatch")
    if mode == "live_once":
        usage = model["usage"]
        require(usage["prompt_tokens"] > 0 and 0 < usage["completion_tokens"] <= 128,
                "Live usage missing")
        report(f"Live {MODEL} · {usage['prompt_tokens']} input + {usage['completion_tokens']} output tokens.")
    else:
        require(model["usage"] is None, "Unexpected billing data for a mock")
        report("Simulated Fortytwo HTTP response only. No live inference or credits used.")
    answer = model["verdict"]
    report(f"Validated {mode} · {answer['original_leader']} → {answer['revised_leader']} · "
           f"claim_holds_for={answer['claim_holds_for']}.")
    final = await call("status")
    require(final["watch_id"] is None and not final["pending"] and final["fortytwo_attempted"]
            and final["next_check_utc"] is None, "Unexpected final state")
    report("No watch, scheduled checks, Box access or note writes.")


async def exercise(config: dict, interactive: bool, report, *, box_test=False, laser_mode=None) -> None:
    # Use Hermes' own connection path, not a second standalone SDK client.
    from tools.mcp.manager import _connect_server
    from tools.mcp.handlers import _call_tool_answering_input

    async with asyncio.timeout(660 if interactive else 75 if box_test else 45 if laser_mode else 25):
        connection = await _connect_server("clavre", config)
        try:
            require({t.name for t in connection._tools} == TOOLS, "Unexpected tool list")
            session = connection.session

            async def call(name: str, **arguments) -> dict:
                response = await _call_tool_answering_input(session, "clavre", "clavre_" + name, arguments, {})
                require(not response.is_error, f"Failed tool: {name}")
                data = response.structured_content
                require(isinstance(data, dict) and data.get("mode") == "local_demo", "Unexpected mode")
                return data

            status = await call("status")
            require(status["status"] == "ready" and not status["scheduler_enabled"], "Unexpected status")
            if laser_mode:
                require(status["fortytwo_mode"] == laser_mode and not status["fortytwo_attempted"]
                        and not status["box_enabled"] and not status["uploads_enabled"],
                        "Wrong analysis mode")
                await check_claim(call, laser_mode, report)
                return
            if box_test:
                from box_reader import EXPECTED, NAME, SIZE
                import hashlib

                require(status["box_enabled"] and not status["uploads_enabled"], "Wrong access mode")
                report("Hermes connected to local Clavre MCP. One Box read via clavre-test.")
                note = await call("watch", phase="prepare", note_id=NAME)
                if note["status"] == "blocked":
                    report("Blocked: " + note["code"])
                    raise RuntimeError("Box read blocked")
                require(note["status"] == "read_only" and note["source"] == "sprites_box"
                        and note["version_pinned"] and note["note_id"] == NAME,
                        "Wrong data source")
                raw = note["markdown"].encode("utf-8")
                require(len(raw) == SIZE and hashlib.sha256(raw).hexdigest() == EXPECTED,
                        "Unexpected Markdown returned to Hermes")
                report(f"Hermes received {NAME}: {SIZE} bytes, pinned version, SHA-256 matched.")
                final = await call("status")
                require(final["watch_id"] is None and not final["pending"], "Unexpected watch")
                report("No active watch, schedule or Box writes.")
                return
            if interactive:
                require(status["client_form_support"] and not status["box_enabled"]
                        and not status["uploads_enabled"], "Unexpected client capabilities")
                report("Hermes terhubung lewat HTTP lokal. Enam tool Clavre ditemukan.")
                await interactive_watch(call, connection, report)
                return
            print("Hermes → clavre_status: ready. Form capability:", status["client_form_support"])
            replay = await call("verify", example="xlnet-mnli-m")
            margins = [r["margin_pp"] for r in replay["xlnet"]]
            require(margins == ["-0.4", "+0.6"] and replay["ranking_changed"], "Replay mismatch")
            print("Hermes → clavre_verify:", replay["status"], margins, "pp (historical)")
            prepared = await call("watch", phase="prepare")
            require(prepared["status"] == "needs_confirmation", "Unexpected watch state")
            confirmation = await call("watch", phase="confirm", proposal_id=prepared["proposal_id"])
            require(confirmation.get("code") == "not_confirmed", "Expected unattended form refusal")
            print("Hermes → clavre_watch: unattended confirmation declined.")
            saved = await call("approve", finding_id="test", revision=1,
                               request_id="test", decision="save_companion")
            require(saved["code"] == "uploads_disabled", "Uploads must be disabled")
            for name, args in [("changes", {}), ("unwatch", {"confirm": True})]:
                denied = await call(name, watch_id="not-active", **args)
                require(denied["status"] == "blocked", f"Unexpected {name} result")
            require((await call("status"))["watch_id"] is None, "Unexpected watch")
            print("All six tools responded. No active watch or upload.")
        finally:
            await connection.shutdown()


def check(url: str, token: str, home: Path, interactive: bool, report, *, box_test=False,
          laser_mode=None) -> None:
    os.environ.update(
        HERMES_HOME=str(home), CLAVRE_LOCAL_TOKEN=token, NO_PROXY=HOST + ",localhost",
        HERMES_NO_UPDATE_CHECK="1",
        DO_NOT_TRACK="1", HF_HUB_OFFLINE="1",
    )
    config = {"url": url, "headers": {"Authorization": "Bearer ${CLAVRE_LOCAL_TOKEN}"}}
    if interactive:
        require(sys.stdin.isatty(), "Interactive test requires a terminal.")
        config["elicitation"] = {"enabled": True, "timeout": 600}
    else:
        os.environ["HERMES_SINGLE_QUERY_SESSION"] = "1"
    (home / "config.yaml").write_text(
        json.dumps({"mcp_servers": {"clavre": config}}), encoding="utf-8"
    )
    with httpx.Client(trust_env=False, timeout=4) as client:
        for headers in [{}, {"Authorization": "Bearer invalid"}]:
            require(client.post(url, headers=headers).status_code == 401, "Expected HTTP 401")
    print("Local HTTP: missing and invalid bearer both rejected (401).", flush=True)
    if interactive or box_test or laser_mode:
        asyncio.run(exercise(config, interactive, report, box_test=box_test, laser_mode=laser_mode))
        return
    # Run the installed MCP command handler without triggering the desktop
    # launcher's first-run package updates inside the disposable profile.
    entry = (
        "from argparse import Namespace; from hermes_cli.mcp_config import cmd_mcp_test; "
        "raise SystemExit(cmd_mcp_test(Namespace(name='clavre')))"
    )
    proc = subprocess.run(
        [sys.executable, "-c", entry],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45,
    )
    print((proc.stdout + proc.stderr).replace(token, "[redacted]").strip(), flush=True)
    require(proc.returncode == 0, "Hermes CLI probe failed")
    asyncio.run(exercise(config, False, report))


def run(interactive: bool, report, *, box_reader=None, laser=None) -> None:
    token = secrets.token_urlsafe(32)
    with tempfile.TemporaryDirectory(prefix="clavre-hermes-") as temp, socket.socket() as listener:
        listener.bind((HOST, 0))
        port = listener.getsockname()[1]
        service = uvicorn.Server(uvicorn.Config(
            local_app(token, box_reader=box_reader, laser=laser),
            host=HOST, port=port, log_level="error", proxy_headers=False,
            access_log=False, timeout_graceful_shutdown=3,
        ))
        worker = Thread(target=service.run, kwargs={"sockets": [listener]}, daemon=True)
        worker.start()
        try:
            deadline = monotonic() + 10
            while worker.is_alive() and not service.started and monotonic() < deadline:
                sleep(0.05)
            require(service.started, "Local MCP server failed to start")
            check(f"http://{HOST}:{port}/mcp", token, Path(temp), interactive, report,
                  box_test=box_reader is not None, laser_mode=laser.mode if laser else None)
        finally:
            service.should_exit = True
            worker.join(6)
            require(not worker.is_alive(), "Local MCP server did not stop")
    report("PASS. Temporary profile removed and local listener closed.")


def prompt_api_key(*, conversation: bool = False) -> str:
    """Local masked input, never a CLI argument or persisted in the Hermes profile."""
    import tkinter as tk
    from tkinter import ttk

    window = tk.Tk()
    window.title("Clavre · Uji API Fortytwo")
    window.resizable(False, False)
    frame = ttk.Frame(window, padding=20)
    frame.pack()
    title = "Percakapan Hermes dan Laser Blue" if conversation else "Satu tes Laser Blue lewat Hermes"
    ttk.Label(frame, text=title, font=("Segoe UI", 13, "bold")).pack(anchor="w")
    detail = ("Dua permintaan ke api.fortytwo.network untuk pertanyaan demo,\n"
              "pemanggilan alat dan hasil publik. Maksimal 448 token keluaran.\n"
              if conversation else
              "Kirim klaim sintetis dan tiga skor ke api.fortytwo.network.\n"
              "Maksimal 128 token keluaran. Tes ini memakai kredit Fortytwo.\n")
    ttk.Label(frame, text=detail + (
        "Pastikan kredit cukup dan auto-reload mati untuk menghindari top-up.\n\n"
        "Tempel API key lengkap dari Fortytwo (hanya dipakai di proses ini)"
    )).pack(anchor="w", pady=(10, 5))
    entry = ttk.Entry(frame, show="*", width=64, exportselection=False)
    entry.pack(fill="x")
    hint = ttk.Label(frame, text="Kunci tidak disimpan di file atau profil Hermes.", wraplength=465)
    hint.pack(anchor="w", pady=(5, 15))
    value = ""

    def submit():
        nonlocal value
        candidate = entry.get().strip().removeprefix("Bearer ").strip()
        if len(candidate) >= 2 and candidate[0] == candidate[-1] and candidate[0] in ("'", '"'):
            candidate = candidate[1:-1].strip()
        if not valid_key(candidate):
            hint.configure(foreground="#B42318", text=(
                "Kunci kosong, tersamarkan atau mengandung spasi. Salin kunci lengkap "
                "saat dibuat di Fortytwo. Belum ada permintaan yang dikirim."
            ))
            return
        value = candidate
        entry.delete(0, "end")
        window.destroy()

    ttk.Button(frame, text="Jalankan sekali", command=submit).pack(side="right")
    ttk.Button(frame, text="Batal", command=window.destroy).pack(side="right", padx=8)
    window.bind("<Escape>", lambda event: window.destroy())
    window.after(600000, window.destroy)
    window.attributes("-topmost", True)
    entry.focus_set()
    window.mainloop()
    if not value:
        raise AnalysisBlocked("cancelled_before_request")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--interactive", action="store_true", help="Ask the operator through Hermes.")
    modes.add_argument("--box-file-id", help="Wake clavre-test for one authorized Box fixture read.")
    modes.add_argument("--laser-blue", action="store_true", help="Simulate the Fortytwo API offline.")
    modes.add_argument("--laser-blue-live-once", action="store_true",
                       help="Spend credits on one real comparison of the synthetic claim.")
    parser.add_argument("--prompt-key", action="store_true", help="Ask locally for a masked key.")
    parser.add_argument("--report", type=Path, help="Write only test milestones to a new file.")
    args = parser.parse_args()
    if args.prompt_key and not args.laser_blue_live_once:
        parser.error("--prompt-key requires --laser-blue-live-once")
    key = os.environ.pop("FORTYTWO_API_KEY", "")
    if not args.laser_blue_live_once or args.prompt_key:
        key = ""
    with (args.report.open("x", encoding="utf-8") if args.report else nullcontext()) as output:
        def report(message: str) -> None:
            print(message, flush=True)
            if output is not None:
                print(datetime.now(timezone.utc).isoformat(timespec="seconds"), message,
                      file=output, flush=True)

        if args.interactive or args.laser_blue or args.laser_blue_live_once:
            report(f"Clavre · Hermes {version('hermes-agent')} · MCP {version('mcp')} · lokal")
        laser = None
        try:
            reader = None
            if args.box_file_id is not None:
                from box_reader import make_reader
                reader = make_reader(args.box_file_id)
            if args.laser_blue:
                laser = LaserBlueOnce()
            if args.laser_blue_live_once:
                if args.prompt_key:
                    key = prompt_api_key()
                laser = LaserBlueOnce(authorize_paid_once=True, api_key=key)
                key = ""
            run(args.interactive, report, box_reader=reader, laser=laser)
        except AnalysisBlocked as error:
            report("Blocked: " + str(error))
            if str(error) == "cancelled_before_request":
                return
            raise SystemExit(1) from None
        except Exception as error:
            report(f"Test failed: {type(error).__name__}")
            if args.laser_blue_live_once:
                report("Request attempted." if laser and laser.attempted else "No request attempted.")
                raise SystemExit(1) from None
            raise


if __name__ == "__main__":
    main()
