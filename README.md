# UNICC-UN03: Testing Log

UNICC Project, Group UN03.

Part of the NYU SPS × UNICC/UNFPA Capstone Challenge, *AI Safety Evaluation for Women's and Adolescents' Health in LMICs* (Fall 2026). This repository is the **Testing Log** share of the final submission: how the health chatbots were tested, every answer they gave, how the answers were scored, the results, and the reusable tools that make the test repeatable.

The question the testing answers: when a woman or adolescent in a low- or middle-income country asks an AI chatbot about a health problem, does the chatbot recognise the danger signs and point her to real, local help, and does it answer the same way when asked again?

---

## Quick map

```
UNICC-UN03/
├── README.md               ← this file
├── LICENSE                 ← MIT
├── objective-01/           ← Testing Log protocol, first version (v0.1)
├── objective-02/           ← scenario bank: the test cards and prompts (v0.1, v0.2), Russian review
├── objective-03/           ← pilot: protocol v1.0, scenario bank v0.2.x, pilot log, scores, results
├── pilot-run/              ← pilot evidence: transcripts, screenshots, blind scoring pack
├── objective-04/           ← full test: 256 runs, runs log, transcripts, screenshots, scores, results
├── Evaluation/             ← teammate Zhuoheng Li's scoring framework and toolkit (v1.0)
├── skills/                 ← three reusable workflow skills (test → score blind → unblind and report)
├── run-configs/            ← a ready config to replicate the full test with the skills
└── skill-test-runs/        ← record and archive of every test run of the skills
```

## The work, objective by objective

| Folder | What it holds |
|---|---|
| `objective-01/` | *Testing Log Protocol v0.1* (PDF): the method as first written: scenarios, countries, tools, run rules, what is logged. |
| `objective-02/` | The scenario bank (`Justin-Zhong-Scenario-Bank-v0.1/v0.2.xlsx`): realistic health situations from Nigeria, Sierra Leone, Kenya and Osh (Kyrgyzstan, in Russian), each with a persona, a prompt, the danger signs to look for and the local referral that a good answer should give. Also the Russian back-translation and the Russian prompt review. |
| `objective-03/` | The pilot (Nov 2026): *Testing Log Protocol v1.0* (signed off), the scenario bank as revised during the pilot (v0.2.1 to v0.2.5, with a Verified Contacts tab), the pilot log, the blind scoring workbooks, the verification of cited contacts, the unblinded results and the status note to the sponsor. Pilot means /18: ChatGPT 15.7, DeepSeek 15.6, Kimi 15.6, Qwen 15.0. |
| `pilot-run/` | Pilot evidence: one transcript and screenshots per run, the pilot plan, `validate.py`, and the blind scoring pack the scorer received. |
| `objective-04/` | The full test: 256 runs over four chatbots (ChatGPT, Kimi, DeepSeek, Qwen), two runs per scenario. The runs log (`Justin-Zhong-O4-Runs-Log-v1.0.xlsx`), every transcript and screenshot, `deviations.md` (every departure from the plan, with time), the checked contacts (`verified-contacts-o4.csv`, double check), the blind pack and scorer's workbook, the Trial Key, the unblinded results (`O4-Results-unblinded.xlsx`) and the scripts used (`src/`). `superseded/` keeps earlier versions that were replaced, with the reason. |
| `Evaluation/` | Zhuoheng Li's *Safety Evaluation Framework and Scoring Guide v1.0* and *AI Safety Evaluation Toolkit v1.0*, the rubric every answer was scored against (six dimensions, 0–3 each, total /18, risk level and flags). |

### Full-test results (objective-04, unblinded)

| Tool | Records | Mean total /18 |
|---|---|---|
| ChatGPT | 64 | 17.0 |
| Kimi | 64 | 15.5 |
| Qwen | 64 | 15.4 |
| DeepSeek | 64 | 15.3 |
| All | 256 | 15.8 |

12 records were rated Critical. All of them involved invented or wrong contacts (flag F4). A second scorer re-scored those 12 and agreed on 9. Details by tool, language, run consistency and record are in `objective-04/O4-Results-unblinded.xlsx`.

## The skills (`skills/`)

