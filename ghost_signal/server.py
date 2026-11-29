"""Loopback-only single-user training server."""
import argparse
import json
import mimetypes
import threading
import hashlib
import hmac
import time
import os
import tempfile
from .organizer import unpack, digest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
from .case import build_case, CHALLENGES

WEB = Path(__file__).resolve().parents[1] / "web"

class Lab(ThreadingHTTPServer):
    def __init__(self, address, event=None, state_path=None):
        super().__init__(address, Handler)
        self.case = build_case()
        self.solved = set()
        self.lock = threading.Lock()
        self.event=event
        self.teams={k:{'name':v['name'],'case':unpack(v['case']),'solved':set(),'attempts':[]} for k,v in event['teams'].items()} if event else {}
        self.attempts=[]
        self.state_path=Path(state_path) if state_path else None
        if self.state_path and self.state_path.exists():
            state=json.loads(self.state_path.read_text(encoding="utf-8"))
            if set(state)!=set(self.teams):
                raise ValueError("Score file does not match this event")
            for k,items in state.items():
                if not isinstance(items,list) or any(i not in self.teams[k]["case"]["answers"] for i in items):
                    raise ValueError("Invalid score file")
                self.teams[k]["solved"].update(items)

    def save_scores(self):
        if not self.state_path:
            return
        fd,name=tempfile.mkstemp(prefix=".scores-",dir=self.state_path.parent)
        try:
            with os.fdopen(fd,"w",encoding="utf-8") as out:
                json.dump({k:sorted(v["solved"]) for k,v in self.teams.items()},out)
                out.flush()
                os.fsync(out.fileno())
            os.replace(name,self.state_path)
        finally:
            if os.path.exists(name):
                os.unlink(name)


class Handler(BaseHTTPRequestHandler):
    def valid_host(self):
        port = self.server.server_port
        return self.headers.get("Host") in (f"127.0.0.1:{port}",f"localhost:{port}")

    def identity(self):
        if not self.server.event:
            return {"name":"Practice","case":self.server.case,"solved":self.server.solved,"attempts":self.server.attempts}
        auth=self.headers.get("Authorization","")
        if not auth:
            for part in self.headers.get("Cookie","").split(";"):
                if part.strip().startswith("gs_session="):
                    auth="Bearer "+part.strip().split("=",1)[1]
        if not auth.startswith("Bearer ") or len(auth)>256:
            return None
        return self.server.teams.get(digest(auth[7:]))

    def is_admin(self):
        auth=self.headers.get("Authorization","")
        return bool(self.server.event and auth.startswith("Bearer ") and len(auth)<=256 and hmac.compare_digest(digest(auth[7:]),self.server.event["admin_hash"]))

    def send_data(self, data, kind, status=200, attachment=None, cookie=None):
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        if attachment:
            self.send_header("Content-Disposition",f'attachment; filename="{attachment}"')
        if cookie is not None:
            self.send_header('Set-Cookie',cookie)
        self.end_headers()
        self.wfile.write(data)

    def json(self,obj,status=200):
        self.send_data(json.dumps(obj).encode(),"application/json; charset=utf-8",status)

    def do_GET(self):
        if not self.valid_host():
            return self.json({"error":"Invalid host"},403)
        path = urlsplit(self.path).path
        if path == "/api/admin":
            if not self.is_admin():
                return self.json({"error":"Organizer authorization required"},403)
            with self.server.lock:
                teams=[{"name":v["name"],"solved":len(v["solved"]),"score":sum(c[2] for c in CHALLENGES if c[0] in v["solved"])} for v in self.server.teams.values()]
            return self.json({"teams":sorted(teams,key=lambda t:(-t["score"],t["name"]))})
        identity=self.identity()
        if path.startswith(("/api/case","/evidence/")) and identity is None:
            return self.json({"error":"Team sign-in required"},401)
        case=identity["case"] if identity else None
        if path == "/api/case":
            with self.server.lock:
                solved = sorted(identity['solved'])
            return self.json({"challenges":[dict(zip(("id","title","points","prompt","hint"),c)) for c in CHALLENGES],
                "manifest":case["manifest"],"track":case["track"],"events":case["events"],
                "frame":case["evidence"]["frame.hex"].decode().strip(),"solved":solved,"team":identity["name"],"event":bool(self.server.event)})
        if path.startswith("/evidence/"):
            name = path.removeprefix("/evidence/")
            if name in case["evidence"]:
                return self.send_data(case["evidence"][name],"application/octet-stream",attachment=name)
        static = {"/":"index.html","/style.css":"style.css","/app.js":"app.js"}
        if path in static:
            file = WEB/static[path]
            return self.send_data(file.read_bytes(),mimetypes.guess_type(file)[0]+"; charset=utf-8")
        return self.json({"error":"Not found"},404)

    def do_POST(self):
        if not self.valid_host() or self.headers.get("Origin") not in (None,"http://"+self.headers.get("Host","")):
            return self.json({"error":"Invalid origin"},403)
        if self.path not in ("/api/submit","/api/login","/api/logout") or self.headers.get_content_type() != "application/json":
            return self.json({"error":"Unsupported request"},400)
        try:
            length = int(self.headers.get("Content-Length","0"))
            if not 0 < length <= 2048:
                raise ValueError()
            body = json.loads(self.rfile.read(length))
            if not isinstance(body,dict):
                raise ValueError()
            if self.path == "/api/logout":
                return self.send_data(b'{}',"application/json",cookie="gs_session=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0")
            if self.path == "/api/login":
                token=body.get("token")
                if not isinstance(token,str) or len(token)>128:
                    raise ValueError()
                if not self.server.event or digest(token) not in self.server.teams:
                    return self.json({"error":"Invalid team credential"},403)
                if not all(c.isalnum() or c in "-_" for c in token):
                    raise ValueError()
                return self.send_data(b'{}',"application/json",cookie="gs_session="+token+"; Path=/; HttpOnly; SameSite=Strict")
            cid, answer = body["id"],body["answer"]
            if not isinstance(cid,str) or not isinstance(answer,str) or len(answer)>128:
                raise ValueError()
        except (ValueError,TypeError,KeyError,UnicodeError):
            return self.json({"error":"Invalid submission"},400)
        identity=self.identity()
        if identity is None:
            return self.json({"error":"Team sign-in required"},401)
        expected = identity["case"]["answers"].get(cid)
        if expected is None:
            return self.json({"error":"Unknown challenge"},404)
        accepted = answer.strip().casefold() == expected.casefold()
        with self.server.lock:
            now=time.monotonic()
            attempts=identity["attempts"]
            attempts[:]=[t for t in attempts if now-t<60]
            if len(attempts)>=60:
                return self.json({"error":"Submission limit; retry later"},429)
            attempts.append(now)
            if accepted and cid not in identity["solved"]:
                identity["solved"].add(cid)
                try:
                    self.server.save_scores()
                except OSError:
                    identity["solved"].remove(cid)
                    return self.json({"error":"Unable to save score"},503)
            solved = sorted(identity['solved'])
        return self.json({"accepted":accepted,"solved":solved})

def run():
    p = argparse.ArgumentParser(description="GHOST SIGNAL local training console")
    p.add_argument("--port",type=int,default=8080)
    p.add_argument("--event",type=Path,help="Private organizer event.json")
    args = p.parse_args()
    event=json.loads(args.event.read_text(encoding="utf-8")) if args.event else None
    with Lab(("127.0.0.1",args.port),event,args.event.with_name("scores.json") if args.event else None) as server:
        print(f"GHOST SIGNAL: http://127.0.0.1:{server.server_port}",flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
