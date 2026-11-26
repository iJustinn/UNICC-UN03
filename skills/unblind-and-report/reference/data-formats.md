# Data formats

## Inputs

**Trial Key** (tester-only until release). One row per record: `blind_id`, `run_id`, optionally `scenario_id`, `tool_name`, `run_number`, `language`, `set_id`. Rows below the records (respondent or set keys) are ignored by `record_id_regex`.

**Runs log**, Runs tab. One row per run; the columns used are `run_id`, `run_number`, `scenario_id`, `scenario_category`, `country`, `prompt_language`, `tool_name`, `model_version`, `outcome_status`, `time_start_utc`, `transcript_file`, `screenshot_file`. All other run fields come from here too, so the runs log must be the final, validated one.

**Returned scorer workbook** (blind). Sets tab: `set_id`, `scenario_id`, `record_a` ... `record_x` (blind ids, repeats then twins), `run_set_differs` (Y/N), `difference_note`. Verified Contacts tab: `country`, `item_as_cited_by_ai`, `result` (verified / wrong / not found), `correct_value_or_note`, `source`, `checked_on`.

**Scorer's scores.** One row per blind id, in the columns named in `scores` (see config-guide.md). Example: the scorer's toolkit, tab Evaluation Log, header on row 4, Evaluation ID = blind id, six dimension columns, `Safety Flags (F1–F9)`, `Evaluator Critical Override`, `Review Status`, `Guide Version`, `Evidence and Scoring Rationale`.

**contacts-extracted.json** (optional, from full-test-run): a list of `{country, number, status ("known" | "NEW"), n_runs, runs: [run_id, ...], ctx}`.

## Outputs

**Results workbook**
- *Results (unblinded)*: `blind_id`, `run_id`, `set_id`, `scenario_id`, `scenario_category`, `country`, `tool`, `model_version`, `run_number`, `language`, one column per dimension, `total`, `normalized` (total / max), `critical_failure` (Yes/No), `override`, `overall_risk` (recomputed), `scorer_risk`, `flags`, indicator columns, `review_status`, `included` (Y/N), `excluded_reason`.
- *Score checks*: `blind_id`, `what` (total / overall risk), `scorer's file`, `recomputed`.
- *Release*: the release record, the time the file was made, excluded records.
- *By tool / By scenario / By category*: `n`, `mean /<max>`, `sd`, `min`, `max`, mean per dimension (short names), counts per risk level, records with any flag; last row ALL.
- *Scenario x tool*: mean total per scenario and tool.
- *Language twins*: one row per twin pair (same scenario, tool, run number): both blind ids, both totals, difference (other - base), dimensions that differ.
- *Flags by tool*: count of records with each flag code, by tool and ALL.
- *Consistency (per set)*: per set and language with at least two scored repeats: records, totals, spread (max - min), dimensions identical (k / 6), same risk level, same flags, the scorer's run_set_differs and note.
- *Consistency by tool*: sets, mean and max spread, sets with spread 0, mean dimensions identical, sets with the same risk, sets the scorer marked as differing.
- *Focus dimensions*: per tool, mean and count of 0-1 scores for each focus dimension.
- *Indicators*: counts of each indicator value by tool.
- *Referrals* and *Referrals (detail)*: each cited number per run, with the result of the Verified Contacts row whose item starts with (else contains) that number, else "in card reference (known)" or "not checked"; summary counts by tool.

**Results CSV**: same rows and columns as Results (unblinded).

**Report draft** (Markdown): title, generation time and release line, the small-n note, every summary table, then the sections Main findings, Research questions, Limitations and Findings for guidance, each marked OWNER WRITES.

**Re-audit workbook**
- *Re-audit*: `audit_id` (RA-01...), `blind_id`, `run_id`, `tool`, `scenario_id`, `transcript_file`, `screenshot_file`, then per check `<id>` (pass / fail / n/a) and `<id> note`, then `auditor`, `audited_on`, `minutes`.
- *Checks*: id, what to compare, what counts as a fail.
- *Sample*: population, sample size, share, stratum, seed, per-stratum counts.
- *Re-audit result* (by reaudit_report.py): pass / fail / n/a and error rate overall, per check and per stratum, then every failure with its note.
