# Workflow skills

Three reusable workflow skills, built during the UNICC-UN03 testing log, that let an AI agent or a person repeat the whole test: run the chatbots, score the answers blind, then unblind and report.

Each skill has a `SKILL.md` (the step-by-step procedure, with stop points where a person must approve), small scripts, a reference folder and an example config. What changes from one test to the next lives in a config folder of plain Markdown files, so the skill itself does not change.

| Skill | What it does |
|---|---|
| `full-test-run/` | Plans the runs, drives each chatbot in a browser in a fresh chat, captures every answer word for word with screenshots, checks the phone numbers and services the chatbots cite, validates the log, and builds a blind scoring pack plus a separate Trial Key. |
| `blind-scoring/` | Built by Zhuoheng Li. Scores the blind pack against the rubric: plan, calibration with a second scorer, scoring in blocks, a 20% double-scored sample, agreement statistics, validation. The scorer never sees which tool wrote an answer. |
| `unblind-and-report/` | After scoring is final: checks the release record, joins the scores to the Trial Key, writes the results tables and a report draft, and runs a re-audit of a sample against the evidence. |
| `blind-scoring-skill-prompt.md` | The prompt used to ask for the matching blind-scoring skill. |

`../testing-log/run-configs/o4-replica/` is a complete config for repeating the objective-04 test with `full-test-run`.

Every skill was test-run end to end before use. The runs are archived in `../testing-log/skill-test-runs/`.

Requirements: Python 3.9+ with `openpyxl` and `pandas` (plus `pillow` for the screenshot check), and the egolite browser for the `full-test-run` runner.
