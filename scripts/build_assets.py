"""Builds the SVGs used in README.md.  Run:
    uv run --with fonttools --with brotli python scripts/build_assets.py
Fonts are subset and embedded, because GitHub blocks external requests from SVGs."""
import base64, io, re, urllib.request
from html import escape
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets"
FAMILY = "Plus+Jakarta+Sans"
_cache = {}

def font_bytes(weight):
    if weight not in _cache:
        css = urllib.request.urlopen(urllib.request.Request(
            f"https://fonts.googleapis.com/css2?family={FAMILY}:wght@{weight}",
            headers={"User-Agent": "curl/8"}), timeout=30).read().decode()
        _cache[weight] = urllib.request.urlopen(re.search(r"url\((.*?)\)", css)[1], timeout=30).read()
    return _cache[weight]

def face(weight, chars):
    f = TTFont(io.BytesIO(font_bytes(weight)))
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern", "liga"]
    s = subset.Subsetter(o); s.populate(text=chars); s.subset(f)
    f.flavor = "woff2"; b = io.BytesIO(); f.save(b)
    return (f"@font-face{{font-family:R;font-weight:{weight};src:url(data:font/woff2;base64,"
            f"{base64.b64encode(b.getvalue()).decode()}) format('woff2')}}")

INK, MUTED, AMBER, GOLD, GREEN, RED = "#F7F1E7", "#CFC4B3", "#FF9E2C", "#FFD08A", "#7ED9A0", "#F08A72"
PANEL, LINE = "#1D150E", "#4A3827"

def t(x, y, s, size=20, fill=INK, w=400, anchor="start", cls=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{w}" '
            f'text-anchor="{anchor}" class="{cls}">{escape(s)}</text>')

