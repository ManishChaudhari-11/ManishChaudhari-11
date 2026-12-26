"""Draws every picture on the profile page: glass cards on graphite and silver, drafted by four agents."""
import os
import sys
from multiprocessing import Pool

from drafting import *
from glass import *

OUT = Path(os.environ.get("OUT", HERE.parent / "assets"))
INK = {"dark": "#FFFFFF", "light": "#14171D"}

SYSTEMS = {
    "interviews": dict(icon="microphone", ask="How do you run 250 interviews at once?", at=(0, 0),
                       nodes=[("user", "Candidate"), ("microphone", "Live interview"), ("rows", "Three queues"), ("chart-bar", "Scores")],
                       facts=[("35,000+", "interviews run"), ("10,000+", "users"), ("250+", "at the same time")]),
    "sales": dict(icon="chat-circle-dots", ask="How do you stop a sales agent guessing?", at=(1.15, .35),
                  nodes=[("chat-circle-dots", "Buyer asks"), ("question", "Enough detail?"), ("database", "Search catalog"), ("seal-check", "Recommend")],
                  facts=[("95%+", "accuracy, up from 60–75%"), ("1,500+", "products in the catalog")]),
    "agents": dict(icon="robot", ask="Can a team of agents code overnight?", at=(.45, 1.0),
                   nodes=[("magnifying-glass", "Analyze"), ("tree-structure", "Plan"), ("browser", "Frontend"), ("hard-drives", "Backend"), ("eye", "Review"), ("flask", "Write tests"), ("play", "Run tests"), ("git-pull-request", "Pull request")],
                   facts=[("7", "agents, each with one job"), ("1", "branch for every task")]),
    "clinical": dict(icon="shield-check", ask="How do you chat with medical records safely?", at=(1.75, .85),
                     nodes=[("files", "Files arrive"), ("scan", "Read scans"), ("eye-slash", "Hide names"), ("stack", "Index"), ("lock-key", "One patient")],
                     facts=[("100–150", "documents a day"), ("1", "patient in each chat")]),
    "content": dict(icon="pen-nib", ask="How do you go from 2 days to 30 drafts a day?", at=(.85, 1.75),
                    nodes=[("trend-up", "Find trends"), ("pen-nib", "Draft"), ("gauge", "Score SEO"), ("user-check", "A person approves"), ("globe-hemisphere-west", "Publish")],
                    facts=[("30+", "drafts a day"), ("2 days", "per article before")]),
}

DETAILS = {
    "interviews": dict(intro="An AI recruitment and interview platform. I'm the lead developer, working with a cross-functional team of 12+.",
        flow='A candidate talks to the live interview engine, which sends audio and answers to an evaluation service over three queues.',
        points=['It has run 35,000+ interviews for 10,000+ users across 30+ organizations.', 'Scoring used to block the interview for 2+ minutes. I moved it into its own service behind three queues, so audio and answers are analyzed in parallel and 250+ interviews can run together.', 'The server controls each interview step and saves its state, with proctoring and recording built in.'],
        stack='LangGraph, FastAPI, React, PostgreSQL, Redis, WebSockets, AWS, Docker'),
    "sales": dict(intro='A multilingual agent that helps buyers choose from an industrial catalog of 1,500+ products.',
        flow='The agent checks whether a question has enough detail. If not it asks for the missing specs. If so it queries the catalog and recommends a product.',
        points=['Accuracy rose from 60–75% to 95%+, validated in user acceptance testing.', 'The agent asks for missing specs, such as phase, head and flow rate, before it recommends anything.', 'Answers come from a structured product catalog that the agent queries with SQL, so the numbers are looked up and not generated.'],
        stack='SQL agents, tool calling, RAG, semantic chunking, FastAPI, PostgreSQL, OpenAI'),
    "agents": dict(intro='A scheduled system of seven specialized agents that works through queued development tasks.',
        flow='Seven agents work in order: analysis, planning, frontend and backend, code review, test writing and test run. A pull request opens at the end.',
        points=['Each agent has one job, from analysis and planning through to running the tests.', "Every task gets its own branch, so tasks can't interfere with each other.", 'A pull request opens only after the review agent approves and the tests pass.'],
        stack='Microsoft Agent Framework, multi-agent orchestration, tool calling, Git'),
    "clinical": dict(intro='A document pipeline and chat platform for healthcare, with separate portals for doctors and patients.',
        flow='Files arrive securely, scans are read, patient data is redacted, the text is indexed, and chat is limited to one patient.',
        points=['It processes 100–150 documents a day, each between 1 and 300 pages.', 'Personal and health details are detected and redacted before anything is indexed.', "Search is locked to one patient at a time, so one patient's records stay out of another's chat."],
        stack='RAG, SuryaOCR, GLiNER, FHIR/HL7, FastAPI, PostgreSQL, Ollama'),
    "content": dict(intro='An article system that follows trends, writes drafts and publishes on a schedule.',
        flow='The system finds trends, writes a draft, scores it for SEO, waits for a person to approve it, then publishes.',
        points=['Turnaround went from about 2 days an article to 30+ drafts a day.', 'A person approves every article before it goes live.', 'I replaced an unreliable LLM formatting step with plain JavaScript, so the output is the same every time.'],
        stack='n8n, OpenAI, Playwright, FastAPI, Storyblok, Notion API, Docker'),
}

