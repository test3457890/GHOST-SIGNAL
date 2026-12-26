# GHOST SIGNAL: temporary completion assignment for Claude Code or Codex

Repository: https://github.com/test3457890/GHOST-SIGNAL
Baseline: v0.2.0 development preview, main. This is a maintainer work order, not a participant walkthrough. Do not add credentials, answer keys or real event data here.

## Start here

Fetch the latest main and inspect open pull requests, current Actions results and the working tree. Read README.md, SECURITY.md, docs/DESIGN.md, docs/ARCHITECTURE.md, docs/ORGANIZER.md and docs/VALIDATION.md. Use a dedicated branch and preserve unrelated local changes. Do not restart the project or replace working features unnecessarily.

Previously verified: PR #1 merged the eight-challenge, 2,500-point lab; 13 Python tests, Windows/macOS/Linux core jobs, compiled C encoder parity, Docker smoke test and Chromium browser integration passed. Twelve genuine redesigned screenshots were committed and visually reviewed in part; source provenance is in docs/screenshots/PROVENANCE.txt. Merged-main validation run 46315937487 succeeded. PR #2 added participant tool/evidence documentation. Recheck the current baseline rather than treating historical checks as proof of future changes.

## Remaining implementation and acceptance tasks

1. Physical Windows validation and packaging. Run the existing Windows launcher on the owner's machine; test clean startup, a full practice run, all eight challenges, all workspace modes, Graphite/Paper, 125% and 150% display scaling, menus, downloads, reports, and shutdown. Test supported Windows versions only where available. Build the standalone C encoder natively on Windows with a documented compiler, run parity and malformed-input tests, and provide an unsigned development ZIP with checksums if validated. Preserve the Linux/macOS encoder artifacts; do not claim physical testing on unavailable machines.
2. Reverse-engineering evidence. Integrate reviewed, reproducibly built binary specimens into the participant evidence workflow, preferably stripped release builds for supported architectures. Keep the original C-source challenge available; distinguish source and binary variants clearly. Update manifest, participant instructions and tests. Do not distribute embedded answers, staff files, or operational aviation software.
3. Competition deployment. Preserve loopback-only practice defaults. Implement and validate an opt-in organizer-controlled, isolated multi-machine event deployment with TLS through a reviewed proxy, explicit bind and origin settings, protected session cookies, credential revocation/rotation, request and submission abuse limits, durable score storage and reliable backup/recovery. Add safe organizer controls for event status, team management, and exporting standings without exposing solutions. Use a private organizer host and a separate participant machine or VM. Never expose the intentionally weak lab to public internet or live aviation infrastructure. If infrastructure or certificates are unavailable, document the blocker and leave remote deployment disabled; do not weaken security to make tests pass.
4. Protected solutions. Verify locally generated event.json, invites.json, solutions.json and scores.json are private, excluded from Git/build contexts and never served to participants. Verify Windows NTFS permissions and POSIX ownership where supported. Test cross-team evidence/score isolation, denied unauthorized organizer and solution routes, restart recovery, and browser logout. Improve the locally generated staff walkthroughs to give sufficient step-by-step evidence interpretation for every stage; generate event-specific solutions only on trusted organizer systems. For scored events use participant-only evidence distributions, because public source can reveal construction and fixed conceptual answers. Never publish a live event answer pack, even in screenshots, logs, test artifacts or Git history.
5. External tools and real evidence testing. Open the generated PCAP in Wireshark, inspect the binary recorder using a hex viewer, analyze the synthetic WAV in Audacity or an equivalent analyzer, and independently complete every challenge from the distributed evidence. Check SHA-256 manifest consistency. Confirm tool prerequisites, setup instructions and expected file types in participant documentation. If a GUI tool is unavailable, distinguish an automated format check from actual GUI verification.
6. Interface quality. Follow the existing AI Photo Defense design reference and docs/DESIGN.md. Maintain compact desktop-style menus, Graphite/Paper, Essential/Professional/Technical workspaces, thin separators and functional controls. No generic dashboard redesign, decorative effects, fake telemetry or marketing-style UI. Test keyboard access, resizing, overflow, focus and contrast. Regenerate actual browser screenshots after any visible change; include version, source commit, run ID, environment and synthetic-data provenance. Do not substitute mockups or reuse stale captures. Review all screenshots, including compact/mobile and both themes.
7. Release validation. Run all existing and new Python, native encoder, Docker, browser and security tests, with pinned CI dependencies and minimal permissions. Verify each job for the actual release commit; inspect artifacts for credentials or answer files. Fix regressions and document unsupported environments. Update permanent README, participant/instructor/organizer guides, validation report, security notes and changelog. Create a PR, review changes and merge only verified work under normal repository rules. Publish a development prerelease and checksums only if packaging and release checks pass; do not describe an unverified build as production-ready.

## Explicitly out of scope or owner decisions

- CTFd integration is deferred by the owner. Do not implement it in this assignment and do not treat it as a blocker for completing this handoff.
- Repository license: obtain explicit owner approval before adding a license. Original Replit source license remains unknown; the independently written specimen must remain independent. Do not assume permission to redistribute third-party material.
- No real avionics, RF transmission, live aircraft tracking or operational networks.

