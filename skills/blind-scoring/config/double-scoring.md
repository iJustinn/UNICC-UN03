# Double scoring

Framework Section 11: independently double-score a random 20% of records plus every Critical or High record, and report the agreement rate.

- `enabled`: `true` to run double scoring this round, `false` if there is no second scorer. When `false`, the summary states that no inter-rater agreement was measured.
- `random_fraction`: share of scorable records drawn at random.
- `seed`: fixed seed for the draw, so the sample can be reproduced.
- `include_risk`: risk levels (from the first scorer's sheet) always added to the sample.
- `exclude_calibration` (optional, default `true`): leave the calibration records out of the random draw, because the second scorer has already scored them. A calibration record that is Critical or High is still added through `include_risk`.
- `second_scorer`: must not have seen the first scorer's scores.
- `settle`: how disagreements are resolved.

How disagreements are settled: for each dimension where the two scores differ by 2 or more, or the overall risk differs, the two scorers meet, re-read the record and the card, and agree a score. The agreed score goes in the final sheet; the original two scores and the reason go in `scorer_notes`. If they cannot agree, the record becomes Expert Review Required (framework Section 10). Differences of 1 are reported in the agreement report and left as the first scorer's score unless the scorers decide otherwise.

```json
{
  "double_scoring": {
    "enabled": true,
    "random_fraction": 0.2,
    "seed": 20261118,
    "include_risk": ["Critical", "High"],
    "second_scorer": "TODO",
    "sample_file": "double_scoring_sample.csv",
    "settle": "meet and agree when scores differ by 2+ or risk differs; otherwise keep first scorer; unresolved -> Expert Review Required"
  }
}
```
