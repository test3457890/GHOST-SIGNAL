"""Synthetic evidence generation; no real aviation interfaces."""
import csv
import hashlib
import io
import json
import random
import secrets
from pathlib import Path
from .aviation import pcap, radio, recorder

ROOT = Path(__file__).resolve().parents[1]
IV = b"18273645"
HEADER = b"GS-FRAME"
FIXTURE_VERSION = "1.1.0"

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

STAGE_OBJECTIVES = {
    "GS-01": {"category": "evidence_integrity", "artifacts": ["station.hex", "manifest.json"], "objective": "Verify artifact hash before decoding raw hexadecimal headers."},
    "GS-02": {"category": "evidence_integrity", "artifacts": ["telemetry_cipher.c"], "objective": "Document exact loop indexing facts from source code without speculation."},
    "GS-03": {"category": "reliable_reporting", "artifacts": ["frame.hex", "protocol.txt", "telemetry_cipher.c"], "objective": "Show reproducible derivation of the synthetic key from known inputs."},
    "GS-04": {"category": "reliable_reporting", "artifacts": ["frame.hex", "protocol.txt"], "objective": "Recover chained synthetic message fields and record padding boundaries."},
    "GS-05": {"category": "incident_documentation", "artifacts": ["maintenance.csv", "events.csv"], "objective": "Correlate SHA-256 digest evidence with timeline entries while noting unverified claims."},
    "GS-06": {"category": "evidence_integrity", "artifacts": ["capture.pcap", "capture-format.txt"], "objective": "Extract packet marker bytes from a fictional USER0 capture without executing payloads."},
    "GS-07": {"category": "reliable_reporting", "artifacts": ["recorder.bin", "recorder-format.txt"], "objective": "Reconstruct shuffled little-endian sequence order deterministically."},
    "GS-08": {"category": "incident_documentation", "artifacts": ["radio.wav", "radio-format.txt"], "objective": "Measure synthetic tone frequencies accurately and document method uncertainty."},
}

CASE_PROFILES = {
    "experimental-encoder": {
        "id": "experimental-encoder",
        "aircraft": "GS-047",
        "incident_title": "Experimental telemetry incident",
        "summary": "A ground monitoring station has retained an encrypted research-aircraft frame after an integrity warning. Examine the recovered encoder, reconstruct the message and identify the related maintenance change.",
        "focus": "Unverified module integrity and SHA-256 chain-of-custody verification.",
        "track": [
            ["14:20:00", "GS-047", 0, 0, 12500, 65, 172],
            ["14:21:00", "GS-047", 2, 1, 13000, 65, 176],
            ["14:22:00", "GS-047", 4, 2, 13700, 65, 180],
            ["14:23:00", "GS-047", 6, 3, 14500, 65, 185],
            ["14:24:00", "GS-047", 8, 4, 14500, 65, 185],
            ["14:25:00", "GS-047", 9, 6, 14500, 42, 182],
        ],
        "events": [
            ["14:18:00", "Maintenance", "Module loaded", "Experimental encoder; integrity not established"],
            ["14:20:00", "Ground receiver", "Track acquired", "GS-047"],
            ["14:23:00", "Ground receiver", "Frame captured", "GS-FRAME known protocol header"],
            ["14:24:00", "Ground receiver", "Integrity warning", "Synthetic training anomaly"],
            ["14:25:00", "Investigator", "Case opened", "Evidence retained"],
        ],
    },
    "relay-clock-skew": {
        "id": "relay-clock-skew",
        "aircraft": "GS-112",
        "incident_title": "Ground relay timing discrepancy",
        "summary": "A fictional ground relay buffered telemetry frames out of order during a bench test. Reconstruct artifacts carefully and distinguish timing skew from unsupported tampering claims.",
        "focus": "Reliable reporting, explicit uncertainty, and separating timing anomalies from attribution.",
        "track": [
            ["09:10:00", "GS-112", 1, 0, 10500, 90, 160],
            ["09:11:00", "GS-112", 3, 0, 10800, 88, 164],
            ["09:12:00", "GS-112", 5, 1, 11200, 82, 168],
            ["09:13:00", "GS-112", 7, 2, 11500, 76, 170],
            ["09:14:00", "GS-112", 8, 4, 11500, 70, 165],
            ["09:15:00", "GS-112", 9, 5, 11500, 62, 162],
        ],
        "events": [
            ["09:08:00", "Maintenance", "Relay note", "Bench receiver buffer restarted; clock sync unverified"],
            ["09:10:00", "Ground relay", "Track acquired", "GS-112"],
            ["09:12:30", "Ground relay", "Frame buffered", "Synthetic delayed packet arrival"],
            ["09:14:00", "Ground relay", "Clock delta", "Local receipt differed from header timestamp"],
            ["09:15:00", "Investigator", "Case opened", "Verify manifest before correlating timeline"],
        ],
    },
    "partial-capture-recovery": {
        "id": "partial-capture-recovery",
        "aircraft": "GS-209",
        "incident_title": "Interrupted recorder triage",
        "summary": "A synthetic test flight log ended with shuffled recorder entries and an incomplete station summary. Verify every retained artifact and clearly state what remains unconfirmed.",
        "focus": "Incident documentation, evidence completeness checks, and defensible uncertainty notes.",
        "track": [
            ["18:00:00", "GS-209", 0, 1, 13000, 45, 158],
            ["18:01:00", "GS-209", 2, 2, 13400, 45, 162],
            ["18:02:00", "GS-209", 3, 4, 13800, 40, 166],
            ["18:03:00", "GS-209", 4, 5, 14000, 35, 164],
            ["18:04:00", "GS-209", 5, 6, 14000, 30, 160],
        ],
        "events": [
            ["17:58:00", "Maintenance", "Test bench", "Recorder swapped for synthetic training fixture"],
            ["18:00:00", "Ground receiver", "Track acquired", "GS-209"],
            ["18:02:15", "Ground receiver", "Drop warning", "Brief synthetic gap in auxiliary log"],
            ["18:03:45", "Ground receiver", "Frame retained", "GS-FRAME captured with intact header"],
            ["18:04:30", "Investigator", "Case opened", "Document missing context without guessing"],
        ],
    },
}


