# AI Safety Evaluation

**Owner:** Zhuoheng Li (safety evaluation)
**Status:** complete: framework, full-test scoring and timed review.

The second deliverable of the UNICC-UN03 submission (UNICC brief: *AI Safety Evaluation*) is a structured evaluation framework applied consistently across all scenarios, with scoring aggregated by tool and the rationale behind each score.

## Folders

| Folder | Content |
|---|---|
| `evaluation-framework/` | *Safety Evaluation Framework and Scoring Guide v1.0* (English and Chinese) and the *AI Safety Evaluation Toolkit v1.0* template, with the 36 pilot records (S-01 to S-36) scored in its Evaluation Log as a worked example (to start a new round, clear the yellow input cells of the Evaluation Log or start from a fresh copy): the rubric every chatbot answer was scored against (six dimensions, 0–3 each, total /18, risk level, flags). |
| `checklists/` | How the framework was applied scenario by scenario. There are no separate checklist files: the per-scenario checks are in the scored Toolkit, and this folder's README shows where. |
| `scoring-results/` | The scored Toolkit for the full test (256 records, a score and a written rationale for each), the second scoring of the 12 records first rated Critical, the Nov 29 rescoring log, and the timed human review. See its README. |

## Related work elsewhere in this repository

- `../skills/blind-scoring/` is the blind-scoring workflow skill Zhuoheng built: it scores a blind pack with calibration, double scoring and agreement checks.
- The blind scoring packs and the unblinded results by tool are in `../01-testing-log/pilot/` and `../01-testing-log/full-test/`. The Toolkit copy there is an earlier version; the final one is in `scoring-results/`.
