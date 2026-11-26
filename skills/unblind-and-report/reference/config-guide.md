# Config guide

A config folder is a set of `.md` files. Prose is for people; settings live in fenced `json` blocks. Each top-level key must be defined in exactly one file (the loader stops if a key appears twice). Paths are relative to the config folder unless absolute. The example `examples/o3-pilot-config/` uses one file per key, as below.

## `scope` (scope.md): which round and which input files

| Key | Required | Meaning |
|---|---|---|
| round_label | yes | Title used in the report draft and the Release tab |
| trial_key | yes | Workbook holding the Trial Key |
| trial_key_sheet | no (Trial Key) | Tab with columns blind_id, run_id (tool_name, run_number, scenario_id, language, set_id optional) |
| record_id_regex | no (`^S-\d+$`) | Only Trial Key rows whose blind_id matches are records |
| runs_log | yes | Workbook with the runs log |
| runs_sheet | no (Runs) | Tab with run_id, run_number, scenario_id, scenario_category, country, prompt_language, tool_name, model_version, outcome_status, time_start_utc, transcript_file, screenshot_file |
| scorer_workbook | yes | The blind workbook as returned by the scorer |
| sets_workbook | no (scorer_workbook) | Workbook holding the filled Sets tab, if not the scorer workbook (for a blind-scoring sheet it is the scoring sheet itself) |
| sets_sheet | no (Sets) | Tab with set_id, scenario_id, record_a, record_b, ..., run_set_differs, difference_note |
| verified_contacts_workbook | no (scorer_workbook) | Workbook holding the Verified Contacts tab (for a blind-scoring sheet: the blind pack's workbook) |
| verified_contacts_sheet | no (Verified Contacts) | Tab with country, item_as_cited_by_ai, result, correct_value_or_note, source, checked_on |
| contacts_extracted | no | Path to full-test-run's `contacts-extracted.json`; null skips the Referrals tables |
| verified_contacts_csv | no | Tester-side Verified Contacts csv whose item text names run ids (full-test-run output `verified-contacts-*.csv`). When given, a citation is judged first by the row for that run; then by the card reference (Countries / Scenarios tabs of verified_contacts_workbook); then by pack rows. Numbers written as a percentage ("100%") are dropped |

## `scores` (scores.md): where the scores are and the scorer's rules

Two score sources are supported: the scorer's toolkit (example `examples/o3-pilot-config/scores.md`) and the scoring sheet of the `blind-scoring` skill (example `examples/blind-scoring-sheet/scores.md`).

| Key | Meaning |
|---|---|
| workbook, sheet, header_row | The scorer's file, tab, and the row that holds column names |
| id_column | Column with the blind id (Evaluation ID) |
| dimensions | Exact column names of the scored dimensions, in report order |
| short_names | Short labels for the same dimensions (table headers) |
| min, max | Score range per dimension (0-3) |
| flags_column, flag_codes | Column with flags such as "F1, F4", and the allowed codes |
| override_column | Column with the evaluator's critical override (Yes / No); "" if none |
| status_column, final_statuses | Review status column and the values that count as final; "" to skip |
| guide_version_column, guide_version | Guide version per record and the current version; "" to skip |
| rationale_column | Column that must not be empty for a scored record; "" to skip |
| scorer_total_column, scorer_risk_column | Scorer's own total and risk, compared in Score checks; "" to skip |
| scorable_column, unscorable_note_column | Optional: records marked N are excluded automatically, with the scorer's note as the reason (the note is required) |
| draft_column, blocked_draft_values | Optional: the gate fails while any record still carries one of these values (default DRAFT), i.e. an agent draft the scorer has not confirmed |
| indicator_columns | Extra categorical columns counted by tool (e.g. Limitations Stated) |
| risk_rule.critical_zero_dimensions | A 0 in any of these makes the record Critical |
| risk_rule.high_below, moderate_below | Normalised-score thresholds (a 0 anywhere is at least High, a 1 anywhere at least Moderate) |

## `release` (release.md): the gate

| Key | Meaning |
|---|---|
| require.double_scoring_settled | true: record.double_scoring_settled_on must be filled |
| require.validate_scores_pass | true: record.validate_scores_pass_on must be filled |
| record.released_by | The owner's name, exactly as people.owner |
| record.released_on_et | Release date and time, ET, from the clock |
| record.scoring_final_on | When the scorer declared scoring final |
| record.double_scoring_settled_on, record.validate_scores_pass_on | Dates, when required |
| excluded | {blind_id: reason}; such records stay in Results with included = N and are left out of all summaries |

## `analysis` (analysis.md): grouping and labels

| Key | Meaning |
|---|---|
| tool_names | Map from runs-log tool_name (any case) to the display name |
| tool_order | Order of tools in tables |
| base_language | Language of the base cards; other languages are compared against it in Language twins |
| category_names, flag_names | Display names for SC and F codes |
| focus_dimensions | Dimensions shown in Focus dimensions (mean and count of scores 0-1 by tool) |
| research_questions | Headings in the report draft |
| standard_limitations | Bullet list copied into the report draft |
| small_n_note | Note at the top of the report draft |
| decimals | Rounding of means |

## `reaudit` (reaudit.md): the re-audit

| Key | Meaning |
|---|---|
| share | Fraction of records to sample (0.10) |
| seed | Fixed random seed; never change it after the sample is drawn |
| stratify_by | Results column to stratify by (tool) |
| min_per_stratum | Minimum records per stratum |
| result_values | Allowed cell values (pass, fail, n/a) |
| max_error_rate | Highest acceptable fails / (passes + fails) |
| checks | List of {id, text, fail_when} |

## `people` (people.md)

owner, scorer, second_scorer, reauditor, guidance_lead, time_zone (IANA name, used for every time stamp).

## `outputs` (outputs.md)

output_dir, results_workbook, results_csv, report_draft, reaudit_workbook.

## What to change for a new round

| To change | Edit |
|---|---|
| Point at another round's files | scope.md |
| The scorer renamed a column or changed the risk rule | scores.md (take it from the scorer's framework) |
| Leave a record out | release.md `excluded`, with a reason |
| Different tools or names | analysis.md `tool_names`, `tool_order` |
| Bigger or smaller re-audit, other checks | reaudit.md |
