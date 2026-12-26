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
    def test_profiles_and_seeded_reproducibility(self):
        from ghost_signal.case import CASE_PROFILES, FIXTURE_VERSION
        for profile in CASE_PROFILES:
            c1 = build_case(profile=profile, seed="lab-01")
            c2 = build_case(profile=profile, seed="lab-01")
            self.assertEqual(c1["fixture_version"], FIXTURE_VERSION)
            self.assertEqual(c1["manifest_sha256"], c2["manifest_sha256"])
            self.assertEqual(c1["answers"], c2["answers"])
            for name in c1["evidence"]:
                self.assertEqual(c1["evidence"][name], c2["evidence"][name])
            c3 = build_case(profile=profile, seed="lab-02")
            self.assertNotEqual(c1["manifest_sha256"], c3["manifest_sha256"])
        with self.assertRaises(ValueError):
            build_case(profile="nonexistent")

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
    def post_json(self,path,payload):
        req=urllib.request.Request(self.base+path,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(req,timeout=5) as r:
            return json.load(r)
    def submit(self,cid,answer):
        return self.post_json("/api/submit",{"id":cid,"answer":answer})
    def test_api_no_answers(self):
        with self.get("/api/case") as r:
            data=json.load(r)
            self.assertNotIn("answers",data)
            self.assertEqual(len(data["challenges"]),8)
            self.assertIn("default-src",r.headers["Content-Security-Policy"])
            self.assertEqual(data["profile"],"experimental-encoder")
            self.assertTrue(data["manifest_sha256"])
            self.assertEqual(len(data["available_profiles"]),3)
            self.assertEqual(len(data["rubric"]),4)
    def test_all_submissions(self):
        self.assertFalse(self.submit("GS-01","incorrect")["accepted"])
        for cid,answer in self.server.case["answers"].items():
            self.assertTrue(self.submit(cid,answer)["accepted"])
        self.assertEqual(len(self.submit("GS-01",self.server.case["answers"]["GS-01"])["solved"]),8)
    def test_practice_reset_switches_profile_and_clears_score(self):
        first_hash = self.server.case["manifest_sha256"]
        self.assertTrue(self.submit("GS-01",self.server.case["answers"]["GS-01"])["accepted"])
        reset = self.post_json("/api/reset",{"profile":"relay-clock-skew","seed":"reset-1"})
        self.assertTrue(reset["reset"])
        self.assertEqual(reset["profile"],"relay-clock-skew")
        self.assertNotEqual(reset["manifest_sha256"],first_hash)
        with self.get("/api/case") as r:
            after = json.load(r)
            self.assertEqual(after["solved"],[])
            self.assertEqual(after["profile"],"relay-clock-skew")
            self.assertNotIn("answers",after)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.post_json("/api/reset",{"profile":"bad-profile"})
        self.assertEqual(cm.exception.code,400)
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.post_json("/api/reset",{"seed":"bad seed!"})
        self.assertEqual(cm.exception.code,400)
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
