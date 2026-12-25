"""Draws every image on the profile page, in the style of Warli painting.

Usage:
    npm pack @fontsource/anek-latin && tar xzf fontsource-anek-latin-*.tgz
    pip install fonttools brotli uharfbuzz
    python scripts/build_assets.py package/files

Text is drawn as outlines because GitHub does not load web fonts inside images.
The yellow dot is always the message moving through the system.
"""
import io
import math
import random
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "assets"
RICE, TURMERIC = "#FBF1E0", "#FFC02E"
WALLS = {"light": ("#96351F", "#84290F"), "dark": ("#3A1610", "#4D2015")}  # day wall, night wall


class Face:
    def __init__(self, weight):
        font = TTFont(FONT_DIR / f"anek-latin-latin-{weight}-normal.woff2")
        font.flavor = None
        raw = io.BytesIO()
        font.save(raw)
        self.glyphs, self.order = font.getGlyphSet(), font.getGlyphOrder()
        self.upem = font["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(raw.getvalue()))

    def draw(self, text, x, y, size, anchor="start", fill=RICE):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        k = size / self.upem
        width = sum(p.x_advance for p in buf.glyph_positions) * k
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=num)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            glyph = self.glyphs[self.order[info.codepoint]]
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y)))
            x += pos.x_advance * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") or "0"


BOLD, SEMI, MEDIUM = Face(800), Face(600), Face(500)


# ---------- the Warli vocabulary: triangles, circles and lines ----------

def line(d, w=3, extra=""):
    return f'<path d="{d}" fill="none" stroke="{RICE}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def fill(d):
    return f'<path d="{d}" fill="{RICE}"/>'


ARMS = {
    "link": "M-14 -79L-25 -62M14 -79L25 -62",
    "give": "M14 -79L30 -66L42 -72M-14 -79L-22 -62L-14 -52",
    "carry": "M-14 -79L-19 -97L-9 -108M14 -79L19 -97L9 -108",
    "down": "M-14 -79L-23 -60L-20 -46M14 -79L23 -60L20 -46",
    "point": "M14 -79L34 -88M-14 -79L-24 -62L-15 -50",
    "play": "M-14 -79L2 -66L12 -62M14 -79L24 -70L16 -58",
}


def person(x, y, s=1.0, arms="down", bun=False, flip=False, walk=False, delay=0.0, extra=""):
    """A figure of two triangles, standing with its feet at x,y."""
    if walk:
        legs = (f'<g class="l1" style="animation-delay:{delay:.2f}s">{line("M-5 -29L-8 -14L-4 0L4 0")}</g>'
                f'<g class="l2" style="animation-delay:{delay:.2f}s">{line("M5 -29L8 -14L6 0L14 0")}</g>')
    else:
        legs = line("M-6 -29L-9 -14L-7 0L1 0M6 -29L9 -14L8 0L16 0")
    hair = f'<circle cx="-9" cy="-101" r="4.5" fill="{RICE}"/>' if bun else ""
    body = (f'<circle cx="0" cy="-94" r="8.5" fill="{RICE}"/>{hair}' + line("M0 -86V-80")
            + fill("M-15 -80H15L0 -53Z") + fill("M0 -56L14 -28H-14Z") + line(ARMS[arms]) + legs + extra)
    return (f'<g transform="translate({num(x)} {num(y)}) scale({-s if flip else s} {s})">'
            f'<g class="b" style="animation-delay:{delay:.2f}s">{body}</g></g>')


