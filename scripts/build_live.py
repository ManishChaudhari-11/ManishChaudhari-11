"""Draws the profile page as a canvas that five cursors build together."""
import random

from stage import *


def bubble(text, x, y, size, color, ink=INK):
    w = BOLD.width(text, size) + size * 1.2
    h = size * 1.9
    return (f'<path d="M{num(x+14)} {num(y+h-2)}l-4 {num(size*.7)}l{num(size*.9)} {num(-size*.7)}Z" fill="{color}"/>' + rect(x, y, w, h, 12, color)
            + BOLD.draw(text, x + size * .6, y + size * 1.28, size, ink))


def hero(theme, mobile):
    s = Stage(20, theme, 1.35 if mobile else 1.1)
    t = s.t
    W, H = (720, 1290) if mobile else (1280, 700)
    left = 40 if mobile else 60
    size = 142 if mobile else 152
    line1, line2 = (222, 352) if mobile else (196, 334)
    out = ""

    # The Writer types the name, with a slip in it. The Painter follows and colors it in.
    clock, brush, slip = .4, 1.5, None
    s.go("Writer", 0, left + 40, line1 + 20)
    s.go("Painter", 0, W * .55, H * .55)
    for word, y, first in (("Manish", line1, 0), ("Chaudhari", line2, 6)):
        for i, letter in enumerate(word):
            x, w = left + BLACK.width(word[:i], size), BLACK.width(letter, size)
            color = t["paint"][(first + i) * 3 % 8]
            if word == "Chaudhari" and i == 2:
                wrong = BLACK.draw("o", x + w / 2, y, size, "{}", "middle")
                slip = (x, y, w, letter, color)
                out += s.show(wrong.format(t["ink"]), clock, brush) + s.show(wrong.format(color), brush, 5.3)
            else:
                out += s.show(BLACK.draw(letter, x, y, size, t["ink"]), clock, brush + .05) + s.show(BLACK.draw(letter, x, y, size, color), brush)
            s.go("Writer", clock, x + w + 4, y - size * .1)
            s.go("Painter", brush, x + w * .7, y - size * (.15 if i % 2 else .5))
            clock, brush = clock + .13, brush + .15
        clock, brush = clock + .2, brush + .15

    # The Checker spots the slip and the Writer comes back to fix it.
    x, y, w, letter, color = slip
    top = y - size * .56
    box = rect(x - 5, top, w + 10, size * .62, 4, "none", f'stroke="{t["ink"]}" stroke-width="3"') + "".join(
        rect(a - 5, b - 5, 10, 10, 2, t["bg"], f'stroke="{t["ink"]}" stroke-width="2.5"') for a in (x - 5, x + w + 5) for b in (top, top + size * .62))
    s.go("Checker", 0, W * .6, H - 90)
    s.go("Checker", 3.4, W * .6, H - 90)
    s.go("Checker", 4.1, x + w * .8, y + 8)
    note = 27 if mobile else 25
    out += s.show(bubble("a, not o", x + 6, top - note * 2.8, note, GREEN), 4.4, 5.6, True)
    out += s.show(bubble("Fixed", x + 6, top - note * 2.8, note, AGENTS["Writer"]), 5.7, 6.7, True)
    out += s.show(box, 4.2, 5.7)
    s.go("Writer", 4.7, left + BLACK.width("Chaudhari", size) * .9, y + 6)
    s.go("Writer", 5.2, x + w + 6, y - size * .3)
    out += s.show(BLACK.draw(letter, x, y, size, color), 5.3, pop=True)
    s.go("Writer", 5.8, x + w + 6, y - size * .3)

    # The Writer adds the line underneath, word by word.
    lines = ("AI engineer. I build agents", "and RAG systems that", "run in production.") if mobile else ("AI engineer. I build agents and", "RAG systems that run in production.")
    small, clock = (44 if mobile else 38), 6.3
    for i, text in enumerate(lines):
        words, ty = text.split(), line2 + (92 if mobile else 78) + i * small * 1.25
        for j, word in enumerate(words):
            tx = left + 4 + BOLD.width(" ".join(words[:j]) + (" " if j else ""), small)
            out += s.show(BOLD.draw(word, tx, ty, small, t["ink"]), clock)
            s.go("Writer", clock, tx + BOLD.width(word, small) + 6, ty - 8)
            clock += .13
    s.go("Writer", 9.2, 560 if mobile else 700, line2 + (232 if mobile else 62))

    # The Builder and the Painter put a robot together, one part at a time.
    ox, oy, z = (372, 634, 1.0) if mobile else (985, 132, 1.16)

    def part(who, body, grab, offset, start, end, turn=0):
        gx, gy = ox + grab[0] * z, oy + grab[1] * z
        moved = f'<g transform="translate({ox} {oy}) scale({z})">{body}</g>'
        return s.drag(who, moved, (gx, gy), offset, start, end, turn)

    far = 170 if mobile else 230
    bot = part("Builder", rect(-62, 290, 40, 84, 12, BLUE) + rect(-76, 354, 60, 28, 14, "#2B63F0"), (-40, 330), (-far, 60), .5, 1.0)
    bot += part("Builder", rect(22, 290, 40, 84, 12, BLUE) + rect(16, 354, 60, 28, 14, "#2B63F0"), (40, 330), (60, 90), 1.2, 1.6)
    bot += part("Builder", rect(-90, 168, 180, 138, 34, ORANGE) + rect(-46, 200, 92, 62, 14, "#FFE1D1"), (60, 280), (90, -120), 1.9, 2.5)
    bot += part("Builder", rect(-134, 184, 38, 96, 19, PINK), (-115, 250), (-far * .7, 20), 2.8, 3.3)
    head = part("Builder", rect(-22, 146, 44, 34, 8, "#7A3FF2") + rect(-118, 20, 236, 138, 46, VIOLET) + rect(-92, 46, 184, 86, 36, INK), (90, 130), (40, -90), 3.7, 4.3)
    head += part("Builder", rect(-5, -22, 10, 48, 5, "#7A3FF2") + f'<circle cy="-28" r="17" fill="{AMBER}"/>', (12, -14), (120, -10), 4.7, 5.1)
    wave = "wave"
    arm = part("Builder", f'<g class="{wave}">' + f'<path d="M84 206L152 128" stroke="{PINK}" stroke-width="38" stroke-linecap="round"/><circle cx="158" cy="118" r="27" fill="{PINK}"/></g>', (128, 166), (90, 60), 5.5, 6.0)
    s.go("Painter", 5.0, ox - 170 * z, oy + 30)
    eyes = part("Painter", f'<g class="blink"><circle cx="-42" cy="88" r="20" fill="{CYAN}"/><circle cx="-36" cy="82" r="6" fill="#fff"/></g>', (-42, 96), (-120, 40), 5.4, 5.8)
    eyes += part("Painter", f'<g class="blink"><circle cx="42" cy="88" r="20" fill="{CYAN}"/><circle cx="48" cy="82" r="6" fill="#fff"/></g>', (42, 96), (110, 60), 6.2, 6.6)
    heart = part("Painter", f'<path class="beat" d="M0 250C-34 228 -30 204 -14 206C-6 207 -2 212 0 217C2 212 6 207 14 206C30 204 34 228 0 250Z" fill="{PINK}"/>', (4, 236), (-130, 30), 7.0, 7.4)
    hop = s.rule([(0, "transform:none"), (10.1, "transform:none"), (10.35, "transform:translateY(-34px)"), (10.6, "transform:none"), (10.8, "transform:translateY(-16px)"), (11, "transform:none"), (20, "transform:none")])
    out += f'<g class="{hop}">{bot}{arm}{head}{eyes}{heart}</g>'
    s.go("Painter", 9.0, ox - (290 if mobile else 212) * z, oy + (200 if mobile else 292) * z)

    # The Checker and the Builder pin up the numbers.
    notes = [("35,000+", "interviews run", AMBER, -2), ("95%+", "agent accuracy", CYAN, 1.5), ("30+", "drafts a day", LIME, -1)]
    nw, nh, gap = (208, 142, 14) if mobile else (212, 138, 18)
    ny = H - nh - (52 if mobile else 54)
    for i, (big, label, color, tilt) in enumerate(notes):
        nx = left + i * (nw + gap)
        body = f'<g transform="rotate({tilt} {num(nx+nw/2)} {num(ny+nh/2)})">' + rect(nx, ny, nw, nh, 6, color) + f'<path d="M{nx+nw-34} {ny+nh}h34v-34Z" fill="#17132B" opacity=".16"/>'
        body += BLACK.draw(big, nx + 18, ny + 64, 47, INK) + BOLD.draw(label, nx + 18, ny + 104, 26 if mobile else 25, INK) + "</g>"
        start = 6.9 + i * .75
        out += s.drag("Checker" if i != 1 else "Builder", body, (nx + nw * (.5 if mobile else .72), ny + nh * .84), (60, 190), start, start + .5, 8)
    s.go("Builder", 9.0, ox + (118 if mobile else 120) * z, oy + 330 * z)

    s.go("Checker", 9.6, 56 if mobile else 770, ny - 96 if mobile else ny + 58)

    # Manish gives the final go-ahead.
    bs = 34 if mobile else 27
    bw, bh = BOLD.width("Approved", bs) + bs * 1.8, bs * 1.9
    bx, by = W - bw - 36, 32
    label = lambda text, fill, ink: rect(bx, by, bw, bh, 14, fill) + BOLD.draw(text, bx + bw / 2, by + bh * .68, bs, ink, "middle")
    out += label("Approve", t["ink"], t["bg"]).replace("<rect", '<rect class="base"', 1)
    s.go("Manish", 0, W + 60, H * .5)
    s.go("Manish", 8.7, W + 60, H * .5)
    s.go("Manish", 9.7, bx + bw * .55, by + bh * .62)
    s.go("Manish", 10.6, bx + bw * .55, by + bh * .62)
    s.go("Manish", 11.5, bx + bw * .15, by + bh + 14)
    out += s.show(label("Approved", GREEN, INK), 10.0)
    ring = s.rule([(0, "transform:scale(0);opacity:0"), (9.9, "transform:scale(.2);opacity:.9"), (10.5, "transform:scale(3);opacity:0"), (20, "opacity:0")], origin=True)
    out += f'<circle class="{ring}" opacity="0" cx="{num(bx+bw*.55)}" cy="{num(by+bh*.6)}" r="34" fill="none" stroke="{AMBER}" stroke-width="5"/>'
    r = random.Random(4)
    for i in range(34):
        a, d = r.uniform(-math.pi, 0), r.uniform(130, 340)
        x1, y1 = math.cos(a) * d, math.sin(a) * d * .8
        k = s.rule([(0, "opacity:0"), (10.1, "transform:translate(0,0);opacity:0"), (10.15, "transform:translate(0,0) rotate(0);opacity:1;animation-timing-function:cubic-bezier(.1,.8,.4,1)"),
                    (10.8, f"transform:translate({num(x1)}px,{num(y1)}px) rotate({r.randint(90,400)}deg);opacity:1;animation-timing-function:ease-in"),
                    (12.4, f"transform:translate({num(x1*1.15)}px,{num(y1+360)}px) rotate({r.randint(400,900)}deg);opacity:0"), (20, "opacity:0")])
        out += f'<g transform="translate({num(ox)} {num(oy+150*z)})"><rect class="{k}" opacity="0" width="{r.randint(10,18)}" height="{r.randint(7,12)}" rx="2" fill="{COLORS[i%8]}"/></g>'
    s.css.append(".wave{transform-box:fill-box;transform-origin:12% 92%;animation:wave 2.6s ease-in-out infinite}@keyframes wave{0%,50%,100%{transform:rotate(0)}10%,30%{transform:rotate(18deg)}20%,40%{transform:rotate(-6deg)}}"
                 ".blink{transform-box:fill-box;transform-origin:center;animation:blink 4.2s infinite}@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}"
                 ".beat{transform-box:fill-box;transform-origin:center;animation:beat 1.3s ease-in-out infinite}@keyframes beat{50%{transform:scale(1.18)}}")
    s.save(f"hero-{theme}" + ("-mobile" if mobile else ""), W, H, out, "Five cursors, named Writer, Painter, Builder, Checker and Manish, build this page together")


