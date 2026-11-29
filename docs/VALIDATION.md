# Validation

Run Python unit and HTTP tests using `python -m unittest discover -s tests -v`. Compile the C specimen with C11 and warnings as errors. Browser validation uses Playwright Chromium: install Playwright 1.51.0, run `python -m playwright install chromium`, then `python -m tools.capture`.

Browser checks exercise all five views, wrong-answer rejection, all correct submissions, score persistence on refresh and evidence download. The capture script saves six actual screenshots before answers are submitted (the mobile screenshot is an overview after scoring; it contains no answer values). Data are synthetic and randomized on each run.

Check the GitHub Actions result for the exact commit before treating these tests as passed. Windows/macOS physical-host behavior, accessibility audit, multi-user deployment, and competition readiness are not verified.
