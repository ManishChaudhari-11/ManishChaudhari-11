"""Draws the Agent city look: every system is a small isometric world."""
import math
import random

from draw import *

BLACK, BOLD = Face("unbounded", 800), Face("unbounded", 600)
THEMES = {  # background, grid, ground, road, road line, text
    "dark": ("#2B1B8F", "#5B46E0", "#4B34D6", "#1D1070", "#8F7CFF", "#FFFFFF"),
    "light": ("#E3DCFF", "#BDB0F7", "#A999FF", "#6B57DE", "#D9D0FF", "#1D1147"),
}
COS = math.cos(math.pi / 6)
CSS = (".p{animation:r 3.3s linear infinite}@keyframes r{from{stroke-dashoffset:0}to{stroke-dashoffset:-100}}"
       ".f{animation:f 2.2s ease-in-out infinite alternate}@keyframes f{to{transform:translateY(-9px)}}"
       ".w{animation:w 4s steps(1) infinite}@keyframes w{0%{opacity:1}55%{opacity:.25}80%{opacity:1}}"
       ".h{animation:h 1.6s ease-in-out infinite alternate}@keyframes h{to{transform:translateY(-5px)}}")


def mix(color, k):
    """Lighten (k > 0) or darken (k < 0) a color."""
    to = 255 if k > 0 else 20
    return "#" + "".join(f"{int(v + (to - v) * abs(k)):02x}" for v in (int(color[i:i + 2], 16) for i in (1, 3, 5)))


class Iso:
    """Isometric space: x runs down-right, y runs down-left, z runs up."""

    def __init__(self, ox, oy, unit):
        self.ox, self.oy, self.u = ox, oy, unit

    def at(self, x, y, z=0):
        return self.ox + (x - y) * COS * self.u, self.oy + (x + y) * .5 * self.u - z * self.u

    def face(self, points, color, extra=""):
        d = "L".join(f"{num(a)} {num(b)}" for a, b in (self.at(*p) for p in points))
        return f'<path d="M{d}Z" fill="{color}" {extra}/>'

    def box(self, x, y, z, w, d, h, color, extra=""):
        t = z + h
        return (f"<g {extra}>" + self.face([(x, y, t), (x + w, y, t), (x + w, y + d, t), (x, y + d, t)], mix(color, .35))
                + self.face([(x, y + d, t), (x + w, y + d, t), (x + w, y + d, z), (x, y + d, z)], color)
                + self.face([(x + w, y, t), (x + w, y + d, t), (x + w, y + d, z), (x + w, y, z)], mix(color, -.3)) + "</g>")

    def left(self, x, y, z, w, h, color, extra=""):
        """A flat panel on a left-facing wall."""
        return self.face([(x, y, z + h), (x + w, y, z + h), (x + w, y, z), (x, y, z)], color, extra)

    def windows(self, x, y, z, w, rows, cols, color, seed):
        r, out = random.Random(seed), ""
        cell = (w - .36) / cols
        for i in range(rows):
            for j in range(cols):
                out += self.left(x + .18 + j * cell, y, z + .3 + i * .5, cell - .12, .28, color,
                                 f'class="w" style="animation-delay:-{r.random()*4:.1f}s"')
        return out


def road(d, t, wide=20):
    return (f'<path d="{d}" fill="none" stroke="{t[3]}" stroke-width="{wide}" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{t[4]}" stroke-width="2" stroke-dasharray="7 8"/>')


def packets(d, color, shift=0.0, count=3, size=13):
    return "".join(f'<path class="p" pathLength="100" d="{d}" fill="none" stroke="{color}" stroke-width="{size}" stroke-linecap="round" '
                   f'stroke-dasharray=".01 200" style="animation-delay:-{k*3.3/count+shift:.1f}s"/>' for k in range(count))


