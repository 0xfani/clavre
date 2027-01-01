"""One-use bridge to a fixed, pre-authorized Sprite. Never run during default tests."""

import asyncio
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from box_probe import EXPECTED, NAME, SIZE


def validated_snapshot(data):
    if (data.get("status") != "matched" or data.get("version_pinned") is not True
            or data.get("file") != NAME or data.get("bytes") != SIZE
            or not isinstance(data.get("markdown"), str)
            or hashlib.sha256(data["markdown"].encode()).hexdigest() != EXPECTED):
        return {"status": "blocked", "reason": "invalid_fixture_response"}
    return {"status": "matched", "markdown": data["markdown"]}


def fetch(file_id):
    fly = Path.home() / ".fly" / "bin" / "fly.exe"
    args = [
        str(fly) if fly.is_file() else "fly", "sprites", "exec", "-o", "your-fly-org",
        "-s", "clavre-test", "--no-port-forward", "--stdin", "--timeout", "30s",
        "--", "python3", "-IB", "-", file_id, "--include-note",
    ]
    # Send only the small stdlib probe via stdin. No service or file is installed.
    env = {k: v for k, v in os.environ.items() if k != "CLAVRE_LOCAL_TOKEN"}
    env.update(FLY_NO_UPDATE_CHECK="1", NO_COLOR="1")
    try:
        proc = subprocess.run(args, input=Path(__file__).with_name("box_probe.py").read_bytes(),
                              capture_output=True, timeout=50, env=env)
        data = json.loads(proc.stdout)
        if data.get("status") == "blocked":
            code = data.get("reason", "http_" + str(data.get("http_status", "error")))
            if isinstance(code, str) and re.fullmatch("[a-z_0-9]{1,48}", code):
                return {"status": "blocked", "reason": code}
        if proc.returncode == 0:
            return validated_snapshot(data)
    except (ValueError, OSError, AttributeError, subprocess.SubprocessError):
        pass
    return {"status": "blocked", "reason": "sprite_exec_failed"}


def make_reader(file_id, transport=fetch):
    if not re.fullmatch(r"[1-9][0-9]{0,24}", file_id):
        raise ValueError("Expected the numeric Box file ID")
    used = False

    async def once():
        nonlocal used
        if used:
            return {"status": "blocked", "reason": "read_already_attempted"}
        used = True
        return await asyncio.to_thread(transport, file_id)

    return once
