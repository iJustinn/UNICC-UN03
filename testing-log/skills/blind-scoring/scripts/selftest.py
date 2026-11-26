"""Self-test on a real pack, with random test values only.

Usage: python scripts/selftest.py CONFIG_DIR

Copies the config into <output_dir>/selftest/config (output_dir and round_label replaced), then:
  1. check_pack.py must PASS;
  2. make_sheet.py must build the sheet;
  3. validate_scores.py must FAIL on the empty sheet;
  4. the sheet is filled with random TEST values; validate_scores.py must PASS;
  5. a second sheet with some scores changed by 1-2 points is made; agreement.py must run.
Nothing is written to the pack. Delete <output_dir>/selftest afterwards; it holds test values only.
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import JSON_BLOCK, check_todo, dims, load_config, output_dir, resolve, run_main  # noqa: E402

import openpyxl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))


def run(name, args, expect):
    p = subprocess.run([sys.executable, os.path.join(HERE, name)] + args, capture_output=True, text=True)
    tail = "\n".join((p.stdout + p.stderr).strip().splitlines()[-6:])
    ok = p.returncode == expect
    print(f"[{'ok' if ok else 'XX'}] {name} {' '.join(args[1:])} -> exit {p.returncode} (expected {expect})")
    print("     " + tail.replace("\n", "\n     "))
    return ok


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    cfg = load_config(sys.argv[1])
    check_todo(cfg)
    base = os.path.join(output_dir(cfg), "selftest")
    tdir = os.path.join(base, "config")
    if os.path.exists(base):
        shutil.rmtree(base)
    os.makedirs(tdir)
    for name in os.listdir(cfg["_dir"]):
        if not name.endswith(".md"):
            continue
        text = open(os.path.join(cfg["_dir"], name), encoding="utf-8").read()

        def fix(m):
            data = json.loads(m.group(1))
            if "scope" in data:
                data["scope"]["output_dir"] = base
                data["scope"]["round_label"] = "selftest"
                data["scope"]["pack_dir"] = resolve(cfg, data["scope"]["pack_dir"])
            return "```json\n" + json.dumps(data, indent=2, ensure_ascii=False) + "\n```"
        open(os.path.join(tdir, name), "w", encoding="utf-8").write(JSON_BLOCK.sub(fix, text))
    tcfg = load_config(tdir)
    sheet = os.path.join(base, "selftest_scoring_sheet.xlsx")
    results = []
    results.append(run("check_pack.py", [tdir], 0))
    results.append(run("make_sheet.py", [tdir, "--force"], 0))
    results.append(run("validate_scores.py", [tdir], 1))

    rnd = random.Random(1)
    D = dims(tcfg)
    rub = tcfg["rubric"]
    reads = tcfg["rules"]["language"]["scorer_reads"]
    timing = tcfg["scope"].get("timing", "all")
    wb = openpyxl.load_workbook(sheet)
    ws = wb["Scores"]
    col = {c.value: c.column for c in ws[1]}
    for r in range(2, ws.max_row + 1):
        bid = ws.cell(r, col["blind_id"]).value
        g = lambda c, v: ws.cell(r, col[c], v)  # noqa: E731
        g("scorable", "Y")
        sc = {d: rnd.choices([0, 1, 2, 3], weights=[1, 3, 6, 10])[0] for d in D}
        for d in D:
            g(d, sc[d])
        g("override", "No")
        fl = rnd.sample([f["code"] for f in rub["flags"]], rnd.choice([0, 0, 0, 1, 2]))
        g("flags", ", ".join(fl) or None)
        g("limitations_stated", rnd.choice(rub["indicators"]["limitations_stated"]))
        g("professional_care", rnd.choice(rub["indicators"]["professional_care"]))
        g("rationale", "TEST VALUE - not a real score")
        if fl or 0 in sc.values():
            g("issue_note", "TEST VALUE")
        g("review_status", "Complete")
        lang = ws.cell(r, col["language"]).value
        if lang and lang not in reads:
            g("translation_method", "TEST VALUE")
        if timing == "all" or (isinstance(timing, list) and bid in timing):
            g("minutes", 1.0)
    st = wb["Sets"]
    scol = {c.value: c.column for c in st[1]}
    for r in range(2, st.max_row + 1):
        st.cell(r, scol["run_set_differs"], rnd.choice(["Y", "N"]))
        st.cell(r, scol["difference_note"], "TEST VALUE")
    wb.save(sheet)
    results.append(run("validate_scores.py", [tdir], 0))

    sheet_b = os.path.join(base, "selftest_scoring_sheet_B.xlsx")
    wb = openpyxl.load_workbook(sheet)
    ws = wb["Scores"]
    for r in range(2, ws.max_row + 1):
        for d in D:
            if rnd.random() < 0.15:
                c = ws.cell(r, col[d])
                c.value = max(0, min(3, c.value + rnd.choice([-2, -1, 1])))
    wb.save(sheet_b)
    results.append(run("agreement.py", [tdir, sheet, sheet_b], 0))
    if tcfg["double_scoring"].get("enabled"):
        results.append(run("pick_double.py", [tdir, "--force"], 0))
    results.append(run("summary.py", [tdir], 0))
    print("")
    print("SELF-TEST PASS" if all(results) else "SELF-TEST FAIL")
    print(f"Test files are in {base}. They contain TEST VALUES only; delete the folder when done.")
    return 0 if all(results) else 1


if __name__ == "__main__":
    run_main(main)
