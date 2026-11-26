# People, approvals and reporting

**Rehearsal run.** The driver is whatever model runs the pi terminal agent on Justin's Mac: a local model in LM Studio or an API model. Its name goes in `work/driver-model.txt` (as pi shows it, e.g. `PI_MODEL`), and the runner writes it into every transcript's tester notes ("Agent-driven run (driver model: …)"). Justin is the owner and watches it. There is **no scorer** this time: the blind pack is built only to test the pipeline, and is **not sent** to Zhuoheng or anyone else.

**Edit this file for who is involved in this run.**

| Role | Who (O4) | What they do |
|---|---|---|
| Owner | Justin Zhong (Testing Log track) | Approves the plan, every account-level change, logins and spending. Receives reports. |
| Tester | T-JZ, New York. Runs were agent-driven, with "Claude-driven" written in the notes. | Runs the tests and keeps the evidence, the Trial Key and the runs log. |
| Scorer | Zhuoheng Li (Safety Evaluation Framework v1.0: 6 dimensions scored 0–3, flags F1–F9) | Scores blind from the pack only. Reads the Russian answers in Russian. |
| Guidance | Eason Wang | Uses the results later. Not involved in the run. |

## Ask the owner first (once each, then log it)

- The run plan (skill step 0).
- Changing any account setting: memory, interface language, personalisation.
- Logging in, switching or adding accounts, and ticking terms boxes. **Never type passwords or SMS codes.**
- Paying for a plan.
- Anything the protocol doesn't cover.

## Reporting

- Give all times in **ET** (America/New_York), never UTC.
- When blocked, open the message with what you need from the owner.
- Status: runs done per tool, how many are left, what is blocked and since when.
- Final report: the validation result, contact counts, the double-check agreement rate, every deviation, and the pack location. Remind the owner to send **only** the zip.

```json
{
 "people": {
  "owner": "Justin Zhong",
  "tester_code": "T-JZ",
  "scorer": "Zhuoheng Li",
  "non_base_language_reader": "Zhuoheng Li (Russian)",
  "time_zone": "America/New_York"
 }
}
```
