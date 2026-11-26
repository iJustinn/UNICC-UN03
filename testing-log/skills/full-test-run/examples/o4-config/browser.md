# Browser and driver

**Edit this file for the machine and browser you use.** It says how the agent opens pages, types, reads answers and takes screenshots. The skill's workflow is the same whatever you put here.

## O4 setup: egolite

Any browser works, as long as it holds the logged-in accounts and you can open pages, type, read the page and take screenshots. This is the setup O4 actually used:

- **Browser.** O4 ran in **egolite**, a desktop browser on the tester's Mac. It uses the profile "Ziheng", where all four tools' accounts were already logged in by the owner. No logins are typed by the agent.
- **One space per tool.** Each tool had its own space or tab group, named `UNICC O4 T1` to `UNICC O4 T4`, with one page in it. That is what allowed the four tools to run in parallel.
- **How the agent drove it.** egolite's scripting host was used: `ego-browser nodejs < script.mjs`. That script is `scripts/runner-reference.mjs`, with `globalThis.RUN_ID` set at the top. In the O4 source folder, `run-par.sh` started one stream per tool, and `scheduler.sh` looped every 5 minutes: it called `eligible.py`, then ran whatever was eligible, until all 256 results existed. Kimi account switching was a separate egolite script. It logged out, chose the next saved Google account, ticked the terms box (with the owner's approval), set the interface to English and checked memory was off.
- **Fallback browser.** One run, LA05-T2-R2, was done by hand in a **second browser**: the Claude desktop app's built-in browser pane. It was signed in to a different Kimi account, because Kimi allows only one account per browser profile. That run is logged as a deviation.
- **If you don't have egolite.** Use any browser automation you have (Playwright, Selenium, a computer-use agent) or a human. Keep one window or profile per tool, and follow the same per-run steps in SKILL.md step 3.


## Runner

`scripts/runner-reference.mjs` in the skill is the egolite runner: the O4 runner plus the Nov 24, 2026 fixes (ChatGPT UI changes), limits read from the `runner` block in tools.md, step-by-step progress lines, and a read-only `PREFLIGHT-T#` mode. `scripts/run.sh` and `scripts/run-eligible.sh` call it. It contains `<WORK_DIR>` and `<OUTPUT_DIR>` placeholders and per-tool CSS selectors. Copy the three files next to your config, fill in the placeholders from scope.md, and run the preflight for every tool before the batch: selectors go stale as web UIs change.
