import json
import math
import random
from datetime import date
from pathlib import Path

from comic import frame

ROOT = Path(__file__).resolve().parent.parent
days = json.loads((ROOT / "data/contributions.json").read_text())["days"]
total = sum(d["count"] for d in days)
peak = max(d["count"] for d in days) or 1
offset = (date.fromisoformat(days[0]["date"]).weekday() + 1) % 7
weeks = (len(days) + offset + 6) // 7
rng = random.Random(101)
co, si = math.cos(.49), math.sin(.49)
items = []


def at(u, v, h=0):
    return 430 + (u * co - v * si) * 14, 196 + (u * si + v * co) * 7 - h


def poly(points, fill):
    return f'<path fill="{fill}" d="M' + "L".join(f"{x:.0f} {y:.0f}" for x, y in points) + 'Z"/>'


def box(u, v, du, dv, low, high, top, front, side):
    a, b, c, d = (u, v), (u + du, v), (u + du, v + dv), (u, v + dv)
    out = ""
    for p, q, fill in ((b, c, side), (c, d, front)):
        out += poly([at(*p, high), at(*q, high), at(*q, low), at(*p, low)], fill)
    return out + poly([at(*k, high) for k in (a, b, c, d)], top)


def bush(u, v):
    x, y = at(u, v)
    leaves = "".join(f'<circle cx="{x + dx:.0f}" cy="{y - dy:.0f}" r="{r}" fill="{f}"/>'
                     for dx, dy, r, f in ((-3, 2, 3, "#2f7a2a"), (3, 2, 3, "#3d9434"), (0, 5, 4, "#52ad3e")))
    return f'<g class="s" style="animation-delay:-{rng.uniform(0, 3):.1f}s">{leaves}</g>'


for i, d in enumerate(days):
    u, v, c = (i + offset) // 7 - weeks / 2, (i + offset) % 7 - 3.5, d["count"]
    depth = (u + .5) * si + (v + .5) * co
    if c:
        h = 6 + 44 * (c / peak) ** .5
        block = (box(u, v, .9, .9, 0, h - 4, "#5fbf3f", "#a8703f", "#825230")
                 + box(u, v, .9, .9, h - 4, h, "#6fd24a", "#3f8f2f", "#2f7024"))
        if c == peak:
            x, y = at(u + .45, v + .45, h + 10)
            block += f'<circle class="t" cx="{x:.0f}" cy="{y:.0f}" r="4" fill="#ffd23f" stroke="#17120f"/>'
        items.append((depth, f'<g class="k" style="animation-delay:{.2 + i * .01:.2f}s"><g class="j" style="animation-delay:{4.6 + (i + offset) // 7 * .07:.2f}s">{block}</g></g>'))
    elif rng.random() < .1:
        items.append((depth, bush(u + .5, v + .5)))
for side in (-4.4, 4.4):
    for _ in range(16):
        u = rng.uniform(-weeks / 2 - 1, weeks / 2)
        items.append((u * si + side * co, bush(u, side)))

ground = box(-weeks / 2 - 1.5, -5, weeks + 3, 10, -14, 0, "#8fce5a", "#8a5a36", "#6e4528")
clouds = "".join(f'<g class="c" style="animation-delay:-{n * 13}s"><path fill="#fff" stroke="#17120f" stroke-width="2" '
                 f'd="M0 {y}h50v-8h-10v-8h-26v8h-14z"/></g>' for n, y in enumerate((62, 92, 50)))
css = """.j{animation:j 4s ease-in-out infinite}@keyframes j{0%,16%,100%{transform:translateY(0)}8%{transform:translateY(-12px)}12%{transform:translateY(0)}14%{transform:translateY(-3px)}}
.k{animation:k .6s cubic-bezier(.3,1.6,.5,1) both}@keyframes k{from{opacity:0;transform:translateY(-70px)}}
.s{animation:s 3s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:50% 100%}
@keyframes s{from{transform:skewX(-7deg)}to{transform:skewX(7deg)}}
.c{animation:c 40s linear infinite}@keyframes c{from{transform:translateX(-60px)}to{transform:translateX(880px)}}
.t{animation:t 1s infinite alternate}@keyframes t{to{opacity:.2}}
@media (prefers-reduced-motion:reduce){.k,.j,.s,.c,.t{animation:none}}"""
body = (clouds + ground + "".join(s for _, s in sorted(items, key=lambda t: t[0]))
        + f'<text x="844" y="326" text-anchor="end">{total:,} blocks mined. Click to rotate.</text>')
(ROOT / "skyline.svg").write_text(frame(860, 340, "BLOCK WORLD", body, css), encoding="utf-8")

PAGE = """<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Block World</title>
<style>body{margin:0;background:#fff8e3;font:900 italic 18px Arial;text-align:center}
canvas{width:100%;height:85vh;touch-action:none;cursor:grab}</style>
<p>Drag to rotate</p><canvas></canvas>
<script>
const days=__DAYS__,off=__OFF__,weeks=__WEEKS__,peak=__PEAK__;
const cv=document.querySelector('canvas'),g=cv.getContext('2d');
let angle=.49,last=null;
function draw(){
 const W=cv.width=cv.clientWidth,H=cv.height=cv.clientHeight,s=W/62,c=Math.cos(angle),n=Math.sin(angle);
 const at=(u,v,h)=>[W/2+(u*c-v*n)*s,H/2+(u*n+v*c)*s*.5-h*s/10];
 const poly=(p,f)=>{g.beginPath();p.forEach(q=>g.lineTo(...q));g.fillStyle=f;g.fill()};
 function box(u,v,du,dv,lo,hi,top,a,b){
  const k=[[u,v],[u+du,v],[u+du,v+dv],[u,v+dv]],nm=[[0,-1],[1,0],[0,1],[-1,0]];
  nm.forEach(([x,y],i)=>{if(x*n+y*c>0){const p=k[i],q=k[(i+1)%4];
   poly([at(...p,hi),at(...q,hi),at(...q,lo),at(...p,lo)],i%2?b:a)}});
  poly(k.map(p=>at(...p,hi)),top)}
 box(-weeks/2-1.5,-5,weeks+3,10,-14,0,'#8fce5a','#8a5a36','#6e4528');
 days.map((d,i)=>[Math.floor((i+off)/7)-weeks/2,(i+off)%7-3.5,d])
  .filter(d=>d[2]).sort((a,b)=>a[0]*n+a[1]*c-b[0]*n-b[1]*c)
  .forEach(([u,v,count])=>{const h=6+44*Math.sqrt(count/peak);
   box(u,v,.9,.9,0,h-4,'#5fbf3f','#a8703f','#825230');
   box(u,v,.9,.9,h-4,h,'#6fd24a','#3f8f2f','#2f7024')});
}
cv.onpointerdown=e=>{last=e.clientX;cv.setPointerCapture(e.pointerId)};
cv.onpointermove=e=>{if(last!==null){angle+=(e.clientX-last)*.01;last=e.clientX;draw()}};
cv.onpointerup=cv.onpointercancel=()=>last=null;
onresize=draw;draw();
</script>"""
for key, value in (("DAYS", json.dumps([d["count"] for d in days])), ("OFF", offset), ("WEEKS", weeks), ("PEAK", peak)):
    PAGE = PAGE.replace(f"__{key}__", str(value))
(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs/index.html").write_text(PAGE, encoding="utf-8")
print("wrote skyline.svg and docs/index.html")