def city(ox, oy, unit, t):
    s = Iso(ox, oy, unit)
    out = ""
    for i in range(-5, 14):
        (a, b), (c, d), (e, f), (g, h) = s.at(i, -7), s.at(i, 16), s.at(-7, i), s.at(16, i)
        out += f'<path d="M{num(a)} {num(b)}L{num(c)} {num(d)}M{num(e)} {num(f)}L{num(g)} {num(h)}" stroke="{t[1]}" stroke-opacity=".45" fill="none"/>'
    out += s.box(-1, -1, -.5, 9.4, 9.4, .5, t[2])
    routes = [([(3.7, 3.7), (1.2, 3.7), (1.2, 1.6)], PINK), ([(3.7, 3.7), (3.7, 1.2), (6, 1.2)], CYAN),
              ([(3.7, 3.7), (3.7, 6.2), (1.6, 6.2)], AMBER), ([(3.7, 3.7), (5.2, 3.7), (5.2, 4.4), (6.8, 4.4)], GREEN),
              ([(3.7, 3.7), (4.6, 3.7), (4.6, 7.2)], ORANGE)]
    ds = ["M" + "L".join(" ".join(map(num, s.at(*p))) for p in points) for points, _ in routes]
    out += "".join(road(d, t, unit * .45) for d in ds)
    out += "".join(packets(d, c, i * .3, size=unit * .3) for i, (d, (_, c)) in enumerate(zip(ds, routes)))
    b = s.box
    out += b(.2, .2, 0, 1.7, 1.4, 3.6, PINK) + s.windows(.2, 1.6, 0, 1.7, 6, 3, "#FFE3EE", 1) + b(.6, .5, 3.6, .8, .7, .6, AMBER)
    out += b(5.6, .1, 0, 1.9, 1.6, 2.3, CYAN) + s.windows(5.6, 1.7, 0, 1.9, 4, 4, "#E9FCFF", 2)
    out += b(5.8, .3, 2.3, 1.5, 1.2, .25, VIOLET, 'class="f"') + b(5.8, .3, 2.9, 1.5, 1.2, .25, PINK, 'class="f" style="animation-delay:-1s"')
    out += b(2.9, 2.9, 0, 1.7, 1.7, 1, VIOLET)
    for i, c in enumerate((LIME, ORANGE, BLUE)):
        out += b(3.1, 3.1, 1 + i * .7, 1.3, 1.3, .35, c, f'class="f" style="animation-delay:-{i*.7}s"')
    out += b(.1, 5.5, 0, 1.5, 1.6, 2.7, AMBER) + s.windows(.1, 7.1, 0, 1.5, 5, 3, "#FFF6DC", 3) + b(.5, 5.9, 2.7, .6, .6, 1.1, ORANGE)
    out += b(6.2, 3.6, 0, 1.9, 1.6, 1.5, GREEN) + s.windows(6.2, 5.2, 0, 1.9, 2, 4, "#E4FFF1", 4)
    out += b(6.4, 3.8, 1.5, .7, 1.1, .7, LIME) + b(7.3, 3.8, 1.5, .6, 1.1, 1.4, BLUE)
    out += b(3.6, 6.7, 0, 1.6, 1.4, 1.1, ORANGE) + s.windows(3.6, 8.1, 0, 1.6, 1, 4, "#FFEADF", 6) + b(3.8, 6.9, 1.1, 1.2, 1, .5, PINK)
    return out


def hero(theme, mobile):
    t = THEMES[theme]
    w, h = (720, 975) if mobile else (1280, 620)
    body = f'<clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath><g clip-path="url(#c)">' + rect(0, 0, w, h, 0, t[0])
    body += city(360, 548, 41, t) if mobile else city(890, 222, 44, t)
    x, y, size, small = (44, 118, 84, 31) if mobile else (56, 150, 78, 25)
    for i, text in enumerate(("Manish", "Chaudhari")):
        body += BLACK.draw(text, x, y + i * size * 1.1, size, t[5])
    lines = ("AI engineer. I build agents", "and RAG systems that run", "in production.") if mobile else ("AI engineer. I build", "agents and RAG systems", "that run in production.")
    for i, text in enumerate(lines):
        body += BOLD.draw(text, x + 2, y + size * 1.1 + small * 2.6 + i * small * 1.45, small, t[5])
    save(f"hero-{theme}" + ("-mobile" if mobile else ""), w, h, body + "</g>", CSS, "Manish Chaudhari, AI engineer")


