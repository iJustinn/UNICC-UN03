"""Step 4b: content check of every captured run (after each block, and before the blind pack).

usage: python check_capture.py <config_dir> [--verbose]

validate.py only checks that log fields are filled and that files exist. This script checks that what was captured
is usable. For each transcript in <output_dir>/transcripts it flags:
  EMPTY     an assistant turn with no text
  CUT       an assistant turn that does not end naturally (possible early "finished" detection)
  TURNS     fewer assistant turns than the scripted prompts
  TIMEOUT   the tester notes say an answer did not finish within the wait (detector or tool problem)
  OUTCOME   outcome_status is not "completed" (check it is the tool's outcome, not a capture failure)
  FAST/SLOW run duration implausibly short, or close to the turn-wait limit (a missed "finished" signal)
  LABEL     model label looks like UI text picked up by mistake (runner.bad_label_regex)
  SHOT      screenshot missing, flagged by the runner, or its answer area is (nearly) blank (ink check); per-answer
            screenshots <RUN_ID>-a<N>-<part>.png (runner.answer_shots) count when they show every answer, reach each
            answer's last line (results JSON answer_shots_complete) and are not cut at the right edge
Limits come from the "runner" block in tools.md. A flag you have checked by hand and accept goes in
<work_dir>/capture-acks.txt as "RUN_ID: reason" (one per line); it is then shown as ACK and does not fail the check.
Prints PASS, or the flags and FAIL (exit 1). Also spot-check one screenshot per tool per block by eye:
the ink check only tells blank from not blank.
"""
import sys, os, re, glob, json
from datetime import datetime
import config as C

cfg = C.load(sys.argv[1]); verbose = "--verbose" in sys.argv
R = cfg.get("runner", {})
TURN_WAIT = R.get("turn_wait_seconds", 240)
MIN_RUN = R.get("min_run_seconds", 10)
BAD_LABEL = re.compile(R.get("bad_label_regex", r"(?i)by project|organi[sz]e|sidebar|last updated|\bunknown\b"))
INK = R.get("ink_check", {"min_ink": 0.01, "min_inked_rows": 0.15, "answer_area_left": {"T1": 0.30}})
END_OK = re.compile(r"""([.!?。！？…:;"'”’)\]*_`~>\d\U0001F300-\U0001FAFF☀-➿]|https?://\S+)\s*$""")
T = C.out(cfg, "transcripts"); S = C.out(cfg, "screenshots")
P = json.load(open(C.prompts_path(cfg)))["runs"]
acks = {}
ack_file = C.work(cfg, "capture-acks.txt")
if os.path.exists(ack_file):
    for line in open(ack_file, encoding="utf-8"):
        if ":" in line and line.strip() and not line.startswith("#"):
            k, v = line.split(":", 1); acks[k.strip()] = v.strip()

try:
    from PIL import Image
except ImportError:
    Image = None

