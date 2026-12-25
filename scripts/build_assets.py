"""Draws every image on the profile page.

Usage:
    npm pack @fontsource/anek-latin && tar xzf fontsource-anek-latin-*.tgz
    pip install fonttools brotli uharfbuzz
    python scripts/build_assets.py package/files

Text is drawn as outlines because GitHub does not load web fonts inside images.
"""
import io
import math
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "assets"

THEMES = {
    "light": dict(sky="#D9EAF7", ink="#14213D", soft="#3C4C6E", string="#5D7192",
                  roof="#B9CFE3", roof2="#9DB9D3", node="#FFFFFF", spool="#8A4B22"),
    "dark": dict(sky="#141D3C", ink="#F3F6FF", soft="#B9C5E6", string="#8593BD",
                 roof="#222E57", roof2="#2E3C6D", node="#1B2747", spool="#C98652"),
}

# name: (label, main color, second color, pattern, string color in dark mode)
KITES = {
    "interviews": ("Interviews", "#D4256B", "#FFD08A", "disc", "#F0689D"),
    "sales": ("Sales agent", "#F28C18", "#FFD978", "half", "#F7A94D"),
    "agents": ("Agent team", "#0C9A8D", "#A9E8DA", "quarters", "#3CC7B9"),
    "clinical": ("Clinical data", "#3867D6", "#C9DBFF", "cross", "#7C9FF5"),
    "content": ("Content", "#7D4CC9", "#D9C6FF", "stripes", "#AD87EC"),
}


class Face:
    def __init__(self, weight):
        font = TTFont(FONT_DIR / f"anek-latin-latin-{weight}-normal.woff2")
        font.flavor = None
        raw = io.BytesIO()
        font.save(raw)
        self.glyphs, self.order = font.getGlyphSet(), font.getGlyphOrder()
        self.upem = font["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(raw.getvalue()))

    def draw(self, text, x, y, size, fill, anchor="start"):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        k = size / self.upem
        width = sum(p.x_advance for p in buf.glyph_positions) * k
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            glyph = self.glyphs[self.order[info.codepoint]]
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y)))
            x += pos.x_advance * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


BOLD, SEMI, MEDIUM = Face(800), Face(600), Face(500)


def kite(name, s=1.0):
    """A paper fighter kite centered on 0,0."""
    _, a, b, pattern, _ = KITES[name]
    w, top, low = 60 * s, 52 * s, 62 * s
    outline = f"M0 {-top}L{w} 0L0 {low}L{-w} 0Z"
    clip = f"k-{name}"
    inner = {
        "disc": f'<circle r="{24*s}" fill="{b}"/>',
        "half": f'<path d="M0 {-top}L{w} 0L0 {low}Z" fill="{b}"/>',
        "quarters": f'<path d="M0 {-top}L{w} 0H{-w}Z" fill="{b}"/>'
                    f'<path d="M0 {-top}L{w} 0H0Z" fill="{a}"/><path d="M0 0H{w}L0 {low}Z" fill="{b}"/>',
        "cross": f'<path d="M{-9*s} {-26*s}H{9*s}V{-9*s}H{26*s}V{9*s}H{9*s}V{26*s}H{-9*s}V{9*s}H{-26*s}V{-9*s}H{-9*s}Z" fill="{b}"/>',
        "stripes": "".join(f'<rect x="{-w}" y="{y*s}" width="{2*w}" height="{11*s}" fill="{b}"/>'
                           for y in (-32, -8, 16)),
    }[pattern]
    tail = f'<path d="M0 {low-5*s}L{13*s} {low+15*s}H{-13*s}Z" fill="{a}"/>'
    ribs = (f'<path d="M0 {-top}V{low}M{-w} 0Q0 {-40*s} {w} 0" fill="none" '
            f'stroke="#14213D" stroke-opacity=".45" stroke-width="{2*s}"/>')
    return (f'<clipPath id="{clip}"><path d="{outline}"/></clipPath>{tail}'
            f'<g clip-path="url(#{clip})"><path d="{outline}" fill="{a}"/>{inner}</g>{ribs}')


