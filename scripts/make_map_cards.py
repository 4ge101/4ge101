import base64
import json
import math
import os
import textwrap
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
    spots.append((355 + 300 * d * math.cos(a), 175 + 108 * d * math.sin(a)))
lines, nodes, last = [], [], {}
for i, (r, (x, y)) in enumerate(zip(shown, spots)):
    lang = r["language"]
    lines.append(f'<path d="M355 175L{x:.0f} {y:.0f}" stroke="{INK}" opacity=".18"/>')
    if lang in last:
        px, py = last[lang]
        d = f"M{px:.0f} {py:.0f}Q355 175 {x:.0f} {y:.0f}"
        lines.append(f'<path class="l" pathLength="1" d="{d}" stroke="{color(lang)}" style="animation-delay:{i * .1:.1f}s"/>'
                     f'<circle r="2.5" fill="{color(lang)}"><animateMotion path="{d}" dur="3s" repeatCount="indefinite"/></circle>')
    last[lang] = (x, y)
    size = 22 if r["stargazers_count"] > 1 else 17 if r["stargazers_count"] else 11
    name = r["name"] if len(r["name"]) < 18 else r["name"][:16] + "…"
    nodes.append(f'<g class="p" style="animation-delay:{i * .1:.1f}s"><circle cx="{x:.0f}" cy="{y:.0f}" r="{size + 4}" fill="{color(lang)}" opacity=".2"/>'
                 f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{size}" fill="{color(lang)}" stroke="{INK}" stroke-width="2.5"/>{logo(lang, x, y, size * 1.15)}'
                 f'<text x="{x:.0f}" y="{y + size + 12:.0f}" text-anchor="middle">{escape(name)}</text></g>')
try:
    face = base64.b64encode(fetch(f"https://github.com/{USER}.png?size=96")).decode()
    centre = ('<clipPath id="a"><circle cx="355" cy="175" r="28"/></clipPath>'
              f'<image href="data:image/png;base64,{face}" x="327" y="147" width="56" height="56" clip-path="url(#a)"/>')
except OSError:
    centre = '<circle cx="355" cy="175" r="28" fill="#000"/><text x="355" y="179" text-anchor="middle">sami</text>'
legend = ""
for i, (lang, c) in enumerate(sorted(count.items(), key=lambda kv: -kv[1])):
    x, y = 730, 36 + i * 28
    legend += (f'<rect x="{x}" y="{y}" width="18" height="18" rx="4" fill="{color(lang)}"/>{logo(lang, x + 9, y + 9, 12)}'
               f'<text x="{x + 24}" y="{y + 13}">{escape(lang)} {c}</text>')
H = max(330, 50 + 28 * len(count))
body = f'<g transform="translate(0 26)">{"".join(lines)}{"".join(nodes)}{centre}{legend}</g>'
css = ("text{font-weight:bold;font-size:10px}.l{fill:none;stroke-width:3;stroke-dasharray:1;animation:l 1.2s both}"
       "@keyframes l{from{stroke-dashoffset:1}}.p{animation:p .5s both}@keyframes p{from{opacity:0}}")
(ROOT / "languages.svg").write_text(frame(860, H + 30, "LANGUAGES I BUILD WITH", body, css), encoding="utf-8")

# projects: stacked cards, each one drops onto the pile
best = [r for n in PICKS for r in repos if r["name"] == n]
cards = ""
for i, r in enumerate(best):
    x, y, lang = 24 + i * 266, 64 + i * 8, r["language"]
    about = textwrap.wrap(r.get("description") or "No description yet", 28)[:2]
    cards += (f'<g class="k" style="animation-delay:{i * .4:.1f}s">'
              f'<rect x="{x + 6}" y="{y + 6}" width="280" height="126" fill="{INK}"/>'
              f'<rect x="{x}" y="{y}" width="280" height="126" fill="#fff" stroke="{INK}" stroke-width="4"/>'
              f'<rect x="{x}" y="{y}" width="62" height="126" fill="{color(lang)}" stroke="{INK}" stroke-width="4"/>'
              f'{logo(lang, x + 31, y + 40, 34)}'
              f'<text class="n" x="{x + 74}" y="{y + 32}">{escape(r["name"])}</text>'
              + "".join(f'<text x="{x + 74}" y="{y + 60 + k * 17}">{escape(t)}</text>' for k, t in enumerate(about))
              + f'<text x="{x + 74}" y="{y + 112}">★ {r["stargazers_count"]}  {escape(lang or "")}</text></g>')
css = (".n{font:italic 900 19px Arial,sans-serif}.k{animation:k .6s cubic-bezier(.3,1.5,.5,1) both}"
       "@keyframes k{from{opacity:0;transform:translateY(-40px)}}")
(ROOT / "projects.svg").write_text(frame(860, 220, "BEST PROJECTS", cards, css), encoding="utf-8")
print("wrote languages.svg and projects.svg", sorted(count))