INK, CREAM, YELLOW, BLUE, PINK = "#17120f", "#fff8e3", "#ffd23f", "#2ec4f0", "#ff4d7a"


def frame(w, h, title, body, extra=""):
    rays = "".join(f'<path d="M{w} 0L{-w} {i * 90 - 60}V{i * 90 - 15}Z"/>' for i in range(12))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>text{{font-family:Arial,Helvetica,sans-serif;fill:{INK};font-size:12px}}
.h{{font:italic 900 22px Arial,sans-serif;fill:#fff;stroke:{INK};stroke-width:4px;paint-order:stroke}}{extra}
.sh{{animation:sh 3s ease-in-out infinite}}@keyframes sh{{0%{{transform:translateX(0)}}35%,100%{{transform:translateX({w + 220}px)}}}}
@media (prefers-reduced-motion:reduce){{.sh{{display:none}}}}</style>
<defs><pattern id="d" width="8" height="8" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#e8c9a0"/></pattern>
<clipPath id="c"><rect width="{w}" height="{h}"/></clipPath></defs>
<rect width="{w}" height="{h}" fill="{CREAM}"/><g clip-path="url(#c)" fill="{BLUE}" opacity=".13">{rays}</g>
<rect width="{w}" height="{h}" fill="url(#d)"/>
<rect x="3" y="3" width="{w - 6}" height="42" fill="{YELLOW}" stroke="{INK}" stroke-width="3"/>
<text class="h" x="16" y="33">{title}</text>
{body}
<g clip-path="url(#c)"><g class="sh" fill="#fff"><path opacity=".35" d="M-50 0h45l-60 {h}h-45z"/><path opacity=".5" d="M5 0h10l-60 {h}h-10z"/></g></g>
<rect x="3" y="3" width="{w - 6}" height="{h - 6}" fill="none" stroke="{INK}" stroke-width="5"/></svg>'''