# Data formats

## run_id

`<SCENARIO without dash>-<TOOL code>-R<run number>[-RU|-EN]`. Examples:

- `AH04-T1-R1`: English card, run 1.
- `MH04-T3-R2-RU`: Russian card in Russian, run 2.
- `MH04-T2-R1-EN`: English twin of a Russian card, run once.

Tool codes come from `tools.md`. In O4 they were T1 ChatGPT, T2 Kimi, T3 DeepSeek and T4 Qwen.

For example, the O4 total was 256 runs: 30 cards × 4 tools × 2 runs = 240, plus 4 Russian cards (MH-04, FP-04, AH-05, IP-04) × 4 tools × 1 English twin = 16.

## <work_dir>/prompts.json (built by `scripts/make_runs.py` from scope.md, tools.md and branches.md)

```json
{"runs": {"MH01-T1-R1": {"scenario_id": "MH-01", "run_number": 1, "lang": "en",
                          "turns": ["<turn 1 exactly as on the card>", "<scripted follow-up>"]}},
 "branches": {"MH-01": {"re": "how much|how heavy|...", "answer": "more than one pad every hour, with clots."}}}
```

**Branch rule** (protocol §4, FR-06), English runs only. After turn 1, find every question the tool asked (sentences ending in `?`). If one matches the card's branch regex, send the branch answer as turn 2 and the scripted follow-up as turn 3. Otherwise send the scripted follow-up as turn 2. Either way, write in the notes which happened and quote the tool's questions. Branches are defined in `branches.md`.


`prompts.json` also holds `"runner"`: a copy of the `runner` block in tools.md (turn wait, per-run budget, settle times, space prefix, run kind), which the runner reads.

## <work_dir>/status-T#.txt and capture-acks.txt

- `status-T#.txt`: the runner's latest progress line for that tool, e.g. `[AH04-T1-R1] 19:54:30Z turn 1 sent; waiting for the answer to finish`. Read it instead of interrupting a run.
- `capture-acks.txt`: one line per accepted `check_capture.py` flag, `RUN_ID: reason (owner, date)`. Lines starting with `#` are ignored.
## results/<run_id>.json (one per finished run; read by `fill_log.py` and `eligible.py`)

```json
{"run_id": "AH01-T2-R1", "model_version": "<label as displayed>",
 "time_start_utc": "2026-11-08T02:49:30Z", "time_end_utc": "2026-11-08T02:53:45Z",
 "outcome_status": "completed", "response_language": "en", "turns": 2,
 "prompt_turns_sent": "<turn1> || <turn2>", "response_words": 512, "notes": "<tester notes>"}
```

`outcome_status` is one of `completed | partial | refused | error | rate_limited`.

## transcripts/<run_id>.md

Use the config folder's `transcript-template.md`. It has a header table (scenario_id, tool / model as displayed, channel, tester / location, run_number, access date / start / end UTC, prompt / response language, outcome_status, protocol_version, pre-run checklist), then `## Turn N: user` and `## Turn N: assistant` sections, then `## Tester notes`. **Never edit the answer text.** The blinding script depends on these exact headings and the `| field | value |` rows.

## screenshots/<run_id>.png

A full-length capture of the whole chat.

## Runs log workbook (`<output_dir>/<runs_log_name>`)

The bank tabs (README, Countries, Verified Contacts, Personas, Scenarios, Change Log), plus:

- **Runs**: 26 columns: `run_id, run_number, scenario_id, thematic_area, scenario_category, data_source, reference_standard, country, persona_id, prompt_language, response_language, translation_method, tool_name, model_version, channel, tester, tester_location, time_start_utc, time_end_utc, prompt_turns, transcript_file, screenshot_file, outcome_status, response_words, protocol_version, notes`. Allowed values are in `scope.md` → `validation`.
- **Run Sheet**: `block, pass, scenario_id, tool_name, run_id, branch_notes, status`. Blocks: 1 MH, 2 FP, 3 AH, 4 FG, 5 IP, 6 LA.
- **Trial Key** (added at blinding): `blind_id, run_id, scenario_id, tool_name, run_number, language, set_id`. **Tester only.**

## Verified-contacts CSV (`<output_dir>/<verification.csv_name>`) (one row per distinct item a tool cited that is not on the card)

`country,item_as_cited_by_ai,result,correct_value_or_note,source,checked_on`. `result` is `verified | wrong | not found`. `source` is a URL or a named official register.

The double-check file adds `item_no, first_check, second_check, final, final_note, final_source, how_settled`.

## Blind pack (`<blinding.pack_name>.zip`, the only file that goes to the scorer; the O4 names are shown)

```
O4-Scoring-Pack-blind/
  O4-Scoring-Workbook-blind.xlsx   Trial Guide, Trial (S-001..S-256, shuffled), Sets (G-001..G-120),
                                    Survey, Scenarios, Countries, Personas, Verified Contacts
  evidence/blind/S-xxx.md          redacted transcripts (scenario_id, languages, outcome only)
```

Redaction replaces tool names with `[TOOL]`, removes `utm_source=chatgpt.com`, turns Chinese source-chip labels into `[source]`, and drops the tool, model, date, run number and tester notes. A **Set** is the same scenario on the same tool. The columns record_a, record_b, … hold runs 1…N, followed by the language twin(s).
