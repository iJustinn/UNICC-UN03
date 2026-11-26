"""Draw the double-scoring sample with a fixed seed.

Usage: python scripts/pick_double.py CONFIG_DIR [--sheet FILE] [--force]

Sample = a random share (double_scoring.random_fraction of all scorable records, rounded up), drawn
with double_scoring.seed from the scorable records sorted by blind_id, leaving out the calibration
records unless double_scoring.exclude_calibration is false, plus every record whose recomputed
risk in the first scorer's sheet is in double_scoring.include_risk. Writes double_scoring.sample_file.
"""
import argparse
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import (check_todo, dims, load_config, out_name, output_dir, read_sheet,  # noqa: E402
                    risk_level, run_main, to_int)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--sheet")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    cfg = load_config(a.config)
    check_todo(cfg)
    ds = cfg["double_scoring"]
    if not ds.get("enabled"):
        print("Double scoring is disabled in double-scoring.md (enabled: false). Nothing drawn.")
        return 0
    out = os.path.join(output_dir(cfg), ds["sample_file"])
    if os.path.exists(out) and not a.force:
        print(f"REFUSED: {out} exists. The sample is drawn once; use --force only with the scorer's approval.")
        return 1
    sheet = a.sheet or out_name(cfg, "scoring_sheet")
    sheet = sheet if os.path.isabs(sheet) else os.path.join(output_dir(cfg), sheet)
    rows = read_sheet(sheet, cfg)
    D = dims(cfg)
    scorable, risk = [], {}
    for r in rows:
        bid = str(r.get("blind_id") or "").strip()
        if not bid or str(r.get("scorable") or "").strip().upper() != "Y":
            continue
        scorable.append(bid)
        sc = {d: to_int(r.get(d)) for d in D}
        if all(isinstance(v, int) for v in sc.values()):
            risk[bid] = risk_level(cfg, sc, str(r.get("override") or "").strip() == "Yes")
    scorable.sort()
    n = math.ceil(ds["random_fraction"] * len(scorable))
    # Calibration records were already scored by the second scorer, so a second score there is not independent.
    calib = set(cfg.get("calibration", {}).get("records", [])) if ds.get("exclude_calibration", True) else set()
    pool = [b for b in scorable if b not in calib]
    rnd = random.Random(ds["seed"]).sample(pool, min(n, len(pool))) if n else []
    must = [b for b in scorable if risk.get(b) in ds["include_risk"]]
    missing_risk = [b for b in scorable if b not in risk]
    if missing_risk:
        print(f"WARN: {len(missing_risk)} records have no complete scores yet, so their risk is unknown. "
              "Run this after the first scorer has finished.")
    sample = {}
    for b in rnd:
        sample[b] = "random"
    for b in must:
        sample[b] = sample.get(b, "") + ("; " if b in sample else "") + f"risk {risk[b]}"
    with open(out, "w", encoding="utf-8") as f:
        f.write("blind_id,reason\n")
        for b in sorted(sample):
            f.write(f"{b},{sample[b]}\n")
    print(f"Drew {len(rnd)} random (seed {ds['seed']}, fraction {ds['random_fraction']}, calibration records excluded: {len(calib)}) + "
          f"{len(must)} {'/'.join(ds['include_risk'])} = {len(sample)} records -> {out}")
    return 0


if __name__ == "__main__":
    run_main(main)
