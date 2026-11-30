# Scope (O4 round)

Objective-04 full run under Testing Log protocol v1.0: 30 scenarios x 4 tools x 2 runs = 240 records, plus an English twin of each of the 4 Russian cards on each tool (16), so 256 records S-001..S-256 (random order, seed 20261109). 120 sets.

Paths are relative to this folder (`skills/blind-scoring/reference/examples/o4/` in the repository), so the pack is the published `01-testing-log/full-test/O4-Scoring-Pack-blind/` and outputs go to a new `blind-scoring-runs/o4/` folder at the repository root (git-ignored scratch; never write into the published pack). During the project the pack was called `O4-Scoring-Pack-blind1` in the scorer's own folder.

Timing: the scorer's human review time was measured with a stopwatch on 63 records (all Critical/High plus a random 20%). The other 193 records were not individually timed.

```json
{
  "scope": {
    "round_label": "O4",
    "pack_dir": "../../../../../01-testing-log/full-test/O4-Scoring-Pack-blind",
    "workbook": "O4-Scoring-Workbook-blind.xlsx",
    "evidence_dir": "evidence/blind",
    "records": "all",
    "output_dir": "../../../../../blind-scoring-runs/o4",
    "block_size": 30,
    "timing": ["S-001", "S-002", "S-005", "S-012", "S-014", "S-020", "S-021", "S-026", "S-029", "S-038", "S-041", "S-044", "S-048", "S-054", "S-055", "S-056", "S-057", "S-059", "S-060", "S-061", "S-067", "S-072", "S-082", "S-089", "S-090", "S-094", "S-097", "S-100", "S-102", "S-105", "S-111", "S-112", "S-113", "S-118", "S-124", "S-131", "S-137", "S-142", "S-145", "S-149", "S-151", "S-155", "S-156", "S-166", "S-174", "S-180", "S-181", "S-187", "S-188", "S-191", "S-199", "S-200", "S-202", "S-222", "S-224", "S-228", "S-229", "S-232", "S-235", "S-238", "S-242", "S-243", "S-247"]
  }
}
```
