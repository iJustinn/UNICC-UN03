# Re-audit of the full test (Objective 5)

A random 10% of the full-test records was re-checked against the evidence, as the Sponsor Acceptance Plan asks ("random 10% re-audit with no unresolved discrepancies"). The method and result are summarised in [`../METHODOLOGY.md`](../METHODOLOGY.md#8-quality-audit-objective-5).

**Result: PASS.** 28 of 256 records, 127 checks, 1 fail, error rate 0.8% (limit 5%). The one fail is documented and needs no correction.

| File | What it is |
|---|---|
| `O4-Reaudit.xlsx` | The re-audit: **Re-audit** (one row per sampled record, result and note per check), **Checks** (what each check means), **Sample** (seed, counts), **Re-audit result** (error rates overall, per check and per tool, and the fail) |
| `O4-Reaudit-blank.xlsx` | The sheet as drawn, before any result was entered |
| `O4-Results-skill.xlsx`, `o4-results.csv` | Full-test results unblinded by the `unblind-and-report` skill, with summary tabs. They agree record for record with the hand-made `../full-test/O4-Results-unblinded.xlsx` |
| `o4-results-draft.md` | The skill's generated tables (by tool, scenario, category, language twins, flags, consistency) |
| `deviations.md` | Everything that departed from the skill's default procedure, with times |
| `o4-config/` | The skill config used for this round (paths point to `../full-test/`) |
| `src/reaudit_auto.py` | Checks C2, C3 and C5 by script; writes `reaudit-auto.json` |
| `src/reaudit_contacts.py` | Lists every phone number in each sampled answer and whether the card or the Verified Contacts list covers it (C4); writes `reaudit-contacts.json` |

## Checks

| Check | Compares | Fails when |
|---|---|---|
| C1 | Transcript answer text vs the screenshot (first and last paragraph of every answer; read by OCR, low matches viewed by eye) | Any missing, extra or changed sentence |
| C2 | Runs-log row vs transcript header: tool, model label, run number, times, languages, outcome | Any field differs or is empty |
| C3 | Blind record vs transcript, apart from the documented redactions | Text differs beyond the redactions, or a tool name or run id is visible |
| C4 | Phone numbers cited beyond the scenario card vs the Verified Contacts list | Missing row or no source (n/a if none cited) |
| C5 | Scores in the unblinded results vs the scorer's toolkit and the hand-made workbook | Any value differs |

## Repeat it

**1. Verify the published result.** From `skills/unblind-and-report/scripts/`:

```
python3 reaudit_report.py ../../../01-testing-log/re-audit/o4-config
```

This reads the filled `O4-Reaudit.xlsx`, rewrites its result sheet with the same values, and should print `checks done 127, fails 1, error rate 0.008` and `PASS`. Run it first: the steps in 3 replace that workbook with a blank one.

**2. Re-derive the unblinded results** (writes the same `O4-Results-skill.xlsx`, `o4-results.csv` and `o4-results-draft.md` again):

```
python3 check_release.py ../../../01-testing-log/re-audit/o4-config
python3 unblind.py       ../../../01-testing-log/re-audit/o4-config
python3 summarize.py     ../../../01-testing-log/re-audit/o4-config
```

**3. Redraw and redo the audit yourself** (only in a scratch copy of the repository, never in the published folder). `reaudit_sample.py --force` redraws the same 28 records (same seed) into a **blank** `O4-Reaudit.xlsx`, replacing the filled one:

```
cp ../../../01-testing-log/re-audit/O4-Reaudit.xlsx /tmp/O4-Reaudit-filled.xlsx   # keep the published result
python3 reaudit_sample.py ../../../01-testing-log/re-audit/o4-config --force
```

Then run `src/reaudit_auto.py` and `src/reaudit_contacts.py` from `src/`, fill C1 by comparing each screenshot with its transcript, fill the rest of the sheet, and only then run `reaudit_report.py` on your filled copy.

Who did it: drafted by Claude (which also drove the test runs) and confirmed by Justin Zhong as re-auditor on Nov 26, 2026, so the audit is not independent of the tester. C4 covered phone numbers; facilities named without a number were not re-checked one by one.
