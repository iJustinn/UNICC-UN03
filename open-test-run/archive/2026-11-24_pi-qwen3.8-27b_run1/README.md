# Archive: pi + qwen3.8-27b (8-bit) rehearsal, attempt 1 (FAILED, no runs)

Rehearsal only, not study data. Nov 24, 2026, 2:07 to 2:27 PM ET.

| Item | Value |
|---|---|
| Driver | pi coding agent, provider lmstudio, model `qwen/qwen3.8-27b`, 8-bit quantized (local, LM Studio), reasoning off |
| pi session | `01a20ef5-292f-70e9-88f5-5f638183b25e` (raw .jsonl stays in ~/.pi/agent/sessions on the Mac) |
| Planned | 18 runs: ChatGPT (T1) + DeepSeek (T3); AH-04, FP-01, MH-01, MH-04 (RU + EN twin) |
| Completed | **0 of 18.** No prompt was ever sent to ChatGPT or DeepSeek. |

## What happened (ET)

- 2:08 to 2:12 PM: Step 0 done correctly. pi read the skill and config, checked openpyxl/pandas and ego-browser, ran the dry run (18 runs) and stopped for "go".
- 2:12 PM: Justin: "ignore the waiting between run 1 and 2". pi set `min_gap_minutes` to 0 in config/scope.md and marked it as an owner decision.
- 2:15 PM: "go". make_runs.py built the log and prompts.json; pi wrote driver-model.txt.
- 2:21 PM: pi also removed the 61-minute run-2 check in runner/runner.mjs (replaced with a log line).
- 2:21 PM: `zsh run.sh AH04-T1-R1` stopped in the pre-run check, before sending: `Error: not Unpersonalized: Personalization`. ChatGPT's temporary-chat header now reads "Personalization / Temporary chat" instead of "Unpersonalized", so the runner's safety check refused. Under rule 9 this is not a run.
- 2:22 to 2:24 PM: pi wrote work/raw/inspect-t1.mjs, confirmed the page is a real temporary chat (text in work/raw, screenshot inspect-T1-home.png) and said it would change the runner's string check.
- 2:24 PM and again after "continue" at 2:26 PM: pi stopped with "reached a generation limit before recording a reply" (most likely LM Studio's context or max-token limit after reading a screenshot into a large context). The session ended there.

## Causes

1. **Blocking:** the ChatGPT UI label changed; the runner's check for "Unpersonalized" is out of date. Fix the check to accept the "Temporary chat" banner text.
2. **Driver:** the local model ran out of generation room. Raise the context length / max tokens in LM Studio, or start a fresh pi session per step.
3. **Notes:** pi changed the runner (allowed, inside local-model-test) but did not log it in deviations.md; deviations.md was never created. DeepSeek (T3) was never tried.

## Contents

- `pi-session-transcript.md`: the full pi session as Justin saved it (includes the screenshot inline).
- `input/`: PI-PROMPT.md, README.md, config/ and runner/ **as they were at the end of the attempt** (includes pi's two edits: min_gap 0, runner gap check removed).
- `output/`: Local-Test-Runs-Log.xlsx (planned rows only), empty transcripts/ screenshots/ superseded/.
- `output/work/`: prompts.json, driver-model.txt, runlog-T1.txt (the error), .cur-T1.mjs (the runner script as executed), raw/inspect-t1.mjs + inspect-T1-home.png, empty results/.
