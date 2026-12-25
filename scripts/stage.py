"""A looping stage where named agents, each with a cursor, build a picture.

Everything is drawn in its finished state, and the animation only hides and moves
things before that. With reduced motion on, visitors see the finished picture.
"""
import math

from draw import *

BLACK, BOLD, SEMI = Face("gabarito", 900), Face("gabarito", 700), Face("gabarito", 600)
THEMES = {
    "dark": dict(bg="#1C1733", dot="#453D70", ink="#FFFFFF", card="#2C2550", soft="#B9B2DD",
                 paint=["#6C9DFF", "#FF6A9E", "#FFC233", "#2FD98A", "#B48BFF", "#FF8A50", "#27D3EE", "#C4F24A"]),
    "light": dict(bg="#F1EEFC", dot="#C6BEE6", ink="#17132B", card="#FFFFFF", soft="#5F5885",
                  paint=["#2B63F0", "#EA2E74", "#E07A00", "#0B9A5E", "#7A3FF2", "#EF5318", "#0089A8", "#5C8A00"]),
}
AGENTS = {"Writer": "#4B8DFF", "Painter": "#FF4F8B", "Builder": "#FF7A3D", "Checker": "#2FD98A", "Manish": "#FFC233"}


class Stage:
    def __init__(self, length, theme, tag=1.0):
        self.T, self.t, self.tag = length, THEMES[theme], tag
        self.css, self.n, self.paths = [], 0, {}

    def rule(self, frames, ease="linear", origin=False):
        """frames: [(seconds, css)]. Returns the class that plays them on a loop."""
        self.n += 1
        k = f"k{self.n}"
        body = "".join(f"{round(max(0, min(100, t / self.T * 100)), 2):g}%{{{c}}}" for t, c in frames)
        self.css.append(f".{k}{{animation:{k} {self.T}s {ease} infinite" + (";transform-box:fill-box;transform-origin:center" if origin else "") + f"}}@keyframes {k}{{{body}}}")
        return k

    def show(self, body, start, end=None, pop=False):
        """Reveal at start. With an end the thing is temporary, so its resting state is hidden."""
        stop = end if end is not None else self.T - .5
        fade = stop + (.15 if end is not None else .45)
        frames = [(0, "opacity:0"), (start, "opacity:0"), (start + .02, "opacity:1"), (stop, "opacity:1"), (fade, "opacity:0"), (self.T, "opacity:0")]
        k = self.rule(frames)
        if pop:
            p = self.rule([(0, "transform:scale(.4)"), (start, "transform:scale(.4)"), (start + .22, "transform:scale(1.12)"), (start + .38, "transform:scale(1)"), (self.T, "transform:scale(1)")], origin=True)
            body = f'<g class="{p}">{body}</g>'
        return f'<g class="{k}"' + (' opacity="0"' if end is not None else "") + f">{body}</g>"

    def go(self, who, t, x, y):
        self.paths.setdefault(who, []).append((t, x, y))

    def drag(self, who, body, grab, offset, start, end, turn=0):
        """The agent carries body from offset to its place, holding it at grab."""
        (gx, gy), (dx, dy) = grab, offset
        self.go(who, start, gx + dx, gy + dy)
        self.go(who, end, gx, gy)
        a = f"transform:translate({num(dx)}px,{num(dy)}px) rotate({turn}deg)"
        k = self.rule([(0, a), (start, a + ";animation-timing-function:cubic-bezier(.5,0,.2,1)"), (end, "transform:none"), (self.T, "transform:none")])
        return self.show(f'<g class="{k}">{body}</g>', start - .1)

    def cursors(self):
        out = ""
        for i, (who, points) in enumerate(self.paths.items()):
            points = sorted(points)
            frames = [(t, f"transform:translate({num(x)}px,{num(y)}px);animation-timing-function:cubic-bezier(.45,0,.2,1)") for t, x, y in points]
            frames = [(0, frames[0][1])] + frames + [(self.T, frames[-1][1])]
            k = self.rule(frames)
            color, s = AGENTS[who], self.tag
            w = BOLD.width(who, 20) + 22
            art = (f'<path d="M0 0L6.5 24L11.5 14.5L22 12Z" fill="{color}" stroke="#fff" stroke-width="2.2" stroke-linejoin="round" transform="scale(1.15)"/>'
                   + rect(18, 24, w, 32, 9, color) + BOLD.draw(who, 29, 46.5, 20, INK))
            _, x, y = points[-1]
            out += (f'<g class="{k}" transform="translate({num(x)} {num(y)})"><g class="idle" style="animation-delay:-{i*.9:.1f}s"><g transform="scale({s})">{art}</g></g></g>')
        return out

    def save(self, name, w, h, body, title):
        body += self.cursors()
        dots = f'<pattern id="d" width="32" height="32" patternUnits="userSpaceOnUse"><circle cx="16" cy="16" r="1.7" fill="{self.t["dot"]}"/></pattern>'
        css = "".join(self.css) + (".idle{animation:idle 3.4s ease-in-out infinite alternate}@keyframes idle{0%{transform:translate(0,0)}50%{transform:translate(5px,-6px)}100%{transform:translate(-4px,4px)}}"
              ".flow{animation:flow 2.4s linear infinite}@keyframes flow{to{stroke-dashoffset:-100}}")
        save(name, w, h, f'<defs>{dots}<clipPath id="c"><rect width="{w}" height="{h}" rx="22"/></clipPath></defs><g clip-path="url(#c)">'
             + rect(0, 0, w, h, 0, self.t["bg"]) + f'<rect width="{w}" height="{h}" fill="url(#d)"/>' + body + "</g>", css, title)
