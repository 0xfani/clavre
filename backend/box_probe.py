"""One read-only Sprites 2 Box smoke test. Run via stdin on the selected Sprite."""

import hashlib
import json
import re
import subprocess
import sys
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, ProxyHandler, build_opener

NAME = "demo-xlnet.md"
SIZE = 220
EXPECTED = "92ffd2cbe2893ec483cb61859ffe28e82aaf9af2bf4e0f6691e167fadec975e0"
GATEWAY = re.compile(r"http://sprite\.internal/v1/gateway/box/[a-zA-Z0-9_-]+/?")


class Blocked(Exception):
    """Messages are fixed and safe to print without Box or connection details."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def find_box():
    outcome = subprocess.run(
        ["sprite-env", "connectors", "find", "box"], capture_output=True, timeout=5,
    )
    if outcome.returncode:
        raise Blocked("connector_discovery_failed")
    return json.loads(outcome.stdout)


def get(url, limit):
    # Only the connector gateway may serve the response. No external redirect,
    # proxy, bearer token, Box SDK, or error body in the logs.
    with build_opener(ProxyHandler({}), NoRedirect()).open(url, timeout=8) as response:
        if response.status != 200:
            raise Blocked("unexpected_response")
        data = response.read(limit + 1)
        if len(data) > limit:
            raise Blocked("size_limit")
        return data


def check(file_id, discover=find_box, read=get, *, include_note=False, include_version=False):
    if not re.fullmatch(r"[1-9][0-9]{0,24}", file_id):
        raise Blocked("invalid_file_id")
    info = discover()
    if info.get("match") != "connected" or len(info.get("candidates") or []) > 1:
        raise Blocked("box_not_uniquely_connected")
    base = info["connector"]["gateway_base_url"]
    if not GATEWAY.fullmatch(base):
        raise Blocked("unexpected_gateway")
    endpoint = base.rstrip("/") + "/2.0/files/" + file_id
    meta = json.loads(read(endpoint + "?fields=id,name,size,file_version", 16384))
    if meta.get("id") != file_id or meta.get("name") != NAME or meta.get("size") != SIZE:
        raise Blocked("wrong_fixture")
    version = (meta.get("file_version") or {}).get("id")
    if not isinstance(version, str) or not re.fullmatch(r"[1-9][0-9]{0,24}", version):
        raise Blocked("missing_version")
    body = read(endpoint + "/content?version=" + version, SIZE)
    if len(body) != SIZE or hashlib.sha256(body).hexdigest() != EXPECTED:
        raise Blocked("fixture_mismatch")
    result = {"status": "matched", "file": NAME, "bytes": SIZE, "version_pinned": True}
    if include_version:
        result["version"] = version
    if include_note:
        # Only the exact public fixture can pass the digest check above.
        result["markdown"] = body.decode("utf-8")
    return result


def main():
    try:
        if len(sys.argv) != 2 and sys.argv[2:] != ["--include-note"]:
            raise Blocked("one_file_id_required")
        outcome = check(sys.argv[1], include_note=len(sys.argv) == 3)
    except Blocked as error:
        outcome = {"status": "blocked", "reason": str(error)}
    except HTTPError as error:
        outcome = {"status": "blocked", "http_status": error.code}
    except (OSError, subprocess.SubprocessError, KeyError, ValueError, TypeError, AttributeError):
        outcome = {"status": "blocked", "reason": "connector_or_response_error"}
    print(json.dumps(outcome))
    return 0 if outcome["status"] == "matched" else 1


if __name__ == "__main__":
    sys.exit(main())
