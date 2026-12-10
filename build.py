"""
Builds the profile README as a pink terminal session drawn straight onto the GitHub page:
every line is its own small transparent SVG (lines/*.svg), so lines that point somewhere
(projects, email, LinkedIn, X) are real links. Needs fontTools (to subset the font):

    python build.py
"""
import base64
import html
import io
import shutil
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).parent
REPO = "https://github.com/diya-18"
RAW = "https://raw.githubusercontent.com/diya-18/diya-18/main"

# ── content ────────────────────────────────────────────────────────────────
TAGLINE = "Backend + AI · ships to prod"

# (label, heading, kind, items); an item is (key, value) or (key, value, url)
SECTIONS = [
    ("SYSTEM", "diyaOS", "kv", [
        ("Kernel", "Go"),
        ("Runtime", "distributed systems · event-driven · real-time"),
        ("Shell", "LLM agents · multi-agent · RAG · NLP"),
        ("Packages", "gRPC · RabbitMQ · K8s · MQTT · Socket.IO"),
        ("Storage", "PostgreSQL · MongoDB · Prisma · Supabase"),
        ("Low-level", "C · C++17 · sockets · packet parsing"),
        ("Processes", "6 running in prod · 3 hackathon builds"),
        ("Roles", "Backend + AI · Forward-Deployed · Product Eng"),
        ("Now", "shipping Go + LLM systems · open to work"),
    ]),
    ("IMPACT", "by the numbers", "num", [
        ("99-100%", "handwritten registers read (EN/HI/PA)"),
        ("5,000", "centres scale-tested · 1.5s dashboard w/ RLS"),
        ("8.6%", "forecast error (WAPE) over 2,912 forecasts"),
        ("~1ms", "top-10 search over 100k passages (C kernel)"),
        ("4", "Go microservices, traced with Jaeger (MyRide)", "https://github.com/diya-18/MyRide"),
        ("88", "automated tests on a hackathon build"),
    ]),
    ("DEPLOYED", "live · click to open", "kv", [
        ("PHC Pulse", "multi-agent health logistics · Meta hack", "https://web-mu-six-60.vercel.app"),
        ("LookOver", "AI pull-request reviewer", "https://lookover-eta.vercel.app"),
        ("CodeRoom", "real-time collaborative code editor", "https://real-time-code-editor-wal9.onrender.com/"),
        ("IoT Hub", "MQTT telemetry + alerts dashboard", "https://iot-dashboard-lovat.vercel.app/login"),
    ]),
    ("SIDE QUESTS", "built for fun", "kv", [
        ("NetPulse", "C++17 packet inspector · L2-L7 · TLS SNI", "https://github.com/diya-18/NetPulse"),
        ("glitterglass", "search engine from scratch · Python + C", "https://glitterglass.onrender.com/"),
    ]),
    ("CONTACT", "say hi", "kv", [
        ("Email", "diyasharmaa2005@gmail.com", "mailto:diyasharmaa2005@gmail.com"),
        ("LinkedIn", "in/diya-sharma-329449237", "https://www.linkedin.com/in/diya-sharma-329449237/"),
        ("X", "@diyasharma1605", "https://x.com/diyasharma1605"),
    ]),
]

THEMES = {   # text only: the page behind it is GitHub's own background
    "dark": dict(text="#ffd6ec", label="#ff5fae", tree="#8a5279", value="#ffc2e2", num="#ff6ec0",
                 user="#ff7ccb", dim="#c08aab", link="#ff8fd0", px_a="#ff8fd0", px_b="#d79cff", shadow="#4a2140"),
    "light": dict(text="#4d1534", label="#c8186a", tree="#d08fb1", value="#7a1a4b", num="#c8186a",
                  user="#b0125b", dim="#9c5a7e", link="#c8186a", px_a="#e0317f", px_b="#8a2fb8", shadow="#f6d0e1"),
}
# ───────────────────────────────────────────────────────────────────────────

