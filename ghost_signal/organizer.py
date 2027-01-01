"""Generate staff-only cases, credentials, rubric, and solution walkthroughs."""
import argparse
import hashlib
import json
import os
import secrets
from pathlib import Path
from .case import CASE_PROFILES, CHALLENGES, FIXTURE_VERSION, STAGE_OBJECTIVES, build_case

DEFENSIBLE_RUBRIC = [
    {
        "criterion": "Evidence Integrity & Manifest Verification",
        "max_points": 3,
        "levels": {
            "0": "No hashes verified or artifacts altered without documentation.",
            "1": "Partial hashes noted without matching against manifest.json.",
            "2": "Most downloaded artifacts verified with minor documentation gaps.",
            "3": "Fixture version, root manifest SHA-256, and analyzed artifact digests recorded accurately.",
        },
    },
    {
        "criterion": "Reproducible Analytical Method",
        "max_points": 3,
        "levels": {
            "0": "Answers listed without showing steps or tools used.",
            "1": "High-level summary only; another analyst could not repeat the work.",
            "2": "Key commands or formulas included with minor missing parameters.",
            "3": "Clear step-by-step method allows independent reproduction on synthetic evidence.",
        },
    },
    {
        "criterion": "Defensible Conclusions & Explicit Uncertainty",
        "max_points": 3,
        "levels": {
            "0": "Unsupported attribution or certainty claimed beyond the evidence.",
            "1": "Findings mix observed facts with assumptions.",
            "2": "Facts separated from hypotheses, with brief limitations noted.",
            "3": "Claims strictly tied to observed artifacts, with alternative explanations and unknowns stated.",
        },
    },
    {
        "criterion": "Incident Documentation & Non-Operational Boundaries",
        "max_points": 3,
        "levels": {
            "0": "Report omits scope or implies live aviation applicability.",
            "1": "Mentions fictional scope briefly without remediation guidance.",
            "2": "Documents findings and remediation steps within synthetic boundaries.",
            "3": "Concise, actionable report preserving offline fictional training disclaimers and next steps.",
        },
    },
]

DEBRIEF_QUESTIONS = [
    "Which artifact hashes did you verify before drawing conclusions, and did the root manifest SHA-256 match?",
    "Where did the synthetic data support a direct fact versus an inference or hypothesis?",
    "What alternative benign explanations (for example, relay buffering or test-bench swaps) could not be ruled out from the supplied files alone?",
    "If you had to reset and replay this exercise for a peer team, what steps would keep evidence and answers strictly separated?",
]

_UNCERTAINTY_NOTES = [
    "Hex decoding confirms the ASCII string in this artifact only; it does not authenticate the sender.",
    "Source inspection confirms the loop indexing of the supplied C file; verify whether a compiled binary matches.",
    "Recovering the synthetic key demonstrates the cipher's weakness, not real avionics cryptographic practice.",
    "Decoded frame text contains unauthenticated fields; treat statuses as untrusted until independently corroborated.",
    "A matching maintenance digest links the token to one row, not necessarily who loaded the module or why.",
    "USER0 packet bytes are fictional records; do not generalize offsets to live aviation links.",
    "Reordered records show logical sequence order, not wall-clock causality without clock verification.",
    "Tone classification depends on sampling rate and SNR assumptions; document threshold choices.",
]


def write_private(path, value):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as out:
        json.dump(value, out, indent=2)


def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()


def pack(case):
    return {**case, "evidence": {k: v.hex() for k, v in case["evidence"].items()}}


def unpack(case):
    return {**case, "evidence": {k: bytes.fromhex(v) for k, v in case["evidence"].items()}}


def walkthrough(case):
    methods = [
        "Decode station.hex as ASCII.",
        "Count distinct key indices in C loop.",
        "XOR first ciphertext block with GS-FRAME and IV to recover key.",
        "Reverse chaining and extract TOKEN field.",
        "Hash ASCII token with SHA-256 and match maintenance digest.",
        "Inspect custom PCAP payload and read MARKER field.",
        "Read GSR1 little-endian records, sort sequence and read final code.",
        "Identify each tone frequency and map using radio-format.txt.",
    ]
    return [
        {
            "id": c[0],
            "title": c[1],
            "answer": case["answers"][c[0]],
            "method": m,
            "objective": STAGE_OBJECTIVES[c[0]]["objective"],
            "uncertainty_note": u,
        }
        for c, m, u in zip(CHALLENGES, methods, _UNCERTAINTY_NOTES)
    ]


def provision(names, profile="experimental-encoder", seed=None):
    profile_keys = list(CASE_PROFILES)
    if profile != "rotate" and profile not in CASE_PROFILES:
        raise ValueError(f"Unknown profile: {profile}")
    admin = secrets.token_urlsafe(32)
    event = {
        "admin_hash": digest(admin),
        "fixture_version": FIXTURE_VERSION,
        "profile_mode": profile,
        "rubric": DEFENSIBLE_RUBRIC,
        "teams": {},
    }
    invites = {"admin_token": admin, "team_tokens": {}}
    solutions = {}
    for idx, name in enumerate(names):
        chosen_profile = profile_keys[idx % len(profile_keys)] if profile == "rotate" else profile
        team_seed = f"{seed}:{name}" if seed is not None else None
        token = secrets.token_urlsafe(32)
        case = build_case(profile=chosen_profile, seed=team_seed)
        event["teams"][digest(token)] = {"name": name, "case": pack(case)}
        invites["team_tokens"][name] = token
        solutions[name] = walkthrough(case)
    return event, invites, solutions


def main():
    p = argparse.ArgumentParser()
    p.add_argument("directory", type=Path)
    p.add_argument("teams", nargs="+")
    p.add_argument(
        "--profile",
        default="experimental-encoder",
        choices=list(CASE_PROFILES) + ["rotate"],
        help="Synthetic case profile for all teams, or 'rotate' across profiles.",
    )
    p.add_argument(
        "--seed",
        default=None,
        help="Optional seed string for reproducible fixture generation per team.",
    )
    a = p.parse_args()
    if len(a.teams) > 50 or len(set(a.teams)) != len(a.teams) or any(not n.strip() or len(n) > 48 for n in a.teams):
        p.error("Provide 1-50 unique team names, at most 48 characters")
    a.directory.mkdir(mode=0o700, parents=True, exist_ok=False)
    event, invites, solutions = provision(a.teams, profile=a.profile, seed=a.seed)
    rubric_doc = {
        "fixture_version": FIXTURE_VERSION,
        "profile_mode": a.profile,
        "rubric": DEFENSIBLE_RUBRIC,
        "debrief_questions": DEBRIEF_QUESTIONS,
        "non_operational_notice": "Fictional offline defensive training only. Keep private organizer files out of participant distributions.",
    }
    for filename, value in (
        ("event.json", event),
        ("invites.json", invites),
        ("solutions.json", solutions),
        ("rubric.json", rubric_doc),
    ):
        write_private(a.directory / filename, value)
    print("Private organizer files generated. Share only individual team credentials.")


if __name__ == "__main__":
    main()
