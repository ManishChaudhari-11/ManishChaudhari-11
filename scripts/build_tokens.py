"""Draws the Tokens look: everything is split the way a language model reads text."""
from draw import *

BLACK, BOLD = Face("schibsted-grotesk", 900), Face("schibsted-grotesk", 700)

NAME = [[("Man", PINK), ("ish", AMBER)], [("Ch", CYAN), ("aud", VIOLET), ("hari", GREEN)]]
ENDINGS = [
    ("Interviews", ["an", "inter", "viewer", "for", "250", "people", "at", "once"]),
    ("Sales", ["a", "sales", "agent", "that", "asks", "before", "it", "answers"]),
    ("Coding", ["seven", "agents", "that", "work", "over", "night"]),
    ("Health", ["a", "private", "chat", "for", "medical", "records"]),
]
SECONDS = 5


def chip(text, x, y, size, color, face=BOLD):
    pad, h = size * .2, size * 1.44
    w = face.width(text, size) + pad * 2
    return rect(x, y, w, h, num(size * .17), color) + face.draw(text, x + pad, y + size * 1.05, size, INK), w


def hero(mobile):
    total = SECONDS * len(ENDINGS)
    width, z = (720, 150) if mobile else (1280, 150)
    css = (".pop{animation:pop .5s cubic-bezier(.2,1.5,.4,1) both;transform-box:fill-box;transform-origin:50% 100%}"
           "@keyframes pop{from{transform:scaleY(0)}}")
    body, n = "", 0
    fit = 1.0
    if mobile:
        fit = 720 / (sum(BLACK.width(t, z) + 22 for t, _ in NAME[1]) + 12)
    for row, tokens in enumerate(NAME):
        x = 0
        for text, color in tokens:
            w = (BLACK.width(text, z) + 22) * fit
            y = row * 166 * fit
            body += (f'<g class="pop" style="animation-delay:{n*.12:.2f}s">' + rect(x, y, w, 156 * fit, 14, color)
                     + BLACK.draw(text, x + 11 * fit, y + 119 * fit, z * fit, INK) + "</g>")
            x, n = x + w + 6, n + 1
    size = 56 if mobile else 50
    top = 352 * fit + 14
    step = size * 1.44 + 6
    x0 = 0
    for text, color in (("I", AMBER), ("built", PINK)):
        art, w = chip(text, x0, top, size, color)
        body += art
        x0 += w + 5
    for e, (_, tokens) in enumerate(ENDINGS):
        x, y = x0, top
        for i, text in enumerate(tokens):
            w = BOLD.width(text, size) + size * .4
            if x + w > width:
                x, y = 0, y + step
            on, off = (e * SECONDS + .5 + i * .25) / total * 100, (e * SECONDS + SECONDS - .15) / total * 100
            k = f"t{e}_{i}"
            css += (f".{k}{{opacity:{int(e == 0)};animation:{k} {total}s steps(1) infinite}}"
                    f"@keyframes {k}{{0%{{opacity:0}}{on:.2f}%{{opacity:1}}{off:.2f}%,100%{{opacity:0}}}}")
            body += f'<g class="{k}">{chip(text, x, y, size, COLORS[(i + e * 3) % 8])[0]}</g>'
            x += w + 5
    bx, by, bw = (0, top + step * 3 + 24, 720) if mobile else (900, 0, 380)
    body += BOLD.draw("What comes next?", bx, by + 34, 34 if mobile else 30, GREY)
    rest = [.34, .2, .12]
    for i, (label, _) in enumerate(ENDINGS):
        y = by + 52 + i * (78 if mobile else 68)
        frames = "".join(f"{e*SECONDS/total*100:.1f}%,{(e*SECONDS+SECONDS-.6)/total*100:.1f}%{{transform:scaleX({1 if e == i else rest[(i-e) % 4 - 1]})}}"
                         for e in range(4))
        css += (f".b{i}{{transform-origin:{bx}px 0;transform:scaleX({1 if i == 0 else rest[i-1]});animation:b{i} {total}s ease-in-out infinite}}"
                f"@keyframes b{i}{{{frames}100%{{transform:scaleX({1 if i == 0 else rest[i-1]})}}}}")
        body += (BOLD.draw(label, bx, y + 26, 30 if mobile else 26, GREY) + rect(bx, y + 36, bw, 20, 6, GREY, 'opacity=".2"')
                 + f'<g class="b{i}">{rect(bx, y + 36, bw, 20, 6, [BLUE, PINK, GREEN, VIOLET][i])}</g>')
    save("hero-mobile" if mobile else "hero", width, by + 52 + 4 * 78 if mobile else 440, body, css, "Manish Chaudhari, AI engineer")


QUESTIONS = {
    "interviews": ["How", "do", "you", "run", "250", "inter", "views", "at", "once?"],
    "sales": ["How", "do", "you", "stop", "a", "sales", "agent", "guess", "ing?"],
    "agents": ["Can", "a", "team", "of", "agents", "code", "over", "night?"],
    "clinical": ["How", "do", "you", "chat", "with", "medical", "records", "safely?"],
    "content": ["How", "do", "you", "go", "from", "2", "days", "to", "30", "drafts", "a", "day?"],
}

