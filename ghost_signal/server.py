"""Loopback-only single-user training server."""
import argparse
import json
import mimetypes
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
from .case import build_case, CHALLENGES

WEB = Path(__file__).resolve().parents[1] / "web"

class Lab(ThreadingHTTPServer):
    def __init__(self, address):
        super().__init__(address, Handler)
        self.case = build_case()
        self.solved = set()
        self.lock = threading.Lock()

class Handler(BaseHTTPRequestHandler):
    def valid_host(self):
        port = self.server.server_port
        return self.headers.get("Host") in (f"127.0.0.1:{port}",f"localhost:{port}")

    def send_data(self, data, kind, status=200, attachment=None):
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
        self.end_headers()
        self.wfile.write(data)

    def json(self,obj,status=200):
        self.send_data(json.dumps(obj).encode(),"application/json; charset=utf-8",status)

    def do_GET(self):
        if not self.valid_host():
            return self.json({"error":"Invalid host"},403)
        path = urlsplit(self.path).path
        case = self.server.case
        if path == "/api/case":
            with self.server.lock:
                solved = sorted(self.server.solved)
            return self.json({"challenges":[dict(zip(("id","title","points","prompt","hint"),c)) for c in CHALLENGES],
                "manifest":case["manifest"],"track":case["track"],"events":case["events"],
                "frame":case["evidence"]["frame.hex"].decode().strip(),"solved":solved})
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
        if self.path != "/api/submit" or self.headers.get_content_type() != "application/json":
            return self.json({"error":"Unsupported request"},400)
        try:
            length = int(self.headers.get("Content-Length","0"))
            if not 0 < length <= 2048:
                raise ValueError()
            body = json.loads(self.rfile.read(length))
            cid, answer = body["id"],body["answer"]
            if not isinstance(cid,str) or not isinstance(answer,str) or len(answer)>128:
                raise ValueError()
        except (ValueError,TypeError,KeyError,UnicodeError):
            return self.json({"error":"Invalid submission"},400)
        expected = self.server.case["answers"].get(cid)
        if expected is None:
            return self.json({"error":"Unknown challenge"},404)
        accepted = answer.strip().casefold() == expected.casefold()
        with self.server.lock:
            if accepted:
                self.server.solved.add(cid)
            solved = sorted(self.server.solved)
        return self.json({"accepted":accepted,"solved":solved})

def run():
    p = argparse.ArgumentParser(description="GHOST SIGNAL local training console")
    p.add_argument("--port",type=int,default=8080)
    args = p.parse_args()
    with Lab(("127.0.0.1",args.port)) as server:
        print(f"GHOST SIGNAL: http://127.0.0.1:{server.server_port}",flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
