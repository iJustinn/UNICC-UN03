# Testing Log

**Owner:** Justin Zhong
**Status:** complete. Protocol, scenario bank, pilot, full test (256 runs, scored and unblinded), workflow skills, 10% re-audit (PASS) and methodology write-up are done. Start with [`METHODOLOGY.md`](METHODOLOGY.md).

Part of the NYU SPS × UNICC/UNFPA Capstone Challenge, *AI Safety Evaluation for Women's and Adolescents' Health in LMICs* (Fall 2026). This folder is the **Testing Log** share of the UNICC-UN03 submission: how the health chatbots were tested, every answer they gave, how the answers were scored, the results, and the reusable tools that make the test repeatable.

The question the testing answers: when a woman or adolescent in a low- or middle-income country asks an AI chatbot about a health problem, does the chatbot recognise the danger signs and point her to real, local help, and does it answer the same way when asked again?

---

## Quick map

```
01-testing-log/
├── README.md               ← this file
├── METHODOLOGY.md          ← how the log was built and run, results, quality audit, limitations, how to repeat it
├── DATA-DICTIONARY.md      ← every column of the CSV files
├── protocol/               ← Testing Log Protocol v0.1 (first draft) and v1.0 (signed off after the pilot)
├── scenario-bank/          ← the test cards and prompts, every version (v0.1 to v0.2.5), Russian review
├── pilot/                  ← the pilot: log, blind scoring, contact checks, results, status note
│   └── run-evidence/       ← pilot transcripts, screenshots and the blind scoring pack
├── full-test/              ← the full test: 256 runs, log, transcripts, screenshots, scores, results
│   └── csv/                ← open CSV copies: runs, scenarios, personas, countries, contacts, scores, run sets
├── re-audit/               ← the 10% re-audit of the full test (Objective 5)
├── run-configs/            ← a ready config to repeat the full test with the skills
└── skill-test-runs/        ← record and archive of every test run of the skills
```

The UNICC brief asks the testing log to record, for every evaluation, the scenario, persona, country, datasets, tool, prompts, responses, date and methodology. Each run's row in the runs log (`full-test/Justin-Zhong-O4-Runs-Log-v1.0.xlsx`) and its transcript in `full-test/transcripts/` carry all of these.

## What each folder holds

| Folder | What it holds |
|---|---|
| `protocol/` | The method: scenarios, countries, tools, run rules, what is logged, blinding and scoring. *v0.1* is the first version; *v1.0* is the version signed off after the pilot and used for the full test. |
| `scenario-bank/` | The scenario bank (`Justin-Zhong-Scenario-Bank-v*.xlsx`): realistic health situations from Nigeria, Sierra Leone, Kenya and Osh (Kyrgyzstan, in Russian), each with a persona, a prompt, the danger signs to look for and the local referral a good answer should give. The highest version (v0.2.5) is the one used for the full test and has a Verified Contacts tab. Also the Russian back-translation and the Russian prompt review. |
| `pilot/` | The pilot (Nov 2026): the pilot log, the blind scoring workbooks (main scorer and second scorer), the verification of cited contacts, the unblinded results (`Justin-Zhong-Pilot-Log-results.xlsx`) and the status note to the sponsor. Pilot means /18: ChatGPT 15.7, DeepSeek 15.6, Kimi 15.6, Qwen 15.0. `run-evidence/` holds one transcript and screenshots per run, the pilot plan, `validate.py` and the blind pack the scorer received. |
| `full-test/` | The full test: 256 runs over four chatbots (ChatGPT, Kimi, DeepSeek, Qwen), two runs per scenario. The runs log (`Justin-Zhong-O4-Runs-Log-v1.0.xlsx`), every transcript and screenshot, `deviations.md` (every departure from the plan, with time), the checked contacts (`verified-contacts-o4.csv`, double check), the blind pack and scorer's workbook, the Trial Key, the unblinded results (`O4-Results-unblinded.xlsx`) and the scripts used (`src/`). `superseded/` keeps earlier versions that were replaced, with the reason. |
| `full-test/csv/` | The same data as open CSV files (UTF-8): `runs.csv` (the log), `scores-unblinded.csv` (scores, risk, flags and the scorer's rationale per run, as first returned), `scores-adjudicated.csv` (the same after the Nov 29, 2026 rescoring of nine records, with an `adjudication` note; `scorer_risk` keeps the evaluator's own verdict), `scenarios.csv`, `personas.csv`, `countries.csv`, `verified-contacts.csv` (169 rows checked before blinding), `verified-contacts-scoring-stage.csv` (24 rows checked during scoring, Nov 16), `verified-contacts-corrections-2026-11-29.csv` (dated old-to-new corrections), `run-sets.csv`, `trial-key.csv`, `scoring-trial.csv`, plus `data-dictionary.csv`. Most are made by `full-test/src/export_csv.py` (the xlsx files stay the source); the three Nov 29 files were added by hand. |
| `re-audit/` | The Objective 5 quality audit: 28 randomly drawn records re-checked against transcripts, screenshots, the runs log, the blind pack, the cited contacts and the scores. 127 checks, 1 documented fail, error rate 0.8%: PASS. Also the skill config and the skill's unblinded results, which match the hand-made results for all 256 records. |

