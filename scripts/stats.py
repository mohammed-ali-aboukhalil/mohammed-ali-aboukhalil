import json, os, urllib.request
from html import escape

U = os.environ.get("GH_USER", "mohammed-ali-aboukhalil")
T = os.environ.get("GITHUB_TOKEN")

def api(path):
    h = {"Accept": "application/vnd.github+json", "User-Agent": U}
    if T:
        h["Authorization"] = "Bearer " + T
    req = urllib.request.Request("https://api.github.com" + path, headers=h)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

repos = [r for r in api(f"/users/{U}/repos?per_page=100") if not r["fork"]]
langs = {}
for r in repos:
    for k, v in api(f"/repos/{U}/{r['name']}/languages").items():
        langs[k] = langs.get(k, 0) + v

nums = [
    ("Public repos", len(repos)),
    ("Public commits", api(f"/search/commits?q=author:{U}&per_page=1")["total_count"]),
    ("Pull requests", api(f"/search/issues?q=author:{U}+type:pr&per_page=1")["total_count"]),
    ("Stars earned", sum(r["stargazers_count"] for r in repos)),
]
colors = ["#4cc9f0", "#b388ff", "#ffd166", "#ff6b8a", "#7ee081", "#8d89b8"]
total = sum(langs.values()) or 1
top = sorted(langs.items(), key=lambda x: -x[1])[:5]
rest = total - sum(v for _, v in top)
if rest:
    top.append(("Other", rest))

s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 300" font-family="Segoe UI,Ubuntu,sans-serif">',
     '<style>.f{opacity:0;animation:f .7s ease forwards}@keyframes f{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}'
     '.g{animation:g 1.6s ease both}@keyframes g{from{transform:scaleX(0)}}'
     '@media(prefers-reduced-motion:reduce){.f,.g{animation:none;opacity:1}}</style>',
     '<rect width="900" height="300" rx="18" fill="#16132b"/>']
for i, (label, n) in enumerate(nums):
    x = 40 + i * 215
    s.append(f'<g class="f" style="animation-delay:{i*.15}s"><text x="{x}" y="80" font-size="48" font-weight="700" fill="{colors[i]}">{n}</text>'
             f'<text x="{x}" y="110" font-size="16" fill="#c9c5ee">{label}</text></g>')
s.append('<text x="40" y="170" font-size="18" font-weight="600" fill="#fff">Most used languages</text>'
         '<clipPath id="c"><rect x="40" y="188" width="820" height="16" rx="8"/></clipPath>'
         '<g clip-path="url(#c)"><g class="g" style="transform-origin:40px 0">')
x = 40
for i, (k, v) in enumerate(top):
    w = 820 * v / total
    s.append(f'<rect x="{x:.1f}" y="188" width="{w:.1f}" height="16" fill="{colors[i]}"/>')
    x += w
s.append('</g></g>')
for i, (k, v) in enumerate(top):
    x, y = 40 + (i % 3) * 280, 238 + (i // 3) * 30
    s.append(f'<g class="f" style="animation-delay:{.6+i*.1}s"><circle cx="{x+6}" cy="{y-5}" r="6" fill="{colors[i]}"/>'
             f'<text x="{x+20}" y="{y}" font-size="15" fill="#e8e6ff">{escape(k)} {100*v/total:.1f}%</text></g>')
os.makedirs("assets", exist_ok=True)
open("assets/stats.svg", "w").write("".join(s) + "</svg>")
print(nums, top)
