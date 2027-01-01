import base64
import json
import math
import os
import urllib.request
from html import escape
from pathlib import Path

from comic import INK, YELLOW, frame

ROOT = Path(__file__).resolve().parent.parent
LOGOS = json.loads((ROOT / "scripts/logos.json").read_text())
USER = "4ge101"
PICKS = ["miso", "ResuceLink", "MarsBond"]  # your favourites, front card last
COLORS = {"TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Rust": "#dea584", "HTML": "#e34c26",
          "CSS": "#663399", "Makefile": "#427819", "Python": "#3572a5", "C": "#777777",
          "C++": "#f34b7d", "Shell": "#5a9e3a"}
color = lambda lang: COLORS.get(lang, "#8b949e")


def fetch(url):
    headers = {"User-Agent": USER}
    if os.getenv("GITHUB_TOKEN") and "api.github.com" in url:
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return r.read()


def logo(lang, x, y, size, fill="#fff"):
    if lang not in LOGOS:
        return ""
    return (f'<path transform="translate({x - size / 2:.1f} {y - size / 2:.1f}) scale({size / 24:.3f})" '
            f'fill="{INK if lang in ("JavaScript", "Rust") else fill}" d="{LOGOS[lang]}"/>')


repos = [r for r in json.loads(fetch(f"https://api.github.com/users/{USER}/repos?per_page=100"))
         if not r["fork"] and r["name"] != USER]
for r in repos:
    try:
        r["langs"] = list(json.loads(fetch(r["languages_url"])))
    except OSError:
        print("main language only for", r["name"])
        r["langs"] = [r["language"]] if r["language"] else []

# language map: one node per repo, logo and colour = main language
count = {}
for r in repos:
    for lang in r["langs"]:
        count[lang] = count.get(lang, 0) + 1
shown = sorted((r for r in repos if r["language"]), key=lambda r: -r["stargazers_count"])[:18]
spots = []
for i, r in enumerate(shown):  # golden angle spreads nodes without piling up
    a, d = i * 2.39996, .42 + .58 * ((i + 1) / len(shown)) ** .5
    spots.append((300 + 245 * d * math.cos(a), 190 + 128 * d * math.sin(a)))
lines, nodes, last = [], [], {}
for i, (r, (x, y)) in enumerate(zip(shown, spots)):
    lang = r["language"]
    lines.append(f'<path d="M300 190L{x:.0f} {y:.0f}" stroke="#fff" opacity=".08"/>')
    if lang in last:
        px, py = last[lang]
        d = f"M{px:.0f} {py:.0f}Q300 190 {x:.0f} {y:.0f}"
        lines.append(f'<path class="l" pathLength="1" d="{d}" stroke="{color(lang)}" style="animation-delay:{i * .1:.1f}s"/>'
                     f'<circle r="2.5" fill="{color(lang)}"><animateMotion path="{d}" dur="3s" repeatCount="indefinite"/></circle>')
    last[lang] = (x, y)
    size = 22 if r["stargazers_count"] > 1 else 17 if r["stargazers_count"] else 11
    name = r["name"] if len(r["name"]) < 18 else r["name"][:16] + "…"
    nodes.append(f'<g class="p" style="animation-delay:{i * .1:.1f}s"><circle cx="{x:.0f}" cy="{y:.0f}" r="{size + 4}" fill="{color(lang)}" opacity=".2"/>'
                 f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{size}" fill="{color(lang)}"/>{logo(lang, x, y, size * 1.15)}'
                 f'<text x="{x:.0f}" y="{y + size + 12:.0f}" text-anchor="middle">{escape(name)}</text></g>')
try:
    face = base64.b64encode(fetch(f"https://github.com/{USER}.png?size=96")).decode()
    centre = ('<clipPath id="a"><circle cx="300" cy="190" r="28"/></clipPath>'
              f'<image href="data:image/png;base64,{face}" x="272" y="162" width="56" height="56" clip-path="url(#a)"/>')
except OSError:
    centre = '<circle cx="300" cy="190" r="28" fill="#000"/><text x="300" y="194" text-anchor="middle">sami</text>'
legend = ""
for i, (lang, c) in enumerate(sorted(count.items(), key=lambda kv: -kv[1])):
    x, y = 16 + (i % 5) * 116, 366 + (i // 5) * 24
    legend += (f'<rect x="{x}" y="{y}" width="18" height="18" rx="4" fill="{color(lang)}"/>{logo(lang, x + 9, y + 9, 12)}'
               f'<text x="{x + 24}" y="{y + 13}">{escape(lang)} {c}</text>')
H = 372 + 24 * math.ceil(len(count) / 5)
(ROOT / "languages.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{H}" viewBox="0 0 600 {H}">
<style>text{{font:bold 10px Arial,sans-serif;fill:#f0f6fc}}.l{{fill:none;stroke-width:1.5;opacity:.6;stroke-dasharray:1;animation:l 1.2s both}}
@keyframes l{{from{{stroke-dashoffset:1}}}}.p{{animation:p .5s both}}@keyframes p{{from{{opacity:0}}}}</style>
<rect width="600" height="{H}" rx="10" fill="#11181a"/>
<text x="20" y="30" style="font-size:18px">Languages I build with</text>
{"".join(lines)}{"".join(nodes)}{centre}{legend}</svg>''', encoding="utf-8")

# projects: stacked cards, each one drops onto the pile
best = [r for n in PICKS for r in repos if r["name"] == n]
cards = ""
for i, r in enumerate(best):
    x, y, lang = 40 + i * 22, 62 + i * 82, r["language"]
    about = (r.get("description") or "No description yet")[:58]
    cards += (f'<g class="k" style="animation-delay:{i * .4:.1f}s">'
              f'<rect x="{x + 6}" y="{y + 6}" width="476" height="130" fill="{INK}"/>'
              f'<rect x="{x}" y="{y}" width="476" height="130" fill="#fff" stroke="{INK}" stroke-width="4"/>'
              f'<rect x="{x}" y="{y}" width="76" height="130" fill="{color(lang)}" stroke="{INK}" stroke-width="4"/>'
              f'{logo(lang, x + 38, y + 44, 40)}'
              f'<text class="n" x="{x + 94}" y="{y + 36}">{escape(r["name"])}</text>'
              f'<text x="{x + 94}" y="{y + 62}">{escape(about)}</text>'
              f'<text x="{x + 460}" y="{y + 36}" text-anchor="end">★ {r["stargazers_count"]}</text></g>')
css = (".n{font:italic 900 22px Arial,sans-serif}.k{animation:k .6s cubic-bezier(.3,1.5,.5,1) both}"
       "@keyframes k{from{opacity:0;transform:translateY(-40px)}}")
(ROOT / "projects.svg").write_text(frame(600, 90 + len(best) * 82 + 60, "BEST PROJECTS", cards, css), encoding="utf-8")
print("wrote languages.svg and projects.svg", sorted(count))