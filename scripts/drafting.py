"""Outlines, and the four agents who draw them.

Fonts: Hanken Grotesk (OFL). Icons: Phosphor Icons (MIT). Both are drawn as paths, because
GitHub does not load web fonts inside images.
"""
import math
import re
from functools import lru_cache
from pathlib import Path

from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
AGENTS = ["Planner", "Writer", "Critic", "Editor"]
ACCENT = {"dark": "#8DB8FF", "light": "#1E5BC6"}


def n(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") or "0"


@lru_cache(None)
def font(weight):
    f = TTFont(HERE / f"fonts/hanken-grotesk/hanken-grotesk-latin-{weight}-normal.woff2")
    return f, f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm


def contours(ops, place):
    """Split recorded drawing steps into contours with their path, flat points, anchors and handles."""
    out, cur = [], None
    for op, args in ops:
        p = [place(*q) for q in args if q]
        if op == "moveTo":
            cur = dict(d=f"M{n(p[0][0])} {n(p[0][1])}", poly=[p[0]], on=[p[0]], han=[])
            out.append(cur)
        elif op == "lineTo":
            cur["d"] += f"L{n(p[0][0])} {n(p[0][1])}"
            cur["poly"].append(p[0]), cur["on"].append(p[0])
        elif op == "qCurveTo":
            off, end = p[:-1], p[-1]
            for i, o in enumerate(off):
                e = end if i == len(off) - 1 else ((o[0] + off[i + 1][0]) / 2, (o[1] + off[i + 1][1]) / 2)
                s = cur["poly"][-1]
                cur["d"] += f"Q{n(o[0])} {n(o[1])} {n(e[0])} {n(e[1])}"
                if math.dist(s, o) + math.dist(o, e) > 26:
                    cur["han"].append((s, o, e))
                cur["poly"] += [tuple((1 - t) ** 2 * s[j] + 2 * t * (1 - t) * o[j] + t * t * e[j] for j in (0, 1)) for t in (i / 6 for i in range(1, 7))]
            cur["on"].append(end)
        elif op == "curveTo":
            s = cur["poly"][-1]
            cur["d"] += "C" + " ".join(f"{n(a)} {n(b)}" for a, b in p)
            if math.dist(s, p[2]) > 14:
                cur["han"] += [(s, p[0], None), (p[2], p[1], None)]
            cur["poly"] += [tuple((1 - t) ** 3 * s[j] + 3 * t * (1 - t) ** 2 * p[0][j] + 3 * t * t * (1 - t) * p[1][j] + t ** 3 * p[2][j] for j in (0, 1)) for t in (i / 8 for i in range(1, 9))]
            cur["on"].append(p[2])
        elif op == "closePath":
            cur["d"] += "Z"
            cur["poly"].append(cur["poly"][0])
    return out


def width(text, size, weight=600, track=0.0):
    _, gs, cm, up = font(weight)
    return sum(gs[cm[ord(c)]].width for c in text) * size / up + track * size * (len(text) - 1)


def letters(text, x, y, size, weight=700, track=0.0):
    """One list of contours per letter."""
    _, gs, cm, up = font(weight)
    k, out = size / up, []
    for c in text:
        pen = DecomposingRecordingPen(gs)
        gs[cm[ord(c)]].draw(pen)
        out.append(contours(pen.value, lambda a, b, x=x: (x + a * k, y - b * k)))
        x += gs[cm[ord(c)]].width * k + track * size
    return out


def text(s, x, y, size, fill, weight=600, anchor="start", extra="", track=0.0):
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, weight, track)
    d = "".join(c["d"] for g in letters(s, x, y, size, weight, track) for c in g)
    return f'<path d="{d}" fill="{fill}" {extra}/>'


def icon(name, x, y, size):
    """A Phosphor icon centered on x, y."""
    raw = (HERE / f"icons/{name}-fill.svg").read_text()
    out = []
    for d in re.findall(r'<path d="([^"]+)"', raw):
        pen = RecordingPen()
        parse_path(d, pen)
        k = size / 256
        out += contours(pen.value, lambda a, b: (x + (a - 128) * k, y + (b - 128) * k))
    return out


def box(x, y, w, h, r):
    """A rounded rectangle as one contour."""
    k = r * .5523
    pen = RecordingPen()
    pen.moveTo((x + r, y))
    pen.lineTo((x + w - r, y)), pen.curveTo((x + w - r + k, y), (x + w, y + r - k), (x + w, y + r))
    pen.lineTo((x + w, y + h - r)), pen.curveTo((x + w, y + h - r + k), (x + w - r + k, y + h), (x + w - r, y + h))
    pen.lineTo((x + r, y + h)), pen.curveTo((x + r - k, y + h), (x, y + h - r + k), (x, y + h - r))
    pen.lineTo((x, y + r)), pen.curveTo((x, y + r - k), (x + r - k, y), (x + r, y))
    pen.closePath()
    return contours(pen.value, lambda a, b: (a, b))