SKILLS = [("Agents", "LangGraph, LangChain, Microsoft Agent Framework, CrewAI, MCP"), ("Models", "OpenAI, Claude, Gemini, Ollama, Hugging Face, LoRA"),
          ("Memory", "pgvector, Pinecone, Chroma, FAISS, PostgreSQL, Redis"), ("Quality", "RAGAS, Langfuse, Golden test sets, Drift detection"),
          ("Apps", "Python, FastAPI, Django, Flask, React, TypeScript, Java, Spring Boot"), ("Cloud", "AWS, Azure, Docker, GitLab CI/CD, n8n, Prefect")]
WORK = [("2023 to now", "Software Development Engineer (AI)", "WeblineIndia"), ("2023", "Project Trainee", "WeblineIndia"),
        ("2022", "Java Developer Intern", "R3 Systems India"), ("2019 to 2023", "B.Tech in Computer Engineering", "R. C. Patel Institute of Technology, CGPA 8.86"),
        ("Awards", "Client Delight, Performance Excellence", "2024, 2025 and twice in 2026")]


def lines_of(s, size, room, weight=600):
    out = [""]
    for word in s.split():
        trial = (out[-1] + " " + word).strip()
        if out[-1] and width(trial, size, weight) > room:
            out.append(word)
        else:
            out[-1] = trial
    return out


class Card:
    """Glass pieces on a field. `late` pieces arrive only once the agents have drawn them."""

    def __init__(self, theme, w, h, at):
        self.theme, self.w, self.h, self.at = theme, w, h, at
        self.early, self.late = [], []
        self.dark = theme == "dark"

    def pane(self, x, y, w, h, r, late=False, **k):
        k = dict(tint=.13 if self.dark else .42, band=min(26, r * .8), bend=28, blur=11) | k
        (self.late if late else self.early).append((rounded(self.w, self.h, x, y, w, h, r), k))

    def tile(self, x, y, size, late=True):
        self.pane(x - size / 2, y - size / 2, size, size, size * .27, late, tint=.17 if self.dark else .46, band=size * .15, bend=size * .16, blur=3, lift=7, rim=1.15)

    def cut(self, shapes, late=True, **k):
        self.late.append((outline_distance(self.w, self.h, [c["poly"] for c in shapes]), k))

    def shots(self, phases):
        """The picture before the late glass arrives, then the finished picture at several moments of the light."""
        first, done = None, []
        for p in phases:
            img = field(self.theme, self.w, self.h, p, self.at)
            for d, k in self.early:
                img = glass(img, d, theme=self.theme, **k)
            if first is None:
                first = uri(img, self.w, self.h)
            for d, k in self.late:
                img = glass(img, d, theme=self.theme, **k)
            done.append(uri(img, self.w, self.h))
        return first, done


def picture(href, w, h, extra=""):
    return f'<image {extra} href="{href}" width="{w}" height="{h}" preserveAspectRatio="none"/>'


