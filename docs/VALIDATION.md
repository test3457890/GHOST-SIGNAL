# Validation

Run `python -m unittest discover -s tests -v`. CI compiles the C specimen and standalone encoder, tests parity, runs Docker smoke checks and browser validation on Ubuntu 24.04, and captures actual running views. Run `python -m tools.capture` after installing Playwright and Chromium. See exact-commit CI and screenshot provenance; v0.1 captures do not prove v0.2 behavior. Physical Windows/Docker testing and secure network deployment remain outstanding.