def svg(w, h, title, body, css=""):
    motion = f"@media (prefers-reduced-motion:no-preference){{{css}}}" if css else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img"><title>{title}</title><style>.p{{opacity:0}}{motion}</style>{body}</svg>\n')


def rooftops(width, base, t):
    """The flat terraces and water tanks of an old city skyline."""
    back = [(0, 58), (110, 84), (205, 50), (300, 72), (430, 44), (520, 90), (610, 60), (735, 78),
            (850, 48), (960, 88), (1070, 56), (1180, 76), (1280, 76)]
    front = [(0, 30), (150, 46), (260, 24), (400, 40), (560, 28), (690, 44), (830, 26), (980, 42), (1130, 30), (1280, 30)]
    def path(steps):
        d = f"M0 {base}"
        for (x, h), (nx, _) in zip(steps, steps[1:]):
            d += f"V{base-h}H{nx}"
        return d + f"V{base}Z"
    tanks = "".join(f'<rect x="{x}" y="{base-h-18}" width="30" height="20" rx="3"/>'
                    for x, h in ((140, 84), (548, 90), (990, 88)) if x < width)
    return (f'<g fill="{t["roof"]}"><path d="{path(back)}"/>{tanks}</g>'
            f'<path d="{path(front)}" fill="{t["roof2"]}"/>')


def hero(theme, mobile):
    t = THEMES[theme]
    if mobile:
        w, h, sx, sy, s = 720, 900, 372, 822, 1.0
        spots = [(110, 500), (300, 440), (505, 470), (205, 650), (610, 640)]
        name_xy, name_size = [(44, 112), (44, 204)], 104
        lines, tag_y, tag_size, lead = ["AI engineer. I build agents and", "RAG systems that run in production."], 262, 36, 44
        label = 28
    else:
        w, h, sx, sy, s = 1280, 520, 800, 452, 1.0
        spots = [(676, 232), (800, 112), (964, 214), (1096, 96), (1196, 262)]
        name_xy, name_size = [(60, 150), (60, 248)], 112
        lines, tag_y, tag_size, lead = ["AI engineer. I build agents and", "RAG systems that run in production."], 308, 32, 42
        label = 23
    css = (f".f{{transform-origin:{sx}px {sy}px;animation:up 1.5s cubic-bezier(.2,.8,.3,1) both}}"
           f".w{{transform-origin:{sx}px {sy}px;animation:sway 7s ease-in-out infinite alternate}}"
           "@keyframes up{from{transform:scale(.08) rotate(-14deg);opacity:0}40%{opacity:1}to{transform:none}}"
           "@keyframes sway{from{transform:rotate(-1.3deg)}to{transform:rotate(1.3deg)}}"
           ".t{animation:tilt 4s ease-in-out infinite alternate}"
           "@keyframes tilt{from{transform:rotate(-5deg)}to{transform:rotate(5deg)}}"
           ".p{animation:run 4s linear infinite}"
           "@keyframes run{0%{stroke-dashoffset:4;opacity:0}8%{opacity:1}50%{opacity:1}58%,100%{stroke-dashoffset:-100;opacity:0}}")
    body = f'<clipPath id="card"><rect width="{w}" height="{h}" rx="18"/></clipPath><g clip-path="url(#card)">'
    body += f'<rect width="{w}" height="{h}" fill="{t["sky"]}"/>' + rooftops(w, h, t)
    strings = ""
    for i, (name, (x, y)) in enumerate(zip(KITES, spots)):
        text, color, _, _, dark = KITES[name]
        bow = 26 if x > sx else -26
        d = f"M{sx} {sy}Q{(x+sx)/2+bow} {(y+sy)/2+18} {x} {y}"
        pulse = dark if theme == "dark" else color
        strings += (
            f'<g class="f" style="animation-delay:{i*.16:.2f}s"><g class="w" style="animation-duration:{6+i*.9:.1f}s">'
            f'<path d="{d}" fill="none" stroke="{t["string"]}" stroke-width="1.8"/>'
            f'<path class="p" pathLength="100" d="{d}" fill="none" stroke="{pulse}" stroke-width="5" '
            f'stroke-linecap="round" stroke-dasharray="4 200" style="animation-delay:{1.8+i*.75:.2f}s"/>'
            f'<g transform="translate({x} {y})"><g class="t" style="animation-duration:{3.4+i*.5:.1f}s">{kite(name, s)}</g>'
            f'{SEMI.draw(text, 0, -66*s, label, t["ink"], "middle")}</g></g></g>')
    body += strings
    # the spool every string winds back to
    body += (f'<g transform="translate({sx} {sy})"><rect x="-44" y="-5" width="88" height="10" rx="5" fill="{t["spool"]}"/>'
             f'<rect x="-24" y="-17" width="48" height="34" rx="4" fill="#E8437F"/>'
             f'<path d="M-14 -17V17M-5 -17V17M5 -17V17M14 -17V17" stroke="#14213D" stroke-opacity=".28" stroke-width="2"/>'
             f'<rect x="-30" y="-23" width="9" height="46" rx="4" fill="{t["spool"]}"/>'
             f'<rect x="21" y="-23" width="9" height="46" rx="4" fill="{t["spool"]}"/></g>')
    for word, (x, y) in zip(("Manish", "Chaudhari"), name_xy):
        body += BOLD.draw(word, x, y, name_size, t["ink"])
    for i, line in enumerate(lines):
        body += MEDIUM.draw(line, name_xy[0][0] + 3, tag_y + i * lead, tag_size, t["soft"])
    return svg(w, h, "Manish Chaudhari, AI engineer", body + "</g>", css)


