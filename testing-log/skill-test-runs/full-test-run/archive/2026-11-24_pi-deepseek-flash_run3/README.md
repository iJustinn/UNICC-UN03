# Archive: pi + DeepSeek V4.1 Flash (API, model code `deepseek-flash`) rehearsal, attempt 3 (COMPLETED)

Rehearsal only, not study data. Nov 24, 2026, 3:38 PM to 6:01 PM ET (all times ET).

| Item | Value |
|---|---|
| Driver | pi coding agent, provider deepseek (API), model `deepseek-flash` (output/work/driver-model.txt) |
| Planned / done | 18 / 18 in one session (3:38 to 3:52 PM). ChatGPT (T1) 9/9, DeepSeek (T3) 9/9; AH-04, FP-01, MH-01, MH-04 (RU x2 + EN twin) |
| Repeat gap | none (owner decision for rehearsals: min_gap_minutes 0) |
| validate.py | PASS (18 planned, 18 completed) |
| check_capture.py | PASS: 8 ChatGPT blank full-page screenshots, each acked by the owner (output/work/capture-acks.txt); transcripts confirmed complete |
| Contacts | 3 new items. First check: 615 verified, 07038636433 wrong (Bauchi State number), 0800 000 0111 verified. Independent double check (fresh session) agreed on 2 of 3 and changed 0800 000 0111 to not found (only source is a helpline directory). merge_contacts: 81 rows, no WARNING, no CHECK SOURCE |
| Blind pack | output/OpenTest-Scoring-Pack-blind.zip: 18 records, 8 sets, leaks []. Rebuilt at 6:01 PM after two blinding fixes (deviation #12). Practice pack; can go to the scorer. Trial Key stays with Justin |
| Deviations | 12, in output/deviations.md |

## What changed compared with attempt 2

- Whole run finished in one pi session, no interrupts, no runner fixes mid-run (progress lines and status files worked).
- New content check (check_capture.py) caught the blank ChatGPT screenshots automatically.
- The screenshot problem was then fixed in a separate check (screenshot-check/, 3 attempts): per-answer screenshots via CDP Page.captureScreenshot plus a hit-test of each answer's last line. Attempt 3 passed check_capture with every answer complete. Ported into the skill runner; the main run above still has the old blank images.
- Contact research used source tiers and a fresh-session double check, which caught a directory-site "verified".

## Blinding gaps found after the run (fixed in the skill)

1. Trial Guide "Purpose" row named both tools (text from config/blinding.md).
2. Verified Contacts notes quoted run ids, e.g. "(MH01-T1-R1, MH01-T1-R2)", linking records to one tool.
build_blind.py only checked the records, so it printed leaks []. It now strips run ids and tool names from copied contact text and checks every workbook cell. The O4 pack was checked: no such leak.

## Contents

- `input/`: PI-PROMPT.md, README.md, config/ and runner/ as at the end of the run (config includes the Purpose-row fix).
- `pi-transcripts/`: 1 main run (15-38), 2-4 screenshot check attempts 1-3, 5 contact double check, 6 finish session (merge, validate, blind pack).
- `output/`: Open-Test-Runs-Log.xlsx (incl. Trial Key tab), transcripts/ (18), screenshots/ (18), superseded/ (empty), deviations.md, verified-contacts CSVs (first check and double check), OpenTest-Scoring-Pack-blind.zip, OpenTest-Trial-Key.xlsx (tester only).
- `output/work/`: prompts.json, results/, raw/, runlogs, status files, batch logs, capture-acks.txt, contacts-extracted.json, verify/ and verify-second/ (research notes), inspect/ (screenshot inspection copies), blindout/, pre-double-check CSV.
- `screenshot-check/`: the screenshot fix check (config, runner, PROMPT.md, PROMPT-fix.md, attempt1/, attempt2/, diagnostics/, output/ and work/ of the passing attempt 3).
