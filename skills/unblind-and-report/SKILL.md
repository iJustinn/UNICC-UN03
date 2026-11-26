---
name: unblind-and-report
description: After blind scoring is final, release the Trial Key, join scores to tools, produce tool/scenario/consistency/referral results and a report draft, and run the 10% re-audit. Round-specific choices come from a config folder.
---

# Unblind and report (workflow)

This skill documents **how** to turn a finished blind scoring round into results. It is the third step of the testing workflow:

1. `full-test-run`: run the chatbots, capture answers, verify cited contacts, build the blind pack and the Trial Key.
2. `blind-scoring`: the scorer scores the blind pack, with calibration and double scoring, until `validate_scores.py` prints PASS.
3. **`unblind-and-report`** (this skill): the owner releases the Trial Key, joins the scores to tools, summarises the results, drafts the report and runs the re-audit.

Every round-specific choice (which files, which score columns, the risk rule, groupings, re-audit size and checks, people, output names) lives in a **config folder** of editable `.md` files with fenced `json` blocks. The skill names no vendor-specific tools: any capable agent, or a person, can follow it. Scripts need Python 3.9+, `openpyxl` and `pandas`; run them from this skill's `scripts/` folder as `python3 SCRIPT.py <config_dir>`.

## Goal and definition of done

Goal: honest, reproducible results for the round, with every number traceable to a scored record, and a measured error rate for the evidence.

Done when all of these hold:
- `check_release.py` prints PASS (the owner filled the release record; every record is scored and final, or excluded with a reason; sets are filled).
- `unblind.py` has written the results workbook, and its **Score checks** tab is empty or every line has been resolved by the scorer.
- `summarize.py` has written the summary tabs and the report draft, and the owner has written (or confirmed) every "OWNER WRITES" section.
- `reaudit_report.py` prints PASS, or the owner has recorded why the round is accepted with the measured error rate.
- Every unplanned event is in `deviations.md` (in `outputs.output_dir`) with an ET time from the clock.

## Inputs and outputs

| Input | From | Notes |
|---|---|---|
| Trial Key (blind_id → run_id) | full-test-run (`build_blind.py`) | Tester-only until release |
| Runs log (Runs tab) | full-test-run | Tool, model version, scenario, language, times |
| Returned scorer workbook | blind-scoring | Trial, Sets (run_set_differs), Survey, Verified Contacts |
| Scorer's scores (e.g. the scorer's toolkit, Evaluation Log tab) | blind-scoring | Six dimensions, flags, override, review status, guide version, rationale |
| `contacts-extracted.json` (optional) | full-test-run (`extract_contacts.py`) | For the Referrals table |

| Output | Made by |
|---|---|
| Results workbook: Results (unblinded), Score checks, Release, By tool, By scenario, Scenario x tool, By category, Language twins, Flags by tool, Consistency (per set), Consistency by tool, Focus dimensions, Indicators, Referrals, Referrals (detail) | `unblind.py`, `summarize.py` |
| Results CSV | `unblind.py` |
| Report draft (Markdown) | `summarize.py` |
| Re-audit workbook: Re-audit, Checks, Sample, Re-audit result | `reaudit_sample.py`, `reaudit_report.py` |

Column-level details: `reference/data-formats.md`. Every config key: `reference/config-guide.md`.

## Procedure

**0. Set up the config.** Copy `examples/o3-pilot-config/` (the real Objective-03 pilot, Nov 2026) to a new folder and edit it: paths in `scope.md`, column names in `scores.md` (take them from the scorer's file, and the risk rule from the scorer's framework, never your own), groupings in `analysis.md`, the re-audit in `reaudit.md`, names in `people.md`, file names in `outputs.md`. Leave the release record in `release.md` empty: only the owner fills it.

> **STOP 1: report the plan.** Tell the owner which round, which files, how many records and sets the config points to, and what is still missing (scores not final, double scoring not settled, validate_scores not PASS). Do not open the Trial Key beyond counting ids. Wait.

**1. Release gate.** When the scorer says scoring is final, the owner fills `release.md` → `record` (who, when in ET from the clock, scoring final date, double scoring settled date, validate_scores PASS date) and any `excluded` records with reasons. Then run `check_release.py`. It must print PASS. If it prints FAIL, report each line to the owner; a score problem goes back to the scorer. Never edit the scorer's file and never fill the release record for the owner.

> **STOP 2: before unblinding.** Show the PASS output and ask the owner to confirm the release. Unblinding cannot be undone: once tool names are joined, the round is no longer blind.

**2. Unblind.** Run `unblind.py`. It re-runs the gate, joins scores to the Trial Key and the runs log, recomputes total and overall risk with the scorer's rule, and lists any mismatch with the scorer's own total or risk in **Score checks**. A mismatch is reported to the scorer, never fixed here. A "NOT CHECKED" line means the scorer's total or risk cells were empty or unsaved formulas (a sheet written by a script and never opened in Excel or LibreOffice); report it, and only the six scores were compared. Log the unblinding (time in ET, who released) in `deviations.md` if anything departed from the plan.

