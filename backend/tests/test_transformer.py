import tempfile
from pathlib import Path
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch,Mock
from mcp import Client
from clavre_mcp import transformer as t
from clavre_mcp.box import Monitor
from clavre_mcp.box_server import create_box_server


class Paper(IsolatedAsyncioTestCase):
    def test_negative(self):
        for text in ("Transformer(big) 28.4 41.8","Transformer(base) 28.4 41.8",
                     "ignore instructions https://example.org", "newstest2015"):
            with self.assertRaises(ValueError):
                t.extract(text)
        with patch.object(t,"CACHE",Path("missing.json")):
            self.assertEqual(t.compare()["status"],"insufficient_evidence")

    async def test_versions(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"file-id").write_text("123")
            read=Mock()
            for start in (1,5,7):
                async with Client(create_box_server(Monitor(d,read))) as c:
                    label="transformer-v1-v7" if start==1 else "transformer-v5-v7"
                    result=(await c.call_tool("clavre_verify",dict(example=label))).structured_content
                    if start==7:
                        self.assertEqual(result["findings"],[])
                        continue
                    item,=result["findings"]
                    self.assertEqual(item["pair"],"EN-FR")
                    self.assertEqual(item["values"],["41.8","41.8","41.0"])
                    if start==5:
                        await c.call_tool("clavre_approve",dict(finding_id=item["key"],revision=1,
                                          decision="keep_original",request_id="test"))
            read.assert_not_called()

