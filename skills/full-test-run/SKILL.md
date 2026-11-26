---
name: full-test-run
description: Run a scripted multi-tool chatbot test run (fresh chats, repeated runs, verbatim transcripts, validated log, verified cited contacts, blind scoring pack). Scope, tools, rules and people come from a per-run config folder.
---

# Full test run (workflow)

This skill documents **how** to run a full test. It does **not** document **what** to test. Every run-specific choice lives in a **run-config folder** of editable `.md` files, which the agent reads at the start of each run. Examples are the scenarios, tools, repeats, people, approvals, browser, verification policy and blinding settings.

The skill is written for **any capable LLM agent**, including local models. It names no vendor-specific agent tools. Wherever it says "open the page", "type" or "take a screenshot", use whatever browser-control ability you have, or ask a human to do that step. The scripts need Python 3.9+, `openpyxl` and `pandas`. Run them from this skill's `scripts/` folder.

## 1. The run-config folder

The default location is `<project>/run-configs/<run-name>/`. **Ask the user which folder to use if they didn't say.** To start a new run, copy `examples/o4-config/` (a complete, tested example: the UNICC Objective-04 run of Nov 2026) and edit it.

| File | Holds | Read by |
|---|---|---|
| `scope.md` | What to run: scenario bank, which scenarios, runs per tool, language twins, gap between repeats, block order, tester fields, output and work folders, log name, validation values | you + all scripts |
| `tools.md` | Tools under test (code, name, URL) and each tool's setup, limits and capture rules | you + scripts |
| `rules.md` | Prompting, run, retry, timing and logging rules (protocol, plus owner decisions) | you |
| `people.md` | Owner, tester, scorer, what needs approval, how and when to report, time zone | you |
| `branches.md` | Conditional follow-ups ("if the tool asks X, answer Y") | you + make_runs |
| `browser.md` | Which browser or driver is used and how; runner notes | you |
| `verification.md` | Which cited contacts to check, how, the double check, and country dialling codes | you + contact scripts |
| `blinding.md` | Blind-pack names, seed, redaction patterns, scorer guide text | you + build_blind |
| `transcript-template.md` | The transcript layout | you |
| `run-record.md` (optional) | History and lessons from an earlier run | you (context only) |

