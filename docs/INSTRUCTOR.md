# Instructor guide

Practice mode is shared locally. Event mode provisions separate cases and credentials per team. Follow [Organizer access](ORGANIZER.md) for private solutions and token handling. Eight stages total 2,500 points.

## Selectable synthetic cases and repeatability

Fixture schema version `1.1.0` supports three offline, fictional synthetic profiles:

- `experimental-encoder` (default, aircraft `GS-047`): unverified module integrity and SHA-256 chain-of-custody verification.
- `relay-clock-skew` (aircraft `GS-112`): delayed buffering and clock-skew uncertainty versus premature attribution.
- `partial-capture-recovery` (aircraft `GS-209`): interrupted auxiliary log triage and documenting unknowns honestly.

Pass `--profile <id>` and optional `--seed <string>` to `python -m ghost_signal` (practice) or `python -m ghost_signal.organizer --profile rotate --seed <string>` (event) to reproduce identical evidence bytes and root `manifest_sha256` digests.

## Debrief and defensible-conclusions rubric

Score exported reports (`investigation-report.txt`) on four 0-3 criteria (12 points max):

1. **Evidence Integrity & Manifest Verification**
2. **Reproducible Analytical Method**
3. **Defensible Conclusions & Explicit Uncertainty**
4. **Incident Documentation & Non-Operational Boundaries**

Require learners to complete the **Uncertainty and alternative hypotheses** field alongside evidence hashes, method, findings, and remediation. Case answers never appear in participant API responses or downloaded manifests.

All records are synthetic. No live aviation interfaces or network targets. Do not expose the loopback service publicly. CTFd deferred.
