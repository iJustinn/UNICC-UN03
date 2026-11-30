# People

```json
{
  "people": {
    "owner": "Justin Zhong",
    "scorer": "Zhuoheng Li",
    "second_scorer": "Eason Wang",
    "reauditor": "Justin Zhong",
    "guidance_lead": "Eason Wang",
    "time_zone": "America/New_York"
  }
}
```

- **Owner** releases the Trial Key, runs the unblinding, writes the findings and signs off. Only the owner fills the release record.
- **Scorer** owns the scores. A Score checks mismatch goes back to the scorer; nobody else edits a score.
- **Re-auditor** fills the re-audit sheet. Ideally not the person who captured the runs; if it is the same person, say so in the report's limitations.
- **Guidance lead** receives the "Findings for guidance" section.
- All times are in the time zone above, taken from the clock (`TZ=America/New_York date`), never estimated.