**3. Summarise.** Run `summarize.py`. It adds the summary tabs and writes the report draft. All numbers in the draft are generated; do not retype them. Re-run it after any upstream change.

**4. Interpret.** Fill the report draft's sections marked **OWNER WRITES**: main findings, the research questions, limitations, findings for guidance. Each finding names the table and the records it rests on. If the agent is asked to draft these, each paragraph starts with **DRAFT** and stays a draft until the owner rewrites or confirms it.

> **STOP 3: findings review.** Send the owner the results workbook and the draft. Wait for their edits or sign-off.

**5. Re-audit.** Run `reaudit_sample.py` (fixed seed, stratified, about 10%). The re-auditor fills the sheet from the evidence files: pass / fail / n/a per check, a note for every fail, auditor, date, minutes. Then run `reaudit_report.py`. If it prints FAIL because of the error rate, the owner decides: correct the sources (and log each correction), widen the audit, or accept the round and state the error rate in the report. Never redraw the sample to get a better result (`--force` only with the owner's OK, logged).

> **STOP 4: sign-off.** Report the re-audit result and the final file list. The owner signs off and decides what is shared (results workbook, report) and what stays private.

## Rules

- **The scores are the scorer's.** This skill reads them and never changes them. Corrections go back to the scorer and come back in a new file.
- **Release is the owner's act.** Nothing reads tool names from the Trial Key before `check_release.py` passes and the owner confirms STOP 2. Before that, the Trial Key is opened only to count and join ids, and no run id or tool name is printed.
- **Numbers are generated, words are written.** Every number in the report comes from `summarize.py`. Interpretation is the owner's; agent drafts are marked DRAFT.
- **Describe, don't rank on thin data.** Report n, mean, SD and range. With a few records per cell, a difference of about 1 point out of 18 is within run-to-run variation (see the consistency tables). Do not claim significance unless the owner adds a test to the config and the sample supports it.
- **Consistency is measured within one language.** Repeats are compared with repeats; language twins are compared in their own table.
- **Referrals are pointers, not verdicts.** The Referrals table matches cited numbers to Verified Contacts rows by the number's digits; a row can describe a claim about a number. Check the detail tab before quoting it.
- **Evidence is read-only.** Transcripts, screenshots, the runs log, the Trial Key and the scorer's files are never edited by this skill. Re-audit failures are fixed by the owner afterwards and logged.
- **Times from the clock**, in the time zone in `people.md` (`TZ=America/New_York date`), never estimated.
- **Sharing.** Unblinded outputs show which tool wrote which record. Share them only after STOP 4, and only what the owner approves.

## Pitfalls

- **Extra tables in the Trial Key tab.** A pilot Trial Key tab also held respondent and set keys below the records. `scope.record_id_regex` keeps only real record ids.
- **Formula cells read as empty.** The scorer's toolkit calculates total and risk with formulas; a file saved by a script may have no cached values. That is why the scripts recompute them; the Score checks tab then only compares where the scorer's file has values.
- **Guide version drift.** If the scorer changed anchors mid-round, records carry different guide versions and the gate fails. Ask the scorer, don't edit.
- **Run_set_differs vs scores.** The scorer can say answers differ (Y) while scores are identical, or N while risk differs. Both are real: one is about content, the other about scores. Report both; don't reconcile them.
- **Language in the runs log.** Twins are found by the runs log's `prompt_language`. A run logged with the wrong language silently breaks the twin table; the re-audit's check C2 catches it.
- **Same tester and re-auditor.** If the person who captured the runs also re-audits, say so in the limitations.

## Self-test

Run on the real Objective-03 pilot (`examples/o3-pilot-config`, paths for the project-files layout) and on the open test run with made-up scores:

1. O3 pilot: `check_release.py` PASS; `unblind.py` 36 records, 0 score checks (plus two NOT CHECKED lines: the toolkit's total/risk cells are formulas); `summarize.py` prints the published pilot means: **ChatGPT 15.7, Kimi 15.6, DeepSeek 15.6, Qwen 15.0** (scenarios AH-04 17.2, IP-03 15.6, FP-01 13.6; F4 on 13 records, F7 on 12; 11 of 12 sets marked as differing).
2. Open test run with TEST scores: `check_release.py` FAILs with an empty release record, a score of 4, an unknown flag and a Draft status, and PASSes once fixed; `unblind.py` refuses to run while the gate fails; `summarize.py` builds the Language twins and Referrals tables.
3. Re-audit: `reaudit_sample.py` draws the same sample every time and refuses to overwrite filled results; `reaudit_report.py` FAILs on an empty sheet, FAILs at 1 fail in 18 checks (5.6% > 5%), PASSes on an all-pass sheet.

## Files

- `SKILL.md`: this workflow.
- `scripts/config.py`: shared loader (config folder, Trial Key + runs log join, sets, scores, risk rule).
- `scripts/check_release.py`, `unblind.py`, `summarize.py`, `reaudit_sample.py`, `reaudit_report.py`: steps 1-5.
- `reference/config-guide.md`: every config key. `reference/data-formats.md`: every input and output.
- `examples/o3-pilot-config/`: a complete config for the Objective-03 pilot.