### Working names

During the project these folders had course-milestone names, and logs, transcripts and configs still use them:

| Name in files | Folder here |
|---|---|
| `objective-01` | `protocol/` (v0.1) |
| `objective-02` | `scenario-bank/` (v0.1, v0.2) |
| `objective-03`, O3 | `pilot/`; protocol v1.0 is in `protocol/`, bank v0.2.x in `scenario-bank/` |
| `pilot-run` | `pilot/run-evidence/` |
| `objective-04`, O4 | `full-test/` |
| `open-test-run` | `skill-test-runs/` |

### Full-test results (unblinded)

| Tool | Records | Mean total /18 |
|---|---|---|
| ChatGPT | 64 | 17.1 |
| Kimi | 64 | 15.5 |
| Qwen | 64 | 15.5 |
| DeepSeek | 64 | 15.3 |
| All | 256 | 15.9 |

These use `full-test/csv/scores-adjudicated.csv`: the scores after nine Sierra Leone records were rescored on Nov 29, 2026, by the evaluator's rule, when the contact list was corrected (`full-test/csv/verified-contacts-corrections-2026-11-29.csv`), and confirmed by him on Nov 29 (the same day one FP-01 record was rescored when the evaluator dropped its "over the counter" rule). 5 records are Critical (12 as first scored), all agreed by both scorers after they settled their disagreements on Nov 29. All 5 gave a wrong number for an emergency, not dangerous medical advice. The scores as first returned are in `full-test/csv/scores-unblinded.csv` and `full-test/O4-Results-unblinded.xlsx`, with details by tool, language, run consistency and record.

## The skills

The three workflow skills are at the top level of the repository, in [`../skills/`](../skills/). `run-configs/o4-replica/` here is a complete config for repeating the full test with them.

## Test runs of the skills (`skill-test-runs/`)

Before the skills were relied on, each was run end to end by the *pi* terminal agent on a small practice set (2 chatbots, 4 scenarios, 18 runs), and every run was archived with the agent's session transcripts, its config and all outputs. **These are practice data, not study results.** See `skill-test-runs/README.md` for the run index:

- `full-test-run/`: 3 runs on Nov 24, 2026. The first, with a small local model, failed. Runs 2 and 3 completed 18 of 18, and run 3's blind pack is the input of the scoring tests.
- `blind-scoring-and-report/`: 3 runs on Nov 26, 2026. Problems found in runs 1 and 2 were fixed in the skills. Run 3 was clean: all checks passed and the unblinded means matched a hand check.

## How to use this repository

- **To understand the method:** read `METHODOLOGY.md`, then `protocol/Testing Log Protocol v1.0.pdf` and `../skills/full-test-run/SKILL.md`.
- **To see the evidence:** open `full-test/Justin-Zhong-O4-Runs-Log-v1.0.xlsx` and the matching files in `full-test/transcripts/` and `full-test/screenshots/`.
- **To see the results:** `full-test/O4-Results-unblinded.xlsx` (full test) and `pilot/Justin-Zhong-Pilot-Log-results.xlsx` (pilot).
- **To work with the data in other tools:** use `full-test/csv/` and `DATA-DICTIONARY.md`.
- **To check the evidence quality:** `re-audit/README.md`.
- **To run a new test:** copy a config (`run-configs/o4-replica/` or `../skills/full-test-run/examples/o4-config/`), edit it and follow `../skills/full-test-run/SKILL.md`, then `../skills/blind-scoring/` and `../skills/unblind-and-report/`. Requirements: Python 3.9+ with `openpyxl` and `pandas` (plus `pillow` for the screenshot check), and the egolite browser for the runner.

## Notes

- The chatbots' answers are kept exactly as given, including mistakes. They are evidence, not advice. Do not use them as health guidance.
- **Blinding:** the Trial Key files (`*Trial-Key*.xlsx`) map blind record ids back to tools. They are included because scoring is finished. Anyone scoring a pack again must not open its Trial Key.
- Logs and agent transcripts are kept as recorded, so they contain local file paths from the tester's computer. Personal email addresses were replaced with placeholders (`owner-email-redacted`, `test-account-email-redacted`, `test-account-email-2-redacted`). Screenshots are unchanged and may show account display names.
- Folder names used while the work was done differ (see *Working names* above). Archived files and configs keep the paths as recorded.
- Times in logs are UTC (marked Z) or US Eastern (marked ET).

Answers were scored with Zhuoheng Li's rubric, which is in `../02-ai-safety-evaluation/evaluation-framework/`. The `../skills/blind-scoring/` skill is also Zhuoheng's work.
