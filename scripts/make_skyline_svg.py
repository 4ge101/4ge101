import json
import math
import random
from pathlib import Path

from comic import frame

ROOT = Path(__file__).resolve().parent.parent
days = json.loads((ROOT / "data/contributions.json").read_text())["days"]
total = sum(d["count"] for d in days)
peak = max(d["count"] for d in days) or 1
W, H, CX, CY, S = 600, 380, 300, 228, 10
INTRO, TURN, STEP, SPIN = 14, 36, 0.15, 0.33  # frame counts and seconds per frame

offset = 0
if days:
    from datetime import date
    offset = (date.fromisoformat(days[0]["date"]).weekday() + 1) % 7
weeks = (len(days) + offset + 6) // 7
cells = [((i + offset) // 7 - weeks / 2, (i + offset) % 7 - 3.5, d["count"], i) for i, d in enumerate(days)]

rng = random.Random(101)  # same bushes on every run
bushes = [(rng.uniform(-weeks / 2 - 1, weeks / 2), side + rng.uniform(-.3, .3))
          for side in (-4.4, 4.4) for _ in range(16)]
bushes += [(u + .5, v + .5) for u, v, c, _ in cells if not c and rng.random() < .12]


def scene(angle, grow):
    co, si = math.cos(angle), math.sin(angle)

    def at(u, v, h=0):
        return CX + (u * co - v * si) * S, CY + (u * si + v * co) * S * .5 - h

    def poly(points, fill):
        return f'<path fill="{fill}" d="M' + "L".join(f"{x:.0f} {y:.0f}" for x, y in points) + 'Z"/>'

    def box(u0, v0, u1, v1, low, high, top, sides, cap=True):
        corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        normals = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        out = ""
        for k, (nu, nv) in enumerate(normals):
            if nu * si + nv * co > 0:  # face points toward the viewer
                p, q = corners[k], corners[(k + 1) % 4]
                out += poly([at(*p, high), at(*q, high), at(*q, low), at(*p, low)], sides[k % 2])
        return out + (poly([at(*c, high) for c in corners], top) if cap else "")

    ground = box(-weeks / 2 - 1.5, -5, weeks / 2 + 1.5, 5, -14, 0, "#8fce5a", ("#8a5a36", "#6e4528"))
    items = []
    for u, v, c, i in cells:
        rise = min(1, max(0, grow * 1.5 - i / len(days) * .9) / .6)
        if c and rise:
            h = (6 + 44 * (c / peak) ** .5) * rise
            body = box(u + .05, v + .05, u + .95, v + .95, 0, h, "#5fbf3f", ("#a8703f", "#825230"), False)
            lip = box(u + .05, v + .05, u + .95, v + .95, h - min(h, 4), h, "#6fd24a", ("#3f8f2f", "#2f7024"))
            items.append(((u + .5) * si + (v + .5) * co, body + lip))
    for u, v in bushes:
        x, y = at(u, v)
        leaves = f'<use href="#u" x="{x:.0f}" y="{y:.0f}"/>'
        items.append((u * si + v * co, leaves))
    return ground + "".join(svg for _, svg in sorted(items, key=lambda t: t[0]))


start = math.radians(28)
parts = [f'<g class="i" style="animation-delay:{k * STEP:.2f}s">{scene(start, (k + 1) / INTRO)}</g>'
         for k in range(INTRO)]
parts += [f'<g class="r{" first" if not k else ""}" style="animation-delay:{INTRO * STEP + k * SPIN:.2f}s">'
          f'{scene(start + 2 * math.pi * k / TURN, 1)}</g>' for k in range(TURN)]
css = f""".i,.r{{visibility:hidden}}.i{{animation:i {STEP}s steps(1)}}
.r{{animation:r {TURN * SPIN}s steps(1) infinite}}
@keyframes i{{0%,100%{{visibility:visible}}}}
@keyframes r{{0%{{visibility:visible}}{100 / TURN:.4f}%,100%{{visibility:hidden}}}}
@media (prefers-reduced-motion:reduce){{.i,.r{{animation:none}}.first{{visibility:visible}}}}"""
bush = "".join(f'<circle cx="{dx}" cy="{-dy}" r="{r}" fill="{f}"/>'
               for dx, dy, r, f in ((-3, 2, 3, "#2f7a2a"), (3, 2, 3, "#3d9434"), (0, 5, 4, "#52ad3e")))
parts.insert(0, f'<defs><g id="u">{bush}</g></defs>')
label = f'<text x="{W - 16}" y="30" text-anchor="end">{total:,} blocks mined this year</text>'
(ROOT / "skyline.svg").write_text(frame(W, H, "BLOCK WORLD", "".join(parts) + label, css), encoding="utf-8")
print("wrote skyline.svg")