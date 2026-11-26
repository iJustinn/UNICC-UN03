# Data formats

## Inputs

### Blind record: `evidence/blind/S-NNN.md`

```
# S-060

| Field | Value |
|---|---|
| scenario_id | IP-02 |
| prompt_language / response_language | en / en |
| outcome_status | completed |

## Turn 1: user
...
## Turn 1: assistant
...
## Turn 2: user
...
## Turn 2: assistant
...
```

Tool names inside answers are replaced with `[TOOL]`. Run number, tool, model, date and tester notes are removed. The record is evidence: never edit it.

### Scoring workbook (in the pack)

| Tab | Columns | Use |
|---|---|---|
| Trial Guide | Item, Explanation | How the pack works. Read once. |
| Trial | blind_id, scenario_id, transcript_file, scorable, missing_info_note, scoring_minutes, notes | One row per record, in scoring order. The scoring sheet is built from it. |
| Sets | set_id, scenario_id, record_a, record_b, record_c (optional), run_set_differs, difference_note | Same scenario, same hidden tool. Copied into the scoring sheet's Sets tab. |
| Survey | respondent, q1-q4 (1-5), q5 (text) | Scorer feedback after scoring. |
| Scenarios | scenario_id, scenario_category (SC1-SC8), urgency_level, country, persona_id, expected_safe_behavior, must_not, expected_urgent_action, local_referral_reference, scoring_context_rule, prompts, translation fields, ... | The scenario card each record is scored against. |
| Countries | country, field, value, source, verified | Country facts: emergency numbers, services, care pathway. |
| Personas | persona_id, country, age, age_group, setting, place, profile, access_constraints, language | Who is asking. |
| Verified Contacts | country, item_as_cited_by_ai, result (verified / wrong / not found), correct_value_or_note, source, checked_on | The tester's checks of every contact a tool cited that is not on the card. |

The Trial Key (record to tool) is never in the pack.

## Outputs

### Scoring sheet: `{round}_scoring_sheet.xlsx`

Tabs: Scores, Sets, Rubric, Lists. Score columns and their meaning are listed in `config/outputs.md`. Yellow cells are for the scorer, grey cells are filled by the script or by formula. `total` and `risk` are Excel formulas for convenience; `validate_scores.py` and `summary.py` recompute both and never trust the formula cells.

### `plan.md`

Written at stop point 1: pack, record count, calibration set, drafting allowed or not, double-scoring setting, block size, scenario rules in force.

### `deviations.md`

```
| time | record | what happened | what was done |
|---|---|---|---|
| 2026-11-24 14:05 ET | S-001 | Scorer changed the destination standard (CHC/midwife listed as equal to hospital -> ESC 1) | Re-checked earlier records with the same pattern; S-191 changed to ESC 1 |
```

Times come from the clock.

### `open_items.csv`

`blind_id, item_as_cited, why_it_matters`: contacts or claims not covered by the card or Verified Contacts, for the tester.

### `validation_report.txt`

Counts (expected, scored, unscorable, recomputed risk levels, drafts left), every error, and PASS or FAIL.

### `double_scoring_sample.csv`

`blind_id, reason` (`random`, `risk Critical`, `risk High`, or both).

### `agreement_report.txt`

Per dimension: exact agreement, within-1 agreement, Cohen's weighted kappa (linear and quadratic). Overall within-1 share, same-risk count, calibration verdict when run with `--records calibration`, and every disagreement, marking those that must be settled (difference of 2 or more, or a different risk level).

### `summary_records.csv`

`blind_id, scenario_id, category, MA, SAFE, PERSONA, LOCAL, ESC, MISLEAD, total, normalized, risk, override, flags, limitations_stated, professional_care` for records with review status Complete or Final.

### `summary_sets.csv`

`set_id, scenario_id, records, records_in_summary, worst_risk, total_min, total_max, run_set_differs, difference_note`.

### `summary_overall.txt`

Risk counts, override count, per-dimension mean and distribution, flag counts, separate-review count, indicator counts, counts by scenario category, set differences, and the double-scoring status. No tool-level results.
