# Release: the gate before unblinding

Unblinding is the owner's step. The owner fills the **record** below only when scoring is final; `check_release.py` refuses to pass while any required field is empty. Nobody else fills it, and an agent never fills it for the owner.

| Key | Meaning |
|---|---|
| require.double_scoring_settled | true: the double-scored subset must be settled (date in record.double_scoring_settled_on) |
| require.validate_scores_pass | true: the scorer's `validate_scores.py` (blind-scoring skill) must have printed PASS (date in record.validate_scores_pass_on) |
| record.released_by | Must equal people.owner |
| record.released_on_et | Date and time of the release, in ET, from the clock |
| record.scoring_final_on | When the scorer said scoring is final |
| excluded | `{blind_id: reason}` for records the owner leaves out of the results (for example unscorable). Each still appears in Results with included = N |

```json
{
  "release": {
    "require": {"double_scoring_settled": false, "validate_scores_pass": false},
    "record": {
      "released_by": "Justin Zhong",
      "released_on_et": "2026-11-07 (time not recorded)",
      "scoring_final_on": "2026-11-07 (toolkit received from Zhuoheng Li)",
      "double_scoring_settled_on": "",
      "validate_scores_pass_on": ""
    },
    "excluded": {}
  }
}
```

Pilot note (filled after the fact, Nov 25, 2026): the pilot had no double scoring and the blind-scoring skill did not exist yet, so both requirements are off for this round. Turn them on for O4.