# Each flow: height, nodes {id: (x, y, width, lines)}, edges (from, to, bend[, dashed])
FLOWS = {
    "interviews": (190, {
        "a": (0, 60, 130, ["Candidate"]), "b": (190, 60, 170, ["Live interview", "engine"]),
        "c": (590, 60, 170, ["Evaluation", "service"])},
        [("a", "b", 0), ("b", "c", -56), ("b", "c", 0), ("b", "c", 56)],
        [("Three queues, side by side", 475, 172)]),
    "sales": (250, {
        "a": (0, 30, 130, ["Buyer’s", "question"]), "b": (180, 30, 150, ["Enough", "detail?"]),
        "c": (400, 30, 130, ["SQL agent"]), "d": (600, 30, 160, ["Recommended", "product"]),
        "e": (160, 170, 190, ["Ask for the", "missing specs"]), "f": (370, 170, 190, ["Catalog of 1,500+", "products"])},
        [("a", "b", 0), ("b", "c", 0), ("c", "d", 0), ("b", "e", 0), ("e", "a", 0), ("c", "f", 0)],
        [("Yes", 365, 50), ("No", 278, 136)]),
    "agents": (270, {
        "a": (0, 20, 130, ["Analysis"]), "b": (190, 20, 130, ["Planning"]), "c": (390, 0, 140, ["Frontend"]),
        "d": (390, 90, 140, ["Backend"]), "e": (610, 20, 150, ["Code review"]),
        "f": (610, 190, 150, ["Test writing"]), "g": (390, 190, 140, ["Test run"]), "h": (150, 190, 170, ["Pull request"])},
        [("a", "b", 0), ("b", "c", 0), ("b", "d", 0), ("c", "e", 0), ("d", "e", 0), ("e", "f", 0), ("f", "g", 0), ("g", "h", 0)], []),
    "clinical": (90, {
        "a": (0, 10, 120, ["Secure file", "intake"]), "b": (160, 10, 110, ["Read", "scans"]),
        "c": (310, 10, 140, ["Redact", "patient data"]), "d": (490, 10, 90, ["Index"]), "e": (620, 10, 140, ["Chat, one", "patient only"])},
        [("a", "b", 0), ("b", "c", 0), ("c", "d", 0), ("d", "e", 0)], []),
    "content": (90, {
        "a": (0, 10, 110, ["Find", "trends"]), "b": (150, 10, 110, ["Draft"]), "c": (300, 10, 120, ["SEO score"]),
        "d": (460, 10, 140, ["A person", "approves"]), "e": (640, 10, 120, ["Publish"])},
        [("a", "b", 0), ("b", "c", 0), ("c", "d", 0), ("d", "e", 0)], []),
}
NODE_H = 66


