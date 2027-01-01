import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "data/contributions.json").read_text())
days = data["days"]
counts = [d["count"] for d in days]
n = len(days)

runs, start = [], None  # (first index, last index) of each streak
for i, c in enumerate(counts + [0]):
    if c and start is None:
        start = i
    elif not c and start is not None:
        runs.append((start, i - 1))
        start = None
size = lambda r: r[1] - r[0] + 1
longest = max(runs, key=size, default=None)
# today may still be empty, so a streak ending yesterday still counts
current = runs[-1] if runs and runs[-1][1] >= n - 2 else None
total, active = sum(counts), sum(1 for c in counts if c)
best = max(range(n), key=counts.__getitem__)


def fmt(i):
    d = date.fromisoformat(days[i]["date"])
    return f"{d:%b} {d.day}"


W, H, LEFT, ROW = 490, 500, 54, 62
per = -(-n // 4)
step = (W - LEFT - 16) / per
out = []
for row in range(4):
    chunk = range(row * per, min(n, (row + 1) * per))
    hi, lo = 70 + row * ROW, 104 + row * ROW
    path, x = f"M{LEFT} {lo}", LEFT
    for i in chunk:
        y = hi if counts[i] else lo
        path += f"V{y}H{x + step:.2f}"
        x += step
    if longest:
        s, e = max(longest[0], chunk[0]), min(longest[1], chunk[-1])
        if s <= e:
            out.append(f'<rect x="{LEFT + (s - chunk[0]) * step:.1f}" y="{hi - 6}" '
                       f'width="{(e - s + 1) * step:.1f}" height="46" fill="#ffb000" opacity=".16"/>')
    out.append(f'<text x="14" y="{lo - 12}">{fmt(chunk[0])}</text>')
    out.append(f'<path class="w" pathLength="1" style="animation-delay:{row * 0.9}s" d="{path}"/>')

stats = [
    ("current streak", f"{size(current) if current else 0} d"),
    ("longest streak (amber)", f"{size(longest) if longest else 0} d"),
    ("active days", f"{active} / {n}"),
    ("contributions", f"{total:,}"),
    (f"best day, {fmt(best)}", str(counts[best])),
    ("per active day", f"{total / active if active else 0:.1f}"),
]
for i, (label, value) in enumerate(stats):
    x, y = 24 + (i % 3) * 156, 350 + (i // 3) * 64
    out.append(f'<text x="{x}" y="{y}">{label}</text><text class="v" x="{x}" y="{y + 28}">{value}</text>')

duty = round(100 * active / n)
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<style>text{{font-family:ui-monospace,Menlo,Consolas,monospace;fill:#8b949e;font-size:11px}}
.t{{fill:#f0f6fc;font-size:15px}} .v{{fill:#f0f6fc;font-size:24px;font-weight:bold}}
.w{{fill:none;stroke:#3fb950;stroke-width:1.4;stroke-dasharray:1;stroke-dashoffset:1;animation:d .9s linear forwards}}
@keyframes d{{to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion:reduce){{.w{{animation:none;stroke-dashoffset:0}}}}</style>
<rect width="{W}" height="{H}" rx="6" fill="#11181a" stroke="#263235"/>
<text class="t" x="14" y="28">CH1: did sami code today?</text>
<text x="{W - 14}" y="28" text-anchor="end">duty cycle {duty}%</text>
<text x="14" y="46">high = yes, low = no. 1 sample per day</text>
<path d="M14 320H{W - 14}" stroke="#263235" stroke-dasharray="3 4"/>
{"".join(out)}
<text x="24" y="480">trigger: rising edge on first commit of the day</text>
</svg>'''
(ROOT / "stats.svg").write_text(svg, encoding="utf-8")
print("wrote stats.svg")