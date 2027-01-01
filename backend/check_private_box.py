"""Use the installed Hermes client with private Fly stdio. Never print file IDs."""
import argparse
import asyncio
import json
import os
from pathlib import Path
import tempfile
import subprocess
import sys

from box_probe import EXPECTED, NAME, SIZE
from check_hermes import TOOLS, require


def config():
    return dict(command=str(Path.home()/".fly"/"bin"/"fly.exe"),
                args=["sprites","exec","-o","your-fly-org","-s","clavre-agent",
                      "--no-port-forward","--stdin","--timeout","180s",
                      "--dir","/home/sprite/clavre/box-v2","--",
                      "/home/sprite/clavre/.venv/bin/python","-B","-m","clavre_mcp","--box"],
                env={"FLY_NO_UPDATE_CHECK":"1","NO_COLOR":"1"},
                connect_timeout=60, timeout=60)


async def exercise(cfg, action):
    from tools.mcp.manager import _connect_server
    from tools.mcp.handlers import _call_tool_answering_input
    connection = await _connect_server("clavre", cfg)
    try:
        require({t.name for t in connection._tools} == TOOLS, "Tool mismatch")

        async def call(tool, **args):
            res = await _call_tool_answering_input(connection.session, "clavre",
                                                   "clavre_"+tool, args, {})
            data = res.structured_content
            require(not res.is_error and data and data["mode"]=="private_box","Invalid MCP response")
            if data["status"]=="blocked":
                raise RuntimeError(data["code"])
            return data

        status = await call("status")
        require(status["persistence"]=="sqlite" and status["box_enabled"]
                and status["uploads_enabled"] == (action=="export") and status["fortytwo_mode"]=="off","Wrong mode")
        print("Hermes -> private clavre-agent -> six MCP tools. SQLite. Model disabled.")
        if action=="export":
            items=(await call("changes",watch_id=status["watch_id"]))["findings"]
            require(len(items)==1 and status["client_form_support"],"Review unavailable")
            item=items[0]
            args=dict(finding_id=item["finding_id"],revision=1,request_id="review-v1-"+item["finding_id"],
                      decision="save_companion")
            first=await call("approve",**args)
            print("Box companion:",first["status"])
            require(first["status"] in ("exported","already_exported"),"Export incomplete")
            require((await call("approve",**args))["status"]=="already_exported","Replay failed")
            print("PASS. Repeated request returned already_exported.")
            return
        if action=="status":
            print(json.dumps({k:v for k,v in status.items() if k!="watch_id"}, indent=2))
            if status["watch_id"]:
                findings = await call("changes",watch_id=status["watch_id"])
                items = findings["findings"]
                print("Saved findings:",len(items))
                if items:
                    data = items[0]["evidence"]
                    require(len(items)==1 and data["source"]=="sprites_box"
                            and data["sha256"]==EXPECTED and data["version_pinned"]
                            and data["claim_line"]==5 and data["bytes"]==SIZE
                            and data["evidence_type"]=="historical_replay"
                            and data["status"]=="context_changed" and data["ranking_changed"]
                            and [r["margin_pp"] for r in data["xlnet"]]==["-0.4","+0.6"],
                            "Stored evidence mismatch")
                    print("Stored Box evidence verified:",data["box_read_utc"],
                          "historical replay, margins -0.4 / +0.6 pp,",items[0]["decision"])
                if status.get("last_error"):
                    raise RuntimeError("Last Box check failed")
                if status.get("last_success_utc"):
                    require(bool(items), "Missing persisted finding")
            return
        if action=="watch":
            require(status["client_form_support"],"No approval dialog available")
            p = await call("watch",phase="prepare")
            require(p["sha256"]==EXPECTED and p["version_pinned"],"Wrong note")
            started = await call("watch",phase="confirm",proposal_id=p["proposal_id"])
            require(started["status"]=="active","Not activated")
            print("Watch activated. Scheduling is managed separately in Fly.")
            return
        data = await call("verify",example="xlnet-mnli-m",note_id=NAME)
        require(data["source"]=="sprites_box" and data["version_pinned"]
                and data["bytes"]==SIZE and data["sha256"]==EXPECTED and data["claim_line"]==5
                and "markdown" not in data and data["fortytwo"] is None,"Invalid Box evidence")
        require(data["status"]=="context_changed" and data["ranking_changed"]
                and data["evidence_type"]=="historical_replay"
                and data["roberta"]["score_pct"]=="90.2"
                and [r["score_pct"] for r in data["xlnet"]]==["89.8","90.8"]
                and [r["margin_pp"] for r in data["xlnet"]]==["-0.4","+0.6"]
                and data["local_verdict"]["claim_holds_for"]=="v1_only","Wrong verdict")
        print(data["box_read_utc"],NAME,"220 bytes, pinned Box version, SHA-256 matched, claim line 5.")
        print("Historical MNLI-m dev: XLNet 89.8 -> 90.8 vs RoBERTa 90.2. Margins -0.4 -> +0.6 pp.")
        print("PASS context_changed / ranking_changed. Original v1 claim holds.")
    finally:
        await connection.shutdown()


def worker(action):
    home = Path(os.environ["HERMES_HOME"])
    cfg = config()
    if action=="export":
        cfg["args"].append("--allow-export")
    if action in ("watch","export"):
        cfg["elicitation"]={"enabled":True,"timeout":90}
    else:
        os.environ["HERMES_SINGLE_QUERY_SESSION"]="1"
    (home/"config.yaml").write_text(json.dumps({"mcp_servers":{"clavre":cfg}}))
    asyncio.run(exercise(cfg, action))


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action",choices=["verify","status","watch","export"],default="verify",nargs="?")
    action = parser.parse_args().action
    os.environ.pop("FORTYTWO_API_KEY",None)
    # Hermes holds its log open on Windows until interpreter shutdown.
    with tempfile.TemporaryDirectory(prefix="clavre-box-") as home:
        env = dict(os.environ, HERMES_HOME=home, HERMES_NO_UPDATE_CHECK="1",
                   DO_NOT_TRACK="1", HF_HUB_OFFLINE="1")
        proc = subprocess.run([sys.executable, "-B", "-c",
                               "import sys,check_private_box as box;box.worker(sys.argv[1])", action],
                              cwd=Path(__file__).resolve().parent, env=env, timeout=210)
    raise SystemExit(proc.returncode)
