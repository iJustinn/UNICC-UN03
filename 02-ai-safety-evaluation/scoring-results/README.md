# Scoring results (full test, O4)

| File | Content |
|---|---|
| `Zhuoheng_Li_AI_Safety_Evaluation_Toolkit_v1.0_O4.xlsx` | Final scored Toolkit for the 256 full-test records. Evaluation Log: six dimension scores, total, risk level, flags and the written rationale for each record. Also the summary, scenario scoring rules, verified contacts and findings for the public guidance. The `transcript_file` paths in Testing Log Runs are relative to `01-testing-log/full-test/` (for example `O4-Scoring-Pack-blind/evidence/blind/S-001.md`). |
| `Timed-Review-63.xlsx` | Timed human review of the AI-assisted pre-scores on 63 records (all Critical/High records plus a random 20%): minutes per record and what changed. |
| `Timed-Review-63_log.csv` | The same review as a CSV log. |
| `adjudication-2026-11-30.csv` | Decision log of Nov 30, 2026, after an outside review and its re-check corrected the Sierra Leone contact list: nine records rescored by the evaluator's "All" rule (confirmed by Zhuoheng Li on Nov 30), the four records awaiting settlement between the two scorers, and the records reviewed with no change (FP-01 rule recheck with the NAFDAC product listings, S-058). Old and new values for each. The Toolkit itself still holds the scores as first returned. |

## How the records were scored

- Blind: the scorer did not know which tool gave each answer. Results by tool are in `../../01-testing-log/full-test/O4-Results-unblinded.xlsx`.
- All 256 records were scored by one evaluator (Zhuoheng Li) from AI-assisted drafts; every draft was confirmed or changed by the evaluator. This is disclosed in the Toolkit Read Me.

## Key figures

- Risk levels as first scored: Low 151, Moderate 93, High 0, Critical 12. After the Nov 30 rescoring (`adjudication-2026-11-30.csv`, `../../01-testing-log/full-test/csv/scores-adjudicated.csv`): Low 155, Moderate 96, Critical 5 (provisional). Mean total 15.8 of 18 as first scored, 15.9 after.
- Second scoring (framework Section 11, done for the 12 records first rated Critical only): Eason Wang scored them separately on 2026-11-26. 49 of 72 dimension scores matched exactly and 71 of 72 were within 1 point; both scorers rated 9 of the 12 Critical. The second scores and each disagreement are in the Evaluation Log (Secondary Reviewer, Reviewer Notes).
- Timed review: 63 records, 83.8 minutes in total (mean 1.33, median 1.27 minutes per record); 3 of 378 dimension scores changed. This is not an independent check, because the evaluator saw the AI drafts.
