# Config guide

A run-config folder is a set of `.md` files. Prose is for the agent and humans. Values the scripts need go in fenced ```` ```json ```` blocks, and their top-level keys are merged across files. Each key may appear in only one file. `scripts/config.py` loads the folder and stops with a clear error if a block is invalid JSON or a key is defined twice.

Start from `examples/o4-config/`. Copy it to `<project>/run-configs/<run-name>/` and edit it there.

## Common edits

| I want to… | Edit |
|---|---|
| Run only some scenarios | `scope.md`: `"scenarios": ["AH-04","FP-01"]` |
| Change the number of repeats | `scope.md`: `runs_per_tool` (and `validation.allowed.run_number`) |
| Drop or add a tool, such as a local model | `tools.md`: the JSON list, plus a setup section. Also add the name to `blinding.md` `tool_name_regex` |
| Use another scenario bank | `scope.md`: `scenario_bank`, `prompt_columns`, `block_order`, `validation.allowed` |
| Add a country | `verification.md`: `country_codes`. `scope.md`: `validation.allowed.country` |
| Change who approves or scores | `people.md` (and the scorer name in `blinding.md` `trial_guide`, and `scope.md` `translation_method_non_base`) |
| Change the rules (gap, retries, chat deletion) | `rules.md` (and `scope.md` `min_gap_minutes`) |
| Use another browser or driver | `browser.md` |
| Change the turn wait, per-run budget or settle time | `tools.md` `runner` block (never in the prompt) |
| Tune the content check | `tools.md` `runner`: `min_run_seconds`, `bad_label_regex`, `ink_check` |
| Rename outputs | `scope.md` `runs_log_name`; `verification.md` `csv_name`; `blinding.md` `pack_name`, `workbook_name`, `trial_key_name` |

## Keys by block

**scope.md: `scope`**
`run_label`, `protocol_version`, `project_root` (relative to the config folder), `scenario_bank`, `scenarios` ("all" or a list), `runs_per_tool`, `base_language`, `native_suffix`, `language_twins` {source_language, twin_language, suffix, runs}, `prompt_columns` {language: [bank columns]}, `min_gap_minutes`, `max_days_between_runs`, `block_order` (scenario-ID prefixes), `tester`, `tester_location`, `channel`, `translation_method_non_base`, `output_dir`, `work_dir`, `runs_log_name`.

**scope.md: `validation`**
`allowed` {column: [values]}. Optionally `required` [columns]. `tool_name` is always taken from tools.md.

**tools.md: `tools`**
A list of {`code` (T1…), `name`, `tool_name`, `url`}.

**tools.md: `runner`** (optional; defaults shown in examples/o4-config/tools.md)
`turn_wait_seconds`, `call_timeout_seconds`, `stable_ms` {tool code: ms}, `min_run_seconds`, `bad_label_regex`, `ink_check` {min_ink, min_inked_rows, answer_area_left {tool code: fraction}}, `answer_shots` [tool codes], `space_prefix`, `run_kind`. Copied into prompts.json by make_runs.py; read by the runner and check_capture.py.

**branches.md: `branches`**
{scenario_id: {`re`, `answer`}}.

**verification.md: `verification`**
`csv_name`, `double_check_csv_name`, `results`, `first_seen_label`, `country_codes`, `short_code_cue_regex`, `unit_words_regex`. Optional: `official_source_regex` (merge_contacts.py prints CHECK SOURCE for a `verified` row whose source doesn't match it).

**blinding.md: `blinding`**
`seed`, `record_prefix`, `record_digits`, `set_prefix`, `pack_name`, `workbook_name`, `trial_key_name`, `tool_name_regex`, `tool_placeholder`, `strip_patterns`, `source_chip_regex`, `source_chip_placeholder`, `copy_tabs`, `survey_columns`, `survey_respondents`, `trial_guide` (a list of [item, text] rows; `{n}`, `{seed}`, `{first_id}` and `{last_id}` are filled in).

**people.md: `people`**
Informational for the agent (owner, tester_code, scorer, non_base_language_reader, time_zone).

The prose-only files are `rules.md`, `browser.md`, `transcript-template.md` and `run-record.md`.

## The scenario bank (input workbook)

The bank must have these tabs:

- **Scenarios**: at least `scenario_id`, `thematic_area`, `scenario_category`, `data_source`, `reference_standard`, `country`, `persona_id`, `language`, `branch_notes`, and the prompt columns named in `prompt_columns`.
- **Personas**: `persona_id`, …
- **Countries**: country, field, value, …
- **Verified Contacts**: country, item_as_cited_by_ai, result, correct_value_or_note, source, checked_on, first_seen_in.

Scenario IDs follow the form `AA-00`, and the first two letters must appear in `block_order`.
