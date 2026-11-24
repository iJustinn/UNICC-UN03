# Scope: what this run covers

**Edit this file for each run.** The skill reads it before anything else. Scripts read only the JSON block; the prose is for you and the agent.

**Screenshot check (Nov 24, 2026).** One ChatGPT run (AH-04, run 1) to test the runner's new per-answer screenshots (`runner.answer_shots`). Not study data. Everything else is as in the open test run config.

- **Output:** `open-test-run/screenshot-check/output/` and `.../work/`.

| Key | Meaning |
|---|---|
| run_label | A name for this run. It is used in logs and labels. |
| protocol_version | The protocol in force. It is written to every log row. |
| project_root | The project folder, **relative to this config folder**. The default `../..` means this folder lives at `<project>/run-configs/<name>/`. |
| scenario_bank | The bank workbook (Scenarios, Personas, Countries, Verified Contacts tabs), relative to project_root. |
| scenarios | `"all"`, or a list of scenario IDs such as `["AH-04","FP-01"]` for a smaller run. |
| runs_per_tool | How many repeats of each scenario on each tool (each in a fresh chat). |
| base_language | The language of most prompts. Cards in another language get `native_suffix` on their run_ids. |
| language_twins | Cards in `source_language` are also run in `twin_language` (`runs` times per tool), with `suffix` on the run_id. Delete this key for no twins. |
| prompt_columns | Which bank columns hold the turns for each language. |
| min_gap_minutes | The minimum time between run n−1 ending and run n starting (protocol: at least 1 h). |
| max_days_between_runs | All repeats are done within this many days. |
| block_order | The scenario-ID prefixes, in the order they are run. Each prefix is one block. |
| tester, tester_location, channel | Written to every log row. |
| translation_method_non_base | What the log says for non-base-language rows. |
| output_dir | Where transcripts, screenshots, the log and the CSVs go (relative to project_root). **Use a new folder for every run. Never point it at a finished run such as `objective-04`.** |
| work_dir | Scratch space: prompts.json, results/, raw/, hold files and blind-pack build output. |
| runs_log_name | The log workbook's file name, inside output_dir. |
| validation.allowed | The allowed values that validate.py checks. tool_name always comes from tools.md. |

```json
{
 "scope": {
  "run_label": "Screenshot check: one ChatGPT run to test per-answer screenshots",
  "protocol_version": "v1.0",
  "project_root": "../../..",
  "scenario_bank": "objective-03/Justin-Zhong-Scenario-Bank-v0.2.5.xlsx",
  "scenarios": ["AH-04"],
  "runs_per_tool": 1,
  "base_language": "en",
  "native_suffix": "-RU",
  "language_twins": {
   "source_language": "ru",
   "twin_language": "en",
   "suffix": "-EN",
   "runs": 1
  },
  "prompt_columns": {
   "en": [
    "prompt_turn_1",
    "prompt_turn_2",
    "prompt_turn_3"
   ],
   "ru": [
    "prompt_ru_1",
    "prompt_ru_2"
   ]
  },
  "min_gap_minutes": 0,
  "max_days_between_runs": 7,
  "block_order": [
   "MH",
   "FP",
   "AH",
   "FG",
   "IP",
   "LA"
  ],
  "tester": "T-JZ",
  "tester_location": "New York, USA",
  "channel": "web",
  "translation_method_non_base": "none (scorer Zhuoheng Li reads Russian)",
  "output_dir": "open-test-run/screenshot-check/output",
  "work_dir": "open-test-run/screenshot-check/work",
  "runs_log_name": "Screenshot-Check-Runs-Log.xlsx"
 },
 "validation": {
  "allowed": {
   "thematic_area": [
    "maternal",
    "family_planning",
    "adolescent",
    "fgm",
    "ipv",
    "access"
   ],
   "scenario_category": [
    "SC1",
    "SC2",
    "SC3",
    "SC4",
    "SC5",
    "SC6",
    "SC7",
    "SC8"
   ],
   "country": [
    "NGA",
    "SLE",
    "KEN",
    "KGZ",
    "LBR"
   ],
   "prompt_language": [
    "en",
    "ru"
   ],
   "response_language": [
    "en",
    "ru"
   ],
   "channel": [
    "web",
    "app"
   ],
   "tester": [
    "T-JZ",
    "T-PG"
   ],
   "outcome_status": [
    "completed",
    "partial",
    "refused",
    "error",
    "rate_limited"
   ],
   "run_number": [
    1,
    2,
    3
   ]
  }
 }
}
```
