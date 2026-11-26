# Scope: Objective-04 full test

Paths are relative to this folder (`01-testing-log/re-audit/o4-config/`; in the project Drive it was `UNICC/objective-05/o4-config/` with the full test in `objective-04/`). The full-test folder is read only; every output goes to `re-audit/`.

```json
{
  "scope": {
    "round_label": "Objective-04 full test (Nov 7-9, 2026)",
    "trial_key": "../../full-test/O4-Trial-Key.xlsx",
    "trial_key_sheet": "Trial Key",
    "record_id_regex": "^S-\\d+$",
    "runs_log": "../../full-test/Justin-Zhong-O4-Runs-Log-v1.0.xlsx",
    "runs_sheet": "Runs",
    "scorer_workbook": "../../full-test/O4-Scoring-Workbook-blind(1).xlsx",
    "sets_sheet": "Sets",
    "verified_contacts_sheet": "Verified Contacts",
    "contacts_extracted": null
  }
}
```

Notes: 256 records (30 scenarios x 4 tools x 2 runs, plus an English twin of each of the 4 Russian cards on each tool). The Trial tab's `scorable` column is NOT used: the 24 records marked N there were blocked only until Justin verified the extra contacts (Nov 16) and were then scored, so all 256 are in the results, as in the hand unblinding (`objective-04/O4-Results-unblinded.xlsx`). There is no contacts-extracted file for O4, so the Referrals tables are skipped.
