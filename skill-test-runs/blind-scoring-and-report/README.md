# blind-scoring + unblind-and-report skills: test runs

(Called `open-test-run/scoring-test/` during the runs; see ../README.md.)

Tests the `blind-scoring` and `unblind-and-report` skills on the practice pack from open test run 3. Practice data, not study results.

| Folder / file | What |
|---|---|
| pack/ | The unzipped blind pack (OpenTest-Scoring-Pack-blind.zip). Read only |
| scoring-config/ | blind-scoring config (acting scorer: Justin; agent may draft; second scorer: a fresh pi session) |
| report-config/ | unblind-and-report config (release record filled by Justin only) |
| PI-PROMPT-1-scoring.md | Main pi session: plan, sheet, calibration, scoring in blocks of 6, Sets, validate, double-scoring sample |
| PI-PROMPT-2-second-scorer.md | Fresh pi session: second scorer for calibration and the double-scored sample |
| PI-PROMPT-3-unblind.md | pi session after scoring is final: release check, unblind, summaries, re-audit |
| tools/pi_transcript.py | Turns a pi session log (jsonl) into a readable markdown transcript |
| archive/ | Runs 1–3 (Nov 26 2026), each with README, pi transcripts, config and outputs |
| scoring-output/, report-output/ | Created by the scripts during a run, then moved into archive/ |
