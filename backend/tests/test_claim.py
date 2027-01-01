"""Hermes-facing claim checks. No test in this module opens an external socket."""

import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import httpx
from mcp import Client

from clavre_mcp import claim, fortytwo
from clavre_mcp.claim import AnalysisBlocked, analyze_fixture
from clavre_mcp.fortytwo import LaserBlueOnce, parse_response
from clavre_mcp.server import create_server

ARGS = {"example": "xlnet-mnli-m", "note_id": "demo-xlnet.md"}
TEST_KEY = "synthetic-test-placeholder"


async def verify(client, **extra):
    reply = await client.call_tool("clavre_verify", {**ARGS, **extra})
    return reply.structured_content


class ClaimTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        asyncio.get_running_loop().slow_callback_duration = 1.0

    async def test_default_is_local_even_with_key_and_rejects_override(self):
        with patch.dict("os.environ", FORTYTWO_API_KEY=TEST_KEY), \
                patch("httpx.AsyncHTTPTransport", side_effect=AssertionError):
            async with Client(create_server()) as client:
                result = await verify(client)
                self.assertIsNone(result["fortytwo"])
                self.assertEqual(result["source"], "local_fixture")
                self.assertEqual(result["claim_line"], 5)
                self.assertEqual(result["xlnet_delta_pp"], "+1.0")
                self.assertEqual(result["local_verdict"]["claim_holds_for"], "v1_only")
                self.assertEqual((await verify(client, live=True))["code"], "unsupported_request")
                self.assertEqual((await verify(client, watch_id="unused"))["status"], "blocked")
                invalid = await client.call_tool("clavre_verify", {**ARGS, "note_id": "../other.md"})
                self.assertTrue(invalid.is_error)

    async def test_missing_or_modified_file_never_reaches_adapter(self):
        laser = LaserBlueOnce()
        original = claim.FIXTURE.read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo-xlnet.md"
            with patch.object(claim, "FIXTURE", path):
                async with Client(create_server(laser=laser)) as client:
                    self.assertEqual((await verify(client))["code"], "fixture_unavailable")
                    for raw in [original + b"\n", original.replace(b"89.8", b"99.8")]:
                        path.write_bytes(raw)
                        self.assertEqual((await verify(client))["code"], "fixture_mismatch")
        self.assertFalse(laser.attempted)

    def test_baseline_must_match_evidence_and_explicit_quote(self):
        replay = claim.historical_replay()
        replay["xlnet"][0]["table"] = 9
        with patch.object(claim, "historical_replay", return_value=replay):
            with self.assertRaisesRegex(AnalysisBlocked, "baseline_mismatch"):
                analyze_fixture()
        with patch.object(claim, "CLAIM", "Unrelated claim"):
            with self.assertRaisesRegex(AnalysisBlocked, "baseline_mismatch"):
                analyze_fixture()

    async def test_simulation_cannot_contact_provider_or_start_watch(self):
        with patch("httpx.AsyncHTTPTransport", side_effect=AssertionError):
            laser = LaserBlueOnce(api_key=TEST_KEY)
            async with Client(create_server(laser=laser)) as client:
                data = await verify(client)
                self.assertEqual(data["fortytwo"]["mode"], "simulated")
                self.assertIsNone(data["fortytwo"]["usage"])
                self.assertEqual(data["local_verdict"], data["fortytwo"]["verdict"])
                self.assertEqual((await verify(client))["code"], "model_already_attempted")
                watch = await client.call_tool("clavre_watch", {"phase": "prepare"})
                self.assertEqual(watch.structured_content["status"], "blocked")

    def test_model_cannot_be_combined_with_box_or_invalid_key(self):
        with self.assertRaises(ValueError):
            create_server(laser=LaserBlueOnce(), box_reader=object())
        self.assertTrue(fortytwo.valid_key("other-key-format-local-test"))
        for key in ["", "has space", "masked...key", "redacted***", "abc…xyz", TEST_KEY + "\nX: 1"]:
            with self.assertRaisesRegex(AnalysisBlocked, "missing_or_invalid_fortytwo_key"):
                LaserBlueOnce(authorize_paid_once=True, api_key=key)

    async def test_live_contract_uses_only_approved_fields_with_fake_transport(self):
        def respond(request):
            self.assertEqual(request.method, "POST")
            self.assertEqual(str(request.url), "https://api.fortytwo.network/v1/chat/completions")
            self.assertEqual(request.headers["Authorization"], "Bearer " + TEST_KEY)
            self.assertNotIn(TEST_KEY.encode(), request.content)
            self.assertNotIn(b"demo-xlnet", request.content)
            payload = json.loads(request.content)
            self.assertEqual(payload["model"], "fortytwo/laser-blue")
            self.assertEqual(payload["max_tokens"], 128)
            self.assertEqual(payload["reasoning_effort"], "none")
            self.assertFalse(payload["store"] or payload["stream"])
            self.assertNotIn("tools", payload)
            system, user = payload["messages"]
            self.assertEqual((system["role"], user["role"]), ("system", "user"))
            self.assertEqual(json.loads(user["content"]), {
                "claim": claim.CLAIM,
                "accuracy_pct": {"roberta_v1": "90.2", "xlnet_v1": "89.8", "xlnet_v2": "90.8"},
            })
            schema = payload["response_format"]["json_schema"]
            self.assertTrue(schema["strict"])
            self.assertFalse(schema["schema"]["additionalProperties"])
            body = fortytwo.simulate(request).json()
            body["usage"] = {"prompt_tokens": 300, "completion_tokens": 33, "total_tokens": 333}
            body["choices"][0]["message"]["reasoning"] = "discard-me"
            return httpx.Response(200, json=body)

        laser = LaserBlueOnce(authorize_paid_once=True, api_key=TEST_KEY)
        with patch("httpx.AsyncHTTPTransport", return_value=httpx.MockTransport(respond)) as transport:
            async with Client(create_server(laser=laser)) as client:
                data = await verify(client)
                self.assertEqual(data["fortytwo"]["usage"]["total_tokens"], 333)
                self.assertNotIn("discard-me", str(data))
                self.assertNotIn(TEST_KEY, str(data))
                self.assertEqual((await verify(client))["code"], "model_already_attempted")
        transport.assert_called_once_with(retries=0, trust_env=False)

    async def test_http_failures_never_retry_redirect_or_echo_bodies(self):
        for code in [302, 401, 402, 429, 502, 504, None]:
            requests = []

            def fail(request):
                requests.append(request)
                if not code:
                    raise httpx.ReadTimeout(TEST_KEY)
                return httpx.Response(code, text=TEST_KEY, headers={"Location": "https://example.org/"})

            laser = LaserBlueOnce(authorize_paid_once=True, api_key=TEST_KEY)
            with patch("httpx.AsyncHTTPTransport", return_value=httpx.MockTransport(fail)):
                with self.assertRaises(AnalysisBlocked) as caught:
                    await laser.compare(analyze_fixture())
                self.assertNotIn(TEST_KEY, str(caught.exception))
                with self.assertRaisesRegex(AnalysisBlocked, "model_already_attempted"):
                    await laser.compare(analyze_fixture())
            self.assertEqual(len(requests), 1)

    def test_untrusted_model_responses_are_rejected(self):
        def sample():
            return fortytwo.simulate(httpx.Request("POST", fortytwo.ENDPOINT)).json()

        expected = analyze_fixture()["local_verdict"]
        for change in [
            lambda b: b.update(model="other"),
            lambda b: b.update(choices=[]),
            lambda b: b["choices"][0].update(finish_reason="length"),
            lambda b: b["choices"][0]["message"].update(tool_calls=[{"name": "write"}]),
            lambda b: b["choices"][0]["message"].update(content="not JSON"),
            lambda b: b["choices"][0]["message"].update(content=json.dumps(dict(expected, extra=1))),
            lambda b: b["choices"][0]["message"].update(content=json.dumps(dict(expected, claim_holds_for="both"))),
            lambda b: b["usage"].update(completion_tokens=129, total_tokens=129),
            lambda b: b["usage"].update(total_tokens=1),
        ]:
            body = sample()
            change(body)
            with self.assertRaises(AnalysisBlocked):
                parse_response(httpx.Response(200, json=body), expected)
