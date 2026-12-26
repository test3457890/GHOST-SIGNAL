# Validation

Run `python -m unittest discover -s tests -v`. CI compiles the C specimen and standalone encoder, tests parity, runs Docker smoke checks and browser validation on Ubuntu 24.04, and captures actual running views. Run `python -m tools.capture` after installing Playwright and Chromium. See exact-commit CI and screenshot provenance; v0.1 captures do not prove v0.2 behavior.

## Repeatability and rubric checks (fixture schema 1.1.0)

Automated tests verify:
- All three synthetic case profiles (`experimental-encoder`, `relay-clock-skew`, `partial-capture-recovery`) produce valid 8-stage evidence sets and sorted manifests with SHA-256 digests and root `manifest_sha256`.
- Seeded generation produces identical artifact bytes and root `manifest_sha256` across runs; distinct seeds produce distinct manifests.
- Participant API (`/api/case`), manifests, and organizer standings (`/api/admin`) never expose case answers.
- Practice `POST /api/reset` validates profile/seed inputs, clears solved state, and updates `manifest_sha256`.
- Event `POST /api/reset` rejects participant credentials (`403`), allows organizer credentials, and persists reset scores atomically to `scores.json`.

Physical Windows/Docker testing, GUI tool walkthroughs (Wireshark/Audacity/hex viewer), and secure multi-machine deployment remain outstanding.