def head(x, y, k, color, seed=0):
    """One agent of the team."""
    return (f'<g transform="translate({num(x)} {num(y)}) scale({k})">' + rect(-4, -62, 8, 24, 4, color) + f'<circle cy="-66" r="10" fill="{AMBER}"/>'
            + rect(-60, -42, 120, 84, 28, color) + rect(-45, -26, 90, 52, 20, INK)
            + "".join(f'<circle class="blink" style="animation-delay:-{seed*.7:.1f}s" cx="{e}" r="10" fill="#fff"/>' for e in (-20, 20)) + "</g>")


def team(theme, mobile):
    """The seven-agent coding system: placed, wired, reviewed, fixed, then shipped."""
    s = Stage(18, theme, 1.0 if mobile else .95)
    t = s.t
    W, H = (480, 850) if mobile else (830, 470)
    roles = [("Analyze", CYAN), ("Plan", AMBER), ("Frontend", PINK), ("Backend", ORANGE), ("Review", GREEN), ("Write tests", BLUE), ("Run tests", VIOLET), ("Pull request", LIME)]
    if mobile:
        spots = [(125 if i % 4 in (0, 3) else 355, 110 + i // 2 * 200) for i in range(8)]
    else:
        spots = [(112 + (i if i < 4 else 7 - i) * 202, 112 if i < 4 else 330) for i in range(8)]
    label, k, out = (28 if mobile else 25), .92, ""

    def tag(text, x, y):
        w = BOLD.width(text, label) + 14
        return rect(x - w / 2, y + 54, w, 32, 6, t["bg"]) + BOLD.draw(text, x, y + 78, label, t["ink"], "middle")

    # Wires first, so they sit under the agents. Each appears once both ends are in place.
    route = "M" + "L".join(f"{x} {y}" for x, y in spots)
    length = sum(math.dist(a, b) for a, b in zip(spots, spots[1:]))
    draw = s.rule([(0, f"stroke-dashoffset:{num(length)}"), (4.6, f"stroke-dashoffset:{num(length)}"), (6.2, "stroke-dashoffset:0"), (17.5, "stroke-dashoffset:0;opacity:1"), (17.9, "stroke-dashoffset:0;opacity:0"), (18, "opacity:0")])
    out += f'<path class="{draw}" d="{route}" fill="none" stroke="{t["dot"]}" stroke-width="12" stroke-linejoin="round" stroke-dasharray="{num(length)}"/>'
    s.go("Writer", 4.5, *spots[0])
    for i, (x, y) in enumerate(spots[1:]):
        s.go("Writer", 4.6 + 1.6 * sum(math.dist(a, b) for a, b in zip(spots[:i + 1], spots[1:i + 2])) / length, x, y)
    pulses = "".join(f'<path class="flow" style="animation-duration:6s;animation-delay:-{d*1.5}s" pathLength="100" d="{route}" fill="none" stroke="{t["ink"]}" stroke-width="14" stroke-linecap="round" stroke-dasharray=".01 200"/>' for d in range(4))
    out += s.show(pulses, 11.2)

    who = ["Builder", "Painter", "Builder", "Painter", "Builder", "Painter", "Builder"]
    for i, ((x, y), (name, color), agent) in enumerate(zip(spots, roles, who)):
        start = .3 + i * .55
        offset = (-90 if x > W / 2 else 110, 130 if y < H / 2 else -130)
        out += s.drag(agent, head(x, y, k, color, i), (x + 34, y + 26), offset, start, start + .5, 10)
        s.go("Writer", start + .75, x + BOLD.width(name, label) / 2 + 6, y + 74)
        out += s.show(tag(name, x, y), start + .7)

    # The Checker sends one agent's work back, and the Builder repairs it.
    x, y = spots[3]
    wait = (50, 690) if mobile else (40, 340)
    s.go("Checker", 0, *wait)
    s.go("Checker", 6.0, *wait)
    s.go("Checker", 6.9, x + 26, y + 22)
    size = 25 if mobile else 23
    bx = x - (70 if mobile else 150)
    rest = (178, 546) if mobile else (388, 196)
    s.go("Builder", 4.6, *rest)
    s.go("Builder", 7.6, *rest)
    s.go("Builder", 8.4, x - 40, y + 26)
    s.go("Builder", 9.1, x - 30, y + 18)
    ring = lambda c: rect(x - 66, y - 48, 132, 96, 30, "none", f'stroke="{c}" stroke-width="6"')
    red = "#FF4D4D"
    out += s.show(ring(red), 7.0, 9.1) + s.show(bubble("Not ready yet", bx, y - 104, size, red, "#17132B"), 7.1, 9.1, True)
    out += s.show(ring(GREEN), 9.1, 10.6) + s.show(bubble("Looks good now", bx - 10, y - 104, size, GREEN), 9.3, 10.6, True)
    s.go("Checker", 9.3, x + 26, y + 22)

    # Only then does the pull request open.
    x, y = spots[7]
    card = rect(x - 58, y - 46, 116, 92, 22, LIME) + f'<g fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"><circle cx="{x-22}" cy="{y-20}" r="9"/><circle cx="{x-22}" cy="{y+22}" r="9"/><circle cx="{x+24}" cy="{y+22}" r="9"/><path d="M{x-22} {y-10}V{y+12}M{x+24} {y+12}V{y-8}Q{x+24} {y-20} {x+12} {y-20}H{x+2}"/></g>'
    out += s.drag("Checker", card, (x + 36, y + 28), (120, -110), 10.3, 11.0, 12)
    out += s.show(tag("Pull request", x, y), 11.1)
    s.go("Checker", 12, *((180, 700) if mobile else (x - 78, y - 122)))
    s.go("Builder", 10.4, *rest)
    s.go("Painter", 4.6, *((178, 346) if mobile else (590, 196)))
    s.go("Writer", 7.2, *((192, 155) if mobile else (184, 196)))
    s.css.append(".blink{transform-box:fill-box;transform-origin:center;animation:blink 4.2s infinite}@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}")
    s.save(f"agents-{theme}" + ("-mobile" if mobile else ""), W, H, out, "Cursors assemble a team of seven coding agents")


if __name__ == "__main__":
    for theme_name in THEMES:
        for small_screen in (False, True):
            hero(theme_name, small_screen)
            team(theme_name, small_screen)
    skills(BOLD, "skills", 830, 23, 96)
    skills(BOLD, "skills-mobile", 680, 38, 0)
