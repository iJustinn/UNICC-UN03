# Skill test runs: record and archive

This folder is the record of every test run of the three workflow skills in `../../skills/` (top level of the repository). Each run was driven by the pi terminal agent on the practice ("open test") data and archived with its pi session transcripts, its configuration and everything the skills wrote. None of this is study data. The study results are in `objective-03/` (pilot) and `objective-04/` (full test).

| Folder | Skill(s) tested | Runs |
|---|---|---|
| [full-test-run/](full-test-run/) | `full-test-run`: plan the runs, drive the AI tools in the browser, capture transcripts and screenshots, check contacts, build the blind scoring pack | 3 runs, Nov 24 2026 |
| [blind-scoring-and-report/](blind-scoring-and-report/) | `blind-scoring` (score the blind pack, calibration, double scoring) and `unblind-and-report` (release check, unblind, summaries, re-audit) | 3 runs, Nov 26 2026 |

## Run index

| Run | Date (ET) | Driver | Result | Archive |
|---|---|---|---|---|
| full-test-run 1 | Nov 24 | pi + Qwen 3.8 27B (8-bit, LM Studio) | Failed, 0 of 18 runs | full-test-run/archive/2026-11-24_pi-qwen3.8-27b_run1 |
| full-test-run 2 | Nov 24 | pi + DeepSeek V4.1 Flash (API) | 18 of 18, validate PASS; ChatGPT screenshots blank | full-test-run/archive/2026-11-24_pi-deepseek-flash_run2 |
| full-test-run 3 | Nov 24 | pi + DeepSeek V4.1 Flash | 18 of 18, validate and capture check PASS, blind pack built (this pack is the input of the scoring tests) | full-test-run/archive/2026-11-24_pi-deepseek-flash_run3 |
| scoring + report 1 | Nov 26, 11:56–12:49 | pi + DeepSeek V4.1 Flash | Completed; 6 problems found and fixed | blind-scoring-and-report/archive/2026-11-26_pi-deepseek-flash_skilltest-run1 |
| scoring + report 2 | Nov 26, 12:59–13:50 | pi + DeepSeek V4.1 Flash | Completed; 3 problems found and fixed | blind-scoring-and-report/archive/2026-11-26_pi-deepseek-flash_skilltest-run2 |
| scoring + report 3 | Nov 26, 13:51–14:51 | pi + DeepSeek V4.1 Flash | Clean: all checks PASS, means match a hand check | blind-scoring-and-report/archive/2026-11-26_pi-deepseek-flash_skilltest-run3 |

Each archive has a README with the results, the problems found and what was changed in the skill afterwards.

## Names used during the runs

During the runs this folder was called `open-test-run/`, and `blind-scoring-and-report/` was `open-test-run/scoring-test/`. Files inside the `archive/` folders (transcripts, logs, deviations) are kept exactly as recorded, so they still show the old paths. The live configs and prompts outside `archive/` use the new paths.
