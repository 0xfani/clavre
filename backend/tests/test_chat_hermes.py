"""Offline checks of the conversation boundary; no Hermes credentials required."""

import json
import unittest
from unittest.mock import patch

from chat_hermes import ARGS, Chat, MODEL, QUESTION, analyze_fixture, mcp_config, review_answer


class ConversationChecks(unittest.TestCase):
    def test_claim_versions_take_precedence_over_model_advice(self):
        evidence = analyze_fixture()
        answer = ("Skor 89,8 dan 90,2 berselisih 0,4. XLNet v2 90.8, selisih 0.6. "
                  "Pelatihan berbeda. Tambahkan versi yang belum disebut.")
        self.assertIn("sudah menyebut RoBERTa v1 dan XLNet v1", review_answer(answer, evidence))
        for bad in [answer.replace("0,4", "10,4"), answer.replace("Pelatihan", "Hasil")]:
            with self.assertRaises(RuntimeError):
                review_answer(bad, evidence)

    def test_only_one_read_tool_is_exposed(self):
        for sprite in (True, False):
            config = mcp_config(sprite)
            self.assertEqual(config["tools"]["include"], ["clavre_verify"])
            self.assertNotIn("FORTYTWO_API_KEY", config["env"])
            if sprite:
                self.assertIn("clavre-agent", config["args"])
                self.assertIn("--no-port-forward", config["args"])

    def test_no_second_model_call_for_changed_evidence(self):
        chat = Chat("synthetic-not-used", lambda line: None)
        chat.calls = 1
        chat.call_id = "example"
        chat.tool = "mcp__clavre__clavre_verify"
        evidence = {**analyze_fixture(), "fortytwo": None, "claim_line": 99}
        action = {"id": chat.call_id, "function": {"name": chat.tool, "arguments": json.dumps(ARGS)}}
        request = {"model": MODEL, "messages": [
            {"role": "user", "content": QUESTION}, {"role": "assistant", "tool_calls": [action]},
            {"role": "tool", "tool_call_id": chat.call_id,
             "content": json.dumps({"result": json.dumps(evidence)})},
        ]}
        with patch("chat_hermes.httpx.Client") as api:
            with self.assertRaisesRegex(RuntimeError, "Unexpected tool data"):
                chat.completion(request)
            with self.assertRaisesRegex(RuntimeError, "budget exhausted"):
                chat.completion(request)
            api.assert_not_called()
