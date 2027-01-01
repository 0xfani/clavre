"""Offline checks use a fake gateway, never Box."""
import json
from pathlib import Path
import unittest
from unittest.mock import Mock

import box_probe as probe


class BoxProbeTests(unittest.TestCase):
    def setUp(self):
        self.base = "http://sprite.internal/v1/gateway/box/conn_fixture"
        self.discovery = {"match": "connected", "connector": {"gateway_base_url": self.base}}
        self.meta = {"id": "123", "name": "demo-xlnet.md", "size": 220, "file_version": {"id": "456"}}
        self.body = (Path(__file__).resolve().parents[1] / "fixtures" / "demo-xlnet.md").read_bytes()
        self.calls = []

    def read(self, url, limit):
        self.calls.append(url)
        return json.dumps(self.meta).encode() if len(self.calls) == 1 else self.body

    def test_only_expected_note_and_pinned_version(self):
        result = probe.check("123", lambda: self.discovery, self.read)
        self.assertEqual(result["status"], "matched")
        self.assertEqual(self.calls, [
            self.base + "/2.0/files/123?fields=id,name,size,file_version",
            self.base + "/2.0/files/123/content?version=456",
        ])
        self.assertNotIn("conn_fixture", str(result))

    def test_no_connection_or_unexpected_gateway(self):
        for discovery in [
            {"match": "restricted"}, {"match": "none"},
            dict(self.discovery, candidates=[{}, {}]),
            {"match": "connected", "connector": {"gateway_base_url": "https://api.box.com"}},
        ]:
            with self.assertRaises(probe.Blocked):
                probe.check("123", lambda: discovery, self.read)
        self.assertFalse(self.calls)

    def test_invalid_id_stops_before_discovery(self):
        discover = Mock()
        with self.assertRaises(probe.Blocked):
            probe.check("123/other", discover, self.read)
        discover.assert_not_called()

    def test_metadata_mismatch_stops_before_content(self):
        for key, value in [("id", "456"), ("name", "different.md"), ("size", 999),
                           ("file_version", None), ("file_version", {"id": ""})]:
            with self.subTest(field=key):
                read = Mock(return_value=json.dumps(dict(self.meta, **{key: value})).encode())
                with self.assertRaises(probe.Blocked):
                    probe.check("123", lambda: self.discovery, read)
                self.assertEqual(read.call_count, 1)

    def test_wrong_bytes_never_pass(self):
        self.body = b"X" * 220
        with self.assertRaisesRegex(probe.Blocked, "fixture_mismatch"):
            probe.check("123", lambda: self.discovery, self.read)
        self.assertEqual(len(self.calls), 2)


if __name__ == "__main__":
    unittest.main()
