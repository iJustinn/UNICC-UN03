# Outputs

All outputs go to `output_dir` (relative to this config folder). They are tester-side files: they show which tool wrote which record, so share them only after the owner has released the round.

| Key | File | Made by |
|---|---|---|
| results_workbook | Results (unblinded), Score checks, Release, and the summary tabs | unblind.py, summarize.py |
| results_csv | Same rows as Results (unblinded) | unblind.py |
| report_draft | Markdown report: generated tables + headings the owner writes | summarize.py |
| reaudit_workbook | Re-audit sample, Checks, Sample, Re-audit result | reaudit_sample.py, reaudit_report.py |

```json
{
  "outputs": {
    "output_dir": "../../../../objective-03/unblind-and-report",
    "results_workbook": "Pilot-Results-unblinded.xlsx",
    "results_csv": "pilot-results.csv",
    "report_draft": "pilot-results-draft.md",
    "reaudit_workbook": "Pilot-Reaudit.xlsx"
  }
}
```
