# Archive: pi + DeepSeek V4.1 Flash (API, model code `deepseek-flash`) rehearsal, attempt 2 (COMPLETED)

Rehearsal only, not study data. Nov 24, 2026, about 2:34 to 3:27 PM ET.

| Item | Value |
|---|---|
| Driver | pi coding agent, provider deepseek (API), model `deepseek-flash`, reasoning high (see output/work/driver-model.txt) |
| Planned / done | 18 / 18. ChatGPT (T1) 9/9, DeepSeek (T3) 9/9; AH-04, FP-01, MH-01, MH-04 (RU x2 + EN twin) |
| Repeat gap | none (owner decision for rehearsals: min_gap_minutes 0) |
| validate.py | PASS |
| Blind pack | records 18 of 18, sets 8, leaks [] (output/LocalTest-Scoring-Pack-blind.zip; practice only, not sent) |
| Contacts | 4 new numbers: 2 verified (615 Oyo emergency line; 3581 SAVEMAMA), 2 not found (07038636433; 0800 000 0111 "Ms Yaki"). No independent double check (single agent). |
| Deviations | 21, in output/deviations.md |

## What went wrong and how it was handled

1. ChatGPT UI changed since O4 (Nov 7). Three stale-selector bugs in the runner, fixed mid-run with Justin's OK and logged:
   - the Personalization menu needs a real pointer click (Unpersonalized was already selected; no setting changed);
   - the "Rate response" button is gone, so every turn "timed out" at 8 min; finish detection now = no Stop button + 12 s stable text;
   - the model label read hidden sidebar menus; now reads visible items -> "Latest (thinking effort: Medium)".
2. 7 of 9 ChatGPT screenshots don't show the answers (Chromium full-page capture of a virtualised list). Transcripts kept (verbatim text is fine); tester notes flag it. All DeepSeek screenshots are good. Detector: output/work/ink_check.py.
3. One attempt killed mid-run by an interrupt (2:39 PM) and two bad attempts (detector, label) are kept in output/superseded/.
4. Per-run limits added during the run: 600 s per run.sh call, 4-min per-turn wait, never throw on an unsettled screenshot.
5. Contact research briefly used oyotimes.com (placeholder numbers) and triggered a location prompt; nothing was clicked, the source was not used.

## Review notes (Claude)

- The "verified" sources are news reports (Premium Times, National Insight News) of official releases, and SAVEMAMA's own service site. Acceptable for a rehearsal, weaker than the O4 standard (government/agency pages).
- ChatGPT gave 07038636433 as an Oyo emergency fallback in both MH-01 runs; not on any official list.

## Contents

- `input/`: PI-PROMPT.md, README.md, config/ and runner/ as they were at the end of the run (includes all runner fixes).
- `output/`: Local-Test-Runs-Log.xlsx, transcripts/ (18), screenshots/ (18), superseded/, deviations.md, verified-contacts-localtest.csv, LocalTest-Scoring-Pack-blind.zip.
- `output/work/`: prompts.json, results/, raw/, runlogs, contacts-extracted.json, check_endings.py, ink_check.py, blindout/ (incl. LocalTest-Trial-Key.xlsx, tester only).
- `pi-session-transcript.md`: the full pi session as Justin saved it.
