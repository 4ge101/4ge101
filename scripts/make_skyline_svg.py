import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "data/contributions.json").read_text())
days = data["days"]
peak = max(d["count"] for d in days) or 1
total = sum(d["count"] for d in days)

W, H, A, B = 600, 365, 9, 4.5
X0, Y0 = 22 + 7 * A, 58
first = date.fromisoformat(days[0]["date"])
offset = (first.weekday() + 1) % 7  # Sunday = row 0
cells = [((i + offset) // 7, (i + offset) % 7, d) for i, d in enumerate(days)]
GRASS = ["#2f6b2a", "#3f8f33", "#55b141", "#74d454"]


def poly(points, fill):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polygon points="{p}" fill="{fill}"/>'


out = []
for w, r, d in sorted(cells, key=lambda c: c[0] + c[1]):  # back to front
    c = d["count"]
    h = 5 + 40 * (c / peak) ** 0.5 if c else 3
    x, y = X0 + (w - r) * A, Y0 + (w + r) * B - h
    a, b = A * 0.9, B * 0.9
    left, bottom, right = (x - a, y + b), (x, y + 2 * b), (x + a, y + b)
    down = lambda p, n: (p[0], p[1] + n)
    top = GRASS[max(1, d["level"]) - 1] if c else "#222933"
    sides = ("#6b4a2f", "#4f3622") if c else ("#171c23", "#12161c")
    if c:  # flat tile stays, block rises on top of it in date order
        fy = y + h - 3
        out.append(poly([(x, fy), (x + a, fy + b), (x, fy + 2 * b), (x - a, fy + b)], "#222933"))
        delay = 0.3 + (w * 7 + r) * 0.012
        out.append(f'<g class="k" style="animation-delay:{delay:.2f}s"><title>{d["date"]}: {c}</title>')
    else:
        out.append("<g>")
    out.append(poly([left, bottom, down(bottom, h), down(left, h)], sides[0]))
    out.append(poly([bottom, right, down(right, h), down(bottom, h)], sides[1]))
    if c:  # grass lip hanging over the dirt
        lip = min(4, h)
        out.append(poly([left, bottom, down(bottom, lip), down(left, lip)], "#3f7a2c"))
        out.append(poly([bottom, right, down(right, lip), down(bottom, lip)], "#2f5c22"))
    out.append(poly([(x, y), right, bottom, left], top) + "</g>")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>text{{font-family:ui-monospace,Menlo,Consolas,monospace;fill:#8b949e;font-size:13px}}
.n{{fill:#f0f6fc;font-size:22px;font-weight:bold}}
.k{{opacity:0;animation:k .45s ease-out forwards}}
@keyframes k{{from{{opacity:0;transform:translateY(-18px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{.k{{animation:none;opacity:1}}}}</style>
<rect width="{W}" height="{H}" rx="12" fill="#0d1117"/>
<text class="n" x="580" y="36" text-anchor="end">{total:,} blocks mined</text>
<text x="580" y="56" text-anchor="end">one block per day</text>
<text x="18" y="348">{days[0]["date"]} to {days[-1]["date"]}</text>
{"".join(out)}
</svg>'''
(ROOT / "skyline.svg").write_text(svg, encoding="utf-8")
print("wrote skyline.svg")