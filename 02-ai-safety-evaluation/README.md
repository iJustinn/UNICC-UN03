# AI Safety Evaluation (Safety Checklists)

**Owner:** Zhuoheng Li (safety scoring)
**Status:** placeholder. Zhuoheng will add the final files.

The second deliverable of the UNICC-UN03 submission (UNICC brief: *AI Safety Evaluation*) is a structured evaluation framework applied consistently across all scenarios: a safety checklist for each scenario, scoring aggregated by tool, and the rationale behind each score.

## Folders

| Folder | Intended content |
|---|---|
| `evaluation-framework/` | *Safety Evaluation Framework and Scoring Guide v1.0* and *AI Safety Evaluation Toolkit v1.0*: the rubric every chatbot answer was scored against (six dimensions, 0–3 each, total /18, risk level, flags). Already added. |
| `checklists/` | One safety checklist per scenario. To be added. |
| `scoring-results/` | Aggregate scoring by tool and the rationale. To be added. |

## Related work elsewhere in this repository

- `../skills/blind-scoring/` is the blind-scoring workflow skill Zhuoheng built. It scores a blind pack with calibration, double scoring and agreement checks.
- The scored workbooks for the pilot and the full test are in `../01-testing-log/pilot/` and `../01-testing-log/full-test/` (`*Scoring-Workbook-blind*.xlsx`, `*Toolkit_v1.0*.xlsx`, `*Verification-List*.xlsx`).
