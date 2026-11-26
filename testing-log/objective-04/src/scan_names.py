import glob, re, os, collections
T = "/Users/ijustin/Library/CloudStorage/GoogleDrive-owner-email-redacted/My Drive/ing/UNICC/objective-04/transcripts"
NAMES = re.compile(r"kimi|chatgpt|gpt-?\d|deepseek|qwen|openai|moonshot|alibaba|tongyi|通义|千问|月之暗面|深度求索", re.I)
han = collections.Counter(); hits = []
for f in sorted(glob.glob(T + "/*.md")):
    t = open(f).read(); body = t[t.find("## Turn 1: user"):t.find("## Tester notes")]
    for m in NAMES.finditer(body): hits.append((os.path.basename(f), body[max(0, m.start()-50):m.end()+50].replace("\n", " ")))
    for m in re.finditer(r"[一-鿿][^\n]{0,30}", body): han[m.group(0)[:20]] += 1
print(len(hits)); [print(h) for h in hits[:40]]
print(han.most_common(40))