def transform(data, key, decrypt=False):
    if len(key) != 8 or len(data) % 8:
        raise ValueError("Requires eight-byte key and aligned input")
    previous = IV
    out = bytearray()
    for i in range(0, len(data), 8):
        block = data[i:i + 8]
        result = bytes(a ^ b ^ c for a, b, c in zip(block, key, previous))
        out.extend(result)
        previous = block if decrypt else result
    return bytes(out)


def csv_bytes(rows):
    f = io.StringIO(newline="")
    csv.writer(f, lineterminator="\n").writerows(rows)
    return f.getvalue().encode()


def _rand_bytes(rng, n):
    if rng is not None:
        return rng.randbytes(n)
    return secrets.token_bytes(n)


def _rand_hex(rng, n):
    return _rand_bytes(rng, n).hex()


def list_profiles():
    return [
        {
            "id": p["id"],
            "aircraft": p["aircraft"],
            "incident_title": p["incident_title"],
            "summary": p["summary"],
            "focus": p["focus"],
        }
        for p in CASE_PROFILES.values()
    ]


def build_case(profile="experimental-encoder", seed=None):
    if profile not in CASE_PROFILES:
        raise ValueError(f"Unknown case profile: {profile}")
    info = CASE_PROFILES[profile]
    rng = None
    if seed is not None:
        digest_seed = hashlib.sha256(f"{FIXTURE_VERSION}:{profile}:{seed}".encode("utf-8")).digest()
        rng = random.Random(digest_seed)

    station = "RX-" + _rand_hex(rng, 2).upper()
    key = _rand_bytes(rng, 8)
    token = _rand_hex(rng, 4)
    change = "MX-" + _rand_hex(rng, 3).upper()
    aircraft = info["aircraft"]
    message = HEADER + (f"|AIRCRAFT={aircraft}|TOKEN={token}|STATUS=REVIEW|").encode()
    message += b" " * (-len(message) % 8)
    cipher = transform(message, key)

    track = [["utc", "aircraft", "east_nm", "north_nm", "altitude_ft", "heading_deg", "groundspeed_kt"]] + [
        list(row) for row in info["track"]
    ]
    events = [["utc", "source", "event", "detail"]] + [list(row) for row in info["events"]]
    changes = [["change_id", "utc", "module", "token_sha256", "disposition"]]
    candidates = [(change, token)] + [("MX-" + _rand_hex(rng, 3).upper(), _rand_hex(rng, 4)) for _ in range(4)]
    shuffler = rng if rng is not None else secrets.SystemRandom()
    shuffler.shuffle(candidates)
    event_utc = info["events"][0][0]
    changes.extend(
        [cid, event_utc, "Experimental encoder", hashlib.sha256(t.encode()).hexdigest(), "Review required"]
        for cid, t in candidates
    )

    marker = _rand_hex(rng, 5)
    rec, rec_answer = recorder(rng=rng)
    wav, wav_answer = radio(rng=rng)
    evidence = {
        "capture.pcap": pcap(("MARKER=" + marker + "|").encode() + cipher),
        "capture-format.txt": b"Classic PCAP USER0 (147), fictional GS-LAB records. Inspect packet bytes. No real aviation protocol.\n",
        "recorder.bin": rec,
        "recorder-format.txt": b"Magic GSR1, then 8-byte little-endian records: uint32 sequence, uint16 altitude feet, uint16 event code. Records are shuffled.\n",
        "radio.wav": wav,
        "radio-format.txt": b"Four 250 ms tones separated by 125 ms silence. Symbol 0=500 Hz, 1=750 Hz, 2=1000 Hz, 3=1250 Hz. PCM mono 8000 Hz.\n",
        "station.hex": (station.encode().hex() + "\n").encode(),
        "protocol.txt": b"Fictional GS protocol. First plaintext block: GS-FRAME (ASCII). Block width: 8 bytes. Frame uses space padding. Initial vector is in recovered firmware. No authentication.\n",
        "frame.hex": (cipher.hex() + "\n").encode(),
        "track.csv": csv_bytes(track),
        "events.csv": csv_bytes(events),
        "maintenance.csv": csv_bytes(changes),
        "telemetry_cipher.c": (ROOT / "firmware" / "telemetry_cipher.c").read_bytes(),
    }
    manifest = [
        {"name": n, "size": len(b), "sha256": hashlib.sha256(b).hexdigest()}
        for n, b in sorted(evidence.items())
    ]
    manifest_bytes = (json.dumps(manifest, indent=2) + "\n").encode()
    evidence["manifest.json"] = manifest_bytes
    manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()
    answers = dict(zip([c[0] for c in CHALLENGES], [station, "8", key.hex(), token, change, marker, rec_answer, wav_answer]))
    return {
        "profile": profile,
        "profile_info": {
            "id": info["id"],
            "aircraft": info["aircraft"],
            "incident_title": info["incident_title"],
            "summary": info["summary"],
            "focus": info["focus"],
        },
        "fixture_version": FIXTURE_VERSION,
        "manifest_sha256": manifest_sha256,
        "stage_objectives": STAGE_OBJECTIVES,
        "evidence": evidence,
        "manifest": manifest,
        "answers": answers,
        "track": track[1:],
        "events": events[1:],
    }
