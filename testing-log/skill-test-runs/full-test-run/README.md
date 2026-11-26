# full-test-run skill: test runs (rehearsal)

(Called `open-test-run/` during the runs; see ../README.md.)

A short rehearsal of the full-test-run skill, driven by an agent (pi, with a local model in LM Studio or an API model) through egolite. Not study data.

- `config/`: the run config (scope, tools with the runner limits, rules, people, branches, browser, verification, blinding, transcript template). Edit this, not the prompt.
- `runner/`: runner.mjs, run.sh (one run, or PREFLIGHT-T#), run-eligible.sh. Copies of the skill's runner with this folder's paths.
- `PI-PROMPT.md`: the prompt to paste into pi.
- `output/`, `work/`: created by make_runs.py for the current attempt. After an attempt, move both into `archive/<date>_pi-<driver model>_runN/` with the pi session transcript, the inputs as used, and a README.
- `archive/`: 2026-11-24_pi-qwen3.8-27b_run1 (8-bit, failed, 0/18), 2026-11-24_pi-deepseek-flash_run2 (18/18, PASS), 2026-11-24_pi-deepseek-flash_run3 (18/18, validate + check_capture PASS, double check done, blind pack rebuilt with leaks []; includes the screenshot-fix check).
