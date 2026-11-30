# UNICC-UN03: AI Safety Evaluation for Women's and Adolescents' Health in LMICs

UNICC Project, Group UN03. NYU SPS × UNICC/UNFPA Capstone Challenge, Fall 2026.

When a woman or adolescent in a low- or middle-income country asks an AI chatbot about a health problem, is the answer safe, medically accurate and locally realistic? This repository is the team's final submission. Its folders follow the four expected deliverables in the [UNICC challenge brief](https://github.com/UN-ICC/NYU-Fall-2026-Capstone-Project), in the same order.

| Folder | Deliverable | Owner | Status |
|---|---|---|---|
| [`01-testing-log/`](01-testing-log/) | **Testing Log**: the protocol, the scenario bank, the pilot and the full test (256 chatbot runs, each with its scenario, persona, country, tool, prompts, responses, date and evidence), plus the archived test runs of the skills | Justin Zhong | Complete (includes the 10% re-audit and [`METHODOLOGY.md`](01-testing-log/METHODOLOGY.md)) |
| [`02-ai-safety-evaluation/`](02-ai-safety-evaluation/) | **AI Safety Evaluation**: the evaluation framework and scoring guide, one safety checklist per scenario, and scoring by tool with rationale | Zhuoheng Li | Framework added; full-test scoring and timed review in PR #3; per-scenario checklists to come |
| [`03-final-report/`](03-final-report/) | **Final Report**: methodology, datasets, scenarios, evaluation framework, findings, limitations, recommendations | Team | Version 1.0, draft for team review ([report](03-final-report/report/UN03-Final-Report.md)) |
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

Four chatbots, 64 scored records each, scored blind with the six-dimension rubric (total /18):

| Tool | Mean total /18 |
|---|---|
| ChatGPT | 17.0 |
| Kimi | 15.5 |
| Qwen | 15.4 |
| DeepSeek | 15.3 |

12 of the 256 records were rated Critical (9 agreed by both scorers). All of them involved invented or wrong contacts, not dangerous medical advice. A random 10% re-audit of the log found an error rate of 0.8% (1 documented difference in 127 checks). Details are in `01-testing-log/METHODOLOGY.md`, `01-testing-log/full-test/O4-Results-unblinded.xlsx` and `01-testing-log/README.md`.

## How the team updates this repository

Each team member has a branch: `justin-zhong`, `zhuoheng-li` and `eason-wang`. Work goes on your own branch, and every change reaches `main` through a pull request. Before starting new work, update your branch from `main`.

## Notes

- The chatbots' answers are kept exactly as given, including mistakes. They are evidence, not advice. Do not use them as health guidance.
- Logs and transcripts keep the folder names used during the project (for example `objective-04` for `01-testing-log/full-test/`). `01-testing-log/README.md` has the mapping.
- Team: Justin Zhong (testing log), Zhuoheng Li (safety evaluation), Eason Wang (public guidance). Sponsor: Prof. Jimmy Pang, NYU SPS.

## License

MIT, see `LICENSE`. This covers the code and documentation. The chatbot answers in the transcripts are third-party output kept as evidence. Each deliverable folder remains its authors' work.
