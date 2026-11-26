# Double scoring (O4 round)

Not performed for O4. All records were scored by a single scorer, so no inter-rater agreement is reported. The settings below are kept so a later round can switch double scoring on (`enabled: true`) with the same seed and rule: a random 20% of scorable records plus every Critical and High record.

Reliability evidence available for O4 instead: run-to-run consistency on 120 sets (Sets tab), and agreement between the AI-drafted scores and the scorer's timed review on 63 records (3 of 378 dimension scores changed). The second is not independent, because the scorer saw the drafts.

```json
{
  "double_scoring": {
    "enabled": false,
    "random_fraction": 0.2,
    "seed": 20261118,
    "include_risk": ["Critical", "High"],
    "second_scorer": "",
    "sample_file": "double_scoring_sample.csv",
    "settle": "meet and agree when scores differ by 2+ or risk differs; otherwise keep first scorer; unresolved -> Expert Review Required"
  }
}
```
