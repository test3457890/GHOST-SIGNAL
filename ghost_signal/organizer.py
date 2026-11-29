"""Generate staff-only cases, credentials and solution walkthroughs."""
import argparse, hashlib, json, os, secrets
from pathlib import Path
from .case import build_case, CHALLENGES

def write_private(path,value):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"w",encoding="utf-8") as out:
        json.dump(value,out,indent=2)

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def pack(case):
    return {**case,"evidence":{k:v.hex() for k,v in case["evidence"].items()}}

def unpack(case):
    return {**case,"evidence":{k:bytes.fromhex(v) for k,v in case["evidence"].items()}}

def walkthrough(case):
    methods=["Decode station.hex as ASCII.","Count distinct key indices in C loop.",
             "XOR first ciphertext block with GS-FRAME and IV to recover key.",
             "Reverse chaining and extract TOKEN field.",
             "Hash ASCII token with SHA-256 and match maintenance digest.",
             "Inspect custom PCAP payload and read MARKER field.",
             "Read GSR1 little-endian records, sort sequence and read final code.",
             "Identify each tone frequency and map using radio-format.txt."]
    return [{"id":c[0],"title":c[1],"answer":case["answers"][c[0]],"method":m} for c,m in zip(CHALLENGES,methods)]

def provision(names):
    admin=secrets.token_urlsafe(32)
    event={"admin_hash":digest(admin),"teams":{}}
    invites={"admin_token":admin,"team_tokens":{}}
    solutions={}
    for name in names:
        token=secrets.token_urlsafe(32)
        case=build_case()
        event["teams"][digest(token)]={"name":name,"case":pack(case)}
        invites["team_tokens"][name]=token
        solutions[name]=walkthrough(case)
    return event,invites,solutions

def main():
    p=argparse.ArgumentParser()
    p.add_argument("directory",type=Path)
    p.add_argument("teams",nargs="+")
    a=p.parse_args()
    if len(a.teams)>50 or len(set(a.teams))!=len(a.teams) or any(not n.strip() or len(n)>48 for n in a.teams):
        p.error("Provide 1-50 unique team names, at most 48 characters")
    a.directory.mkdir(mode=0o700,parents=True,exist_ok=False)
    for filename,value in zip(("event.json","invites.json","solutions.json"),provision(a.teams)):
        write_private(a.directory/filename,value)
    print("Private organizer files generated. Share only individual team credentials.")

if __name__=="__main__":
    main()