def flow(name, theme):
    t = THEMES[theme]
    height, nodes, edges, notes = FLOWS[name]
    color = KITES[name][4] if theme == "dark" else KITES[name][1]
    n = len(edges)
    cycle = max(3.2, n * .55 + 1)
    css = (f".p{{animation:run {cycle:.1f}s linear infinite}}"
           "@keyframes run{0%{stroke-dashoffset:10;opacity:0}3%{opacity:1}22%{opacity:1}26%,100%{stroke-dashoffset:-100;opacity:0}}")
    body = '<g transform="translate(2 2)">'
    for i, (src, dst, bend) in enumerate(edges):
        ax, ay, aw, _ = nodes[src]
        bx, by, bw, _ = nodes[dst]
        acx, acy, bcx, bcy = ax + aw / 2, ay + NODE_H / 2, bx + bw / 2, by + NODE_H / 2
        if ax + aw <= bx:
            p, q = (ax + aw, acy), (bx, bcy)
        elif bx + bw <= ax and abs(by - ay) < 60:
            p, q = (ax, acy), (bx + bw, bcy)
        elif bcx < ax:  # back and up to an earlier step
            p, q = (ax, acy), (bcx, by + NODE_H)
        else:
            p, q = (acx, ay + NODE_H), (bcx, by)
        if src == "e" and dst == "a":
            d, angle = f"M{p[0]} {p[1]}Q{q[0]} {p[1]} {q[0]} {q[1]+2}", -90
        elif bend:
            mid = (p[0] + q[0]) / 2
            d, angle = f"M{p[0]} {p[1]}C{p[0]+55} {p[1]+bend} {p[0]+60} {p[1]+bend} {mid} {p[1]+bend}S{q[0]-55} {q[1]+bend} {q[0]-2} {q[1]}", None
        elif abs(p[1] - q[1]) > 2 and abs(p[0] - q[0]) > 2:
            mid = (p[0] + q[0]) / 2
            d, angle = f"M{p[0]} {p[1]}C{mid} {p[1]} {mid} {q[1]} {q[0]-2} {q[1]}", 0
        else:
            d, angle = f"M{p[0]} {p[1]}L{q[0]} {q[1]}", math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
        delay = i * .55 if name != "interviews" else (0 if i == 0 else .7 + i * .12)
        body += (f'<path d="{d}" fill="none" stroke="{t["string"]}" stroke-width="2"/>'
                 f'<path class="p" pathLength="100" d="{d}" fill="none" stroke="{color}" stroke-width="6" '
                 f'stroke-linecap="round" stroke-dasharray="10 200" style="animation-delay:{delay:.2f}s"/>')
        if angle is not None:
            body += f'<path transform="translate({q[0]} {q[1]}) rotate({angle:.0f})" d="M-11 -6L0 0L-11 6Z" fill="{t["string"]}"/>'
    for x, y, w, lines in nodes.values():
        body += f'<rect x="{x}" y="{y}" width="{w}" height="{NODE_H}" rx="8" fill="{t["node"]}" stroke="{color}" stroke-width="2"/>'
        start = y + NODE_H / 2 + 7 - (len(lines) - 1) * 11
        for i, line in enumerate(lines):
            body += SEMI.draw(line, x + w / 2, start + i * 22, 20, t["ink"], "middle")
    for text, x, y in notes:
        body += MEDIUM.draw(text, x, y, 18, t["soft"], "middle")
    return svg(764, height, KITES[name][0], body + "</g>", css)


OUT.mkdir(exist_ok=True)
for theme in THEMES:
    (OUT / f"hero-{theme}.svg").write_text(hero(theme, False))
    (OUT / f"hero-{theme}-mobile.svg").write_text(hero(theme, True))
    for flow_name in FLOWS:
        (OUT / f"{flow_name}-{theme}.svg").write_text(flow(flow_name, theme))
for kite_name in KITES:
    (OUT / f"kite-{kite_name}.svg").write_text(
        svg(136, 146, KITES[kite_name][0], f'<g transform="translate(68 62)">{kite(kite_name)}</g>'))
