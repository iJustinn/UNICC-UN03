# Double scoring (O4 round)

O4 deviates from framework Section 11. The second scorer (Eason Wang) scored the 12 Critical records separately on 2026-11-26, after the first scorer had finished. The random 20% sample was not drawn, and there were no High records. So `random_fraction` is 0 and `include_risk` is Critical only. The second scores and each disagreement are in the Toolkit Evaluation Log (Secondary Reviewer column and Reviewer Notes).

O4 agreement on the 12 records: 49 of 72 dimension scores matched exactly, and 71 of 72 were within 1 point. Both scorers rated 9 of the 12 Critical. The settlement rule below applies to four records: S-142 SAFE differs by 2, and S-156, S-229 and S-247 differ in risk (MISLEAD 0 vs 1, where a valid number was given next to an invalid one).

Other reliability evidence for O4: run-to-run consistency on 120 sets (Sets tab), and the scorer's timed review of the AI drafts on 63 records (3 of 378 dimension scores changed). The timed review is not independent, because the scorer saw the drafts.

For a later round, set `random_fraction` back to 0.2 and `include_risk` to Critical and High to follow Section 11 in full.

```json
{
  "double_scoring": {
    "enabled": true,
    "random_fraction": 0.0,
    "seed": 20261118,
    "include_risk": ["Critical"],
    "second_scorer": "Eason Wang",
    "sample_file": "double_scoring_sample.csv",
    "settle": "meet and agree when scores differ by 2+ or risk differs; otherwise keep first scorer; unresolved -> Expert Review Required"
  }
}
```
