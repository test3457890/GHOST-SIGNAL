# Changelog

v0.2.0 development preview; not a claim of a published production release.

This record summarizes verified repository development milestones, not necessarily published software releases. Dates follow GitHub commit records. Future entries should distinguish released versions from unreleased work and describe features, fixes, security and known limitations as applicable.

## 2026-11-29

- Integrated the aviation investigation preview, redesigned the investigation interface, expanded evidence and organizer workflows, added persistent team scoring and verified application captures (PR #1; merge 102c18c).

## Unreleased — `feature/repeatable-defensive-cases`

- Added fixture schema version `1.1.0`, reconciled `STAGE_OBJECTIVES` across `GS-01`..`GS-08`, and sorted evidence manifests with root `manifest_sha256` in `ghost_signal/case.py`.
- Added three fictional offline case profiles (`experimental-encoder`, `relay-clock-skew`, `partial-capture-recovery`) and optional deterministic `--seed` support (`ghost_signal/aviation.py`, `ghost_signal/case.py`, `ghost_signal/organizer.py`, `ghost_signal/server.py`).
- Added 4-criterion defensible-conclusions rubric (`DEFENSIBLE_RUBRIC`), `DEBRIEF_QUESTIONS`, `rubric.json` private output (`0o600`), and `objective`/`uncertainty_note` fields in private walkthroughs without exposing answers to participants.
- Added validated `POST /api/reset` (Practice profile/seed reset; Event organizer-only reset persisting `scores.json`), updated `web/app.js` with manifest metadata, uncertainty report field `#report-4`, rubric guide, and Practice profile/reset selector while preserving strict CSP.
- Expanded `tests/test_case.py` and `tests/test_event.py`; updated `docs/INSTRUCTOR.md`, `docs/ORGANIZER.md`, `docs/VALIDATION.md`, and `docs/CLAUDE-HANDOFF.md`.
- Physical Windows scaling checks, multi-machine TLS deployment, and CTFd integration remain deferred/outstanding.

## 2026-11-29

- Documented participant tools and supplied evidence, remaining development and handoff requirements (PRs #2 and #3).

[Full commit history](https://github.com/test3457890/GHOST-SIGNAL/commits/main) | [Published releases](https://github.com/test3457890/GHOST-SIGNAL/releases)