FONT_FILE = ROOT / "fonts" / "vt323.woff2"   # VT323, SIL Open Font License (fonts/LICENSE)
FONT = "VT323,'Courier New',monospace"
FS, CW = 20, 8.0        # VT323 at 20px is 8px per glyph
W, H, BASE = 800, 26, 19  # every line image: same width so they all scale together on small screens
PX = 9                  # banner pixel size
USER, HOST = "diya", "sharma"
PROMPT = f"{USER}@{HOST}:~$ "

GLYPHS = {   # 5x7 pixel letters for the banner
    "D": ["1110.", "1..1.", "1...1", "1...1", "1...1", "1..1.", "1110."],
    "I": ["11111", "..1..", "..1..", "..1..", "..1..", "..1..", "11111"],
    "Y": ["1...1", "1...1", ".1.1.", "..1..", "..1..", "..1..", "..1.."],
    "A": [".111.", "1...1", "1...1", "11111", "1...1", "1...1", "1...1"],
    "S": [".1111", "1....", "1....", ".111.", "....1", "....1", "1111."],
    "H": ["1...1", "1...1", "1...1", "11111", "1...1", "1...1", "1...1"],
    "R": ["1111.", "1...1", "1...1", "1111.", "1.1..", "1..1.", "1...1"],
    "M": ["1...1", "11.11", "1.1.1", "1.1.1", "1...1", "1...1", "1...1"],
    " ": ["...", "...", "...", "...", "...", "...", "..."],
}


def esc(s):
    return html.escape(s, quote=False)


# ── the session, as a list of lines ────────────────────────────────────────
# a line is dict(spans=[(css class, text)], url=None, kind="text" | "banner", typing=None, cursor=False)

def build_lines():
    keyw = max(len(it[0]) for _, _, kind, items in SECTIONS if kind == "kv" for it in items)
    numw = max(len(it[0]) for _, _, kind, items in SECTIONS if kind == "num" for it in items)
    L = []
    add = lambda spans, **kw: L.append(dict(spans=spans, **kw))
    blank = lambda: L.append(None)

    add([("user", f"{USER}@{HOST}"), ("dim", ":~$ ")], typing="figlet diya sharma")
    L.append(dict(kind="banner", spans=[]))
    add([("dim", f"  {TAGLINE}")])
    blank()
    add([("user", f"{USER}@{HOST}"), ("dim", ":~$ ")], typing="neofetch --pink")
    add([("tree", "-" * 72)])
    for label, head, kind, items in SECTIONS:
        add([("label", f"[{label}]"), ("tree", " -> "), ("dim", head)])
        for j, it in enumerate(items):
            k, v, url = (*it, None) if len(it) == 2 else it
            branch = "`--" if j == len(items) - 1 else "|--"
            if kind == "num":
                spans = [("tree", f"  {branch} "), ("num", k.ljust(numw)), ("value", f"  {v}")]
            else:
                spans = [("tree", f"  {branch} "), ("key", k.ljust(keyw)), ("tree", " -> "),
                         ("link" if url else "value", v)]
            if url:
                spans.append(("label", "  >>"))
            add(spans, url=url)
        blank()
    add([("user", f"{USER}@{HOST}"), ("dim", ":~$ ")], cursor=True)
    return L


# ── rendering ──────────────────────────────────────────────────────────────

def font_face(chars):
    """VT323 cut down to the characters this line uses, so each little line file stays small."""
    opts = subset.Options()
    opts.flavor = "woff"
    opts.layout_features = []
    font = TTFont(FONT_FILE)
    sub = subset.Subsetter(opts)
    sub.populate(text=chars)
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff"
    font.save(buf)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"@font-face {{ font-family: 'VT323'; src: url(data:font/woff;base64,{b64}) format('woff'); }}"