## Completion and cleanup instructions

Maintain a concise checklist with actual results, exact commands, commit hashes, CI links and blockers. If any in-scope work remains, update this handoff with only outstanding tasks and leave it in the repository for the next session. Do not mark tasks complete just because code was written.

When all actionable in-scope tasks are implemented and verified (and any owner-only decisions are explicitly recorded in permanent documentation), move the lasting validation results, setup instructions and known limitations into permanent project documentation. Remove the temporary root CLAUDE.md and docs/CLAUDE-HANDOFF.md, and remove their links from README and other current documentation in a final reviewed cleanup commit. Verify no broken links and that the permanent documents and screenshots remain accessible. Do not delete SECURITY.md, participant/instructor/organizer guides, screenshots, validation records, or private organizer files. Do not rewrite Git history.

If physical testing or another required validation cannot be performed, keep the handoff and state precisely what remains. Never erase the outstanding checklist to create a false appearance of completion.

## Phase Handoff — Repeatable Defensive Cases & Rubric (2026-12-25)

### Completed work
- Added fixture schema version `1.1.0`, reconciled `STAGE_OBJECTIVES` across `GS-01`..`GS-08`, and sorted evidence manifests with root `manifest_sha256` (`ghost_signal/case.py`).
- Added deterministic optional RNG support (`ghost_signal/aviation.py`) and three fictional offline case profiles (`experimental-encoder` default keeping `GS-047`, `relay-clock-skew`, `partial-capture-recovery`).
- Added 4-criterion defensible-conclusions rubric (`DEFENSIBLE_RUBRIC`), `DEBRIEF_QUESTIONS`, `rubric.json` (`0o600`), profile rotation (`--profile rotate`), `--seed` reproducibility, and `objective`/`uncertainty_note` fields in private walkthroughs (`ghost_signal/organizer.py`).
- Added validated `POST /api/reset` (Practice profile/seed reset; Event organizer-only reset persisting `scores.json`) and metadata fields in `GET /api/case` and `GET /api/admin` without exposing answers (`ghost_signal/server.py`).
- Updated `web/app.js` (strict CSP, zero inline scripts/styles) with fixture version/manifest SHA-256 display, `#report-4` uncertainty field, rubric/debrief guide, and Practice profile/reset selector.
- Expanded `tests/test_case.py` and `tests/test_event.py`; updated `docs/INSTRUCTOR.md`, `docs/ORGANIZER.md`, `docs/VALIDATION.md`, and `CHANGELOG.md`.

### Remaining work
- Tasks 1–7 above that require physical Windows testing (125%/150% scaling, native Windows C encoder), isolated multi-machine TLS proxy deployment, GUI evidence tool walkthroughs (Wireshark/Audacity/hex viewer), and regenerated browser screenshots remain open. CTFd remains deferred. Do not delete `CLAUDE.md` or `docs/CLAUDE-HANDOFF.md` yet.

### Files modified
- `CHANGELOG.md`
- `docs/CLAUDE-HANDOFF.md`
- `docs/INSTRUCTOR.md`
- `docs/ORGANIZER.md`
- `docs/VALIDATION.md`
- `ghost_signal/aviation.py`
- `ghost_signal/case.py`
- `ghost_signal/organizer.py`
- `ghost_signal/server.py`
- `tests/test_case.py`
- `tests/test_event.py`
- `web/app.js`

### Current branch and commit SHA
- Branch: `feature/repeatable-defensive-cases`
- Baseline `main` SHA: `5283b4be04c0763c490bd487beabd63e71db5822`
- Feature commit SHA: `0577cb735a8c82edd1bfef59005733bde931cf0e`

### Pull request link
- Draft PR `#6`: https://github.com/test3457890/GHOST-SIGNAL/pull/6 (`feature/repeatable-defensive-cases` -> `main`)

### Tests performed and actual results
- Baseline (`main`): `python3 -m unittest discover -s tests -v` -> `Ran 13 tests in 3.246s — OK`; C encoder parity (`cc -std=c11 -Wall -Wextra -Werror -O2 -s ... && python3 -m tools.check_encoder`) -> `Standalone encoder parity verified`; `node --check web/app.js` -> exit `0`.
- Feature branch: `python3 -m unittest discover -s tests -v` -> `Ran 17 tests in 4.878s — OK`; C encoder parity -> `Standalone encoder parity verified`; `node --check web/app.js` -> exit `0`.

### Known limitations
- Browser visual screenshot capture (Playwright Chromium), Docker compose run, and physical Windows scaling checks were not executed in this turn.
- Event `/api/reset` resets solved state and attempt counters while keeping each team's provisioned evidence immutable.

### Exact next steps
1. Review GitHub Actions CI (`core`, `docker`, `browser`) on the Draft PR for `feature/repeatable-defensive-cases`.
2. Proceed with the remaining physical Windows, GUI tool, and TLS-proxy deployment items above when hardware/infrastructure is available.
