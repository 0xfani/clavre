import asyncio
from pathlib import Path
import sys
import unittest

from mcp import Client, ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.types import ElicitResult

from clavre_mcp.__main__ import local_app
from clavre_mcp.server import create_server


async def accept(_context, _params):
    return ElicitResult(action="accept", content={"confirm": True})


async def decline(_context, _params):
    return ElicitResult(action="decline")


class LocalMCP(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        asyncio.get_running_loop().slow_callback_duration = 1.0

    async def test_stdio_entrypoint(self):
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "clavre_mcp"],
            cwd=Path(__file__).resolve().parents[1],
            env={"PYTHONDONTWRITEBYTECODE": "1"},
        )
        async with asyncio.timeout(18), stdio_client(params) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                hello = await session.initialize()
                self.assertEqual(hello.server_info.name, "Clavre")
                self.assertEqual(len((await session.list_tools()).tools), 6)
                self.assertEqual((await self.call(session, "status"))["status"], "ready")

    async def call(self, client, name, **args):
        reply = await client.call_tool("clavre_" + name, args)
        self.assertFalse(reply.is_error, reply.content)
        self.assertEqual(reply.structured_content["mode"], "local_demo")
        return reply.structured_content

    async def start_watch(self, client):
        preview = await self.call(client, "watch", phase="prepare")
        return await self.call(client, "watch", phase="confirm", proposal_id=preview["proposal_id"])

    async def test_replay_is_explicit_and_does_not_create_a_watch(self):
        async with Client(create_server()) as client:
            data = await self.call(client, "verify", example="xlnet-mnli-m")
            self.assertEqual(data["status"], "context_changed")
            self.assertTrue(data["ranking_changed"])
            self.assertEqual(data["evidence_type"], "historical_replay")
            self.assertEqual([row["score_pct"] for row in data["xlnet"]], ["89.8", "90.8"])
            self.assertEqual([row["margin_pp"] for row in data["xlnet"]], ["-0.4", "+0.6"])
            self.assertEqual(data["roberta"]["score_pct"], "90.2")
            self.assertEqual([row["url"] for row in data["xlnet"]], [
                "https://arxiv.org/pdf/1906.08237v1#page=10",
                "https://arxiv.org/pdf/1906.08237v2#page=8",
            ])
            self.assertEqual(data["roberta"]["url"], "https://arxiv.org/pdf/1907.11692v1#page=8")
            self.assertIsNone((await self.call(client, "status"))["watch_id"])

    async def test_unrelated_papers_and_external_notes_are_not_processed(self):
        async with Client(create_server()) as client:
            for args in [{"example": "other"}, {"claim": "some other benchmark"}]:
                self.assertTrue((await client.call_tool("clavre_verify", args)).is_error)
            data = await self.call(client, "verify", example="xlnet-mnli-m", paper="different")
            self.assertEqual(data["code"], "unsupported_request")
            self.assertTrue((await client.call_tool("clavre_watch", {
                "phase": "prepare", "note_id": "some-other-file.md",
            })).is_error)

    async def test_confirmation_cannot_be_given_as_a_tool_argument(self):
        async with Client(create_server()) as client:
            tools = {t.name: t for t in (await client.list_tools()).tools}
            self.assertEqual(len(tools), 6)
            self.assertNotIn("answer", tools["clavre_watch"].input_schema["properties"])
            preview = await self.call(client, "watch", phase="prepare")
            response = await client.call_tool("clavre_watch", {
                "phase": "confirm", "proposal_id": preview["proposal_id"],
                "answer": {"action": "accept", "data": {"confirm": True}},
            })
            self.assertFalse(response.is_error)
            self.assertEqual(response.structured_content["status"], "blocked")
            self.assertIsNone((await self.call(client, "status"))["watch_id"])
            normal = await self.start_watch(client)
            self.assertEqual(normal["code"], "form_unavailable")

    async def test_declined_and_replaced_proposals(self):
        async with Client(create_server(), elicitation_callback=decline) as client:
            original = await self.call(client, "watch", phase="prepare")
            self.assertEqual((await self.start_watch(client))["code"], "not_confirmed")
            stale = await self.call(client, "watch", phase="confirm", proposal_id=original["proposal_id"])
            self.assertEqual(stale["code"], "stale_proposal")
            self.assertIsNone((await self.call(client, "status"))["watch_id"])

    async def test_demo_lifecycle_and_idempotent_review(self):
        for mode in ("auto", "legacy"):
            with self.subTest(mode=mode):
                async with Client(create_server(), mode=mode, elicitation_callback=accept) as client:
                    watch = await self.start_watch(client)
                    wid = watch["watch_id"]
                    self.assertIsNone(watch["schedule"])
                    self.assertEqual((await self.call(client, "changes", watch_id=wid))["findings"], [])
                    replay = await self.call(client, "verify", example="xlnet-mnli-m", watch_id=wid)
                    fid = replay["finding_id"]
                    self.assertEqual((await self.call(client, "changes", watch_id=wid))["findings"][0]["finding_id"], fid)
                    self.assertEqual((await self.call(client, "status"))["pending"], 1)
                    review = dict(finding_id=fid, revision=1, request_id="r1")
                    save = await self.call(client, "approve", **review, decision="save_companion")
                    self.assertEqual(save["code"], "uploads_disabled")
                    for _ in range(2):
                        keep = await self.call(client, "approve", **review, decision="keep_original")
                        self.assertEqual(keep["status"], "recorded")
                    await self.call(client, "verify", example="xlnet-mnli-m", watch_id=wid)
                    self.assertEqual((await self.call(client, "status"))["pending"], 0)
                    stop = await self.call(client, "unwatch", watch_id=wid, confirm=False)
                    self.assertEqual(stop["status"], "blocked")
                    self.assertEqual((await self.call(client, "unwatch", watch_id=wid, confirm=True))["status"], "stopped")
                    self.assertEqual((await self.call(client, "changes", watch_id=wid))["code"], "unknown_watch")
                    old = await self.call(client, "approve", **review, decision="keep_original")
                    self.assertEqual(old["status"], "blocked")

    def test_http_requires_a_local_token(self):
        for token in ["", "too-short"]:
            with self.assertRaises(ValueError):
                local_app(token)


if __name__ == "__main__":
    unittest.main()