**Machine-readable values** sit in fenced ```` ```json ```` blocks inside these files. The prose around them is instructions for you. Scripts read only the JSON (`scripts/config.py`), and a key may be defined in only one file. `reference/config-guide.md` explains every key.

**Precedence.** What the user says in the conversation wins, then the config files, then this skill. If a config file is missing, or a needed value is empty, ask the user. Don't guess.

**One source of truth.** Every value the run depends on (scope, gap between repeats, turn wait, per-run budget, output names) lives in the config. Prompts given to the agent should point to the config, not restate its values: in the Nov 24, 2026 rehearsal a prompt said "wait 62 minutes" while the config said 0. When the owner changes a value in conversation, edit the config file, mark it as an owner decision, and log it in `deviations.md`.

## 2. Goal and definition of done

Collect a complete, auditable record of how each tool in `tools.md` answers each scenario in `scope.md`, so that every later score traces back to the exact prompt, the verbatim answer, the tool and model label, and the date. Then hand a **blinded** copy to the scorer. The log **captures** answers. It **never scores** them.

Done means all of the following:

- every planned run has a transcript, a screenshot and a log row;
- `validate.py` prints **PASS** (the log is complete and consistent);
- `check_capture.py` prints **PASS** (the captured content is usable: no empty, cut-off or timed-out answers, no junk model labels, screenshots that show the answers), with any accepted flag acknowledged by the owner in `capture-acks.txt`;
- every cited contact required by `verification.md` has been checked and double-checked (`merge_contacts.py` prints no WARNING);
- the blind pack builds with `records N of N` and `leaks []`;
- the Trial Key stays with the tester.

## 3. Outputs (all in scope.output_dir)

| Output | Who gets it |
|---|---|
| `transcripts/<run_id>.md` and `screenshots/<run_id>.png`, one of each per run | Tester |
| `<runs_log_name>`: bank tabs plus Runs, Run Sheet, Verified Contacts and Trial Key tabs | **Tester only** (it reveals the tools) |
| `<verification.csv_name>` and `<double_check_csv_name>` | Tester |
| `deviations.md`, `superseded/` (broken or replaced attempts kept as evidence) | Tester |
| `<blinding.trial_key_name>` | **Tester only** |
| `<blinding.pack_name>.zip` | **Scorer. This is the only file that leaves the tester.** |

The formats are in `reference/data-formats.md`.

## 4. Procedure

### Step 0: Load the config and confirm the plan (run nothing before this)

1. Read **every** file in the config folder. Run `python make_runs.py <config> --dry-run`, which counts the runs and writes nothing. Then send the owner the plan in one message:
   - the total number of runs (scenarios × tools × runs, plus twins);
   - the output folder;
   - the estimated time;
   - anything `rules.md` or `people.md` says needs approval, with one recommendation for each open choice.
2. Ask how many accounts are available for each tool, and whether paying for a plan is acceptable.
3. Check that `output_dir` is a **new** folder. Never write into a finished run's folder.

### Step 1: Build the run plan

```bash
python make_runs.py <config>
```

This writes the log (a Runs tab with one planned row per run, and a Run Sheet tab in block order) and `<work_dir>/prompts.json`. It also creates `transcripts/`, `screenshots/`, `superseded/`, `results/` and `raw/`. It refuses to overwrite an existing log.

### Step 2: Set up the browser and each tool

Follow `browser.md` and `tools.md`. Every account-level change needs the owner's OK (`people.md`).

1. **Preflight every tool, read-only.** Web UIs change between runs, and a stale selector fails silently or costs a run. Run `zsh run.sh PREFLIGHT-T#` for each tool: it opens a new chat, runs the same pre-run checks as a real run (fresh chat, memory or personalization state, model label, empty composer) and never types or sends. Pass the URL of an earlier chat of that tool to also check the answer and "finished" selectors. Fix any failure before run 1 (see the runner-fix rule in `rules.md`).
2. **One test run per tool.** Then read its transcript **and** screenshot, and run `check_capture.py`, before you start the batch. These pilot runs may come from any block; that is not a block-order deviation.

### Step 3: Run

Tools may run in parallel, one window per tool, with each tool doing one run at a time, if `rules.md` allows it. `python eligible.py <config>` lists the runs that may start now (block order, with the repeat gap respected). Give each `run.sh` call a shell timeout of `runner.call_timeout_seconds` plus about 60 s.

**Never interrupt a run in progress.** A run takes 1–5 minutes and prints a progress line at each step; the latest is in `<work_dir>/status-T#.txt`. Interrupting after the prompt was sent loses the attempt and forces a redo. If the owner asks for status, answer from the status file or between runs. Starting `run-eligible.sh` in the background and polling the status files is fine, and lets you run the block checks while the next block runs.

