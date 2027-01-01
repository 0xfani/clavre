import tempfile
from pathlib import Path
from unittest import IsolatedAsyncioTestCase
from unittest.mock import Mock
from mcp import Client
from mcp.types import ElicitResult
from clavre_mcp.box import Monitor, AnalysisBlocked
from clavre_mcp.claim import FIXTURE
from clavre_mcp.box_server import create_box_server
from clavre_mcp.export import save

async def decline(*args):
    return ElicitResult(action="decline")

class Export(IsolatedAsyncioTestCase):
    def setUp(self):
        root=tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        path=Path(root.name)
        (path/"file-id").write_text("123")
        self.m=Monitor(path,lambda _:("42",FIXTURE.read_bytes()))
        self.w=self.m.start("42")
        self.f=self.m.tick()["finding_id"]
        self.send=Mock(return_value="999")
        self.args=(self.m,self.f,"test",Mock(return_value=("mock","0")),self.send)

    def test_repeat(self):
        self.assertEqual(save(*self.args),"exported")
        self.assertEqual(save(*self.args),"already_exported")
        self.send.assert_called_once()
        self.assertEqual(self.m.status()["pending"],0)

    def test_timeout(self):
        self.send.side_effect=TimeoutError
        for i in range(2):
            with self.assertRaises(AnalysisBlocked):
                save(*self.args)
        self.send.assert_called_once()

    def test_changed(self):
        self.args[3].side_effect=AnalysisBlocked("baseline_changed")
        with self.assertRaises(AnalysisBlocked):
            save(*self.args)
        self.send.assert_not_called()

    async def test_decline(self):
        async with Client(create_box_server(self.m,True),elicitation_callback=decline) as c:
            r=await c.call_tool("clavre_approve",dict(finding_id=self.f,revision=1,
                                decision="save_companion",request_id="test"))
            self.assertEqual(r.structured_content["code"],"not_confirmed")
            self.assertIsNone(self.m.active()["decision"])