# ---------- things that stand on a platform ----------

def robot(s, x, y, color, z=0.0, delay=0.0):
    b = s.box
    return (f'<g class="h" style="animation-delay:-{delay:.1f}s">' + b(x + .12, y + .15, z, .22, .35, .25, INK) + b(x + .5, y + .15, z, .22, .35, .25, INK)
            + b(x, y, z + .25, .84, .66, .7, color) + b(x + .08, y + .06, z + 1.0, .68, .54, .55, mix(color, .25))
            + s.left(x + .16, y + .6, z + 1.12, .52, .26, INK) + s.left(x + .22, y + .6, z + 1.18, .12, .14, "#FFFFFF") + s.left(x + .5, y + .6, z + 1.18, .12, .14, "#FFFFFF")
            + b(x + .36, y + .28, z + 1.55, .1, .1, .3, INK) + b(x + .3, y + .22, z + 1.85, .22, .22, .2, AMBER) + "</g>")


def tower(s, color, rows=4, seed=1):
    return s.box(-.8, -.7, 0, 1.6, 1.4, rows * .5 + .4, color) + s.windows(-.8, .7, 0, 1.6, rows, 3, mix(color, .85), seed) + s.box(-.4, -.4, rows * .5 + .4, .8, .7, .4, AMBER)


def paper(s, x, y, z, hidden=False, color="#FFFFFF"):
    """An upright sheet facing left."""
    out = s.box(x, y, z, 1.1, .12, 1.5, color)
    for i, w in enumerate((.8, .6, .8, .45)):
        bar = INK if hidden and i % 2 == 0 else "#A9B2D6"
        out += s.left(x + .14, y + .12, z + 1.16 - i * .3, w, .2 if hidden and i % 2 == 0 else .1, bar)
    return out


def shelf(s, colors, rows=3):
    out = s.box(-1, -.6, 0, 2, 1.2, .2, INK)
    for r in range(rows):
        for i in range(3):
            out += s.box(-.9 + i * .62, -.45, .2 + r * .62, .54, .9, .54, colors[(r * 2 + i) % len(colors)])
    return out


def bars(s, colors=(PINK, AMBER, GREEN)):
    return "".join(s.box(-.9 + i * .65, -.3, 0, .5, .6, h, c) for i, (h, c) in enumerate(zip((.8, 1.4, 2.1), colors)))


def gate(s, color):
    return s.box(-.9, -.2, 0, .35, .4, 1.9, color) + s.box(.65, -.2, 0, .35, .4, 1.9, color) + s.box(-1.1, -.25, 1.9, 2.3, .5, .4, mix(color, .2))


def bubble(s, color, z=1.9):
    return f'<g class="f">{s.box(-.6, -.1, z, 1.3, .25, .75, color)}' + "".join(s.left(-.35 + i * .35, .15, z + .3, .16, .16, INK) for i in range(3)) + "</g>"


def dish(s):
    return s.box(-.8, -.6, 0, 1.6, 1.2, .8, VIOLET) + s.box(-.12, -.12, .8, .24, .24, 1.3, INK) + "".join(
        s.box(-.5 + i * .16, -.5 + i * .16, 2.1 + i * .32, 1 - i * .32, 1 - i * .32, .2, c, f'class="f" style="animation-delay:-{i*.5}s"') for i, c in enumerate((CYAN, PINK, AMBER)))


