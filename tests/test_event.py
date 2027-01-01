import hashlib, json, struct, wave, io, tempfile, unittest, threading, urllib.request, urllib.error
from pathlib import Path
from ghost_signal.case import build_case
from ghost_signal.organizer import provision, unpack, digest, write_private
from ghost_signal.server import Lab

class EvidenceTests(unittest.TestCase):
    def test_new_evidence(self):
        case=build_case(); ev=case["evidence"]; answers=case["answers"]
        p=ev["capture.pcap"]
        self.assertEqual(struct.unpack_from("<I",p,20)[0],147)
        self.assertIn(("MARKER="+answers["GS-06"]).encode(),p)
        rows=list(struct.iter_unpack("<IHH",ev["recorder.bin"][4:]))
        self.assertEqual(str(max(rows)[2]),answers["GS-07"])
        with wave.open(io.BytesIO(ev["radio.wav"])) as w:
            samples=struct.unpack("<12000h",w.readframes(12000))
        result=[]
        for start in range(0,12000,3000):
            segment=samples[start:start+2000]
            crossings=sum(a<=0<b for a,b in zip(segment,segment[1:]))
            result.append(str(round((crossings*4-500)/250)))
        self.assertEqual("".join(result),answers["GS-08"])
    def test_private_export(self):
        event,invites,solutions=provision(["A","B"])
        for name,token in invites["team_tokens"].items():
            case=unpack(event["teams"][digest(token)]["case"])
            self.assertEqual({s["id"]:s["answer"] for s in solutions[name]},case["answers"])
        self.assertNotEqual(solutions["A"],solutions["B"])
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"solutions.json"
            write_private(p,solutions)
            with self.assertRaises(FileExistsError):
                write_private(p,solutions)

class EventTests(unittest.TestCase):
    def setUp(self):
        self.event,self.invites,self.solutions=provision(["A","B"])
        self.server=Lab(("127.0.0.1",0),self.event)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True); self.thread.start()
        self.base="http://127.0.0.1:"+str(self.server.server_port)
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join()
    def request(self,path,token=None,body=None):
        headers={}
        if token: headers["Authorization"]="Bearer "+token
        if body is not None: headers["Content-Type"]="application/json"
        return urllib.request.urlopen(urllib.request.Request(self.base+path,data=None if body is None else json.dumps(body).encode(),headers=headers),timeout=5)
    def denied(self,path,code,token=None):
        with self.assertRaises(urllib.error.HTTPError) as ctx: self.request(path,token)
        self.assertEqual(ctx.exception.code,code)
    def test_isolation(self):
        a,b=[self.invites["team_tokens"][n] for n in ["A","B"]]
        self.denied("/api/case",401);self.denied("/evidence/frame.hex",401)
        self.denied("/api/admin",403,a);self.denied("/solutions.json",404,a)
        with self.request("/api/case",a) as r: data=json.load(r)
        self.assertNotIn("answers",data);self.assertEqual(data["team"],"A")
        answer=self.solutions["A"][0]["answer"]
        with self.request("/api/submit",a,{"id":"GS-01","answer":answer}) as r:
            self.assertTrue(json.load(r)["accepted"])
        with self.request("/api/case",b) as r: self.assertEqual(json.load(r)["solved"],[])
        with self.request("/api/admin",self.invites["admin_token"]) as r:
            standings=json.load(r)["teams"]
        self.assertEqual(standings[0]["score"],100)
        self.assertNotIn("answer",standings[0])
        with self.request("/api/login",body={"token":a}) as r:
            self.assertIn("HttpOnly",r.headers["Set-Cookie"])

    def test_score_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"scores.json"
            self.server.state_path=path
            a=self.invites["team_tokens"]["A"]
            with self.request("/api/submit",a,{"id":"GS-01","answer":self.solutions["A"][0]["answer"]}) as r:
                self.assertTrue(json.load(r)["accepted"])
            with Lab(("127.0.0.1",0),self.event,path) as restarted:
                self.assertEqual(restarted.teams[digest(a)]["solved"],{"GS-01"})
                self.assertEqual(restarted.teams[digest(self.invites["team_tokens"]["B"])]["solved"],set())

    def test_event_reset_requires_admin_and_persists(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"scores.json"
            self.server.state_path=path
            a=self.invites["team_tokens"]["A"]
            with self.request("/api/submit",a,{"id":"GS-01","answer":self.solutions["A"][0]["answer"]}) as r:
                self.assertTrue(json.load(r)["accepted"])
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                self.request("/api/reset",a,{})
            self.assertEqual(ctx.exception.code,403)
            with self.request("/api/reset",self.invites["admin_token"],{"team":"A"}) as r:
                res=json.load(r)
                self.assertTrue(res["reset"])
                self.assertEqual(res["teams"][0]["score"],0)
            with Lab(("127.0.0.1",0),self.event,path) as restarted:
                self.assertEqual(restarted.teams[digest(a)]["solved"],set())

    def test_rotate_profiles_and_rubric_metadata(self):
        event1,inv1,sol1=provision(["Team1","Team2","Team3"],profile="rotate",seed="evt-2026")
        event2,inv2,sol2=provision(["Team1","Team2","Team3"],profile="rotate",seed="evt-2026")
        profiles=[event1["teams"][digest(inv1["team_tokens"][n])]["case"]["profile"] for n in ["Team1","Team2","Team3"]]
        self.assertEqual(profiles,["experimental-encoder","relay-clock-skew","partial-capture-recovery"])
        self.assertEqual(sol1["Team1"],sol2["Team1"])
        self.assertIn("objective",sol1["Team1"][0])
        self.assertIn("uncertainty_note",sol1["Team1"][0])
        self.assertEqual(len(event1["rubric"]),4)