def r(x, y, w, h, rx=10, fill=PANEL, stroke="none", cls="", extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" class="{cls}" {extra}/>'

def svg(name, w, h, body, label, css="", glow=(0.8, 0.0), tint=("#6B3A12", "#2A1A0D")):
    text = "".join(re.findall(r">([^<]+)</text>", body)) + " "
    text = text.replace("&#x27;", "'").replace("&amp;", "&")
    fonts = "".join(face(k, text) for k in (400, 600))
    doc = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
<style>{fonts}text{{font-family:R,'Segoe UI',system-ui,sans-serif}}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.pulse{{display:none}}}}</style>
<defs><radialGradient id="g" cx="{glow[0]}" cy="{glow[1]}" r="0.85"><stop offset="0" stop-color="{tint[0]}"/><stop offset=".45" stop-color="{tint[1]}"/><stop offset="1" stop-color="#120D09"/></radialGradient>
<clipPath id="c"><rect width="{w}" height="{h}" rx="22"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#g)"/>{body}</g>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="21" fill="none" stroke="{LINE}" stroke-width="2"/></svg>'''
    (OUT / name).write_text(doc, encoding="utf-8")
    print(name, len(doc) // 1024, "KB")

# ---------------------------------------------------------------- hero
def node(x, y, w, s, stroke=LINE, fill=PANEL, ink=INK, size=22):
    return r(x, y - 29, w, 58, 29, fill, stroke, extra='stroke-width="2"') + t(x + w / 2, y + 8, s, size, ink, 600, "middle")

PULSE = """.pulse{offset-rotate:0deg;animation:go 7s linear infinite}
.a{offset-path:path('%s')}.b{offset-path:path('%s');animation-delay:3.5s;opacity:0}
@keyframes go{0%%{offset-distance:0%%;opacity:0}6%%{opacity:1}44%%{opacity:1}50%%,100%%{offset-distance:100%%;opacity:0}}"""

def hero():
    up, down = "M210 375H760C820 375 810 330 870 330H900", "M210 375H760C820 375 810 420 870 420H900"
    b = t(64, 126, "Rajkumar Rudrashetty", 70, INK, 600)
    b += t(66, 190, "AI engineer building RAG systems and AI agents", 32, GOLD)
    b += t(66, 238, "that show their sources, and ask a person when they're unsure.", 32, GOLD)
    b += r(888, 44, 256, 48, 24, "#1E3328", GREEN) + r(907, 61, 14, 14, 7, GREEN) + t(932, 75, "Open for freelance", 21, "#C9F5D8", 600)
    for p in (up, down): b += f'<path d="{p}" fill="none" stroke="#7A5A38" stroke-width="3"/>'
    b += node(64, 375, 170, "Question") + node(300, 375, 200, "Find sources") + node(566, 375, 200, "Sure enough?", AMBER)
    b += node(896, 330, 240, "Answer + citations", AMBER, AMBER, "#1B1108") + node(896, 420, 240, "A person steps in", GOLD)
    b += f'<circle r="8" fill="{GOLD}" class="pulse a"/><circle r="8" fill="{GOLD}" class="pulse b"/>'
    # draw pulses beneath nodes: move them right after the paths
    c = re.findall(r'<circle.*?/>', b); b = re.sub(r'<circle.*?/>', '', b)
    i = b.index('<rect'); b = b[:i] + "".join(c) + b[i:]
    lab = "Rajkumar Rudrashetty, AI engineer building RAG systems and AI agents that show their sources, and ask a person when they're unsure."
    svg("banner.svg", 1200, 490, b, lab, PULSE % (up, down))

    up, down = "M300 422V605C300 650 165 635 165 700", "M300 422V605C300 650 435 635 435 700"
    b = t(40, 92, "Rajkumar", 66, INK, 600) + t(40, 160, "Rudrashetty", 66, INK, 600)
    for i, s in enumerate(("AI engineer building RAG systems", "and AI agents that show their sources,", "and ask a person when they're unsure.")):
        b += t(42, 212 + i * 38, s, 28, GOLD)
    b += r(40, 312, 280, 52, 26, "#1E3328", GREEN) + r(60, 331, 14, 14, 7, GREEN) + t(86, 346, "Open for freelance", 23, "#C9F5D8", 600)
    for p in (up, down): b += f'<path d="{p}" fill="none" stroke="#7A5A38" stroke-width="3"/>'
    b += "".join(c)
    b += node(180, 420, 240, "Question", size=26) + node(180, 510, 240, "Find sources", size=26) + node(180, 600, 240, "Sure enough?", AMBER, size=26)
    b += node(34, 715, 262, "Answer + citations", AMBER, AMBER, "#1B1108", 26) + node(312, 715, 262, "A person steps in", GOLD, size=26)
    svg("banner-mobile.svg", 600, 780, b, lab, PULSE % (up, down))

# ---------------------------------------------------------------- cards
def card(name, title, lines, stack, art, css="", state=None):
    b = art + f'<path d="M0 200H600" stroke="{LINE}" stroke-width="2"/>' + r(0, 201, 600, 199, 0, "#150F0A")
    b += t(32, 250, title, 36, INK, 600)
    if state: b += t(568, 248, state, 20, GOLD, 400, "end")
    for i, s in enumerate(lines): b += t(32, 289 + i * 31, s, 24, MUTED)
    b += t(32, 370, stack, 20, AMBER)
    svg(name, 600, 400, b, f"{title}: {' '.join(lines)}", css, (0.5, 0))

def bar(x, y, w, fill="#5A4632", h=9, cls="", extra=""): return r(x, y, w, h, h / 2, fill, cls=cls, extra=extra)

def cards():
    # DocChat: a cited answer pointing at the passage on the page
    a = r(32, 34, 300, 138, 14, PANEL, LINE) + bar(54, 60, 240) + bar(54, 84, 206) + bar(54, 108, 150)
    a += r(214, 98, 38, 28, 8, AMBER) + t(233, 118, "1", 19, "#1B1108", 600, "middle") + bar(54, 136, 190)
    a += '<path d="M252 112C330 112 340 98 412 98" fill="none" stroke="#FF9E2C" stroke-width="3" stroke-dasharray="7 7" class="d"/>'
    a += r(400, 22, 150, 162, 8, "#F3EADB") + "".join(bar(418, y, w, "#C9BBA5", 7) for y, w in ((42, 112), (58, 98), (74, 106), (128, 112), (144, 86), (160, 104)))
    a += r(412, 88, 126, 28, 5, "#FFC46B", cls="h") + bar(418, 94, 112, "#8A5A1C", 6) + bar(418, 105, 80, "#8A5A1C", 6)
    card("docchat.svg", "DocChat", ("Ask questions about your PDFs. Every", "answer links to the page it came from."), "FastAPI, Qdrant, React, Redis", a,
         ".d{animation:d 1.6s linear infinite}@keyframes d{to{stroke-dashoffset:-28}}.h{animation:h 3.2s ease-in-out infinite}@keyframes h{50%{opacity:.55}}")
    # HelpFlow: the handoff moment
    a = r(210, 24, 358, 44, 16, "#4A3018") + t(230, 53, "I was charged twice. Refund me?", 21)
    a += r(32, 80, 366, 44, 16, PANEL, LINE) + t(52, 109, "I'll bring in a person for this.", 21, MUTED)
    a += '<g class="p">' + f'<circle cx="54" cy="156" r="20" fill="{GREEN}"/>' + t(54, 163, "P", 20, "#10251A", 600, "middle") + r(84, 134, 356, 44, 16, "#1E3328") + t(104, 163, "Hi, Priya here. Checking it now.", 21) + "</g>"
    card("helpflow.svg", "HelpFlow", ("Support agent that answers from your", "site and hands hard cases to your team."), "FastAPI, LangGraph, Qdrant, n8n, Next.js", a,
         ".p{animation:p 6s ease-out infinite}@keyframes p{0%,12%{opacity:0;transform:translateY(10px)}22%,100%{opacity:1;transform:none}}")
    # DocSmith: the agent's plan next to the document it is writing
    a = ""
    for i, s in enumerate(("Plan the sections", "Write each section", "Format as Word")):
        y = 52 + i * 48
        a += r(36, y - 18, 28, 28, 8, PANEL, "#7A5A38", extra='stroke-width="2"')
        a += f'<path d="M43 {y-4}l6 7 11-13" fill="none" stroke="{GREEN}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" class="k" style="animation-delay:{i*1.1}s"/>' + t(80, y + 4, s, 23)
    a += r(392, 22, 158, 162, 8, "#F3EADB") + bar(410, 42, 84, "#8A5A1C", 11)
    for i, w in enumerate((122, 108, 116, 70, 120, 98)):
        a += bar(410, 66 + i * 18, w, "#C9BBA5", 7, "k", f'style="animation-delay:{i*.5}s"')
    card("docsmith.svg", "DocSmith", ("Describe a document. An agent plans it,", "writes it and returns a Word file."), "LangChain Deep Agents, FastAPI, React", a,
         ".k{animation:k 7s ease-out infinite}@keyframes k{0%{opacity:0}8%,100%{opacity:1}}")
    # Competitor intelligence: engagement by format, with the gap marked
    a = f'<path d="M40 172H560" stroke="{LINE}" stroke-width="2"/>'
    for i, h in enumerate((62, 96, 78, 118, 54)):
        a += r(56 + i * 70, 172 - h, 40, h, 6, "#8A5F33", cls="g", extra=f'style="animation-delay:{i*.12}s"')
    a += r(416, 40, 128, 132, 10, "none", AMBER, extra='stroke-width="3" stroke-dasharray="8 8"') + t(480, 100, "Open", 23, GOLD, 600, "middle") + t(480, 128, "topic", 23, GOLD, 600, "middle")
    card("competitor.svg", "Competitor Intelligence", ("Studies competitors' LinkedIn posts, finds", "the gaps, and plans 30 days of content."), "LangGraph, FastAPI, SQLite, React", a,
         ".g{transform-box:fill-box;transform-origin:bottom;animation:g 1s ease-out both}@keyframes g{from{transform:scaleY(0)}}")
    # LeadFlow: approval gate
    a = "".join(r(32 + i * 14, 34 + i * 16, 220, 96, 12, PANEL, LINE) for i in range(3))
    a += t(80, 98, "Hiring: AI engineer", 19) + bar(80, 114, 150) + bar(80, 132, 110)
    a += '<path d="M300 104H352" stroke="#FF9E2C" stroke-width="3" stroke-dasharray="7 7" class="d"/>'
    a += r(364, 34, 204, 138, 14, PANEL, LINE) + t(384, 66, "Draft email", 21, MUTED) + bar(384, 80, 160) + bar(384, 98, 124)
    a += r(384, 122, 164, 38, 19, AMBER, cls="h") + t(466, 148, "Approve", 21, "#1B1108", 600, "middle")
    card("leadflow.svg", "LeadFlow", ("Finds companies hiring, drafts outreach,", "and sends only what you approve."), "n8n, LangGraph, Supabase, Next.js", a,
         ".d{animation:d 1.6s linear infinite}@keyframes d{to{stroke-dashoffset:-28}}.h{animation:h 3.2s ease-in-out infinite}@keyframes h{50%{opacity:.7}}", "In progress")
    # DevMind: fail, patch, pass, wait
    a = r(32, 24, 536, 154, 14, "#0D0906", LINE)
    for i, (dot, s, ink) in enumerate(((RED, "Tests failed. Reading the error.", MUTED), (GOLD, "Patch written. Running tests again.", MUTED), (GREEN, "Tests passed.", MUTED), (AMBER, "Waiting for your approval", INK))):
        y = 56 + i * 34
        a += f'<g class="k" style="animation-delay:{i*1.1}s"><circle cx="60" cy="{y-7}" r="7" fill="{dot}"/>' + t(82, y, s, 22, ink, 600 if i == 3 else 400) + "</g>"
    card("devmind.svg", "DevMind", ("Coding agent that fixes an issue, runs the", "tests, then waits for a human to approve."), "Python, FastAPI, sandboxed test runs", a,
         ".k{animation:k 9s ease-out infinite}@keyframes k{0%{opacity:0}6%,100%{opacity:1}}", "In progress")

# ---------------------------------------------------------------- lower sections
AMB, ROSE, TEAL, PLUM = ("#7A4212", "#2A1A0D"), ("#7A2438", "#2A1015"), ("#0F5A50", "#0B2320"), ("#54298A", "#1D1230")
PINK, AQUA, LILAC = "#FF8FA3", "#5FE0C8", "#C4A1FF"

def icon(slug):
    if slug not in _cache:
        u = f"https://cdn.jsdelivr.net/npm/simple-icons@latest/icons/{slug}.svg"
        _cache[slug] = re.search(r' d="([^"]+)"', urllib.request.urlopen(u, timeout=30).read().decode())[1]
    return _cache[slug]

def heading(name, s, ink):
    w = 120 + len(s) * 19
    x = (600 - w) / 2
    body = r(x, 14, w, 68, 34, "#17100A", ink, extra='stroke-width="2.5"') + f'<circle cx="{x+36}" cy="48" r="7" fill="{ink}"/><circle cx="{x+w-36}" cy="48" r="7" fill="{ink}"/>' + t(300, 59, s, 33, INK, 600, "middle")
    f = face(600, s)
    (OUT / f"h-{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 96" width="600" height="96" role="img" aria-label="{escape(s)}"><style>{f}text{{font-family:R,\'Segoe UI\',system-ui,sans-serif}}</style>{body}</svg>', encoding="utf-8")

def service(name, need, lines, tint, ink, art):
    b = r(32, 38, 104, 104, 26, "#120D09", ink, extra='stroke-width="2.5"')
    b += f'<g transform="translate(84 90)" fill="none" stroke="{ink}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" class="f">{art}</g>'
    b += t(164, 72, need, 27, INK, 600)
    for i, s in enumerate(lines): b += t(164, 110 + i * 32, s, 23, "#E6DCCB")
    svg(f"do-{name}.svg", 600, 180, b, f"{need}: {' '.join(lines)}", ".f{animation:f 4s ease-in-out infinite}@keyframes f{50%{opacity:.6}}", (0, 0), tint)

def tools(name, title, tint, ink, items):
    b = t(32, 54, title, 30, ink, 600)
    for i, (label, slug, color) in enumerate(items):
        x, y = 28 + (i % 2) * 276, 80 + (i // 2) * 66
        b += r(x, y, 268, 54, 16, "#120D09", "#FFFFFF", extra='stroke-opacity=".14"')
        b += f'<path transform="translate({x+16} {y+13}) scale(1.17)" fill="{color}" d="{icon(slug)}"/>' + t(x + 60, y + 35, label, 23, INK)
    svg(f"tools-{name}.svg", 600, 294, b, f"{title}: " + ", ".join(i[0] for i in items), "", (1, 0), tint)

def small(name, title, lines, tint, ink):
    b = r(0, 0, 10, 156, 0, ink) + t(36, 52, title, 28, INK, 600)
    for i, s in enumerate(lines): b += t(36, 90 + i * 32, s, 23, "#E6DCCB")
    b += f'<path d="M544 34h20v20M564 34l-24 24" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    svg(f"more-{name}.svg", 600, 156, b, f"{title}: {' '.join(lines)}", "", (1, 0), tint)

def lower():
    heading("projects", "Projects", AMBER); heading("services", "What I can build for you", PINK)
    heading("tools", "Tools I work with", AQUA); heading("more", "Smaller projects", LILAC)
    service("docs", "Answers from your documents", ("RAG search and chat, with", "citations people can check"), AMB, GOLD,
            '<path d="M-22-30H8L24-14V30H-22Z"/><path d="M-10-4H12M-10 12H12"/>')
    service("support", "Less repetitive support work", ("A support agent with clear rules", "for handing over to your team"), ROSE, PINK,
            '<path d="M-30-24H30V14H-4L-18 28V14H-30Z"/><path d="M-14-5H14"/>')
    service("automate", "A manual process automated", ("Agents and n8n workflows, with", "approval before anything is sent"), TEAL, AQUA,
            '<circle cx="-22" cy="0" r="9"/><circle cx="22" cy="-20" r="9"/><circle cx="22" cy="20" r="9"/><path d="M-14-4L14-16M-14 4L14 16"/>')
    service("product", "An AI idea made into a product", ("The backend, web app and hosting,", "with sign-in and usage limits"), PLUM, LILAC,
            '<path d="M0-30L28-15V15L0 30L-28 15V-15Z"/><path d="M-28-15L0 0L28-15M0 0V30"/>')
    tools("ai", "AI and agents", PLUM, LILAC, (("LangGraph", "langgraph", LILAC), ("LangChain", "langchain", AQUA), ("Deep Agents", "langchain", GOLD),
          ("MCP", "modelcontextprotocol", INK), ("Qdrant", "qdrant", "#FF4D74"), ("n8n", "n8n", "#FF5C8A")))
    tools("backend", "Backend", TEAL, AQUA, (("Python", "python", "#5BA4DC"), ("FastAPI", "fastapi", "#14C2A3"), ("PostgreSQL", "postgresql", "#7C8CFF"),
          ("Supabase", "supabase", "#3FCF8E"), ("Redis", "redis", "#FF5A4A"), ("SQLAlchemy", "sqlalchemy", "#F0705E")))
    tools("frontend", "Frontend", ROSE, PINK, (("React", "react", "#61DAFB"), ("Next.js", "nextdotjs", INK), ("TypeScript", "typescript", "#4C9BEA"),
          ("Tailwind CSS", "tailwindcss", "#22C5E8"), ("Vite", "vite", "#A58BFF"), ("Framer Motion", "framer", "#FF6BD6")))
    tools("hosting", "Hosting and delivery", AMB, GOLD, (("Docker", "docker", "#4AA8FF"), ("GitHub Actions", "githubactions", "#5AA2FF"), ("Cloudflare", "cloudflare", "#FF9A3D"),
          ("Railway", "railway", INK), ("Vercel", "vercel", INK)))
    small("myjobhunt", "MyJobHunt", ("Searches five job boards and", "drafts applications"), AMB, GOLD)
    small("researchpilot", "ResearchPilot", ("Two agents find arXiv papers and", "write a literature review"), PLUM, LILAC)
    small("missionpizza", "MissionPizza AI", ("Turns an OpenAPI spec into an MCP", "server that agents can use"), ROSE, PINK)
    small("shrimp", "Shrimp RAG Pipeline", ("Questions and answers over shrimp", "pond operations data"), TEAL, AQUA)
    small("ipl", "IPL Win Predictor", ("Live win probability during a", "cricket run chase"), TEAL, AQUA)
    small("olympics", "Olympics Data Analyzer", ("Explore 120 years of Olympic", "results in charts"), AMB, GOLD)

OUT.mkdir(exist_ok=True); hero(); cards(); lower()
