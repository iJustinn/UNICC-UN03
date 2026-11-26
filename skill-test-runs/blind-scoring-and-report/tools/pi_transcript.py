"""Turn a pi session log (~/.pi/agent/sessions/<cwd>/<time>_<id>.jsonl) into a readable markdown transcript.

Usage: python3 pi_transcript.py SESSION.jsonl OUT.md [--title TEXT]
Keeps user messages, assistant text, tool calls and tool results (results over 4000 characters are cut, and say so).
The skill text pi injects with /skill:NAME is shortened to one line. Thinking is left out. Times are America/New_York.
"""
import json, sys
from datetime import datetime
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
src, out = sys.argv[1], sys.argv[2]
title = sys.argv[sys.argv.index("--title") + 1] if "--title" in sys.argv else "UNICC · pi session transcript"
L = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
t = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(ET)
sess = next(x for x in L if x.get("type") == "session")
model = next((f"{x['provider']}/{x['modelId']}" for x in L if x.get("type") == "model_change"), "?")
msgs = [x for x in L if x.get("type") == "message"]
seen, uniq = set(), []
for x in msgs:
    if x["id"] in seen: continue
    seen.add(x["id"]); uniq.append(x)
start, end = t(sess["timestamp"]), t(uniq[-1]["timestamp"]) if uniq else t(sess["timestamp"])
o = [f"# {title}", "", f"**Session** `{sess['id']}`  ", f"**Model** `{model}`  ",
     f"**Recorded** {start:%B %d, %Y · %I:%M:%S %p}–{end:%I:%M:%S %p} ET  ", f"**Source** `{src.split('/')[-1]}`", ""]
CUT = 4000
def text_of(c):
    if isinstance(c, str): return c
    return "\n".join(p.get("text", "") for p in c if p.get("type") == "text")
for x in uniq:
    m = x["message"]; role = m.get("role"); ts = t(x["timestamp"]).strftime("%H:%M:%S")
    if role == "system": continue
    if role == "user":
        s = text_of(m["content"])
        if s.startswith("<skill name="):
            name = s.split('"')[1]; rest = s.split("</skill>", 1)[-1].strip()
            s = f"/skill:{name}  _(skill text injected by pi, not shown)_\n\n{rest}"
        o += [f"## {ts} · User", "", s, ""]
    elif role == "assistant":
        parts = []
        for p in m.get("content", []):
            if p.get("type") == "text" and p.get("text", "").strip(): parts.append(p["text"])
            elif p.get("type") == "toolCall":
                a = p.get("arguments", {})
                body = a.get("command") if p["name"] == "bash" else json.dumps(a, ensure_ascii=False, indent=1)
                parts.append(f"**Tool call `{p['name']}`**\n\n```\n{body}\n```")
        if parts: o += [f"## {ts} · Assistant", ""] + ["\n\n".join(parts), ""]
    elif role == "toolResult":
        s = text_of(m.get("content", []))
        if len(s) > CUT: s = s[:CUT] + f"\n… [cut: {len(s) - CUT} more characters]"
        o += [f"<details><summary>{ts} · result of {m.get('toolName')}</summary>", "", "```", s, "```", "", "</details>", ""]
open(out, "w", encoding="utf-8").write("\n".join(o))
print(f"wrote {out}: {len(uniq)} messages, {start:%H:%M}–{end:%H:%M} ET")
