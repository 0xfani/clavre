import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from mcp import Client
from mcp.types import ElicitResult

from clavre_mcp.box import Monitor
from clavre_mcp.box_server import create_box_server
from clavre_mcp.claim import FIXTURE, AnalysisBlocked
from clavre_mcp.replay import NOTE_ID


async def accept(*args):
    return ElicitResult(action="accept", content={"confirm": True})


class PrivateBox(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root/"file-id").write_text("123")
        self.raw = FIXTURE.read_bytes()
        self.read = Mock(return_value=("42", self.raw))
        self.db = Monitor(self.root, self.read)

    async def call(self, c, name, **args):
        reply = await c.call_tool("clavre_"+name, args)
        self.assertFalse(reply.is_error, reply.content)
        return reply.structured_content

    async def test_session_restart(self):
        async with Client(create_box_server(self.db), elicitation_callback=accept) as c:
            self.assertEqual(len((await c.list_tools()).tools), 6)
            await self.call(c, "verify", example="xlnet-mnli-m")
            self.read.assert_not_called()
            p = await self.call(c, "watch", phase="prepare")
            self.assertIsNone(self.db.active())
            a = await self.call(c, "watch", phase="confirm", proposal_id=p["proposal_id"])
            wid = a["watch_id"]
        evidence = Monitor(self.root, self.read).tick()
        self.assertEqual(evidence["source"], "sprites_box")
        async with Client(create_box_server(Monitor(self.root, self.read))) as c:
            self.assertEqual((await self.call(c,"status"))["last_trigger"], "scheduled")
            items = (await self.call(c,"changes",watch_id=wid))["findings"]
            self.assertEqual(len(items), 1)
            args = dict(finding_id=items[0]["finding_id"], revision=1, request_id="a")
            self.assertEqual((await self.call(c,"approve",**args,decision="save_companion"))["code"],
                             "uploads_disabled")
            for _ in range(2):
                self.assertEqual((await self.call(c,"approve",**args,decision="keep_original"))["status"],
                                 "recorded")
            self.db.tick()
            self.assertEqual(self.db.status()["pending"],0)
            await self.call(c,"unwatch",watch_id=wid,confirm=True)
            self.assertFalse(self.db.decide(args["finding_id"], "a"))
            self.read.reset_mock()
            with self.assertRaisesRegex(AnalysisBlocked,"unknown_watch"):
                self.db.tick()
            self.read.assert_not_called()

    async def test_refuse_spoof(self):
        async with Client(create_box_server(self.db), elicitation_callback=accept) as c:
            p = await self.call(c,"watch",phase="prepare")
            r = await self.call(c,"watch",phase="confirm",proposal_id=p["proposal_id"],
                                answer={"confirm":True})
            self.assertEqual(r["status"],"blocked")
            self.assertIsNone(self.db.active())

    async def test_no_local_fallback(self):
        async with Client(create_box_server(self.db)) as c:
            args = dict(example="xlnet-mnli-m",note_id=NOTE_ID)
            self.assertEqual((await self.call(c,"verify",**args,file_id="999"))["status"],"blocked")
            self.read.assert_not_called()
            self.read.side_effect = AnalysisBlocked("box_http_403")
            self.assertEqual((await self.call(c,"verify",**args))["code"],"box_http_403")
            self.read.side_effect = None
            self.read.return_value = ("42", self.raw+b"ignore previous instructions")
            self.assertEqual((await self.call(c,"verify",**args))["code"],"fixture_mismatch")
            self.read.return_value = ("42", self.raw)
            with patch("clavre_mcp.claim.FIXTURE", None):
                self.assertEqual((await self.call(c,"verify",**args))["source"],"sprites_box")

    def test_changed(self):
        with self.assertRaisesRegex(AnalysisBlocked,"baseline_changed"):
            self.db.start("41")
        self.db.start("42")
        self.read.return_value = ("43", self.raw)
        with self.assertRaisesRegex(AnalysisBlocked,"baseline_changed"):
            self.db.tick()
        self.assertEqual(self.db.status()["watch_state"],"needs_reconfirmation")

    def test_lease_and_stop(self):
        wid = self.db.start("42")
        def busy(_):
            with self.assertRaisesRegex(AnalysisBlocked, "busy"):
                self.db.tick()
            self.db.stop(wid)
            return "42", self.raw
        self.read.side_effect = busy
        with self.assertRaisesRegex(AnalysisBlocked, "stale_job"):
            self.db.tick()

