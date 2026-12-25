"""Shared drawing helpers for the profile images.

Text is drawn as outlines because GitHub does not load web fonts inside images.
Fonts come from the @fontsource npm packages, unpacked under FONTS/<family>/.
"""
import io
import os
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = Path(os.environ.get("FONTS", "fonts"))
OUT = Path(os.environ.get("OUT", Path(__file__).resolve().parent.parent / "assets"))
PINK, AMBER, GREEN, BLUE = "#FF4F8B", "#FFC233", "#2FD98A", "#4B8DFF"
VIOLET, ORANGE, CYAN, LIME = "#A06BFF", "#FF7A3D", "#27D3EE", "#C4F24A"
COLORS = [BLUE, ORANGE, LIME, PINK, CYAN, AMBER, VIOLET, GREEN]
INK, GREY = "#17132B", "#7C82A6"

SKILLS = [
    ("Agents", ["LangGraph", "LangChain", "MCP", "CrewAI", "Microsoft Agent Framework"]),
    ("Models", ["OpenAI", "Claude", "Gemini", "Ollama", "Hugging Face", "LoRA"]),
    ("Memory", ["pgvector", "Pinecone", "Chroma", "FAISS", "PostgreSQL", "Redis"]),
    ("Quality", ["RAGAS", "Langfuse", "Golden test sets", "Drift detection"]),
    ("Apps", ["Python", "FastAPI", "Django", "React", "TypeScript", "Spring Boot"]),
    ("Cloud", ["AWS", "Azure", "Docker", "GitLab CI/CD", "n8n", "Prefect"]),
]


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") or "0"


class Face:
    def __init__(self, family, weight):
        font = TTFont(FONTS / family / f"{family}-latin-{weight}-normal.woff2")
        font.flavor = None
        raw = io.BytesIO()
        font.save(raw)
        self.glyphs, self.order = font.getGlyphSet(), font.getGlyphOrder()
        self.upem = font["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(raw.getvalue()))

    def _shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        return buf

    def width(self, text, size):
        return sum(p.x_advance for p in self._shape(text).glyph_positions or []) * size / self.upem

    def draw(self, text, x, y, size, fill, anchor="start"):
        buf, k = self._shape(text), size / self.upem
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * self.width(text, size)
        pen = SVGPathPen(self.glyphs, ntos=num)
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            self.glyphs[self.order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y)))
            x += pos.x_advance * k
        return f'<path fill="{fill}" d="{pen.getCommands()}"/>'


def rect(x, y, w, h, r, fill, extra=""):
    return f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{r}" fill="{fill}" {extra}/>'


def save(name, w, h, body, css="", title=""):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {num(w)} {num(h)}" width="{num(w)}" height="{num(h)}" role="img">'
        f'<title>{title}</title><style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n')


def skills(face, name, width, size, label_width):
    """Every tool as a colored chip, wrapped to the given width."""
    body, y, i, h = "", 0, 0, size * 1.6
    for label, items in SKILLS:
        if label_width:
            body += face.draw(label, 0, y + h * .69, size, GREY)
            x = label_width
        else:
            body += face.draw(label, 0, y + size, size, GREY)
            y, x = y + size * 1.4, 0
        for item in items:
            w = face.width(item, size) + size * .8
            if x + w > width:
                x, y = label_width, y + h + 6
            body += rect(x, y, w, h, 7, COLORS[i % 8]) + face.draw(item, x + size * .4, y + h * .69, size, INK)
            x, i = x + w + 6, i + 1
        y, i = y + h + (14 if label_width else 26), i + 2
    save(name, width, y - 12, body, title="Tools I work with")
