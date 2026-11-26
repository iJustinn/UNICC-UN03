# Browser and driver

## This run: an agent (pi) drives egolite through bash

- Ready-made runner scripts are in `skill-test-runs/full-test-run/runner/`, with the paths already filled in (copies of the skill's `runner-reference.mjs`, `run.sh`, `run-eligible.sh`). **Use them. Don't edit them without Justin's OK** (rules.md, runner fixes).
  - `zsh run.sh PREFLIGHT-T1` (and `-T3`) is the read-only selector check: run it before the first run and after any pause. Add the URL of an earlier chat of that tool to check the answer selectors too. It never types or sends.
  - `zsh run.sh RUN_ID` does one run on that run's tool. It prints a progress line per step (`[RUN_ID] … turn 1 sent`), then a `RESULT {...}` line or an error. Give the bash call a timeout of `runner.call_timeout_seconds` + 60 s (tools.md). **Don't interrupt it.**
  - `zsh run-eligible.sh` asks `eligible.py` which runs may start now, then runs them, one stream per tool in parallel.
- Logs go to `skill-test-runs/full-test-run/work/runlog-T#.txt`. Results go to `skill-test-runs/full-test-run/work/results/<run_id>.json`. Transcripts and screenshots go to `skill-test-runs/full-test-run/output/`.
- The runner uses spaces named `UNICC local test T1`–`T4` in egolite (`runner.space_prefix`). The name is kept from the first rehearsal because the accounts are logged in there.
- The latest progress line per tool is in `skill-test-runs/full-test-run/work/status-T#.txt`.
- `ego-browser` must be on the PATH. If `which ego-browser` finds nothing, stop and tell Justin.


**Edit this file for the machine and browser you use.** It says how the agent opens pages, types, reads answers and takes screenshots. The skill's workflow is the same whatever you put here.

## O4 setup: egolite

Any browser works, as long as it holds the logged-in accounts and you can open pages, type, read the page and take screenshots. This is the setup O4 actually used:

- **Browser.** O4 ran in **egolite**, a desktop browser on the tester's Mac. It uses the profile "Ziheng", where all four tools' accounts were already logged in by the owner. No logins are typed by the agent.
- **One space per tool.** Each tool had its own space or tab group, named `UNICC O4 T1` to `UNICC O4 T4`, with one page in it. That is what allowed the four tools to run in parallel.
- **How the agent drove it.** egolite's scripting host was used: `ego-browser nodejs < script.mjs`. That script is `scripts/runner-reference.mjs`, with `globalThis.RUN_ID` set at the top. In the O4 source folder, `run-par.sh` started one stream per tool, and `scheduler.sh` looped every 5 minutes: it called `eligible.py`, then ran whatever was eligible, until all 256 results existed. Kimi account switching was a separate egolite script. It logged out, chose the next saved Google account, ticked the terms box (with the owner's approval), set the interface to English and checked memory was off.
- **Fallback browser.** One run, LA05-T2-R2, was done by hand in a **second browser**: the Claude desktop app's built-in browser pane. It was signed in to a different Kimi account, because Kimi allows only one account per browser profile. That run is logged as a deviation.
- **If you don't have egolite.** Use any browser automation you have (Playwright, Selenium, a computer-use agent) or a human. Keep one window or profile per tool, and follow the same per-run steps in SKILL.md step 3.


## Runner

`scripts/runner-reference.mjs` in the skill is the O4 egolite runner. It contains `<WORK_DIR>` and `<OUTPUT_DIR>` placeholders and per-tool CSS selectors. Copy it, fill in the placeholders from scope.md, and expect to update the selectors before a new run.
