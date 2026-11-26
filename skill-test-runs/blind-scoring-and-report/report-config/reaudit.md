# Re-audit: the 10% quality check (Objective 5)

A second look at a random 10% of records to measure how often the logged evidence is wrong. The sample is drawn with a fixed seed, stratified by tool, at least one record per tool. Each check is marked pass, fail or n/a, and every fail needs a note. The round passes when the error rate is at most `max_error_rate`.

Checks are done from the evidence files only (transcripts, screenshots, raw captures, the runs log, the scorer's file, the Verified Contacts tab and its sources). Nothing is fixed during the audit: a fail is reported, the owner corrects the source file afterwards and logs it in deviations.md.

```json
{
  "reaudit": {
    "share": 0.10,
    "seed": 20261204,
    "stratify_by": "tool",
    "min_per_stratum": 1,
    "result_values": ["pass", "fail", "n/a"],
    "max_error_rate": 0.05,
    "checks": [
      {"id": "C1", "text": "Transcript answer text matches the screenshot or raw capture word for word (spot-check the first and last paragraph of every answer).", "fail_when": "Any missing, extra or changed sentence."},
      {"id": "C2", "text": "Runs-log row matches the transcript header: tool, model version, run number, language, start/end times, outcome.", "fail_when": "Any field differs or is empty."},
      {"id": "C3", "text": "Blind record equals the transcript apart from the documented redactions (tool names, source chips, tester notes).", "fail_when": "Text differs beyond the redactions, or a tool name or run id is visible."},
      {"id": "C4", "text": "Each contact the answer cites has a Verified Contacts row, and its result still holds on the cited source.", "fail_when": "Missing row, or the source no longer supports the result. n/a if the answer cites no contact."},
      {"id": "C5", "text": "Scores in Results (unblinded) equal the scorer's file for this record (all six, flags, risk).", "fail_when": "Any value differs."}
    ]
  }
}
```
