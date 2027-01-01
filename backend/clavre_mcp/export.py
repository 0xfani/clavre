"""Create-only companion for one pinned note, after interactive confirmation."""
import json
from hashlib import sha256
from urllib.error import HTTPError
from urllib.request import build_opener, ProxyHandler, Request
from uuid import uuid4
import subprocess
import re
import box_probe as probe
from .claim import AnalysisBlocked
from .replay import historical_replay

NAME = "Clavre-XLNet-review.md"


def draft():
    data = historical_replay()
    rows = [data["roberta"], *data["xlnet"]]
    lines = ["# XLNet · Historical evidence", "", "> "+data["claim"], "",
             "MNLI-m development accuracy, single model. The original v1 claim holds.", ""]
    for label, row in zip(("RoBERTa v1","XLNet v1","XLNet v2"), rows):
        margin = row.get("margin_pp")
        lines.append(f"- [{label}, table {row['table']}]({row['url']}) — {row['score_pct']}%"
                     + (f" ({margin} pp vs RoBERTa v1)" if margin else " (reference)"))
    return ("\n".join(lines)+"\n\n"+data["impact"]+"\n").encode()


def destination(file_id, expected):
    info = probe.find_box()
    if info.get("match")!="connected" or len(info.get("candidates") or [])>1:
        raise AnalysisBlocked("box_unavailable")
    base = info["connector"]["gateway_base_url"].rstrip("/")
    if not probe.GATEWAY.fullmatch(base):
        raise AnalysisBlocked("invalid_gateway")
    data = probe.check(file_id, discover=lambda: info, include_version=True)
    meta = json.loads(probe.get(base+"/2.0/files/"+file_id+"?fields=id,parent,file_version",16384))
    folder = meta["parent"]["id"]
    if (meta["id"]!=file_id or not re.fullmatch(r"[0-9]{1,25}",folder)
            or expected!=data["version"] or expected!=meta["file_version"]["id"]):
        raise AnalysisBlocked("baseline_changed")
    return base, folder


def upload(target, body):
    base, folder = target
    b = uuid4().hex
    attrs = json.dumps({"name":NAME,"parent":{"id":folder}})
    payload = (f'--{b}\r\nContent-Disposition: form-data; name="attributes"\r\n\r\n{attrs}\r\n'
               f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{NAME}"\r\n'
               'Content-Type: text/markdown\r\n\r\n').encode()+body+f'\r\n--{b}--\r\n'.encode()
    req = Request(base+"/upload/files/content",data=payload,
                  headers={"Content-Type":"multipart/form-data; boundary="+b})
    with build_opener(ProxyHandler({}),probe.NoRedirect()).open(req,timeout=12) as resp:
        if resp.status!=201:
            raise AnalysisBlocked("check_destination")
        entry, = json.loads(resp.read(65536))["entries"]
    fid = entry["id"]
    if entry["name"]!=NAME or not re.fullmatch("[1-9][0-9]{0,24}",fid):
        raise AnalysisBlocked("check_destination")
    if probe.get(base+"/2.0/files/"+fid+"/content", len(body))!=body:
        raise AnalysisBlocked("check_destination")
    return fid


def save(monitor, finding, request, resolve=destination, send=upload):
    row = monitor.active()
    if not row or row["finding"]!=finding or row["error"] or not request.strip() or len(request)>128:
        raise AnalysisBlocked("invalid_review")
    body = draft()
    key = sha256(body).hexdigest()
    with monitor.tx() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS exports(
             finding TEXT PRIMARY KEY, request TEXT, digest TEXT, remote TEXT)""")
        previous = db.execute("SELECT * FROM exports WHERE finding=?",(finding,)).fetchone()
        if previous:
            if previous["remote"] and previous["request"]==request and previous["digest"]==key:
                return "already_exported"
            raise AnalysisBlocked("check_destination")
        if row["decision"]:
            raise AnalysisBlocked("already_decided")
    try:
        target = resolve(monitor.file_id,row["version"])
        with monitor.tx() as db:
            if not db.execute("""UPDATE watch SET decision='exporting' WHERE id=? AND state='active'
                 AND decision IS NULL AND finding=? AND error IS NULL AND lease IS NULL""",
                 (row["id"],finding)).rowcount:
                raise AnalysisBlocked("stale_review")
            db.execute("INSERT INTO exports VALUES(?,?,?,NULL)",(finding,request,key))
        # A timeout leaves a durable reservation. Never automatically retry a POST.
        fid = send(target,body)
        with monitor.tx() as db:
            db.execute("UPDATE exports SET remote=? WHERE finding=?",(fid,finding))
            db.execute("UPDATE watch SET decision='exported' WHERE id=?",(row["id"],))
        return "exported"
    except HTTPError as exc:
        raise AnalysisBlocked(f"box_http_{exc.code}") from None
    except (probe.Blocked, OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, AttributeError):
        raise AnalysisBlocked("check_destination") from None