# Steps of each system, and which step each one hands its work to.
SYSTEMS = {
    "interviews": (["Candidate", "Live interview", "Queue 1", "Queue 2", "Queue 3", "Scores"],
                   [(0, 1, 0), (1, 2, 1), (1, 3, 1), (1, 4, 1), (2, 5, 2), (3, 5, 2), (4, 5, 2)]),
    "sales": (["Question", "Enough detail?", "Search catalog", "Recommend"],
              [(0, 1, 0), (1, 0, 1), (0, 1, 2), (1, 2, 3), (2, 3, 4)]),
    "agents": (["Analyze", "Plan", "Frontend", "Backend", "Review", "Write tests", "Run tests", "Pull request"],
               [(0, 1, 0), (1, 2, 1), (1, 3, 1), (2, 4, 2), (3, 4, 2), (4, 5, 3), (5, 6, 4), (6, 7, 5)]),
    "clinical": (["Receive", "Read scans", "Redact", "Index", "Chat with one patient"],
                 [(0, 1, 0), (1, 2, 1), (2, 3, 2), (3, 4, 3)]),
    "content": (["Find trends", "Draft", "Score SEO", "Person approves", "Publish"],
                [(0, 1, 0), (1, 2, 1), (2, 3, 2), (3, 4, 3)]),
}


def question(name, shift):
    body, x, size = "", 0, 27
    for i, text in enumerate(QUESTIONS[name]):
        art, w = chip(text, x, 0, size, COLORS[(i * 3 + shift) % 8])
        body += art
        x += w + 3
    save(f"q-{name}", x - 3, size * 1.44, body, title=" ".join(QUESTIONS[name]))


def system(name, shift, mobile):
    """Steps as tokens. The arcs between them carry each hand-off."""
    steps, links = SYSTEMS[name]
    beats = max(b for *_, b in links) + 1
    cycle = beats * .8 + .8
    colors = [COLORS[(i * 3 + shift) % 8] for i in range(len(steps))]
    body = arcs = ""
    if mobile:
        size, gap = 38, 34
        h = size * 1.44
        spots = [(0, i * (h + gap)) for i in range(len(steps))]
        widths = [BOLD.width(s, size) + size * .4 for s in steps]
        right = max(widths) + 6
    else:
        size = 34
        while sum(BOLD.width(s, size) + size * .4 + 10 for s in steps) > 836:
            size -= .5
        widths = [BOLD.width(s, size) + size * .4 for s in steps]
        space = (830 - sum(widths)) / (len(steps) - 1)
        space = min(space, 60)
        spots, x = [], (830 - sum(widths) - space * (len(steps) - 1)) / 2
        h = size * 1.44
        for w in widths:
            spots.append((x, 130))
            x += w + space
    for a, b, beat in links:
        far = abs(b - a)
        back = b < a
        if mobile:
            y1, y2 = spots[a][1] + h * .62, spots[b][1] + h * .38
            x1, x2 = widths[a] + 5, widths[b] + 5
            reach = right + 50 + far * 46 + (90 if back else 0)
            d = f"M{num(x1)} {num(y1)}C{num(reach)} {num(y1)} {num(reach)} {num(y2)} {num(x2)} {num(y2)}"
        elif back:
            y = 130 + h + 5
            x1, x2 = spots[a][0] + widths[a] / 2, spots[b][0] + widths[b] / 2
            d = f"M{num(x1)} {y}C{num(x1)} {y+70} {num(x2)} {y+70} {num(x2)} {y}"
        else:
            x1, x2, up = spots[a][0] + widths[a] * .62, spots[b][0] + widths[b] * .38, 34 + far * 34
            d = f"M{num(x1)} 125C{num(x1)} {125-up} {num(x2)} {125-up} {num(x2)} 125"
        k = f"a{beat}"
        arcs += (f'<path d="{d}" fill="none" stroke="{colors[a]}" stroke-width="4" stroke-linecap="round" opacity=".45"/>'
                 f'<path class="{k}" pathLength="100" d="{d}" fill="none" stroke="{colors[a]}" stroke-width="10" stroke-linecap="round" stroke-dasharray="14 300"/>')
    css = ""
    for beat in range(beats):
        on, off = beat * .8 / cycle * 100, (beat * .8 + .75) / cycle * 100
        css += (f".a{beat}{{stroke-dashoffset:14;opacity:0;animation:a{beat} {cycle:.1f}s linear infinite}}"
                f"@keyframes a{beat}{{0%,{on:.2f}%{{stroke-dashoffset:14;opacity:0}}{on+.5:.2f}%{{opacity:1}}{off-.5:.2f}%{{opacity:1}}{off:.2f}%,100%{{stroke-dashoffset:-100;opacity:0}}}}")
    for text, (x, y), color in zip(steps, spots, colors):
        body += chip(text, x, y, size, color)[0]
    if name == "sales" and not mobile:
        body += BOLD.draw("asks back when something is missing", 415, 130 + h + 84, 22, GREY, "middle")
    if mobile:
        w, hh = 680, spots[-1][1] + h
        save(f"{name}-mobile", w, hh, arcs + body, css, name)
    else:
        lift = 116 - .75 * (34 + max(abs(b - a) for a, b, _ in links) * 34)
        save(name, 830, 130 + h - lift + (96 if name == "sales" else 4),
             f'<g transform="translate(0 {num(-lift)})">{arcs}{body}</g>', css, name)


hero(False)
hero(True)
for shift, system_name in enumerate(SYSTEMS):
    question(system_name, shift * 2)
    system(system_name, shift * 2, False)
    system(system_name, shift * 2, True)
skills(BOLD, "skills", 830, 22, 96)
skills(BOLD, "skills-mobile", 680, 38, 0)
