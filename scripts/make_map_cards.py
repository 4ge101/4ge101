import json
import math
import os
import urllib.error
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
USER = "4ge101"
PICKS = ["miso", "ResuceLink", "MarsBond"]  # change to your favourites (max 4)
COLORS = {"TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Rust": "#dea584",
          "HTML": "#e34c26", "CSS": "#663399", "Makefile": "#427819", "Python": "#3572a5",
          "C": "#8a8a8a", "C++": "#f34b7d", "Shell": "#89e051"}


def get(url):
    headers = {"User-Agent": USER}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100")
         if not r["fork"] and r["name"] != USER]
for r in repos:
    try:
        r["langs"] = list(get(r["languages_url"]))
    except urllib.error.HTTPError as e:  # rate limit: fall back to main language
        print("main language only for", r["name"], e.code)
        r["langs"] = [r["language"]] if r["language"] else []


def color(lang):
    return COLORS.get(lang, "#8b949e")


def node(x, y, radius, fill, title, sub, i):
    return (f'<g class="p" style="animation-delay:{0.3 + i * 0.15:.2f}s">'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{radius + 5:.0f}" fill="{fill}" opacity=".18"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{radius:.0f}" fill="{fill}"/>'
            f'<text class="b" x="{x:.0f}" y="{y + radius + 18:.0f}">{escape(title)}</text>'
            f'<text x="{x:.0f}" y="{y + radius + 32:.0f}">{escape(sub)}</text></g>')


def line(a, b, stroke):
    return f'<path d="M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}" stroke="{stroke}" opacity=".45"/>'


def save(name, heading, h, body):
    (ROOT / name).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" width="490" height="{h}" viewBox="0 0 490 {h}">
<style>text{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#8b949e;font-size:11px;text-anchor:middle}}
.b{{fill:#f0f6fc;font-weight:bold;font-size:12px}}.h{{fill:#f0f6fc;font-weight:bold;font-size:18px;text-anchor:start}}
.p{{opacity:0;animation:p .5s ease forwards}}@keyframes p{{to{{opacity:1}}}}</style>
<rect width="490" height="{h}" rx="10" fill="#11181a"/>
<text class="h" x="20" y="32">{heading}</text>
{body}</svg>''', encoding="utf-8")
    print("wrote", name)


# languages: circle size = number of repos using it
count = {}
for r in repos:
    for lang in r["langs"]:
        count[lang] = count.get(lang, 0) + 1
top = sorted(count.items(), key=lambda kv: -kv[1])[:8]
lines, nodes = [], []
for i, (lang, c) in enumerate(top):
    angle = 2 * math.pi * i / len(top) - math.pi / 2
    x, y = 245 + 180 * math.cos(angle), 225 + 135 * math.sin(angle)
    lines.append(line((245, 225), (x, y), color(lang)))
    nodes.append(node(x, y, 10 + 18 * c / top[0][1], color(lang), lang,
                      f"{c} repo{'s' if c > 1 else ''}", i))
centre = '<circle cx="245" cy="225" r="30" fill="#000"/><text class="b" x="245" y="229">sami</text>'
save("languages.svg", "What I build with", 420, "".join(lines + nodes) + centre)

# projects: lines join projects that share a language
best = ([r for n in PICKS for r in repos if r["name"] == n] if PICKS
        else sorted(repos, key=lambda r: (-r["stargazers_count"], r["name"]))[:4])
spots = [(130, 100), (360, 120), (120, 240), (350, 260)]
lines, nodes = [], []
for i, (r, (x, y)) in enumerate(zip(best, spots)):
    for other, spot in zip(best[:i], spots):
        shared = [l for l in r["langs"] if l in other["langs"]]
        if shared:
            lines.append(line((x, y), spot, color(shared[0])))
    nodes.append(node(x, y, 30, color(r["language"]), r["name"],
                      f'{r["language"] or "no language"}, ★ {r["stargazers_count"]}', i))
save("projects.svg", "Best projects", 340, "".join(lines + nodes))
print("picked:", [r["name"] for r in best])