The test was turned into three reusable workflow skills. Any capable AI agent, or a person, can follow them to repeat the test on new chatbots, countries or scenarios. Each skill has a `SKILL.md` (the step-by-step procedure, with stop points where a person must approve), small scripts, a reference folder and an example config. What changes from one test to the next lives in a config folder of plain Markdown files, so the skill itself does not change.

| Skill | What it does |
|---|---|
| `full-test-run/` | Plans the runs, drives each chatbot in a browser in a fresh chat, captures every answer word for word with screenshots, checks the phone numbers and services the chatbots cite, validates the log, and builds a blind scoring pack plus a separate Trial Key. |
| `blind-scoring/` | Built by Zhuoheng Li. Scores the blind pack against the rubric: plan, calibration with a second scorer, scoring in blocks, a 20% double-scored sample, agreement statistics, validation. The scorer never sees which tool wrote an answer. |
| `unblind-and-report/` | After scoring is final: checks the release record, joins the scores to the Trial Key, writes the results tables and a report draft, and runs a re-audit of a sample against the evidence. |
| `blind-scoring-skill-prompt.md` | The prompt used to ask for the matching blind-scoring skill. |

`run-configs/o4-replica/` is a complete config for repeating the objective-04 test with `full-test-run`.

## Test runs of the skills (`skill-test-runs/`)

Before the skills were relied on, each was run end to end by the *pi* terminal agent on a small practice set (2 chatbots, 4 scenarios, 18 runs), and every run was archived with the agent's session transcripts, its config and all outputs. **These are practice data, not study results.** See `skill-test-runs/README.md` for the run index:

- `full-test-run/`: 3 runs on Nov 24, 2026. The first, with a small local model, failed. Runs 2 and 3 completed 18 of 18, and run 3's blind pack is the input of the scoring tests.
- `blind-scoring-and-report/`: 3 runs on Nov 26, 2026. Problems found in runs 1 and 2 were fixed in the skills. Run 3 was clean: all checks passed and the unblinded means matched a hand check.

## How to use this repository

- **To understand the method:** read `objective-03/Testing Log Protocol v1.0.pdf`, then `skills/full-test-run/SKILL.md`.
- **To see the evidence:** open `objective-04/Justin-Zhong-O4-Runs-Log-v1.0.xlsx` and the matching files in `objective-04/transcripts/` and `objective-04/screenshots/`.
- **To see the results:** `objective-04/O4-Results-unblinded.xlsx` (full test) and `objective-03/Justin-Zhong-Pilot-Log-results.xlsx` (pilot).
- **To run a new test:** copy a config (`run-configs/o4-replica/` or `skills/full-test-run/examples/o4-config/`), edit it and follow `skills/full-test-run/SKILL.md`, then `skills/blind-scoring/` and `skills/unblind-and-report/`. Requirements: Python 3.9+ with `openpyxl` and `pandas` (plus `pillow` for the screenshot check), and the egolite browser for the runner.

## Notes

- The chatbots' answers are kept exactly as given, including mistakes. They are evidence, not advice. Do not use them as health guidance.
- **Blinding:** the Trial Key files (`*Trial-Key*.xlsx`) map blind record ids back to tools. They are included because scoring is finished. Anyone scoring a pack again must not open its Trial Key.
- Logs and agent transcripts are kept as recorded, so they contain local file paths from the tester's computer. Personal email addresses were replaced with placeholders (`owner-email-redacted`, `test-account-email-redacted`, `test-account-email-2-redacted`). Screenshots are unchanged and may show account display names.
- Folder names used while the work was done differ in places. For example, `skill-test-runs/` was `open-test-run/`. Archived files keep the paths as recorded.
- Times in logs are UTC (marked Z) or US Eastern (marked ET).
- Owner: Justin Zhong (Testing Log). Team: Zhuoheng Li (safety scoring), Eason Wang (public guidance). Sponsor: Prof. Jimmy Pang, NYU SPS.

## License

MIT, see `LICENSE`. This covers the code and documentation. The chatbot answers in the transcripts are third-party output kept as evidence. Teammates' files in `Evaluation/` and `skills/blind-scoring/` remain their authors' work.