STATIONS = {
    "interviews": [("Candidates", lambda s: robot(s, -.9, -.5, CYAN) + robot(s, .2, -.3, ORANGE, delay=.8)),
                   ("Live interview", lambda s: tower(s, PINK, 4)),
                   ("Three queues", None),
                   ("Scores", bars)],
    "sales": [("Buyer asks", lambda s: robot(s, -.4, -.3, BLUE)),
              ("Agent asks back", lambda s: robot(s, -.4, -.3, ORANGE, delay=.6) + bubble(s, LIME, 2.3)),
              ("Checks catalog", lambda s: shelf(s, (PINK, CYAN, AMBER, GREEN))),
              ("Recommends", lambda s: s.box(-.7, -.6, 0, 1.4, 1.2, 1.1, AMBER) + s.left(-.1, .6, 0, .25, 1.1, PINK) + s.box(-.7, -.1, 1.1, 1.4, .25, .06, PINK))],
    "clinical": [("Files arrive", lambda s: "".join(paper(s, -.5 + i * .12, -.6 + i * .45, 0) for i in range(3))),
                 ("Reads scans", lambda s: s.box(-1, -.7, 0, 2, 1.4, .7, BLUE) + s.left(-.7, .7, .25, 1.3, .2, CYAN, 'class="w"') + paper(s, -.55, -.1, .7)),
                 ("Hides names", lambda s: paper(s, -.55, 0, 0, True)),
                 ("Indexes", lambda s: shelf(s, (GREEN, CYAN, LIME))),
                 ("One patient", lambda s: s.box(-.8, -.6, 0, 1.6, 1.2, 1.3, VIOLET) + s.left(-.2, .6, .35, .4, .55, AMBER) + s.box(-.5, -.1, 1.3, .2, .2, .6, INK) + s.box(.3, -.1, 1.3, .2, .2, .6, INK) + s.box(-.5, -.1, 1.9, 1, .2, .2, INK))],
    "content": [("Finds trends", dish),
                ("Drafts", lambda s: "".join(paper(s, -.5 + i * .12, -.6 + i * .45, 0, color=c) for i, c in enumerate((CYAN, AMBER, "#FFFFFF")))),
                ("Scores SEO", lambda s: bars(s, (ORANGE, PINK, LIME))),
                ("Person approves", lambda s: s.box(-.4, -.25, 0, .8, .5, 1.0, PINK) + s.box(-.27, -.22, 1.0, .54, .45, .5, "#C98A5E") + s.box(-.3, -.25, 1.4, .6, .5, .2, INK) + bubble(s, GREEN, 1.95)),
                ("Publishes", lambda s: tower(s, GREEN, 3, 5))],
}


def panel(name, theme, body, h, lit=""):
    t = THEMES[theme]
    save(f"{name}-{theme}", 830, h, f'<clipPath id="c"><rect width="830" height="{h}" rx="16"/></clipPath><g clip-path="url(#c)">'
         + rect(0, 0, 830, h, 0, t[0]) + body + "</g>", CSS, name)


def platform(x, y, unit, t):
    return Iso(x, y, unit).box(-1.5, -1.5, -.35, 3, 3, .35, t[2])


def system(name, theme):
    t = THEMES[theme]
    stations = STATIONS[name]
    n = len(stations)
    unit = 34 if n == 4 else 30
    gap = 830 / n
    spots = [(gap * (i + .5), 178 + (0 if i % 2 else 26)) for i in range(n)]
    size = 19 if n == 4 else 16.5
    out = ""
    colors = [CYAN, AMBER, PINK, LIME]
    lanes = name == "interviews"
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(spots, spots[1:])):
        if lanes and i == 1:
            x3, y3 = spots[3]
            for k in (-1, 0, 1):
                d = f"M{num(x1)} {num(y1)}L{num(x1+95)} {num(y1+k*52)}H{num(x3-95)}L{num(x3)} {num(y3)}"
                out += road(d, t, 17) + packets(d, colors[k + 1], .4 * k + .4, 4, 12)
        elif not (lanes and i == 2):
            d = f"M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}"
            out += road(d, t, 17) + packets(d, colors[i % 4], i * .5, 2, 12)
    for (x, y), (label, art) in zip(spots, stations):
        if art:
            s = Iso(x, y, unit)
            out += platform(x, y, unit, t) + art(s)
        out += BOLD.draw(label, x, 290, size, t[5], "middle")
    panel(name, theme, out, 316)


