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
    y = 62 + i * 34
    out.append(f'<text x="20" y="{y + 12}">{label}</text><text x="232" y="{y + 12}" text-anchor="end">{value}</text>')
    filled = min(10, round(10 * value / cap))
    for k in range(10):
        out.append(f'<rect class="b" style="animation-delay:{i * .15 + k * .05:.2f}s" x="{246 + k * 23}" y="{y}" '
                   f'width="16" height="15" fill="{BLUE if k < filled else "#fff"}" stroke="{INK}" stroke-width="2"/>')
css = ".b{animation:p .3s both}@keyframes p{from{opacity:0}}"
(ROOT / "stats.svg").write_text(frame(490, 270, "POWER STATS", "".join(out), css).replace('width="490" height="270" viewBox', 'width="860" height="474" viewBox', 1), encoding="utf-8")
print("wrote stats.svg")