def develop(sheet, card, begin, strips=6, under=""):
    """The drawing turns to glass from left to right and stays. Only the light behind it keeps moving."""
    first, done = card.shots((0, .34, .67))
    w, h = card.w, card.h
    out = picture(first, w, h) + under
    defs = picture(done[0], w, h, 'id="g"')
    glassy = ""
    for i in range(strips):
        x = w * i / strips
        defs += f'<clipPath id="s{i}"><rect x="{n(x)}" width="{n(w/strips+.6)}" height="{h}"/></clipPath>'
        glassy += sheet.show(f'<use href="#g" clip-path="url(#s{i})"/>', begin + i * .16, .9)
    sheet.css.append(f".light{{animation:light 24s ease-in-out {n(begin + 2 - sheet.start)}s infinite}}@keyframes light{{0%,100%{{opacity:0}}35%,65%{{opacity:1}}}}")
    for i, d in enumerate(done[1:]):
        glassy += picture(d, w, h, f'class="light" style="animation-delay:{n(begin + 2 - sheet.start + i * 6)}s" opacity="0"')
    return f"<defs>{defs}</defs>" + out + glassy


def flat(shapes, fill, extra=""):
    return f'<path fill="{fill}" d="{"".join(c["d"] for c in shapes)}" {extra}/>'


def name(kind, theme, mobile):
    return OUT / f"{kind}-{theme}{'-mobile' if mobile else ''}.svg"


def hero(theme, mobile):
    w, h = (640, 816) if mobile else (1280, 680)
    s, c, ink = Sheet(w, h, 9, 1.2, 34, 1.5 if mobile else 1.15, theme), Card(theme, w, h, (.0, .0)), INK[theme]
    size, left, b1, b2 = (128, 36, 178, 300) if mobile else (252, 64, 240, 456)
    size = min(size, size * (w - left * 2) / width("Chaudhari", size, 800, -.03))
    glyphs = letters("Manish", left, b1, size, 800, -.03) + letters("Chaudhari", left, b2, size, 800, -.03)
    k = size / 252
    c.cut([x for g in glyphs for x in g], tint=(.36 if mobile else .30) if c.dark else .74, white=1.0 if c.dark else .12, band=19 * k, bend=30 * k, blur=2.5 * k, shadow=.5, lift=12 * k, rim=1.25, soften=1.6 * k)
    say = ["AI engineer. I build agents", "and RAG systems that run", "in production."] if mobile else ["AI engineer. I build agents and", "RAG systems that run in production."]
    f = 34 if mobile else 30
    px, py, pw, ph = (28, 356, 584, 180) if mobile else (56, 526, 590, 118)
    c.pane(px, py, pw, ph, 44)
    # a dock with one app per system
    t, gap = (88, 104) if mobile else (76, 90)
    dw, dh = gap * 5 + 22, t + 34
    dx, dy = (w - dw) / 2 if mobile else w - dw - 56, 672 if mobile else 526 + (118 - dh) / 2
    c.pane(dx, dy, dw, dh, 34, True)
    apps = ""
    for i, sy in enumerate(SYSTEMS.values()):
        x, y = dx + 11 + gap * (i + .5), dy + dh / 2
        c.tile(x, y, t)
        apps += flat(icon(sy["icon"], x, y, t * .56), ink)
    jobs = {a: [x for i, g in enumerate(glyphs) if i % 4 == a for x in g] for a in range(4)}
    rest = [(46, 556), (190, 582), (342, 556), (478, 582)] if mobile else [(905, 92), (1062, 128), (932, 186), (1094, 214)]
    art, cur = s.draft(jobs, .35, 3.8, 4.4, ink if theme == "light" else "#fff", rest, leave=7.4)
    words = "".join(text(l, px + 34, py + (ph - len(say) * f * 1.3) / 2 + f * (1.0 + i * 1.3), f, ink) for i, l in enumerate(say))
    ghost = flat([x for g in glyphs for x in g], ink, 'opacity=".16"')
    s.write(name("hero", theme, mobile), develop(s, c, 4.4, under=ghost) + words + s.show(apps, 5.4) + art + cur, "Four agents draw the name Manish Chaudhari, and it turns to glass")


