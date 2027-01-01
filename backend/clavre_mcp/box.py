"""Private, single-owner Box demo. No network calls during public replay."""
from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import time
from urllib.error import HTTPError
from uuid import uuid4

import box_probe
from .claim import AnalysisBlocked, analyze_note


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_note(file_id):
    try:
        data = box_probe.check(file_id, include_note=True, include_version=True)
        return data["version"], data["markdown"].encode("utf-8")
    except box_probe.Blocked as exc:
        raise AnalysisBlocked(str(exc)) from None
    except HTTPError as exc:
        raise AnalysisBlocked(f"box_http_{exc.code}") from None
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError, AttributeError):
        raise AnalysisBlocked("box_unavailable") from None


class Monitor:
    def __init__(self, root, reader=read_note):
        root = Path(root)
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.file_id = (root / "file-id").read_text("ascii").strip()
        if not re.fullmatch(r"[1-9][0-9]{0,24}", self.file_id):
            raise ValueError("Invalid private file binding")
        self.reader = reader
        self.path = root / "watch.sqlite3"
        with self.tx() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS watch (
                id TEXT PRIMARY KEY, file TEXT, version TEXT, state TEXT,
                last_success TEXT, last_attempt TEXT, error TEXT, evidence TEXT,
                finding TEXT UNIQUE, decision TEXT, lease TEXT, expires REAL,
                trigger_name TEXT)""")
            db.execute("CREATE UNIQUE INDEX IF NOT EXISTS one_active ON watch(state) WHERE state='active'")
            db.execute("UPDATE watch SET state='needs_reconfirmation' WHERE state='active' AND file<>?",
                       (self.file_id,))

    @contextmanager
    def tx(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            with db:
                db.execute("BEGIN IMMEDIATE")
                yield db
        finally:
            db.close()

    def snapshot(self):
        version, raw = self.reader(self.file_id)
        if not isinstance(version, str) or not re.fullmatch(r"[1-9][0-9]{0,24}", version):
            raise AnalysisBlocked("missing_version")
        return version, dict(analyze_note(raw, source="sprites_box"), version_pinned=True,
                             box_read_utc=utc(), fortytwo=None)

    def active(self):
        with self.tx() as db:
            return db.execute("SELECT * FROM watch WHERE file=? AND state='active'",
                              (self.file_id,)).fetchone()

    def status(self):
        with self.tx() as db:
            row = db.execute("SELECT * FROM watch WHERE file=? ORDER BY rowid DESC LIMIT 1",
                             (self.file_id,)).fetchone()
        if not row:
            return dict(watch_id=None, watch_state="inactive", pending=0)
        active = row["state"] == "active"
        return dict(watch_id=row["id"] if active else None, watch_state=row["state"],
                    pending=int(bool(active and row["finding"] and not row["decision"])),
                    last_success_utc=row["last_success"], last_attempt_utc=row["last_attempt"],
                    last_error=row["error"], last_trigger=row["trigger_name"])

    def start(self, version):
        current, _ = self.snapshot()
        if current != version:
            raise AnalysisBlocked("baseline_changed")
        wid = uuid4().hex
        with self.tx() as db:
            if db.execute("SELECT 1 FROM watch WHERE state='active'").fetchone():
                raise AnalysisBlocked("already_active")
            db.execute("INSERT INTO watch(id,file,version,state) VALUES(?,?,?,'active')",
                       (wid, self.file_id, version))
        return wid

    def tick(self, wid=None, trigger="scheduled"):
        lease = uuid4().hex
        with self.tx() as db:
            row = db.execute("SELECT * FROM watch WHERE state='active' AND file=?",
                             (self.file_id,)).fetchone()
            if not row or (wid is not None and row["id"] != wid):
                raise AnalysisBlocked("unknown_watch")
            if (row["expires"] or 0) > time.time():
                raise AnalysisBlocked("busy")
            db.execute("UPDATE watch SET lease=?,expires=? WHERE id=?",
                       (lease, time.time()+120, row["id"]))
        # Never hold the SQLite lock over a gateway call.
        error = None
        try:
            version, evidence = self.snapshot()
            if version != row["version"]:
                raise AnalysisBlocked("baseline_changed")
        except AnalysisBlocked as exc:
            error = str(exc)
        with self.tx() as db:
            if not db.execute("""UPDATE watch SET lease=NULL,expires=NULL,last_attempt=?,
                trigger_name=?,error=? WHERE id=? AND lease=? AND state='active' AND expires>?""",
                (utc(), trigger, error, row["id"], lease, time.time())).rowcount:
                raise AnalysisBlocked("stale_job")
            if error in ("baseline_changed","wrong_fixture","fixture_mismatch","missing_version",
                         "baseline_mismatch"):
                db.execute("UPDATE watch SET state='needs_reconfirmation' WHERE id=?", (row["id"],))
            if not error:
                finding = row["finding"] or uuid4().hex
                db.execute("UPDATE watch SET evidence=?,finding=?,last_success=? WHERE id=?",
                           (json.dumps(evidence), finding, utc(), row["id"]))
        if error:
            raise AnalysisBlocked(error)
        return dict(evidence, watch_id=row["id"], finding_id=finding)

    def decide(self, finding, request):
        with self.tx() as db:
            return bool(db.execute("""UPDATE watch SET decision=? WHERE file=? AND state='active'
                AND finding=? AND (decision IS NULL OR decision=?)""",
                (request, self.file_id, finding, request)).rowcount)

    def stop(self, wid):
        with self.tx() as db:
            return bool(db.execute("UPDATE watch SET state='stopped' WHERE file=? AND id=? AND state='active'",
                                   (self.file_id, wid)).rowcount)


def private_monitor():
    os.umask(0o077)
    return Monitor(Path.home() / ".clavre")


if __name__ == "__main__":
    try:
        private_monitor().tick()
        print("Box check completed. Historical evidence only.")
    except AnalysisBlocked as exc:
        if str(exc) == "unknown_watch":
            print("No active watch. Skipped.")
        else:
            raise SystemExit(str(exc)) from None

