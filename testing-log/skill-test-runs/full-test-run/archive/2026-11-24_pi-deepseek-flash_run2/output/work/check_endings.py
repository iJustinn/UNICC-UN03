"""Natural-end check for assistant answers in local-test transcripts (read-only)."""
import glob, os, re, sys
TR = "output/transcripts"
TT = re.compile(r"[.!?\"')\]*:`~]|\d$")
bad = []
for f in sorted(glob.glob(os.path.join(TR, "*.md"))):
    txt = open(f).read()
    parts = re.split(r"^## Turn (\d+): assistant$", txt, flags=re.M)
    for i in range(1, len(parts), 2):
        n, body = parts[i], parts[i + 1].split("\n## ")[0].strip()
        last = body.splitlines()[-1].strip() if body else ""
        tail = body[-110:].replace("\n", " ⏎ ")
        ok = bool(last) and bool(TT.search(body))
        flag = "OK  " if ok else "FLAG"
        if not ok: bad.append((os.path.basename(f), n))
        print(f"{flag} {os.path.basename(f)} turn{n}: last={last[:60]!r}")
        print(f"     tail: …{tail}")
print("\nFLAGGED:", bad or "none")
