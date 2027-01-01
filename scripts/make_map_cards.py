import json
import math
import os
import urllib.error
import urllib.request
from html import escape
from pathlib import Path

from comic import INK, frame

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
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{radius + 5:.0f}" fill="#fff" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{radius:.0f}" fill="{fill}"/>'
            f'<text class="b" x="{x:.0f}" y="{y + radius + 18:.0f}">{escape(title)}</text>'
            f'<text x="{x:.0f}" y="{y + radius + 32:.0f}">{escape(sub)}</text></g>')


def line(a, b, stroke):
    return f'<path d="M{a[0]:.0f} {a[1]:.0f}L{b[0]:.0f} {b[1]:.0f}" stroke="{stroke}" stroke-width="4"/>'


def save(name, heading, h, body):
    css = (".b{font-weight:900;font-style:italic;font-size:13px}text{text-anchor:middle}.h{text-anchor:start}"
           ".p{animation:p .5s both}@keyframes p{from{opacity:0}}")
    (ROOT / name).write_text(frame(490, h, heading.upper(), body, css), encoding="utf-8")
    print("wrote", name)


# every language; circle size = number of repos using it
count = {}
for r in repos:
    for lang in r["langs"]:
        count[lang] = count.get(lang, 0) + 1
top = sorted(count.items(), key=lambda kv: -kv[1])
lines, nodes = [], []
for i, (lang, c) in enumerate(top):
    angle = 2 * math.pi * i / len(top) - math.pi / 2
    far = 1 if len(top) < 9 or i % 2 == 0 else .62  # two rings when crowded
    x, y = 360 + 295 * far * math.cos(angle), 295 + 180 * far * math.sin(angle)
    d = f"M360 295Q{(360 + x) / 2 + (y - 295) * .18:.0f} {(295 + y) / 2 - (x - 360) * .18:.0f} {x:.0f} {y:.0f}"
    lines.append(f'<path class="l" pathLength="1" d="{d}" stroke="{color(lang)}" style="animation-delay:{i * .12:.2f}s"/>'
                 f'<circle r="4" fill="{INK}" opacity="0"><animateMotion path="{d}" dur="2.4s" begin="{1 + i * .2:.1f}s" repeatCount="indefinite"/>'
                 f'<set attributeName="opacity" to="1" begin="{1 + i * .2:.1f}s"/></circle>')
    nodes.append(node(x, y, 12 + 18 * c / top[0][1], color(lang), lang, f"{c} repo{'s' if c > 1 else ''}", i))
centre = ('<circle cx="360" cy="295" r="38" fill="#ffd23f" stroke="#17120f" stroke-width="4"/>'
          '<text class="b" x="360" y="300">sami</text>')
css = (".b{font-weight:900;font-style:italic;font-size:13px}text{text-anchor:middle}.h{text-anchor:start}"
       ".p{animation:p .5s both}@keyframes p{from{opacity:0}}"
       ".l{fill:none;stroke-width:5;stroke-dasharray:1;animation:l .9s ease-out both}@keyframes l{from{stroke-dashoffset:1}}")
(ROOT / "languages.svg").write_text(
    frame(720, 540, "LANGUAGES I BUILD WITH", "".join(lines) + centre + "".join(nodes), css), encoding="utf-8")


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