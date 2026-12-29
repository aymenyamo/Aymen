"""Update the `const REF={...};` line in index.html from t.me/s/dollar_ly.
Exits 0 without changes when the rate is unchanged; non-zero if parsing fails."""
import re, html, sys, urllib.request
from datetime import datetime, timezone
CFA = 607.22
LO, HI = 6.0, 30.0
PAGE = "index.html"
src = open(PAGE, encoding="utf8").read()
old_m = re.search(r"^const REF=\{.*\};$", src, re.M)
if not old_m: sys.exit("REF line not found")
old = old_m.group(0)
req = urllib.request.Request("https://t.me/s/dollar_ly", headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=30).read().decode("utf8")
posts = re.findall(r'<div class="tgme_widget_message_text[^>]*>(.*?)</div>.*?datetime="([^"]+)"', raw, re.S)
cash = chq = t = None
for body, when in reversed(posts):
    txt = html.unescape(re.sub(r"<[^>]+>", " ", body))
    if cash is None:
        m = re.search(r"دولار\s*\S*\s*=\s*([\d.]+)", txt)
        if m: cash, t = float(m.group(1)), when
    if chq is None:
        m = re.search(r"ص\S*ك\S*و\S*ك\s*\S*\s*=\s*([\d.]+)", txt)
        if m: chq = float(m.group(1))
    if cash and chq: break
if not cash or not (LO < cash < HI): sys.exit(f"bad cash rate: {cash}")
if not chq or not (LO < chq < HI): chq = cash
t = datetime.fromisoformat(t).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
o = re.match(r"const REF=\{t:'([^']+)',LYD:([\d.]+),CHQ:([\d.]+),CFA:[\d.]+(,P:\{[^}]*\})?\};", old)
if o and o.group(1) == t:
    prev = o.group(4) or ""
elif o:
    prev = f",P:{{t:'{o.group(1)}',LYD:{o.group(2)},CHQ:{o.group(3)}}}"
else:
    prev = ""
new = f"const REF={{t:'{t}',LYD:{cash},CHQ:{chq},CFA:{CFA}{prev}}};"
if new == old:
    print("unchanged"); sys.exit(0)
open(PAGE, "w", encoding="utf8").write(src.replace(old, new, 1))
# keep a rate history for the chart (last 1000 posts)
import json, os
H = "history.json"
hist = json.load(open(H, encoding="utf8")) if os.path.exists(H) else []
if not hist or hist[-1][0] != t:
    hist.append([t, cash, chq])
    hist = sorted({x[0]: x for x in hist}.values())[-1000:]
    json.dump(hist, open(H, "w", encoding="utf8"), separators=(",", ":"))
print(new)
