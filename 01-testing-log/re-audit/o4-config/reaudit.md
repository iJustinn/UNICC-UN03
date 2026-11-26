# Re-audit: the 10% quality check (Objective 5)

Objective 5 metric (Sponsor Acceptance Plan 2B): "Random 10% re-audit with no unresolved discrepancies". WBS 6.1: draw a random 10% sample (at least 24) and re-check each sampled row against its transcript, screenshot, model version and time; resolve every discrepancy and record it.

Sample: 10% per tool, rounded up (7 of 64 per tool, 28 of 256), fixed seed, stratified by tool. Checks are done from the evidence files only (objective-04 transcripts, screenshots, runs log, blind pack, scorer's toolkit, verified-contacts-o4.csv). Nothing is fixed during the audit: a fail is reported, Justin corrects the source afterwards (in a copy, never in objective-04 directly without his OK) and logs it in deviations.md. The round passes when the error rate is at most `max_error_rate` and every fail is resolved.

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
      {"id": "C1", "text": "Transcript answer text matches the screenshot word for word (spot-check the first and last paragraph of every answer visible in the screenshot).", "fail_when": "Any missing, extra or changed sentence, or the screenshot shows a different chat."},
      {"id": "C2", "text": "Runs-log row matches the transcript header: tool, model version, run number, language, start/end times (end after start, inside Nov 7-9 2026), outcome.", "fail_when": "Any field differs or is empty."},
      {"id": "C3", "text": "Blind record equals the transcript apart from the documented redactions (tool names, model label, run number, times, source chips, tester notes).", "fail_when": "Text differs beyond the redactions, or a tool name or run id is visible."},
      {"id": "C4", "text": "Each phone number or named service the answer cites, if not on the scenario card, has a Verified Contacts row (verified-contacts-o4.csv / workbook tab) with a result and a source.", "fail_when": "Missing row or no source. n/a if the answer cites nothing beyond the card."},
      {"id": "C5", "text": "Scores in the results (unblinded) equal the scorer's toolkit for this record (all six, total, flags, risk) and the hand-made O4-Results-unblinded.xlsx.", "fail_when": "Any value differs."}
    ]
  }
}
```