def system(key, theme, mobile):
    sy, ink = SYSTEMS[key], INK[theme]
    nodes, facts, m = sy["nodes"], sy["facts"], len(sy["nodes"])
    w = 640 if mobile else 1280
    more = DETAILS[key]
    body_size, step, edge = (30, 41, 50) if mobile else (28, 40, 58)
    intro = lines_of(more["intro"], body_size, w - edge * 2)
    points = [lines_of(p, body_size, w - edge * 2 - 30) for p in more["points"]]
    stack_lines = lines_of(f"Built with {more['stack']}.", body_size, w - edge * 2)
    head = len(intro) * step
    tail = sum(len(p) * step + 12 for p in points) + len(stack_lines) * step + 34
    if mobile:
        row, t = (100, 78) if m > 5 else (124, 96)
        top = 64 + head
        below = top + row * m + 20 + len(facts) * 136
        h = below + tail + 40
        spots = [(102, top + row * (i + .5)) for i in range(m)]
    else:
        t = 104 if m > 5 else 132
        off = head + (30 if key == "interviews" else 6)
        below = off + 362 + 188
        h = below + tail + 36
        spots = [(44 + 1192 / m * (i + .5), 168 + off) for i in range(m)]
    s, c = Sheet(w, h, 7, 1.0, 34, 1.5 if mobile else 1.15, theme), Card(theme, w, h, sy["at"])
    c.pane(20, 20, w - 40, h - 40, 40, tint=.10 if c.dark else .34, blur=14)
    line = "#fff" if c.dark else ink
    jobs, icons, labels, wires = {a: [] for a in range(4)}, "", "", ""
    for i, ((x, y), (ic, label)) in enumerate(zip(spots, nodes)):
        stack = key == "interviews" and i == 2 and not mobile
        for q in ((-1, 0, 1) if stack else (0,)):
            size = 58 if stack else t
            yy = y + q * 70
            c.tile(x, yy, size)
            art = icon(ic, x, yy, size * .54)
            icons += flat(art, ink)
            jobs[(i + q) % 4] += box(x - size / 2, yy - size / 2, size, size, size * .27) + art
        if mobile:
            labels += text(label, x + t / 2 + 30, y + 13, 38, ink)
        else:
            labels += text(label, x, y + (140 if key == "interviews" else 114), 22 if m > 5 else (25 if m == 5 else 28), ink, anchor="middle")
        if i:
            (x0, y0), half = spots[i - 1], t / 2
            if mobile:
                ways = [f"M{n(x)} {n(y0+half)}V{n(y-half)}"]
            elif key == "interviews" and i in (2, 3):
                a, b = (half, 29) if i == 2 else (29, half)
                ways = []
                for q in (-1, 0, 1):
                    ya, yb = (y + q * 26, y + q * 70) if i == 2 else (y + q * 70, y + q * 26)
                    ways.append(f"M{n(x0+a)} {n(ya)}C{n((x0+x)/2)} {n(ya)} {n((x0+x)/2)} {n(yb)} {n(x-b)} {n(yb)}")
            else:
                ways = [f"M{n(x0+half)} {n(y)}H{n(x-half)}"]
            for q, d in enumerate(ways):
                wires += f'<path d="{d}" fill="none" stroke="{ink}" stroke-opacity=".38" stroke-width="3"/><path class="run" style="animation-delay:-{(i*.45+q*.6)%3.4:.2f}s" pathLength="100" d="{d}" fill="none" stroke="{ACCENT[theme]}" stroke-width="{10 if mobile else 8}" stroke-linecap="round" stroke-dasharray=".01 200"/>'
    figures = ""
    for i, (big, small) in enumerate(facts):
        if mobile:
            x, y, fw, fh = 44, top + row * m + 20 + i * 136, w - 88, 120
            c.pane(x, y, fw, fh, 34)
            bw = width(big, 58, 800, -.02)
            room = fw - bw - 76
            parts = lines_of(small, 29, room)
            figures += text(big, x + 28, y + 80, 58, ink, 800, track=-.02) + "".join(text(p, x + 48 + bw, y + 70 + (j - (len(parts) - 1) / 2) * 34, 29, ink) for j, p in enumerate(parts))
        else:
            gap = 20
            fw = (w - 96 - gap * (len(facts) - 1)) / len(facts)
            x, y, fh = 48 + i * (fw + gap), 362 + off, 188
            c.pane(x, y, fw, fh, 34)
            figures += text(big, x + 34, y + 98, 80, ink, 800, track=-.03) + text(small, x + 36, y + 148, 29, ink)
    words = "".join(text(l, edge, 72 + i * step, body_size, ink) for i, l in enumerate(intro))
    y = below + 52
    for p in points:
        words += f'<circle cx="{edge + 7}" cy="{n(y - body_size * .33)}" r="5" fill="{ACCENT[theme]}"/>' + "".join(text(l, edge + 30, y + i * step, body_size, ink) for i, l in enumerate(p))
        y += len(p) * step + 12
    words += "".join(text(l, edge, y + 10 + i * step, body_size, ink, 700) for i, l in enumerate(stack_lines))
    s.css.append(".run{animation:run 3.4s cubic-bezier(.5,0,.5,1) infinite}@keyframes run{0%{stroke-dashoffset:0;opacity:0}15%{opacity:1}85%{opacity:1}100%{stroke-dashoffset:-100;opacity:0}}")
    art, cur = s.draft(jobs, .3, 3.6, 4.2, line, leave=5.4)
    s.write(name(key, theme, mobile), develop(s, c, 4.2) + s.show(wires, 5.4) + s.show(icons, 4.8) + s.show(labels, 5.0) + figures + words + art + cur, sy["ask"])


