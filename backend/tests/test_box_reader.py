"""Exercise the MCP bridge without invoking fly or contacting Box."""
from pathlib import Path
import unittest
from unittest.mock import Mock

from mcp import Client
from box_reader import make_reader, validated_snapshot
from clavre_mcp.server import create_server

FIXTURE = (Path(__file__).resolve().parents[1] / "fixtures" / "demo-xlnet.md").read_text(encoding="utf-8")


class TestReader(unittest.IsolatedAsyncioTestCase):
    def test_mismatch_fails_closed(self):
        for content in [FIXTURE + "x", "", None]:
            out = validated_snapshot(dict(status="matched", version_pinned=True, file="demo-xlnet.md",
                                          bytes=220, markdown=content))
            self.assertEqual(out["status"], "blocked")
            self.assertNotIn("markdown", out)

    async def test_only_one_prepare_can_read(self):
        fetch = Mock(return_value={"status": "matched", "markdown": FIXTURE})
        async with Client(create_server(box_reader=make_reader("123", fetch))) as client:
            async def call(phase):
                result = await client.call_tool("clavre_watch", {"phase": phase})
                return result.structured_content
            self.assertEqual((await call("confirm"))["status"], "blocked")
            fetch.assert_not_called()
            note = await call("prepare")
            self.assertEqual(note["markdown"], FIXTURE)
            self.assertEqual(note["status"], "read_only")
            self.assertEqual((await call("prepare"))["code"], "read_already_attempted")
            fetch.assert_called_once_with("123")
            status = (await client.call_tool("clavre_status", {})).structured_content
            self.assertIsNone(status["watch_id"])
            self.assertFalse(status["uploads_enabled"])

    async def test_failed_read_cannot_retry(self):
        fetch = Mock(return_value={"status": "blocked", "reason": "http_403"})
        reader = make_reader("123", fetch)
        self.assertEqual((await reader())["reason"], "http_403")
        self.assertEqual((await reader())["reason"], "read_already_attempted")
        fetch.assert_called_once_with("123")