def svg(w, h, c, face, body, defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}" font-size="{FS}px">
<defs>{defs}</defs>
<style>
{face}
text, tspan {{ white-space: pre; }}
.user {{ fill: {c['user']}; }} .dim {{ fill: {c['dim']}; }} .tree {{ fill: {c['tree']}; }} .label {{ fill: {c['label']}; }}
.key {{ fill: {c['text']}; }} .value {{ fill: {c['value']}; }} .num {{ fill: {c['num']}; }}
.link {{ fill: {c['link']}; text-decoration: underline; }}
.cursor {{ animation: blink 1.06s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .cursor {{ animation: none; }} }}
</style>
<g text-rendering="optimizeSpeed" shape-rendering="crispEdges">
{body}
</g>
</svg>'''


def render_line(line, c, face):
    spans = "".join(f'<tspan class="{cls}">{esc(t)}</tspan>' for cls, t in line["spans"])
    body, defs = f'<text x="0" y="{BASE}">{spans}</text>', ""
    n = sum(len(t) for _, t in line["spans"])
    if line.get("typing"):
        cmd = line["typing"]
        x0 = n * CW
        steps = ";".join(f"{i * CW:.1f}" for i in range(len(cmd) + 1))
        defs = (f'<clipPath id="t"><rect x="{x0:.1f}" y="0" height="{H}" width="0">'
                f'<animate attributeName="width" values="{steps}" dur="{len(cmd) * 0.06:.2f}s" begin="0.4s" '
                f'fill="freeze" calcMode="discrete"/></rect></clipPath>')
        body += f'<text x="{x0:.1f}" y="{BASE}" class="key" clip-path="url(#t)">{esc(cmd)}</text>'
    if line.get("cursor"):
        body += f'<rect class="cursor" x="{n * CW:.1f}" y="{BASE - 15}" width="{CW:.0f}" height="18" fill="{c["label"]}"/>'
    return svg(W, H, c, face, body, defs)


def render_banner(word, c):
    """Big pixel-block name: a soft offset shadow, then the pixels in a pink gradient."""
    cells, cx = [], 0
    for ch in word:
        g = GLYPHS[ch]
        cells += [((cx + k) * PX, 4 + r * PX) for r, row in enumerate(g) for k, bit in enumerate(row) if bit == "1"]
        cx += len(g[0]) + 1
    shadow = "".join(f'<rect x="{a + 3}" y="{b + 3}" width="{PX}" height="{PX}"/>' for a, b in cells)
    body = "".join(f'<rect x="{a}" y="{b}" width="{PX - 1}" height="{PX - 1}"/>' for a, b in cells)
    defs = (f'<linearGradient id="g" y1="0" y2="0" gradientUnits="userSpaceOnUse" x1="0" x2="{cx * PX}">'
            f'<stop offset="0" stop-color="{c["px_a"]}"/><stop offset="1" stop-color="{c["px_b"]}"/></linearGradient>')
    return svg(W, 7 * PX + 14, c, "", f'<g fill="{c["shadow"]}">{shadow}</g><g fill="url(#g)">{body}</g>', defs)


def alt(line):
    if line["kind"] == "banner":
        return "DIYA SHARMA"
    return ("".join(t for _, t in line["spans"]) + (line.get("typing") or "")).strip() or " "


def main():
    lines = build_lines()
    out = ROOT / "lines"
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir()
    rows, n = [], 0
    for line in lines:
        if line is None:
            rows.append("<br>")
            continue
        line.setdefault("kind", "text")
        n += 1
        name = f"{n:02d}"
        face = "" if line["kind"] == "banner" else font_face("".join(t for _, t in line["spans"]) + (line.get("typing") or ""))
        for t, c in THEMES.items():
            doc = render_banner("DIYA SHARMA", c) if line["kind"] == "banner" else render_line(line, c, face)
            (out / f"{name}_{t}.svg").write_text(doc, encoding="utf-8")
        pic = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{RAW}/lines/{name}_dark.svg">'
               f'<img alt="{html.escape(alt(line))}" src="{RAW}/lines/{name}_light.svg" align="top"></picture>')
        rows.append(f'<a href="{line.get("url") or REPO}">{pic}</a><br>')
    (ROOT / "README.md").write_text("<p>\n" + "\n".join(rows) + "\n</p>\n", encoding="utf-8")
    print(f"built {n} lines x {len(THEMES)} themes and README")


if __name__ == "__main__":
    main()