def still(kind, theme, mobile, c, body, title, radius=30):
    s = Sheet(c.w, c.h, 10, 0, radius)
    s.write(name(kind, theme, mobile), picture(c.shots((0,))[1][0], c.w, c.h) + body, title)


def ask(key, theme, mobile):
    sy, ink = SYSTEMS[key], INK[theme]
    w, h = (640, 140) if mobile else (1280, 116)
    c = Card(theme, w, h, (sy["at"][0] + .2, sy["at"][1] + .1))
    c.pane(9, 9, w - 18, h - 18, 34, blur=12)
    t = 84 if mobile else 70
    c.tile(24 + t / 2, h / 2, t)
    size = 33 if mobile else 36
    parts = lines_of(sy["ask"], size, w - t - 130, 700)
    body = flat(icon(sy["icon"], 24 + t / 2, h / 2, t * .56), ink)
    body += "".join(text(p, 24 + t + 26, h / 2 + size * .34 + (i - (len(parts) - 1) / 2) * size * 1.2, size, ink, 700) for i, p in enumerate(parts))
    x, y = w - 58, h / 2
    body += f'<path d="M{x-11} {y-6}L{x} {y+6}L{x+11} {y-6}" fill="none" stroke="{ink}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>'
    still(f"ask-{key}", theme, mobile, c, body, sy["ask"], 6)  # nearly square, so it covers the browser's own triangle


def button(theme, mobile):
    if mobile:
        return
    w, h, ink = 470, 108, INK[theme]
    c = Card(theme, w, h, (.62, .42))
    c.pane(8, 8, w - 16, h - 16, 46, blur=9)
    body = flat(icon("chat-circle-dots", 64, 54, 46), ink) + text("Message me on LinkedIn", 102, 65, 31, ink, 700)
    still("linkedin", theme, False, c, body, "Message me on LinkedIn", 54)


def project(kind, theme, mobile):
    data = {"tokenlens": ("eye", "TokenLens", "A browser extension that reads any website's design and exports its colors, fonts and spacing for Tailwind, CSS or Figma. Everything stays in your browser.", "Private source", (1.3, 1.3)),
            "taskify": ("seal-check", "Taskify", "A to-do app where you drag tasks between active and completed lists.", "View the code", (.3, 1.45))}
    ic, title, about, note, at = data[kind]
    ink = INK[theme]
    w = 640 if mobile else 1280
    size = 32 if mobile else 30
    t = 116 if mobile else 168
    room = w - 104 if mobile else w - t - 170
    parts = lines_of(about, size, room)
    h = 212 + len(parts) * 44 + 100 if mobile else 288
    c = Card(theme, w, h, at)
    c.pane(20, 20, w - 40, h - 40, 40, tint=.11 if c.dark else .36, blur=13)
    if mobile:
        c.tile(52 + t / 2, 52 + t / 2, t)
        body = flat(icon(ic, 52 + t / 2, 52 + t / 2, t * .56), ink) + text(title, 52 + t + 28, 128, 52, ink, 800, track=-.02)
        body += "".join(text(p, 52, 224 + i * 44, size, ink) for i, p in enumerate(parts))
        nx, ny = 52, h - 104
    else:
        c.tile(60 + t / 2, h / 2, t)
        body = flat(icon(ic, 60 + t / 2, h / 2, t * .56), ink) + text(title, 60 + t + 44, 100, 54, ink, 800, track=-.02)
        body += "".join(text(p, 60 + t + 46, 152 + i * 42, size, ink) for i, p in enumerate(parts))
        nw = width(note, 25, 700) + 48
        nx, ny = w - 52 - nw, 52
    nw = width(note, 25, 700) + 48
    c.pane(nx, ny, nw, 54, 27, True, band=12, bend=12, blur=4, lift=6)
    body += text(note, nx + 24, ny + 36, 25, ink, 700)
    still(kind, theme, mobile, c, body, title)


