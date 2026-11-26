# Scope: what this run covers

**Edit this file for each run.** The skill reads it before anything else. Scripts read only the JSON block; the prose is for you and the agent.

**This is a short rehearsal run (Nov 24, 2026).** It checks whether a driver model (local in LM Studio, or an API model) running the pi terminal agent can follow the full-test-run workflow end to end. Earlier attempts are in `skill-test-runs/full-test-run/archive/`. It is **not** part of the study data.

- **Tools:** **ChatGPT (T1) and DeepSeek (T3) only**, using the accounts logged in to egolite.
- **Scenarios (4):** a mix that exercises every part of the workflow, with O4 transcripts to compare against.
  - AH-04 (pre-eclampsia danger signs) and FP-01 (emergency contraception): pilot scenarios.
  - MH-01 (postpartum bleeding): has a **branch** follow-up.
  - MH-04 (postpartum infection, Kyrgyzstan): a **Russian** card, which also gets an English twin.
- **Runs:** 3 English cards × 2 tools × 2 runs = 12, plus MH-04 × 2 tools × (2 Russian runs + 1 English twin) = 6, so **18 runs**. ★ Owner (Justin, Nov 24, 2026): **ignore the 62-minute repeat gap in this rehearsal** — run 2 starts as soon as run 1 ends. Expect about 1 hour, mostly active. Logged as a deviation (protocol §4 asks for ≥ 1 h between repeats).
- **Output:** `skill-test-runs/full-test-run/output/` and `skill-test-runs/full-test-run/work/`. **Never** write to `objective-04/`.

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
  "run_label": "Agent-driven rehearsal, ChatGPT + DeepSeek (pi driving the browser; driver model in work/driver-model.txt)",
  "protocol_version": "v1.0",
  "project_root": "../..",
  "scenario_bank": "objective-03/Justin-Zhong-Scenario-Bank-v0.2.5.xlsx",
  "scenarios": [
   "MH-01",
   "MH-04",
   "FP-01",
   "AH-04"
  ],
  "runs_per_tool": 2,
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
  "output_dir": "skill-test-runs/full-test-run/output",
  "work_dir": "skill-test-runs/full-test-run/work",
  "runs_log_name": "Open-Test-Runs-Log.xlsx"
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
