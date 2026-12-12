# Created and owned by Shoukhin.
import unittest,json,copy,tempfile
from pathlib import Path
from unittest.mock import patch,MagicMock
from core import run
E=json.loads(Path(__file__).with_name("example.json").read_text())
class Tests(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(run(E)["jobs"][0]["state"],"complete")
    def test_claim(self):
        self.assertEqual(run(E)["events"][0]["receipt"],1)
    def test_wrong_worker(self):
        d=copy.deepcopy(E);d["operations"][-1]["worker"]="worker-b";self.assertRaises(ValueError,run,d)
    def test_wrong_receipt(self):
        d=copy.deepcopy(E);d["operations"][-1]["receipt"]=2;self.assertRaises(ValueError,run,d)
    def test_capability(self):
        d=copy.deepcopy(E);d["operations"]=d["operations"][:1]+[dict(action="claim",worker="worker-b")];self.assertEqual(run(d)["jobs"][0]["state"],"pending")
    def test_persist(self):
        with tempfile.TemporaryDirectory() as td:
            db=str(Path(td)/"q.sqlite");run(dict(E,operations=E["operations"][:2]),db);self.assertEqual(run(dict(E,operations=E["operations"][2:]),db)["jobs"][0]["state"],"complete")
