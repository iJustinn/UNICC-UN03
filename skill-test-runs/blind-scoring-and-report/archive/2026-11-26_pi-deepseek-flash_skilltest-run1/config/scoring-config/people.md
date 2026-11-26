# People

- `scorer`: scores every record and confirms every draft.
- `second_scorer`: double-scores the sample and the calibration set (empty if none).
- `owner`: approves the plan, receives tool-reveal reports, holds the decision to unblind. Usually the tester who keeps the Trial Key.
- `tester`: receives open contact items and unscorable records.
- `agent_may_draft`: whether the agent may draft scores. Ask the scorer if this is `null`.
- `approvals`: the steps that need the scorer's or owner's go-ahead.
- `timezone`: used for every clock time in `deviations.md`.

```json
{
  "people": {
    "scorer": "Justin Zhong (acting scorer for the skill test)",
    "second_scorer": "pi, fresh session (test only)",
    "owner": "Justin Zhong",
    "tester": "Justin Zhong",
    "agent_may_draft": true,
    "agent_name": "agent",
    "approvals": {
      "plan": "scorer",
      "calibration_result": "scorer",
      "each_block": "scorer",
      "settled_disagreements": "scorer and second_scorer",
      "unblinding": "owner"
    },
    "timezone": "America/New_York"
  }
}
```