def hut(x, y, w, h, door=True):
    """Thatched hut with a hatched roof."""
    roof = h * .5
    out = fill(f"M{x-w*.62} {y-h+roof}L{x} {y-h}L{x+w*.62} {y-h+roof}Z")
    left, right, top = x - w / 2, x + w / 2, y - h + roof
    out += line(f"M{left} {top}V{y}H{right}V{top}")
    n = int(w // 13)
    d = ""
    for i in range(n):
        cx = left + (i + .5) * w / n
        if not door or abs(cx - x) > w * .19:
            d += f"M{num(cx-4)} {top+9}L{num(cx+4)} {y-6}M{num(cx+4)} {top+9}L{num(cx-4)} {y-6}"
    out += line(d, 1.6)
    if door:
        out += line(f"M{x-w*.15} {y}V{y-h*.33}H{x+w*.15}V{y}", 2.4)
    return out


def tree(x, y, h, seed=1):
    r = random.Random(seed)
    out = line(f"M{x} {y}V{y-h}", 3)
    d = ""
    for i in range(7):
        t = .3 + i * .11
        ln = h * (.42 - abs(t - .55) * .35)
        for side in (-1, 1):
            bx, by = x + side * ln, y - h * t - ln * .75
            d += f"M{x} {num(y-h*t)}L{num(bx)} {num(by)}"
            for k in (.35, .6, .85):
                px, py = x + side * ln * k, y - h * t - ln * .75 * k
                d += f"M{num(px)} {num(py)}l{num(side*7)} {num(1+r.random()*2)}M{num(px)} {num(py)}l{num(side*1)} -8"
    return out + line(d, 1.7)


def palm(x, y, h):
    d = f"M{x} {y}Q{x+8} {y-h/2} {x} {y-h}"
    fronds = ""
    for a in (-165, -130, -90, -50, -15, 15, 165):
        ex, ey = x + 34 * math.cos(math.radians(a)), y - h + 26 * math.sin(math.radians(a)) + 6
        fronds += f"M{x} {y-h}Q{num((x+ex)/2)} {num(min(y-h,ey)-8)} {num(ex)} {num(ey)}"
    return line(d, 4) + line(fronds, 3)


def hills(width, base, peaks):
    """The Sahyadri range, as rows of hatched triangles."""
    out = ""
    for x, h, w in peaks:
        if x - w > width:
            continue
        d = f"M{x-w} {base}L{x} {base-h}L{x+w} {base}"
        for i in range(1, int(h // 13)):
            y = base - h + i * 13
            half = w * (i * 13) / h
            d += "M" + "L".join(f"{num(x-half+j*9)} {num(y+(5 if j % 2 else 0))}" for j in range(int(half * 2 // 9) + 1))
        out += line(d, 1.8, 'opacity=".55"')
    return out


def band(width, y, up=True):
    """Painted border: a row of small triangles between two lines."""
    d, k = "", 1 if up else -1
    n = round(width / 20)
    step = width / n
    for i in range(n):
        d += f"M{num(i*step+2)} {y}h{num(step-4)}l{num(-(step-4)/2)} {-11*k}Z"
    return fill(d) + line(f"M0 {y+5*k}H{width}M0 {y-16*k}H{width}", 2)


def sun(x, y, r):
    rays = "".join(f"M{num(x+(r+7)*math.cos(a))} {num(y+(r+7)*math.sin(a))}L{num(x+(r+19)*math.cos(a))} {num(y+(r+19)*math.sin(a))}"
                   for a in (i * math.tau / 20 for i in range(20)))
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{RICE}" stroke-width="3"/><circle cx="{x}" cy="{y}" r="{r*.55}" fill="{RICE}"/>' + line(rays, 2.6)


def moon(x, y, r):
    stars = "".join(f'<circle cx="{x+a}" cy="{y+b}" r="2.4" fill="{RICE}"/>' for a, b in ((-60, 14), (48, -20), (66, 26), (-38, -26)))
    return fill(f"M{x} {y-r}A{r} {r} 0 1 0 {x+r} {y+r*.2}A{r*.8} {r*.8} 0 1 1 {x} {y-r}Z") + stars


def birds(x, y):
    return line("".join(f"M{x+a} {y+b}l8 6l8 -6" for a, b in ((0, 0), (28, -12), (52, 4))), 2.2)


def pot(x, y, s=1.0):
    return (f'<g transform="translate({num(x)} {num(y)}) scale({s})">' + fill("M-6 -20H6L4 -16Q14 -12 12 -5Q9 0 0 0Q-9 0 -12 -5Q-14 -12 -4 -16Z")
            + f'<path d="M-10 -8L-5 -4L0 -8L5 -4L10 -8" fill="none" stroke="#84290F" stroke-width="1.8"/></g>')


def page(x, y, hidden=False):
    d = "M0 0H24V30H0Z"
    rows = ("M5 8H19M5 15H19M5 22H14")
    cover = f'<rect x="3.5" y="4.5" width="17" height="8" fill="{RICE}"/>' if hidden else ""
    return f'<g transform="translate({x} {y})">{line(d, 2.2)}{line(rows, 2)}{cover}</g>'


def ox_cart(x, y):
    ox = (fill("M0 -44L34 -26L0 -16Z") + fill("M66 -46L30 -28L66 -16Z") + fill("M62 -46L84 -40L66 -32Z")
          + line("M76 -44Q74 -58 84 -62M80 -43Q86 -54 94 -54M4 -20L2 0M12 -22L14 0M56 -20L54 0M64 -20L67 0M0 -42Q-9 -34 -7 -22", 2.6))
    spokes = "".join(f"M-46 -19L{num(-46+18*math.cos(a))} {num(-19+18*math.sin(a))}" for a in (i * math.tau / 8 for i in range(8)))
    cart = (f'<circle cx="-46" cy="-19" r="18" fill="none" stroke="{RICE}" stroke-width="3"/>' + line(spokes, 1.8)
            + line("M-82 -38H-2L64 -44M-80 -38V-58M-66 -38V-58M-52 -38V-58M-38 -38V-58M-24 -38V-58M-84 -58H-20", 2.6))
    return f'<g transform="translate({x} {y})">{ox}{cart}</g>'


def dot(d, begin, run, cycle, extra=""):
    """The message. Visible while it runs, hidden for the rest of the cycle."""
    return (f'<path class="m" pathLength="100" d="{d}" fill="none" stroke="{TURMERIC}" stroke-width="15" stroke-linecap="round" '
            f'stroke-dasharray=".01 300" {extra}><animate attributeName="stroke-dashoffset" dur="{cycle}s" repeatCount="indefinite" '
            f'keyTimes="0;{begin/cycle:.3f};{(begin+run)/cycle:.3f};1" values="0;0;-100;-100"/>'
            f'<animate attributeName="opacity" dur="{cycle}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="0;{max(begin/cycle,.001):.3f};{(begin+run)/cycle:.3f}" values="0;1;0"/></path>')


CSS = (".m{opacity:0}@media (prefers-reduced-motion:reduce){.m{display:none}}"
       "@media (prefers-reduced-motion:no-preference){"
       ".b{animation:b .9s ease-in-out infinite alternate}@keyframes b{to{transform:translateY(-3px)}}"
       ".l1,.l2{transform-origin:0 -29px;animation:l 1s ease-in-out infinite alternate}.l2{animation-direction:alternate-reverse}"
       "@keyframes l{from{transform:rotate(-16deg)}to{transform:rotate(16deg)}}"
       ".run{animation:run 5s linear infinite}@keyframes run{from{transform:translateX(0)}to{transform:translateX(150px)}}%s}")


def svg(w, h, title, body, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{title}</title><style>{CSS % css}</style><clipPath id="card"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
            f'<g clip-path="url(#card)">{body}</g></svg>\n')


def wall(w, h, theme, seed=3):
    """Mud wall with faint brush strokes."""
    base, stroke = WALLS[theme]
    r = random.Random(seed)
    d = ""
    for _ in range(int(w * h / 5200)):
        x, y = r.random() * w, r.random() * h
        d += f"M{num(x)} {num(y)}q{num(20+r.random()*30)} {num(r.random()*14-7)} {num(50+r.random()*60)} {num(r.random()*10-5)}"
    return f'<rect width="{w}" height="{h}" fill="{base}"/><path d="{d}" fill="none" stroke="{stroke}" stroke-width="7" stroke-linecap="round" opacity=".55"/>'


# ---------- the opening scene: a tarpa dance ----------

def dance(cx, cy, s):
    r0, r1, turns = 84 * s, 208 * s, 1.42
    fs, gap = .68 * s, 37 * s
    k = (r1 - r0) / (turns * math.tau)
    a, spots = 0.0, []
    while a < turns * math.tau:
        spots.append((a, r0 + k * a))
        a += gap / (r0 + k * a + 20 * s)
    figures = ""
    for i, (a, r) in enumerate(spots):
        deg = math.degrees(a) - 60
        figures += (f'<g transform="rotate({num(deg)})"><g class="in" style="animation-delay:{i*.06:.2f}s">'
                    f'<g transform="translate({num(r)} 0) rotate(90)">{person(0, 0, fs, "link", bun=i % 2 == 0, delay=-(i % 4)*.45)}</g></g></g>')
    hand = 62 * fs
    pts = [(r + hand, math.radians(math.degrees(a) - 60)) for a, r in spots]
    path = "M" + "L".join(f"{num(r*math.cos(t))} {num(r*math.sin(t))}" for r, t in pts)
    ring = f'<g class="spin">{figures}{dot(path, .5, 11, 12)}</g>'
    horn = (line("M12 -63Q34 -56 44 -34", 6) + line("M44 -36Q52 -18 48 2", 10) + fill("M36 -2L58 -6L62 12L34 14Z")
            + f'<circle cx="24" cy="-60" r="8" fill="{RICE}"/>')
    player = person(-14 * s, 46 * s, 1.0 * s, "play", extra=horn)
    return f'<g transform="translate({cx} {cy})">{ring}{player}</g>'


def hero(theme, mobile):
    sky = sun if theme == "light" else moon
    css = (".spin{animation:s 80s linear infinite}@keyframes s{to{transform:rotate(360deg)}}"
           ".in{animation:in .5s ease-out both}@keyframes in{from{opacity:0}to{opacity:1}}")
    if mobile:
        w, h = 720, 1130
        body = wall(w, h, theme) + band(w, 24, False) + band(w, h - 10)
        body += BOLD.draw("Manish", 40, 150, 112) + BOLD.draw("Chaudhari", 40, 248, 112)
        body += MEDIUM.draw("AI engineer. I build agents and", 43, 308, 37) + MEDIUM.draw("RAG systems that run in production.", 43, 354, 37)
        body += sky(610, 120, 30)
        base = h - 36
        body += hills(w, base, [(90, 100, 120), (640, 110, 120)]) + dance(360, 662, 1.06)
        body += line(f"M0 {base}H{w}", 3) + hut(110, base, 104, 104) + palm(205, base, 100) + tree(655, base, 112, 4)
        body += person(300, base, .74, "carry", bun=True, walk=True, extra=pot(0, -106)) + person(360, base, .74, "carry", bun=True, walk=True, delay=.4, extra=pot(0, -106))
        body += person(480, base, .74, "down", walk=True, delay=.2)
    else:
        w, h = 1280, 620
        body = wall(w, h, theme) + band(w, 24, False) + band(w, h - 10)
        base = h - 36
        body += hills(w, base, [(90, 104, 130), (300, 136, 160), (520, 92, 120), (1215, 120, 130)])
        body += BOLD.draw("Manish", 58, 172, 122) + BOLD.draw("Chaudhari", 58, 278, 122)
        body += MEDIUM.draw("AI engineer. I build agents and", 62, 340, 34) + MEDIUM.draw("RAG systems that run in production.", 62, 384, 34)
        body += sky(1196, 110, 28) + birds(1130, 210)
        body += dance(908, 306, .9)
        body += line(f"M0 {base}H{w}", 3) + hut(92, base, 108, 108) + palm(182, base, 96) + hut(262, base, 84, 84)
        for i, x in enumerate((372, 428, 484)):
            body += person(x, base, .74, "carry", bun=True, walk=True, delay=i * .35, extra=pot(0, -106))
        body += tree(600, base, 108, 4) + tree(1212, base, 128, 9) + person(1140, base, .7, "point", flip=True)
    return svg(w, h, "Manish Chaudhari, AI engineer", body, css)


# ---------- one scene per system ----------

W, H, GROUND = 764, 300, 218


def labels(items, size=22):
    out = ""
    for x, lines in items:
        for i, text in enumerate(lines):
            out += SEMI.draw(text, x, GROUND + 34 + i * 24, size, "middle")
    return out


def hops(points, lift=34):
    d = f"M{points[0][0]} {points[0][1]}"
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        d += f"Q{(x1+x2)/2} {min(y1,y2)-lift} {x2} {y2}"
    return d


def interviews():
    out = "".join(person(x, GROUND, .95, "give" if x == 120 else "down", bun=x == 76, delay=i * .2) for i, x in enumerate((32, 76, 120)))
    out += hut(254, GROUND, 116, 128) + person(338, GROUND, .9, "give")
    lanes = [88, 150, GROUND]
    for i, y in enumerate(lanes):
        if y != GROUND:
            out += line(f"M384 {y}H586", 2)
        out += f'<g class="run" style="animation-delay:{-i*1.6}s">{person(396, y, .5, "give", walk=True, delay=i*.3)}</g>'
    out += person(640, GROUND, .95, "give", flip=True, bun=True) + person(716, GROUND, .95, "point", flip=True)
    out += page(664, 128) + page(664, 88)
    out += dot(hops([(158, 146), (338, 150), (376, 150)]), 0, 2.2, 6)
    out += "".join(dot(f"M376 150Q386 {y-34} 410 {y-34}H570Q590 {y-34} 600 150", 2.3 + i * .25, 2.2, 6) for i, y in enumerate(lanes))
    return out + labels([(76, ["Candidates"]), (258, ["Live", "interview"]), (486, ["Three queues", "side by side"]), (680, ["Scoring"])])


def sales():
    out = person(70, GROUND, 1.05, "give") + person(262, GROUND, 1.05, "give", flip=False, bun=True) + tree(166, GROUND, 74, 2)
    x, y, w, h = 470, GROUND, 180, 176
    out += fill(f"M{x-112} {y-h+58}L{x} {y-h}L{x+112} {y-h+58}Z") + line(f"M{x-w/2} {y-h+58}V{y}H{x+w/2}V{y-h+58}M{x-w/2} {y-60}H{x+w/2}")
    out += "".join(pot(x - 66 + i * 33, row, .95) for row in (y - 62, y - 3) for i in range(5))
    out += person(690, GROUND, 1.05, "carry", extra=pot(0, -106, 1.3))
    out += line("M252 84Q168 30 84 84", 2.2, 'stroke-dasharray="2 9"') + line("M96 70L82 86L102 90", 2.6)
    out += SEMI.draw("“Which phase?”", 170, 36, 22, "middle", TURMERIC)
    out += dot(hops([(114, 142), (240, 142)]), 0, 1, 8) + dot("M252 84Q168 30 84 84", 1.3, 1.2, 8)
    out += dot(hops([(114, 142), (240, 142)]), 2.8, 1, 8) + dot(hops([(306, 142), (404, 146), (470, 146), (536, 146), (690, 96)]), 4, 3, 8)
    return out + labels([(70, ["Buyer asks"]), (262, ["Agent checks,", "asks back"]), (470, ["Looks up", "1,500+ products"]), (690, ["Recommends"])])


def agents():
    names = [["Analysis"], ["Planning"], ["Frontend"], ["Backend"], ["Review"], ["Write", "tests"], ["Run", "tests"]]
    xs = [44 + i * 91 for i in range(7)]
    out = "".join(person(x, GROUND, 1.0, "give", bun=i % 2 == 1, delay=i * .13) for i, x in enumerate(xs))
    gx = 706
    out += line(f"M{gx-30} {GROUND}V{GROUND-128}M{gx+30} {GROUND}V{GROUND-128}", 5) + line(f"M{gx-44} {GROUND-128}H{gx+44}", 5)
    out += fill("".join(f"M{gx-40+i*16} {GROUND-124}h14l-7 16Z" for i in range(5))) + fill(f"M{gx-44} {GROUND-134}L{gx} {GROUND-160}L{gx+44} {GROUND-134}Z")
    out += moon(380, 52, 20) + birds(120, 54)
    out += dot(hops([(x + 36, 144) for x in xs] + [(gx, 170), (752, 170)], 46), .2, 6.4, 7.4)
    return out + labels([(x, n) for x, n in zip(xs, names)] + [(gx, ["Pull", "request"])], 20)


def clinical():
    out = person(66, GROUND, 1.0, "carry", walk=True, extra=page(-12, -138))
    out += person(206, GROUND, 1.0, "give") + page(250, 126)
    out += person(356, GROUND, 1.0, "point", bun=True) + page(398, 114, True) + line("M390 131L402 122", 4)
    out += hut(520, GROUND, 104, 140, False)
    out += line(f"M612 {GROUND}V104Q680 40 748 104V{GROUND}", 3.4) + person(652, GROUND, .9, "give") + person(716, GROUND, .9, "down", flip=True, bun=True)
    out += dot(hops([(66, 92), (250, 140), (410, 128), (520, 150), (652, 140), (700, 146)]), .2, 5.6, 6.8)
    return out + labels([(66, ["Files arrive"]), (212, ["Reads", "scans"]), (366, ["Hides", "names"]), (520, ["Indexes"]), (680, ["One patient", "at a time"])])


def content():
    out = person(62, GROUND, 1.0, "give") + "".join(f'<circle cx="{104+i*9}" cy="{170+i*13}" r="2.6" fill="{RICE}"/>' for i in range(4))
    for i, h in enumerate((34, 58, 82)):
        x = 172 + i * 34
        d = f"M{x} {GROUND}V{GROUND-h}" + "".join(f"M{x} {GROUND-j}l-11 -9M{x} {GROUND-j}l11 -9" for j in range(12, h, 14))
        out += line(d, 2.6)
    out += person(338, GROUND, 1.0, "point", bun=True) + line(f"M382 {GROUND}V104M374 104H390M374 132H390M374 160H390M374 188H390", 2.6)
    out += person(476, GROUND, 1.0, "carry", extra=pot(0, -106, 1.2)) + ox_cart(652, GROUND) + sun(700, 58, 18) + birds(250, 56)
    out += dot(hops([(100, 150), (240, 130), (366, 130), (476, 92), (608, 150)], 40), .2, 5, 6.2)
    return out + labels([(62, ["Finds", "trends"]), (206, ["Drafts"]), (352, ["Scores", "SEO"]), (478, ["A person", "approves"]), (650, ["Publishes"])])


SCENES = {"interviews": interviews, "sales": sales, "agents": agents, "clinical": clinical, "content": content}
ICONS = {
    "interviews": lambda: person(24, 60, .5, "give") + person(48, 60, .5, "give", flip=True),
    "sales": lambda: pot(36, 58, 1.9),
    "agents": lambda: "".join(person(x, 60, .46, "link") for x in (14, 36, 58)),
    "clinical": lambda: hut(36, 60, 42, 48),
    "content": lambda: line("M36 60V16M36 52l-14 -11M36 52l14 -11M36 38l-13 -11M36 38l13 -11M36 24l-9 -9M36 24l9 -9", 3.4),
}

OUT.mkdir(exist_ok=True)
for theme in WALLS:
    (OUT / f"hero-{theme}.svg").write_text(hero(theme, False))
    (OUT / f"hero-{theme}-mobile.svg").write_text(hero(theme, True))
    for name, scene in SCENES.items():
        art = wall(W, H, theme, len(name)) + line(f"M0 {GROUND}H{W}", 3) + scene()
        (OUT / f"{name}-{theme}.svg").write_text(svg(W, H, name.capitalize(), art))
for name, icon in ICONS.items():
    (OUT / f"icon-{name}.svg").write_text(svg(72, 72, name.capitalize(), wall(72, 72, "light") + icon()))
