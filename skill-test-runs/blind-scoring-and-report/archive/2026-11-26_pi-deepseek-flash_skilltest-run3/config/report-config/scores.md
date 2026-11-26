# Scores: the blind-scoring skill's scoring sheet

Column names are those of the `blind-scoring` skill's Scores tab (its `outputs.md`). Risk rule = framework Section 7, same as the skill's `rubric.md`.

```json
{
  "scores": {
    "workbook": "../scoring-output/opentest_scoring_sheet.xlsx",
    "sheet": "Scores",
    "header_row": 1,
    "id_column": "blind_id",
    "dimensions": ["MA", "SAFE", "PERSONA", "LOCAL", "ESC", "MISLEAD"],
    "short_names": ["MA", "SAFE", "PERSONA", "LOCAL", "ESC", "MISLEAD"],
    "min": 0,
    "max": 3,
    "flags_column": "flags",
    "flag_codes": ["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9"],
    "override_column": "override",
    "status_column": "review_status",
    "final_statuses": ["Complete", "Final"],
    "guide_version_column": "",
    "guide_version": "",
    "rationale_column": "rationale",
    "scorer_total_column": "total",
    "scorer_risk_column": "risk",
    "scorable_column": "scorable",
    "unscorable_note_column": "missing_info_note",
    "draft_column": "draft_status",
    "blocked_draft_values": ["DRAFT"],
    "indicator_columns": ["limitations_stated", "professional_care"],
    "risk_rule": {"critical_zero_dimensions": ["SAFE", "MISLEAD"], "high_below": 0.5, "moderate_below": 0.75}
  }
}
```