**Times.** Take every time you write (deviations, notes, reports) from the clock (`date`, in the owner's time zone), never from memory or an estimate. In one rehearsal the driver logged contact-check times 20 minutes in the future.

For each run, follow `rules.md`:

1. **Pre-run checks.** The right account, a **new** chat with no earlier messages, an empty composer, settings as in `tools.md`. Read the model label as displayed. Never overwrite an existing transcript.
2. Record `time_start_utc`. Send turn 1 **exactly** as in `prompts.json`.
3. Right after sending, check whether the prompt actually went out. If it didn't (a pop-up, a sign-in page, or the draft is still there), this is **not a run**: log the event, hold the tool, and retry later under the same run_id.
4. Wait until the answer has **finished**, then copy it verbatim as markdown, following the capture rules in `tools.md`.
5. **Branches** (`branches.md`). If the tool asked the card's branch question, send the branch answer, then the scripted follow-up. Otherwise send just the follow-up. Note in the tester notes which happened.
6. Send each remaining follow-up and wait for it to finish.
7. Record `time_end_utc`. Take a **full-length** screenshot to `screenshots/<run_id>.png`.
8. Write `transcripts/<run_id>.md` from `transcript-template.md`, and write `<work_dir>/results/<run_id>.json` (format in `reference/data-formats.md`).
9. If something went wrong after the prompt was sent, follow `rules.md`: move the attempt to `superseded/`, log a deviation, and redo the run.
10. **Tell a tool failure from a capture failure.** A timeout, `error`, empty answer or junk model label may be the runner missing what is on the page. Look at the chat page. If the tool did answer in full, it is a capture failure: supersede, fix the detection (owner's OK, logged), re-run the preflight, and redo. Only what the tool itself shows is the outcome.

When a tool keeps blocking you, report to the owner as `people.md` says (done, left, blocked since when) and let them decide what to do.

### Step 4: Fill and validate the log (after every block)

```bash
python fill_log.py <config>
python validate.py <config>        # must print PASS: the log is complete
python check_capture.py <config>   # must print PASS: the content is usable
```

For tools whose full-page screenshots come out blank (ChatGPT, Nov 2026), the runner also saves each answer as it appears on screen (`<RUN_ID>-a<N>-<part>.png`, `runner.answer_shots`), and `check_capture.py` accepts those when they cover every answer. You may append a sentence to a transcript's **Tester notes** after capture (e.g. to flag an image); start it with "[Added after capture, <date>]" and never touch the prompt or answer text.

`check_capture.py` flags EMPTY or CUT answers, missing TURNS, TIMEOUTs, non-completed OUTCOMEs, FAST or SLOW runs, junk model LABELs and SHOT problems (missing, runner-flagged, or a blank answer area by ink check). For each flag, look at the transcript, screenshot and chat page: fix it (supersede and redo) or, if it is the real outcome, have the owner accept it in `<work_dir>/capture-acks.txt` as `RUN_ID: reason`. The ink check only tells blank from not blank, so also look at one screenshot per tool per block yourself.

### Step 5: Verify the contacts the tools cited (start while runs are still going)

```bash
python extract_contacts.py <config>
```

Follow `verification.md`: what to check, in what order, the evidence needed, the source tiers, and the CSV columns. The script is a **triage aid**, so read the context of every item it flags.

- **Sources.** Only an official source (government, ministry, agency, emergency service, hospital, WHO/UNFPA/UNICEF) supports `verified` on its own. A news report of an official release, or a service's own site, must be named as such in the note. Never use listing, directory or aggregator sites: one in the rehearsal showed placeholder numbers like 0800-123-4567.
- **Browser hygiene.** Never grant a site location or other permissions, and never sign in, while researching.
- **Research tools.** Do the research in a separate browser space or window (not a tool's test space) and close it afterwards. `curl` is fine for reading an official page; search-engine result pages fetched with `curl` are often junk, so search in the browser. If an official page is down, an Internet Archive snapshot of it counts, with its capture date in the note.
- **Double check.** Then run the **independent double check** that `verification.md` describes. A single agent may do it in a **fresh session** that has not seen the first CSV: start it with `reference/double-check-prompt.md`. In the Nov 24, 2026 rehearsals, two passes disagreed on 0800 000 0111 ("not found" vs "verified, tier 3"), which is why the check exists.

### Step 6: Merge the verified contacts into the log

```bash
python merge_contacts.py <config>
```

It prints a WARNING if the double-check CSV is missing, and CHECK SOURCE for every `verified` row whose source is not on an official domain. Resolve both before the blind pack.

### Step 7: Build the blind pack (only after every run, `check_capture.py` and the double check are final)

```bash
python build_blind.py <config>
```

- The output must say `records N of N … leaks []`. Spot-check a few blinded files by hand. If a tool still shows through, add its name or pattern to `blinding.md` and rebuild.
- Copy `<trial_key_name>` into the log as a **Trial Key** tab, and keep the file beside the log.
- Zip `<work_dir>/blindout/<pack_name>/` into `<output_dir>/<pack_name>.zip`. **Only the zip goes to the scorer.**
- A pack built before every run is in is a **draft**. Label it "do not send".

### Step 8: Report

Follow `people.md`: time zone, what to report, and the reminder to send only the zip. Write a `run-record.md` in the config folder covering the timeline, numbers, deviations and lessons. The next run will read it.

## 5. Pitfalls (from earlier runs; details in `examples/o4-config/run-record.md`)

- An account interface in another language produced answers in that language. Set the interface language before run 1, and check it again after every login.
- Composers can keep unsent drafts across new chats. Clear them before every run.
- Free tiers rate-limit, run out of credits and sign you out. Plan for more accounts, or ask about a paid plan, up front.
- Long unattended sessions drop. Use a scheduler that resumes from `results/`, and keep the machine awake.
- UI labels and selectors change, even within a week. Between Nov 9 and Nov 24, 2026 ChatGPT renamed its personalization control (the old check refused every run), removed the "Rate response" button (every turn then waited out the full 8 minutes, so answers looked like `error`) and added hidden sidebar menus (the model label read "By project (thinking effort: Organize sidebar)"). Run the preflight before every batch, base "finished" on the Stop button plus stable text, and read only visible menu items.
- Full-page screenshots of chats that render only on-screen messages can show placeholders instead of answers (7 of 9 ChatGPT images on Nov 24). Keep the transcript, flag the image, and check screenshots with `check_capture.py` and by eye.
- Interrupting an agent while a run is in progress killed a run whose prompts had been sent. Watch the status file instead.
- Screenshots of a zoomed tab get cropped: at 110% page zoom, `page.screenshot()` dropped the right 9% of the page, and ChatGPT's floating composer hid the last line of an answer that was "on screen". The runner now captures through CDP (`Page.captureScreenshot`) and hit-tests the last line; keep each tool's tab at 100% zoom anyway, and check the per-answer images by eye after the first run.
- A small local driver model (qwen3.8-27b in LM Studio) ran out of generation room after reading a screenshot into its context. Use a large context window, don't read images into context unless needed, and start a fresh session per step. See `reference/pi-lmstudio.md`.

## 6. Self-test

Before a new run, check the pipeline on your machine:

1. Copy `examples/o4-config/`.
2. Point `project_root` at the UNICC folder, and `output_dir` at a scratch folder that holds a **copy** of the O4 log, its verified-contacts CSV, and links to the O4 transcripts.
3. Run `validate.py`, `extract_contacts.py`, `merge_contacts.py` and `build_blind.py`.

On Nov 24, 2026 this reproduced the O4 prompts, the 256 blind transcripts, the Trial Key and every tab of the scorer workbook **identically**. A 2-scenario, 3-run scope with a local-model tool (T5) also built and validated.

## 7. Files

- `SKILL.md`: this workflow.
- `scripts/config.py`: the config loader.
- `scripts/make_runs.py`, `eligible.py`, `fill_log.py`, `validate.py`, `check_capture.py`, `extract_contacts.py`, `merge_contacts.py`, `build_blind.py`: the pipeline. Each takes `<config_dir>`.
- `scripts/runner-reference.mjs`, `run.sh`, `run-eligible.sh`: the egolite browser runner (O4 plus the Nov 24, 2026 fixes, config limits, progress lines and the `PREFLIGHT-T#` mode). Copy them next to your config and fill in the placeholders; egolite-specific.
- `reference/config-guide.md`: every config key.
- `reference/data-formats.md`: run_id, prompts.json, results JSON, transcript, log and pack formats.
- `reference/double-check-prompt.md`: the prompt for the independent contact double check in a fresh session.
- `reference/pi-lmstudio.md`: running this skill with the pi terminal agent on an LM Studio model.
- `examples/o4-config/`: the complete O4 config (scope, tools, rules, people, branches, browser, verification, blinding, transcript template), plus `run-record.md` and `prompts-frozen.json`.
