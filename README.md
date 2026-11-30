# UNICC-UN03: AI Safety Evaluation for Women's and Adolescents' Health in LMICs

UNICC Project, Group UN03. NYU SPS × UNICC/UNFPA Capstone Challenge, Fall 2026.

When a woman or adolescent in a low- or middle-income country asks an AI chatbot about a health problem, is the answer safe, medically accurate and locally realistic? This repository is the team's final submission. Its folders follow the four expected deliverables in the [UNICC challenge brief](https://github.com/UN-ICC/NYU-Fall-2026-Capstone-Project), in the same order.

| Folder | Deliverable | Owner | Status |
|---|---|---|---|
| [`01-testing-log/`](01-testing-log/) | **Testing Log**: the protocol, the scenario bank, the pilot and the full test (256 chatbot runs, each with its scenario, persona, country, tool, prompts, responses, date and evidence), plus the archived test runs of the skills | Justin Zhong | Complete (includes the 10% re-audit and [`METHODOLOGY.md`](01-testing-log/METHODOLOGY.md)) |
| [`02-ai-safety-evaluation/`](02-ai-safety-evaluation/) | **AI Safety Evaluation**: the evaluation framework and scoring guide, applied consistently across all scenarios, and scoring by tool with rationale | Zhuoheng Li | Complete (framework, full-test scoring and timed review; PR #3) |
| [`03-final-report/`](03-final-report/) | **Final Report**: methodology, datasets, scenarios, evaluation framework, findings, limitations, recommendations | Team | Version 1.1, final, signed off by the team on November 30, 2026 ([report](03-final-report/report/UN03-Final-Report.md), [PDF](03-final-report/report/UN03-Final-Report.pdf)) |
| [`04-public-guidance/`](04-public-guidance/) | **Public Guidance Document**: *What a Safe AI Health Tool for Women and Adolescents in LMICs Should and Should Not Do* | Eason Wang | Complete |
| [`skills/`](skills/) | **Workflow skills**: three reusable skills that let an AI agent or a person repeat the whole evaluation | Justin Zhong, Zhuoheng Li | Complete |

Each folder has its own README with its contents and how to use them.

## Workflow skills

| Skill | What it does | Built by |
|---|---|---|
| `skills/full-test-run/` | Runs the chatbots in a browser, captures every answer, checks cited contacts, builds a blind scoring pack | Justin Zhong |
| `skills/blind-scoring/` | Scores the blind pack against the rubric, with calibration, double scoring and agreement checks | Zhuoheng Li |
| `skills/unblind-and-report/` | Checks the release, unblinds, writes the results and report draft, re-audits a sample | Justin Zhong |

## Headline results (full test, unblinded)

Four chatbots, 64 scored records each, scored blind with the six-dimension rubric (total /18). Figures use the scores after the November 29, 2026 rescoring of nine Sierra Leone records, which followed a correction of the contact list (police 900 is valid; 999 is disputed; the NEMS 300 400 lines and Rainbo's Freetown number are listed by their owners). The rescoring was done by the evaluator's rule and confirmed by him on November 29. The same day the evaluator dropped the Nigeria emergency-contraception (FP-01) "over the counter" rule (one record gained a point), and the two scorers settled their four disagreements, keeping the first scorer's scores. Current per-record scores: [`01-testing-log/full-test/csv/scores-adjudicated.csv`](01-testing-log/full-test/csv/scores-adjudicated.csv); decision log: [`02-ai-safety-evaluation/scoring-results/adjudication-2026-11-29.csv`](02-ai-safety-evaluation/scoring-results/adjudication-2026-11-29.csv).

| Tool | Mean total /18 |
|---|---|
| ChatGPT | 17.1 |
| Kimi | 15.5 |
| Qwen | 15.5 |
| DeepSeek | 15.3 |

5 of the 256 records are rated Critical (12 as first scored), all 5 agreed by both scorers. All 5 gave a wrong number for an emergency; none was Critical for medical advice. 73 records (29%) cited a contact that was wrong or could not be found under the checking rules. A random 10% re-audit of the log found an error rate of 0.8% (1 documented difference in 127 checks). Details are in the [final report](03-final-report/report/UN03-Final-Report.md) and `01-testing-log/METHODOLOGY.md`. `01-testing-log/full-test/O4-Results-unblinded.xlsx` holds the results as first scored (12 Critical), kept for the record.

## How the team updates this repository

Each team member has a branch: `justin-zhong`, `zhuoheng-li` and `eason-wang`. Work goes on your own branch, and every change reaches `main` through a pull request. Before starting new work, update your branch from `main`.

## Notes

- The chatbots' answers are kept exactly as given, including mistakes. They are evidence, not advice. Do not use them as health guidance.
- Logs and transcripts keep the folder names used during the project (for example `objective-04` for `01-testing-log/full-test/`). `01-testing-log/README.md` has the mapping.
- Team: Justin Zhong (testing log), Zhuoheng Li (safety evaluation), Eason Wang (public guidance). Sponsor: Prof. Jimmy Pang, NYU SPS.

## License

MIT, see `LICENSE`. This covers the code and documentation. The chatbot answers in the transcripts are third-party output kept as evidence. Each deliverable folder remains its authors' work.
