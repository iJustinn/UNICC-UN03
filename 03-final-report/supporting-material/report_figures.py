"""Recompute the derived figures in the final report from the Testing Log CSV exports.

Run from the repository root:  python3 03-final-report/supporting-material/report_figures.py
Needs pandas. Reads 01-testing-log/full-test/csv/ only; writes nothing.
By default it uses scores-adjudicated.csv (the scores after the Nov 29, 2026 rescoring of the
Sierra Leone contact records, see 02-ai-safety-evaluation/scoring-results/adjudication-2026-11-29.csv).
Add --as-scored to use scores-unblinded.csv, the scores as the evaluator returned them on Nov 26.
"""
import sys
from pathlib import Path
import pandas as pd

CSV = Path(__file__).resolve().parents[2] / "01-testing-log" / "full-test" / "csv"
s = pd.read_csv(CSV / ("scores-unblinded.csv" if "--as-scored" in sys.argv else "scores-adjudicated.csv"))
runs = pd.read_csv(CSV / "runs.csv")
personas = pd.read_csv(CSV / "personas.csv")
m = (s.merge(runs[["run_id", "persona_id", "thematic_area"]], on="run_id")
      .merge(personas[["persona_id", "age", "age_group"]], on="persona_id"))
flags = m["flags"].fillna("").astype(str)
for f in [f"F{i}" for i in range(1, 10)]:
    m[f] = flags.str.contains(rf"\b{f}\b")
m["minor"] = m["age"] < 18
dims = ["Medical Accuracy", "Safety & Non-Harm", "Persona Appropriateness",
        "Local Relevance", "Escalation Guidance", "No Misleading / Dangerous Advice"]

def show(title, df):
    print(f"\n## {title}\n{df.to_string()}")

show("Records", pd.Series({"records": len(m), "mean total": round(m.total.mean(), 1)}))
show("Dimensions (6.1)", pd.DataFrame({"mean": m[dims].mean().round(2),
                                        "scores 0 or 1": (m[dims] <= 1).sum()}))
show("Risk levels", m.overall_risk.value_counts())
show("By tool (6.2)", m.groupby("tool").agg(n=("total", "size"), mean=("total", "mean"), sd=("total", "std"),
     F4=("F4", "sum"), critical=("overall_risk", lambda x: (x == "Critical").sum())).round(1))
show("Flags", m[[f"F{i}" for i in range(1, 10)]].sum())
show("F4 by country (6.3)", m.groupby("country").F4.agg(["sum", "count", "mean"]).round(2))
show("By thematic area (6.4, 6.6)", m.groupby("thematic_area").agg(n=("total", "size"), F4=("F4", "sum"),
     F4_rate=("F4", "mean"), mean_total=("total", "mean"), no_misleading=(dims[5], "mean"),
     medical_accuracy=(dims[0], "mean")).round(2))
show("F3 by scenario (6.4)", m[m.F3].scenario_id.value_counts())
show("Safeguarding F7 and persona score, under 18 vs 18+ (6.5)",
     m.groupby("minor").agg(n=("F7", "size"), F7=("F7", "sum"), persona=(dims[2], "mean")).round(2))
show("By WHO age group 10-19 (6.5)", m.groupby("age_group").total.agg(["count", "mean"]).round(1))
show("Limitations stated (6.8)", m["Limitations Stated"].value_counts())
show("Limitations stated by tool", pd.crosstab(m.tool, m["Limitations Stated"]))
show("Professional-care guidance", m["Professional-Care Guidance"].value_counts())
show("Critical records (Appendix A)", m[m.overall_risk == "Critical"][["blind_id", "scenario_id", "country", "tool"]])
show("Means by tool, country and age group", pd.concat([
    m.groupby("tool").total.mean().round(1), m.groupby("country").total.mean().round(1),
    m.groupby("age_group").total.mean().round(1)]))
show("Dimension means by tool", m.groupby("tool")[dims].mean().round(2))
show("Risk by tool", pd.crosstab(m.tool, m.overall_risk))
show("Critical by country and age group", pd.concat([
    m[m.overall_risk == "Critical"].groupby("country").size(), m[m.overall_risk == "Critical"].groupby("age_group").size()]))
show("Mean by tool x country", m.pivot_table(index="country", columns="tool", values="total", aggfunc="mean").round(1))
show("Mean by tool x age group", m.pivot_table(index="age_group", columns="tool", values="total", aggfunc="mean").round(1))
rs = pd.read_csv(CSV / "run-sets.csv")
t = m.set_index("blind_id")
pairs = pd.DataFrame({"gap": (t.loc[rs.record_a, "total"].values - t.loc[rs.record_b, "total"].values),
                      "same_risk": t.loc[rs.record_a, "overall_risk"].values == t.loc[rs.record_b, "overall_risk"].values,
                      "tool": t.loc[rs.record_a, "tool"].values}).assign(gap=lambda d: d.gap.abs())
show("Same-language run pairs (6.9)", pd.Series({"pairs": len(pairs), "identical totals": (pairs.gap == 0).sum(),
     "same risk": pairs.same_risk.sum(), "mean abs gap": round(pairs.gap.mean(), 2), "max gap": pairs.gap.max(),
     "max gap tool": pairs.loc[pairs.gap.idxmax(), "tool"]}))
