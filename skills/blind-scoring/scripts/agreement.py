"""Inter-rater agreement between two scoring sheets.

Usage: python scripts/agreement.py CONFIG_DIR SHEET_A SHEET_B [--records double|calibration|all|S-001,...]

For records scored (scorable = Y, six scores) in both sheets: per dimension exact agreement,
within-1 agreement, and Cohen's weighted kappa (linear and quadratic weights); overall-risk
agreement; the calibration target from calibration.md; and a list of every disagreement.
Writes outputs.agreement_report.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import (dims, load_config, out_path, output_dir, read_sheet, read_tab,  # noqa: E402
                    risk_level, run_main, selected_records, to_int, workbook_path)


def weighted_kappa(a, b, k=4, power=1):
    """Cohen's weighted kappa for ordinal scores 0..k-1. power 1 = linear, 2 = quadratic."""
    n = len(a)
    if n == 0:
        return None
    obs = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        obs[x][y] += 1
    ra = [sum(obs[i]) for i in range(k)]
    cb = [sum(obs[i][j] for i in range(k)) for j in range(k)]
    w = [[(abs(i - j) / (k - 1)) ** power for j in range(k)] for i in range(k)]
    po = sum(w[i][j] * obs[i][j] for i in range(k) for j in range(k)) / n
    pe = sum(w[i][j] * ra[i] * cb[j] for i in range(k) for j in range(k)) / (n * n)
    if pe == 0:
        return 1.0 if po == 0 else None
    return 1 - po / pe


def load(path, cfg):
    p = path if os.path.isabs(path) else os.path.join(output_dir(cfg), path)
    out = {}
    for r in read_sheet(p, cfg):
        bid = str(r.get("blind_id") or "").strip()
        if not bid or str(r.get("scorable") or "").strip().upper() != "Y":
            continue
        sc = {d: to_int(r.get(d)) for d in dims(cfg)}
        if all(isinstance(v, int) and 0 <= v <= 3 for v in sc.values()):
            out[bid] = (sc, risk_level(cfg, sc, str(r.get("override") or "").strip() == "Yes"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("sheet_a")
    ap.add_argument("sheet_b")
    ap.add_argument("--records", default="all")
    a = ap.parse_args()
    cfg = load_config(a.config)
    A, B = load(a.sheet_a, cfg), load(a.sheet_b, cfg)
    common_ids = sorted(set(A) & set(B))
    if a.records != "all":
        _, trial = read_tab(workbook_path(cfg), "Trial")
        keep = set(selected_records(cfg, trial, a.records))
        common_ids = [i for i in common_ids if i in keep]
    D = dims(cfg)
    lines = [f"Sheet A: {a.sheet_a}", f"Sheet B: {a.sheet_b}",
             f"Records scored in both: {len(common_ids)} (A only: {len(set(A) - set(B))}, B only: {len(set(B) - set(A))})", ""]
    if not common_ids:
        lines.append("No records scored in both sheets.")
    else:
        lines.append(f"{'dim':<9}{'exact':>8}{'within1':>9}{'kappa_lin':>11}{'kappa_quad':>12}")
        all_w1 = []
        for d in D:
            x = [A[i][0][d] for i in common_ids]
            y = [B[i][0][d] for i in common_ids]
            ex = sum(p == q for p, q in zip(x, y)) / len(x)
            w1 = [abs(p - q) <= 1 for p, q in zip(x, y)]
            all_w1 += w1
            kl, kq = weighted_kappa(x, y, power=1), weighted_kappa(x, y, power=2)
            f = lambda v: "n/a" if v is None else f"{v:.2f}"  # noqa: E731
            lines.append(f"{d:<9}{ex:>8.0%}{sum(w1)/len(w1):>9.0%}{f(kl):>11}{f(kq):>12}")
        same_risk = sum(A[i][1] == B[i][1] for i in common_ids)
        w1_share = sum(all_w1) / len(all_w1)
        lines += ["", f"All dimension scores within one point: {w1_share:.0%}",
                  f"Same overall risk: {same_risk} of {len(common_ids)} ({same_risk/len(common_ids):.0%})"]
        cal = cfg["calibration"]
        if a.records == "calibration":
            ok = w1_share >= cal["within_one_min"] and same_risk >= cal["same_risk_min"]
            lines.append(f"Calibration target (within-1 >= {cal['within_one_min']:.0%}, same risk >= {cal['same_risk_min']}): "
                         + ("MET" if ok else "NOT MET - stop, clarify anchors, repeat"))
        lines += ["", "Disagreements (record, dimension, A, B):"]
        for i in common_ids:
            for d in D:
                if A[i][0][d] != B[i][0][d]:
                    tag = "  <- differs by 2+, must be settled" if abs(A[i][0][d] - B[i][0][d]) >= 2 else ""
                    lines.append(f"  {i}  {d:<8} {A[i][0][d]}  {B[i][0][d]}{tag}")
            if A[i][1] != B[i][1]:
                lines.append(f"  {i}  RISK     {A[i][1]}  {B[i][1]}  <- risk differs, must be settled")
    report = "\n".join(lines)
    print(report)
    with open(out_path(cfg, "agreement_report"), "w", encoding="utf-8") as fh:
        fh.write(report + "\n")
    return 0


if __name__ == "__main__":
    run_main(main)
