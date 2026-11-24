"""Objective check: is the ANSWER COLUMN of a full-page chat screenshot actually inked?
Background-relative, so it works for light (ChatGPT) and dark (DeepSeek) themes: background is the most
common grey level in the answer column; ink = pixels differing from it by >40. Missing answers (placeholders
or blank) show a near-zero ink share."""
import glob, os
from collections import Counter
from PIL import Image

def ink(path, sidebar_frac=0.30, top=300):
    im = Image.open(path).convert("L")
    w, h = im.size
    crop = im.crop((int(w * sidebar_frac), top, w, h))
    px = crop.load()
    cw, ch = crop.size
    small = crop.resize((max(1, cw // 4), max(1, ch // 4)))
    bg = Counter(small.getdata()).most_common(1)[0][0]
    rows, dark = [], 0
    step = max(1, ch // 400)
    for y in range(0, ch, step):
        n = 0
        for x in range(0, cw, 4):
            if abs(px[x, y] - bg) > 40:
                n += 1
        dark += n
        rows.append(n)
    total = max(1, (cw // 4) * len(rows))
    return w, h, bg, dark / total, sum(1 for r in rows if r > 0) / max(1, len(rows))

for f in sorted(glob.glob("output/screenshots/*.png")):
    w, h, bg, frac, inked = ink(f)
    verdict = "MISSING ANSWERS" if (frac < 0.01 or inked < 0.15) else "answers visible"
    print(f"{os.path.basename(f):24s} {w}x{h:<6d} bg={bg:<3d} ink={frac:.4f} inked_rows={inked:.2f}  -> {verdict}")