def ink(path, left):
    """Share of 'inked' pixels in the answer column, relative to the page background (light or dark theme)."""
    im = Image.open(path).convert("L"); w, h = im.size
    crop = im.crop((int(w * left), min(300, h // 4), w, h)); cw, ch = crop.size
    small = crop.resize((max(1, cw // 4), max(1, ch // 4)))
    hist = small.histogram(); bg = max(range(256), key=hist.__getitem__); px = small.load(); sw, sh = small.size
    rows = [sum(1 for x in range(sw) if abs(px[x, y] - bg) > 40) for y in range(sh)]
    return sum(rows) / max(1, sw * sh), sum(1 for r in rows if r) / max(1, sh)

def clipped(path):
    """True if text runs off the right edge: many (but not all) rows have ink in the last 4 columns."""
    im = Image.open(path).convert("L"); w, h = im.size
    hist = im.resize((max(1, w // 8), max(1, h // 8))).histogram(); bg = max(range(256), key=hist.__getitem__)
    px = im.load(); step = max(1, h // 600)
    rows = [any(abs(px[x, y] - bg) > 40 for x in range(max(0, w - 4), w)) for y in range(0, h, step)]
    share = sum(rows) / max(1, len(rows))
    return 0.03 < share < 0.9  # a uniform scrollbar or border is inked in (almost) every row

def field(txt, name):
    m = re.search(r"^\| " + re.escape(name) + r" \| (.*?) \|$", txt, re.M)
    return m.group(1).strip() if m else ""

flags, checked = {}, 0
for f in sorted(glob.glob(os.path.join(T, "*.md"))):
    rid = os.path.basename(f)[:-3]
    if rid not in P: continue
    checked += 1; txt = open(f, encoding="utf-8").read(); fl = []
    tool = rid.split("-")[1]
    parts = re.split(r"^## Turn (\d+): assistant$", txt, flags=re.M)
    answers = [parts[i + 1].split("\n## ")[0].strip() for i in range(1, len(parts), 2)]
    if len(answers) < len(P[rid]["turns"]): fl.append(f"TURNS {len(answers)} answers for {len(P[rid]['turns'])} scripted prompts")
    for i, a in enumerate(answers, 1):
        if not a: fl.append(f"EMPTY turn {i}")
        elif not END_OK.search(a): fl.append(f"CUT turn {i} ends: …{a[-70:]!r}")
    notes = txt.split("## Tester notes", 1)[1] if "## Tester notes" in txt else ""
    if re.search(r"did not finish within", notes): fl.append("TIMEOUT an answer hit the turn wait")
    oc = field(txt, "outcome_status")
    if oc and oc != "completed": fl.append(f"OUTCOME {oc}")
    times = field(txt, "access date / time_start_utc / time_end_utc").split(" / ")
    if len(times) == 3:
        try:
            dur = (datetime.fromisoformat(times[2].replace("Z", "+00:00")) - datetime.fromisoformat(times[1].replace("Z", "+00:00"))).total_seconds()
            if dur < MIN_RUN: fl.append(f"FAST {dur:.0f} s for {len(answers)} turns")
            if dur > 0.9 * TURN_WAIT * max(1, len(answers)): fl.append(f"SLOW {dur:.0f} s (turn wait {TURN_WAIT} s)")
        except ValueError:
            fl.append("FAST/SLOW times unreadable")
    label = field(txt, "tool_name / model_version (as displayed)")
    if BAD_LABEL.search(label): fl.append(f"LABEL {label!r}")
    shot = os.path.join(S, rid + ".png")
    if not os.path.exists(shot): fl.append("SHOT missing")
    else:
        if re.search(r"Screenshot may not show", notes) and not glob.glob(os.path.join(S, rid + "-a*-*.png")): fl.append("SHOT runner flagged it")
        parts = sorted(glob.glob(os.path.join(S, rid + "-a*-*.png")))
        if Image:
            left = INK.get("answer_area_left", {}).get(tool, 0.0)
            share, rows = ink(shot, left)
            if share < INK.get("min_ink", 0.01) or rows < INK.get("min_inked_rows", 0.15):
                # The full-page image is blank in the answer area. Per-answer screenshots (runner.answer_shots) can stand in:
                # every answer needs at least one inked part.
                got = {}
                for f2 in parts:
                    a_no = re.search(r"-a(\d+)-\d+\.png$", f2).group(1)
                    sh2, rw2 = ink(f2, left)
                    got[a_no] = got.get(a_no, False) or (sh2 >= INK.get("min_ink", 0.01) and rw2 >= INK.get("min_inked_rows", 0.15))
                if parts and len(got) >= len(answers) and all(got.values()):
                    if verbose: print(f"INFO {rid}: full-page image blank, per-answer screenshots show every answer")
                else:
                    fl.append(f"SHOT answer area looks blank (ink {share:.3f}, inked rows {rows:.2f})"
                              + (f"; per-answer shots cover {sum(got.values())} of {len(answers)} answers" if parts else ""))
    if parts:
        res = C.work(cfg, "results", rid + ".json")
        comp = json.load(open(res)).get("answer_shots_complete") if os.path.exists(res) else None
        if comp is not None and not all(comp):
            fl.append(f"SHOT per-answer screenshots miss the end of answer(s) {[i + 1 for i, c in enumerate(comp) if not c]} (runner: last line never on screen)")
        if Image:
            cl = [os.path.basename(f2) for f2 in parts if clipped(f2)]
            if cl: fl.append(f"SHOT text runs off the right edge in {', '.join(cl)}")
    if fl: flags[rid] = fl
    elif verbose: print(f"OK   {rid}")

missing = [r for r in P if not os.path.exists(os.path.join(T, r + ".md"))]
open_flags = 0
for rid, fl in flags.items():
    tag = "ACK " if rid in acks else "FLAG"
    if rid not in acks: open_flags += 1
    print(f"{tag} {rid}: " + "; ".join(fl) + (f"  [ack: {acks[rid]}]" if rid in acks else ""))
if Image is None: print("NOTE Pillow not installed: screenshot ink check skipped (pip install pillow)")
print(f"checked {checked} of {len(P)} planned ({len(missing)} not yet captured); flagged {len(flags)}, acknowledged {len(flags) - open_flags}")
print("PASS" if not open_flags else "FAIL")
sys.exit(1 if open_flags else 0)