def agents(theme):
    """Seven robots pass a task along, then the gate opens."""
    t = THEMES[theme]
    names = ["Analyze", "Plan", "Frontend", "Backend", "Review", "Write tests", "Run tests", "Pull request"]
    colors = [CYAN, AMBER, PINK, ORANGE, LIME, BLUE, GREEN, VIOLET]
    spots = [(112 + i * 202, 142) for i in range(4)] + [(112 + i * 202, 372) for i in range(4)]
    whole = "M112 142H790Q822 142 822 174V214Q822 246 790 246H40Q8 246 8 278V340Q8 372 40 372H718"
    out = road(whole, t, 17) + packets(whole, "#FFFFFF" if theme == "dark" else AMBER, 0, 5, 13)
    for i, ((x, y), name, color) in enumerate(zip(spots, names, colors)):
        s = Iso(x, y, 32)
        out += platform(x, y, 32, t) + (gate(s, color) if i == 7 else robot(s, -.42, -.33, color, delay=i * .35))
        out += BOLD.draw(name, x, y + 74, 18, t[5], "middle")
    panel("agents", theme, out, 468)


def system_mobile(name, theme):
    """The same world folded into two columns, so labels stay readable on a phone."""
    t = THEMES[theme]
    if name == "agents":
        labels = ["Analyze", "Plan", "Frontend", "Backend", "Review", "Write tests", "Run tests", "Pull request"]
        colors = [CYAN, AMBER, PINK, ORANGE, LIME, BLUE, GREEN, VIOLET]
        stations = [(label, (lambda s, c=c, i=i: gate(s, c) if i == 7 else robot(s, -.42, -.33, c, delay=i * .35)))
                    for i, (label, c) in enumerate(zip(labels, colors))]
    else:
        stations = [item for item in STATIONS[name] if item[1]]
    lanes = name == "interviews"
    row_h = 236
    spots = []
    for i in range(len(stations)):
        row, col = divmod(i, 2)
        x = 240 if i == len(stations) - 1 and col == 0 else (120 if col == row % 2 else 360)
        spots.append((x, 150 + row * row_h + (54 if lanes and row else 0)))
    out, tints = "", [CYAN, AMBER, PINK, LIME]
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(spots, spots[1:])):
        if lanes and i == 1:
            for k in (-1, 0, 1):
                m = 300 + k * 58
                d = f"M{x1} {y1}L{m} {y1+124}V{y2-124}L{x2} {y2}"
                out += road(d, t, 17) + packets(d, tints[k + 1], .4 * k + .4, 4, 12)
        else:
            d = f"M{x1} {y1}L{x2} {y2}"
            out += road(d, t, 17) + packets(d, tints[i % 4], i * .5, 2, 12)
    for (x, y), (label, art) in zip(spots, stations):
        s = Iso(x, y, 36)
        out += platform(x, y, 36, t) + art(s)
        w = BOLD.width(label, 21) + 18
        out += rect(x - w / 2, y + 60, w, 34, 8, t[0]) + BOLD.draw(label, x, y + 84, 21, t[5], "middle")
    if lanes:
        w = BOLD.width("Three queues", 21) + 18
        out += rect(112 - w / 2, 330, w, 34, 8, t[0]) + BOLD.draw("Three queues", 112, 354, 21, t[5], "middle")
    h = spots[-1][1] + 116
    save(f"{name}-{theme}-mobile", 480, h, f'<clipPath id="c"><rect width="480" height="{h}" rx="16"/></clipPath><g clip-path="url(#c)">'
         + rect(0, 0, 480, h, 0, t[0]) + out + "</g>", CSS, name)


def icon(name, art):
    s = Iso(40, 50, 17)
    save(f"icon-{name}", 80, 80, art(s), CSS, name)


for theme_name in THEMES:
    hero(theme_name, False)
    hero(theme_name, True)
    agents(theme_name)
    for system_name in STATIONS:
        system(system_name, theme_name)
    for system_name in (*STATIONS, "agents"):
        system_mobile(system_name, theme_name)
icon("interviews", lambda s: tower(s, PINK, 4))
icon("sales", lambda s: robot(s, -.6, -.5, ORANGE))
icon("agents", lambda s: robot(s, -1.2, -.6, CYAN) + robot(s, .1, -.2, LIME, delay=.8))
icon("clinical", lambda s: paper(s, -.55, 0, 0, True))
icon("content", dish)
SKILL_FACE = Face("unbounded", 600)
skills(SKILL_FACE, "skills", 830, 17.5, 100)
skills(SKILL_FACE, "skills-mobile", 680, 31, 0)
