import json
from datetime import date
from pathlib import Path

from comic import BLUE, INK, frame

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


rows = [  # label, value, full bar
    ("CONTRIBUTIONS", total, 1000),
    ("CURRENT STREAK", size(current) if current else 0, 100),
    ("LONGEST STREAK", size(longest) if longest else 0, 100),
    ("ACTIVE DAYS", active, n),
    (f"BEST DAY ({fmt(best).upper()})", counts[best], 30),
    ("PER ACTIVE DAY", round(total / active, 1) if active else 0, 10),
]
out = []
for i, (label, value, cap) in enumerate(rows):
    x, y = 20 + (i % 2) * 231, 62 + (i // 2) * 150
    filled = min(10, round(10 * value / cap))
    bars = "".join(f'<rect x="{x + 14 + k * 19}" y="{y + 104}" width="15" height="16" stroke="{INK}" stroke-width="2" '
                   f'fill="{BLUE if k < filled else "#fff"}"/>' for k in range(10))
    out.append(f'<g class="b" style="animation-delay:{i * .15:.2f}s"><rect x="{x + 5}" y="{y + 5}" width="219" height="136" fill="{INK}"/>'
               f'<rect x="{x}" y="{y}" width="219" height="136" fill="#fff" stroke="{INK}" stroke-width="3"/>'
               f'<rect x="{x}" y="{y}" width="219" height="30" fill="{"#ff4d7a" if i % 3 == 0 else "#ffd23f"}" stroke="{INK}" stroke-width="3"/>'
               f'<text x="{x + 110}" y="{y + 20}" text-anchor="middle" style="font-weight:900">{label}</text>'
               f'<text class="h" x="{x + 110}" y="{y + 84}" text-anchor="middle" style="font-size:46px">{value}</text>{bars}</g>')
css = ".b{animation:p .5s both}@keyframes p{from{opacity:0;transform:translateY(14px)}}"
(ROOT / "stats.svg").write_text(frame(490, 548, "POWER STATS", "".join(out), css), encoding="utf-8")
print("wrote stats.svg")