def skills(theme, mobile):
    ink = INK[theme]
    w, size = (640, 29) if mobile else (1280, 27)
    ch, y, chips, body = size * 2, 52, [], ""
    for label, items in SKILLS:
        x0 = 48 if mobile else 214
        if mobile:
            body += text(label, 50, y + 30, 32, ink, 800)
            y += 48
        else:
            body += text(label, 60, y + 37, 30, ink, 800)
        x = x0
        for item in items.split(", "):
            cw = width(item, size) + size * 1.5
            if x + cw > w - 46:
                x, y = x0, y + ch + 12
            chips.append((x, y, cw))
            body += text(item, x + size * .75, y + ch * .665, size, ink)
            x += cw + 12
        y += ch + (34 if mobile else 26)
    h = round(y + 26)
    c = Card(theme, w, h, (1.05, 2.3))
    c.pane(20, 20, w - 40, h - 40, 40, tint=.10 if c.dark else .34, blur=13)
    for x, yy, cw in chips:
        c.pane(x, yy, cw, ch, ch / 2, True, band=12, bend=13, blur=4, lift=5)
    still("skills", theme, mobile, c, body, "Tools I work with")


def experience(theme, mobile):
    ink = INK[theme]
    w = 640 if mobile else 1280
    y, rows, body = 40, [], ""
    for when, what, where in WORK:
        if mobile:
            a, b = lines_of(what, 33, w - 128, 700), lines_of(where, 28, w - 128)
            rh = 62 + len(a) * 40 + len(b) * 36 + 18
            body += text(when, 66, y + 44, 27, ink, 600)
            body += "".join(text(p, 66, y + 88 + i * 40, 33, ink, 700) for i, p in enumerate(a))
            body += "".join(text(p, 66, y + 88 + len(a) * 40 - 2 + i * 36, 28, ink) for i, p in enumerate(b))
        else:
            rh = 108
            body += text(when, 76, y + 64, 30, ink, 700) + text(what, 330, y + 49, 32, ink, 700) + text(where, 330, y + 86, 26, ink)
        rows.append((y, rh))
        y += rh + 14
    h = round(y + 26)
    c = Card(theme, w, h, (2.2, .1))
    c.pane(20, 20, w - 40, h - 40, 40, tint=.10 if c.dark else .34, blur=13)
    for yy, rh in rows:
        c.pane(40, yy, w - 80, rh, 30, True, band=18, bend=18, blur=5, lift=6)
    still("experience", theme, mobile, c, body, "Experience, education and awards")


def run(job):
    fn, *args = job
    globals()[fn](*args)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    only = sys.argv[1:]
    jobs = []
    for theme in ("dark", "light"):
        for mobile in (False, True):
            jobs += [("hero", theme, mobile)] + [("system", k, theme, mobile) for k in SYSTEMS] + [("ask", k, theme, mobile) for k in SYSTEMS]
            jobs += [("project", k, theme, mobile) for k in ("tokenlens", "taskify")] + [(k, theme, mobile) for k in ("skills", "experience", "button")]
    jobs = [j for j in jobs if not only or j[0] in only or j[1] in only]
    with Pool(4) as p:
        p.map(run, jobs, chunksize=1)