class Sheet:
    """A drawing that plays once and stays. Its resting state is the finished picture."""

    def __init__(self, w, h, length, start=0.0, radius=28, tag=1.0, theme="dark"):
        self.theme = theme
        self.w, self.h, self.T, self.start, self.radius, self.tag = w, h, length, start, radius, tag
        self.css, self.k = [], 0

    def rule(self, frames, ease="linear"):
        self.k += 1
        name = f"k{self.k}"
        steps = "".join(f"{max(0, min(100, t / self.T * 100)):.4g}%{{{c}}}" for t, c in frames)
        self.css.append(f".{name}{{animation:{name} {self.T}s {ease} -{self.start}s both}}@keyframes {name}{{{steps}}}")
        return name

    def show(self, body, at, fade=.6, until=None, out=.5):
        frames = [(0, "opacity:0"), (at, "opacity:0;animation-timing-function:cubic-bezier(.3,0,.2,1)"), (at + fade, "opacity:1")]
        frames += [(self.T, "opacity:1")] if until is None else [(until, "opacity:1"), (until + out, "opacity:0"), (self.T, "opacity:0")]
        r = self.rule(frames)
        return f'<g class="{r}"' + (' opacity="0"' if until is not None else "") + f">{body}</g>"

    def draft(self, jobs, begin, span, gone, line="#fff", rest=None, leave=None, points=True):
        """jobs: contours per agent. Each agent draws its own at the same time, with visible points and handles."""
        lines = cursors = ""
        for a, own in jobs.items():
            if not own:
                continue
            name, ink = AGENTS[a], ACCENT[self.theme]
            size = [sum(math.dist(p, q) for p, q in zip(c["poly"], c["poly"][1:])) for c in own]
            t, way = begin + a * .12, []
            for c, l in zip(own, size):
                rest_part = span * .25 / len(own)
                s, e = t + rest_part, t + rest_part + span * .75 * l / sum(size)
                r = self.rule([(0, "stroke-dashoffset:1;opacity:1"), (s, "stroke-dashoffset:1"), (e, "stroke-dashoffset:0"), (gone, "stroke-dashoffset:0;opacity:1"), (gone + .9, "stroke-dashoffset:0;opacity:0"), (self.T, "stroke-dashoffset:0;opacity:0")])
                lines += f'<path class="{r}" opacity="0" pathLength="1" stroke-dasharray="1 1" fill="none" stroke="{line}" stroke-width="1.8" d="{c["d"]}"/>'
                if points:
                    han = "".join(f'<path d="M{n(p[0])} {n(p[1])}L{n(o[0])} {n(o[1])}' + (f"L{n(q[0])} {n(q[1])}" if q else "") + f'"/><circle cx="{n(o[0])}" cy="{n(o[1])}" r="2.4" fill="{ink}" stroke="none"/>' for p, o, q in c["han"])
                    if han:
                        lines += self.show(f'<g fill="none" stroke="{ink}">{han}</g>', s, .2, min(e + .5, gone))
                    keep, last = [], None
                    for p in c["on"]:
                        if last is None or math.dist(p, last) > 9:
                            keep.append(p)
                            last = p
                    lines += self.show(f'<g fill="#fff" stroke="{ink}" stroke-width="1.6">' + "".join(f'<rect x="{n(p[0]-3)}" y="{n(p[1]-3)}" width="6" height="6"/>' for p in keep) + "</g>", s, .2, gone)
                poly, far, last = c["poly"], 0, 0
                way.append((s, *poly[0]))
                for p, q in zip(poly, poly[1:]):
                    far += math.dist(p, q)
                    if far - last > l / 14 or q is poly[-1]:
                        way.append((s + (e - s) * far / l, *q))
                        last = far
                t = e
            ex, ey = rest[a] if rest else way[-1][1:]
            way.append((gone + 1.1, ex, ey))
            at = lambda x, y: f"transform:translate({n(x)}px,{n(y)}px)"
            frames = [(0, at(*way[0][1:]) + ";opacity:0"), (begin * .5, at(*way[0][1:]) + ";opacity:1")] + [(tt, at(x, y) + ";opacity:1" + (";animation-timing-function:cubic-bezier(.5,0,.1,1)" if i == len(way) - 2 else "")) for i, (tt, x, y) in enumerate(way)]
            end = leave or self.T - .7
            frames += [(end, at(ex, ey) + ";opacity:1"), (end + .5, at(ex, ey) + ";opacity:0"), (self.T, at(*way[0][1:]) + ";opacity:0")]
            edge, tag, word = ("#FFFFFF", "#2B313C", "#FFFFFF") if self.theme == "dark" else ("#8A94A6", "#FFFFFF", "#14171D")
            r, w = self.rule(frames), width(name, 16) + 22
            still = f' transform="translate({n(ex)} {n(ey)})"' + (' opacity="0"' if leave else "")
            cursors += (f'<g class="{r}"{still}><g transform="scale({self.tag})"><path d="M0 0L5.6 16.5L8.6 9.6L15.5 6.8Z" fill="{ink}" stroke="{edge}" stroke-width="1.2" stroke-linejoin="round"/>'
                        f'<rect x="13" y="15" width="{n(w)}" height="27" rx="13.5" fill="{tag}" stroke="{edge}" stroke-opacity=".5" stroke-width="1"/>' + text(name, 24, 34, 16, word) + "</g></g>")
        return lines, cursors

    def write(self, path, body, title):
        motion = "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        Path(path).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img"><title>{title}</title>'
            f'<style>{"".join(self.css)}{motion}</style><clipPath id="c"><rect width="{self.w}" height="{self.h}" rx="{self.radius}"/></clipPath><g clip-path="url(#c)">{body}</g></svg>\n')
