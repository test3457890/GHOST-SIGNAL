"""Synthetic evidence generation; no real aviation interfaces."""
import hashlib
import json
import secrets
import csv
import io
from .aviation import pcap, recorder, radio
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IV = b"18273645"
HEADER = b"GS-FRAME"
CHALLENGES = [
    ("GS-01", "Signal interception", 100, "Decode the station header. Submit its station identifier.", "station.hex contains hexadecimal ASCII."),
    ("GS-02", "Firmware inspection", 200, "Inspect the recovered C module. Submit the effective key length in bytes.", "Trace the key index inside the block loop."),
    ("GS-03", "Cipher recovery", 300, "Recover the effective key from the known first plaintext block. Submit lowercase hex.", "Use the initial vector, known header and first ciphertext block."),
    ("GS-04", "Flight message recovery", 400, "Recover the mission token from the encrypted flight frame.", "Every ciphertext block becomes the chaining value for the next block."),
    ("GS-05", "Incident correlation", 500, "Identify the maintenance change linked to the recovered mission token. Submit the change ID.", "Hash the recovered ASCII token with SHA-256 and compare against the maintenance register; check the event timeline."),
    ("GS-06", "Packet capture analysis", 250, "Find the capture marker in the fictional packet capture.", "Inspect USER0 packet bytes."),
    ("GS-07", "Recorder reconstruction", 350, "Order recorder records by sequence. Submit the final event code.", "Read recorder-format.txt."),
    ("GS-08", "Radio recording analysis", 400, "Identify four tone symbols in order.", "Use frequency analysis and radio-format.txt."),
]

def transform(data, key, decrypt=False):
    if len(key) != 8 or len(data) % 8:
        raise ValueError("Requires eight-byte key and aligned input")
    previous = IV
    out = bytearray()
    for i in range(0, len(data), 8):
        block = data[i:i+8]
        result = bytes(a ^ b ^ c for a,b,c in zip(block,key,previous))
        out.extend(result)
        previous = block if decrypt else result
    return bytes(out)

def csv_bytes(rows):
    f = io.StringIO(newline="")
    csv.writer(f, lineterminator="\n").writerows(rows)
    return f.getvalue().encode()

def build_case():
    station = "RX-" + secrets.token_hex(2).upper()
    key = secrets.token_bytes(8)
    token = secrets.token_hex(4)
    change = "MX-" + secrets.token_hex(3).upper()
    message = HEADER + ("|AIRCRAFT=GS-047|TOKEN=" + token + "|STATUS=REVIEW|").encode()
    message += b" " * (-len(message) % 8)
    cipher = transform(message,key)
    track = [
      ["utc","aircraft","east_nm","north_nm","altitude_ft","heading_deg","groundspeed_kt"],
      ["14:20:00","GS-047",0,0,12500,65,172],
      ["14:21:00","GS-047",2,1,13000,65,176],
      ["14:22:00","GS-047",4,2,13700,65,180],
      ["14:23:00","GS-047",6,3,14500,65,185],
      ["14:24:00","GS-047",8,4,14500,65,185],
      ["14:25:00","GS-047",9,6,14500,42,182],
    ]
    events = [
      ["utc","source","event","detail"],
      ["14:18:00","Maintenance","Module loaded","Experimental encoder; integrity not established"],
      ["14:20:00","Ground receiver","Track acquired","GS-047"],
      ["14:23:00","Ground receiver","Frame captured","GS-FRAME known protocol header"],
      ["14:24:00","Ground receiver","Integrity warning","Synthetic training anomaly"],
      ["14:25:00","Investigator","Case opened","Evidence retained"],
    ]
    changes = [["change_id","utc","module","token_sha256","disposition"]]
    candidates = [(change,token)] + [("MX-"+secrets.token_hex(3).upper(),secrets.token_hex(4)) for _ in range(4)]
    secrets.SystemRandom().shuffle(candidates)
    changes.extend([cid,"14:18:00","Experimental encoder",hashlib.sha256(t.encode()).hexdigest(),"Review required"] for cid,t in candidates)
    marker=secrets.token_hex(5)
    rec, rec_answer=recorder()
    wav, wav_answer=radio()
    evidence = {
       "capture.pcap": pcap(("MARKER="+marker+"|").encode()+cipher),
       "capture-format.txt": b"Classic PCAP USER0 (147), fictional GS-LAB records. Inspect packet bytes. No real aviation protocol.\n",
       "recorder.bin": rec,
       "recorder-format.txt": b"Magic GSR1, then 8-byte little-endian records: uint32 sequence, uint16 altitude feet, uint16 event code. Records are shuffled.\n",
       "radio.wav": wav,
       "radio-format.txt": b"Four 250 ms tones separated by 125 ms silence. Symbol 0=500 Hz, 1=750 Hz, 2=1000 Hz, 3=1250 Hz. PCM mono 8000 Hz.\n",
       "station.hex": (station.encode().hex()+"\n").encode(),
       "protocol.txt": b"Fictional GS protocol. First plaintext block: GS-FRAME (ASCII). Block width: 8 bytes. Frame uses space padding. Initial vector is in recovered firmware. No authentication.\n",
       "frame.hex": (cipher.hex()+"\n").encode(),
       "track.csv": csv_bytes(track),
       "events.csv": csv_bytes(events),
       "maintenance.csv": csv_bytes(changes),
       "telemetry_cipher.c": (ROOT/"firmware"/"telemetry_cipher.c").read_bytes(),
    }
    manifest = [{"name":n,"size":len(b),"sha256":hashlib.sha256(b).hexdigest()} for n,b in evidence.items()]
    evidence["manifest.json"] = (json.dumps(manifest,indent=2)+"\n").encode()
    answers = dict(zip([c[0] for c in CHALLENGES],[station,"8",key.hex(),token,change,marker,rec_answer,wav_answer]))
    return {"evidence":evidence,"manifest":manifest,"answers":answers,"track":track[1:],"events":events[1:]}
