import hashlib
import json
import unittest
import threading
import urllib.request
import urllib.error
from ghost_signal.case import build_case, transform, IV, HEADER
from ghost_signal.server import Lab

class CaseTests(unittest.TestCase):
    def test_roundtrip(self):
        key = bytes(range(8))
        for payload in [b"", bytes(range(256)), b"\x00"*16]:
            self.assertEqual(transform(transform(payload,key),key,True),payload)
    def test_alignment(self):
        with self.assertRaises(ValueError):
            transform(b"bad",b"12345678")
    def test_evidence_solver(self):
        case = build_case()
        ev = case["evidence"]
        cipher = bytes.fromhex(ev["frame.hex"].decode())
        key = bytes(a^b^c for a,b,c in zip(cipher[:8],HEADER,IV))
        self.assertEqual(key.hex(),case["answers"]["GS-03"])
        message = transform(cipher,key,True).decode()
        token = message.split("TOKEN=")[1].split("|")[0]
        self.assertEqual(token,case["answers"]["GS-04"])
        row = next(r for r in ev["maintenance.csv"].decode().splitlines() if hashlib.sha256(token.encode()).hexdigest() in r)
        self.assertEqual(row.split(",")[0],case["answers"]["GS-05"])
        self.assertEqual(bytes.fromhex(ev["station.hex"].decode()).decode(),case["answers"]["GS-01"])
        self.assertEqual(case["answers"]["GS-02"],"8")
    def test_manifest(self):
        case = build_case()
        for item in json.loads(case["evidence"]["manifest.json"]):
            b = case["evidence"][item["name"]]
            self.assertEqual(hashlib.sha256(b).hexdigest(),item["sha256"])
            self.assertEqual(len(b),item["size"])
    def test_fresh_cases(self):
        self.assertNotEqual(build_case()["answers"]["GS-03"],build_case()["answers"]["GS-03"])

class HttpTests(unittest.TestCase):
    def setUp(self):
        self.server = Lab(("127.0.0.1",0))
        self.thread = threading.Thread(target=self.server.serve_forever,daemon=True)
        self.thread.start()
        self.base = "http://127.0.0.1:"+str(self.server.server_port)
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
    def get(self,path):
        return urllib.request.urlopen(self.base+path,timeout=5)
    def submit(self,cid,answer):
        req=urllib.request.Request(self.base+"/api/submit",data=json.dumps({"id":cid,"answer":answer}).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=5) as r:
            return json.load(r)
    def test_api_no_answers(self):
        with self.get("/api/case") as r:
            data=json.load(r)
            self.assertNotIn("answers",data)
            self.assertEqual(len(data["challenges"]),5)
            self.assertIn("default-src",r.headers["Content-Security-Policy"])
    def test_all_submissions(self):
        self.assertFalse(self.submit("GS-01","incorrect")["accepted"])
        for cid,answer in self.server.case["answers"].items():
            self.assertTrue(self.submit(cid,answer)["accepted"])
        self.assertEqual(len(self.submit("GS-01",self.server.case["answers"]["GS-01"])["solved"]),5)
    def test_download_and_missing(self):
        with self.get("/evidence/frame.hex") as r:
            self.assertEqual(r.read(),self.server.case["evidence"]["frame.hex"])
            self.assertIn("attachment",r.headers["Content-Disposition"])
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.get("/evidence/../ghost_signal/server.py")
        self.assertEqual(cm.exception.code,404)
    def test_host_guard(self):
        req=urllib.request.Request(self.base+"/api/case",headers={"Host":"example.org"})
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(req,timeout=5)
        self.assertEqual(cm.exception.code,403)
