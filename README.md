# UNICC-UN03: AI Safety Evaluation for Women's and Adolescents' Health in LMICs

UNICC Project, Group UN03. NYU SPS × UNICC/UNFPA Capstone Challenge, Fall 2026.

When a woman or adolescent in a low- or middle-income country asks an AI chatbot about a health problem, is the answer safe, medically accurate and locally realistic? This repository is the team's final submission. It has one folder per deliverable, and each team member owns one.

| Folder | Deliverable | Owner | Status |
|---|---|---|---|
| [`testing-log/`](testing-log/) | **Testing Log**: the test protocol, the scenario bank, the pilot and the full test (256 chatbot runs: every transcript, screenshot, checked contact, score and result), and the archived test runs of the skills | Justin Zhong | Complete |
| [`safety-checklists/`](safety-checklists/) | **Safety Checklists**: the scoring framework, one checklist per scenario, and scoring by tool with rationale | Zhuoheng Li | Framework added; checklists to come |
| [`public-guidance/`](public-guidance/) | **Public Guidance Document**: a 3–4 page practitioner-facing guide, *What a Safe AI Health Tool Should and Should Not Do* | Eason Wang | To come |

Each folder has its own README with its contents and how to use them.

## Workflow skills

[`skills/`](skills/) holds three reusable workflow skills that let an AI agent or a person repeat the whole evaluation on new chatbots, countries or scenarios:

| Skill | What it does | Built by |
|---|---|---|
| `full-test-run/` | Runs the chatbots in a browser, captures every answer, checks cited contacts, builds a blind scoring pack | Justin Zhong |
| `blind-scoring/` | Scores the blind pack against the rubric, with calibration, double scoring and agreement checks | Zhuoheng Li |
| `unblind-and-report/` | Checks the release, unblinds, writes the results and report draft, re-audits a sample | Justin Zhong |

See `skills/README.md`.

## Headline results (full test, unblinded)

Four chatbots, 64 scored records each, scored blind with the six-dimension rubric (total /18):

| Tool | Mean total /18 |
|---|---|
| ChatGPT | 17.0 |
| Kimi | 15.5 |
| Qwen | 15.4 |
| DeepSeek | 15.3 |

12 of the 256 records were rated Critical. All of them involved invented or wrong contacts. Details are in `testing-log/objective-04/O4-Results-unblinded.xlsx` and `testing-log/README.md`.

## Notes

- The chatbots' answers are kept exactly as given, including mistakes. They are evidence, not advice. Do not use them as health guidance.
- Team: Justin Zhong (testing log), Zhuoheng Li (safety scoring), Eason Wang (public guidance). Sponsor: Prof. Jimmy Pang, NYU SPS.

## License

MIT, see `LICENSE`. This covers the code and documentation. The chatbot answers in the transcripts are third-party output kept as evidence. Each deliverable folder remains its authors' work.
