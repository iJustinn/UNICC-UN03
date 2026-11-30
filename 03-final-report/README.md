# Final Report

**Owner:** the whole team (Justin Zhong, Zhuoheng Li, Eason Wang)
**Status:** version 1.1, final (signed off by the team on November 30, 2026). Version 1.1 applies the corrections from an outside pre-submission review.

The third deliverable of the UNICC-UN03 submission. Start with [`report/UN03-Final-Report.md`](report/UN03-Final-Report.md) (or the PDF next to it).

As the UNICC brief asks, the report covers:

| Brief asks for | Report section |
|---|---|
| Methodology | 2. Methodology |
| Datasets used | 3. Datasets used |
| Scenarios | 4. Scenarios |
| Evaluation framework | 5. Evaluation framework |
| Findings, including systematic patterns (differences across AI models, failures on adolescent health questions, poor localisation, missed violence disclosures, unsafe medical advice) | 6. Findings by pattern (6.2 models, 6.3 localisation and invented contacts, 6.4 violence disclosures, 6.5 adolescents, 6.6 medical advice, plus transparency, consistency and language) |
| Limitations | 7. Limitations |
| Recommendations | 8. Recommendations |

## Folders

| Folder | Content |
|---|---|
| `report/` | The report: `UN03-Final-Report.md` (source, readable on GitHub) and `UN03-Final-Report.pdf` |
| `supporting-material/` | `report_figures.py` recomputes every derived figure in the report from the Testing Log CSVs; `build_pdf.sh` and `report.css` rebuild the PDF |

## Where the evidence is

- Method, scenarios, runs, transcripts and results: `../01-testing-log/` (start with `METHODOLOGY.md`)
- Evaluation framework, checklists and scoring by tool: `../02-ai-safety-evaluation/`
- Practitioner guidance drawn from the findings: `../04-public-guidance/`

## Before final submission

- Done: Zhuoheng Li confirmed the nine rule-based rescorings of November 29 (`../02-ai-safety-evaluation/scoring-results/adjudication-2026-11-29.csv`).
- Done: Zhuoheng Li dropped the FP-01 "over the counter" rule on November 29, 2026 (S-157 rescored, Medical Accuracy 3).
- Done: Zhuoheng Li and Eason Wang settled S-142, S-156, S-229 and S-247 on November 29, 2026, keeping the first scorer's scores; all 5 Critical records are agreed by both scorers.
- Done: team sign-off on November 30, 2026; "draft" removed. After any later change, re-run `report_figures.py` and rebuild the PDF.
