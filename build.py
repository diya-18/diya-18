"""
Builds the flat pink terminal profile card (dark_mode.svg, light_mode.svg) and the clickable
project buttons under it (links/*.svg). Standard library only:

    python build.py
"""
import base64
import html
from pathlib import Path

ROOT = Path(__file__).parent

# ── content ────────────────────────────────────────────────────────────────
TAGLINE = "Backend + AI · ships to prod"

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
        ("4", "Go microservices, traced with Jaeger"),
        ("88", "automated tests on a hackathon build"),
    ]),
    ("DEPLOYED", "live", "kv", [
        ("PHC Pulse", "multi-agent health logistics · Meta hack"),
        ("LookOver", "AI pull-request reviewer"),
        ("CodeRoom", "real-time collaborative code editor"),
        ("IoT Hub", "MQTT telemetry + alerts dashboard"),
    ]),
    ("SIDE QUESTS", "built for fun", "kv", [
        ("NetPulse", "C++17 packet inspector · L2-L7 · TLS SNI"),
        ("glitterglass", "search engine from scratch · Python + C"),
    ]),
    ("CONTACT", "say hi", "kv", [
        ("Email", "diyasharmaa2005@gmail.com"),
        ("LinkedIn", "in/diya-sharma-329449237"),
        ("X", "@diyasharma1605"),
    ]),
]

# clickable buttons under the card: (file id, label, kind, url) — kind "live" or "code"
LINKS = [
    ("phc-pulse", "PHC Pulse", "live", "https://web-mu-six-60.vercel.app"),
    ("lookover", "LookOver", "live", "https://lookover-eta.vercel.app"),
    ("coderoom", "CodeRoom", "live", "https://real-time-code-editor-wal9.onrender.com/"),
    ("iot-hub", "IoT Hub", "live", "https://iot-dashboard-lovat.vercel.app/login"),
    ("glitterglass", "glitterglass", "live", "https://glitterglass.onrender.com/"),
    ("myride", "MyRide", "code", "https://github.com/diya-18/MyRide"),
    ("netpulse", "NetPulse", "code", "https://github.com/diya-18/NetPulse"),
]
CONTACT_LINKS = [
    ("email", "Email", "mail", "mailto:diyasharmaa2005@gmail.com"),
    ("linkedin", "LinkedIn", "in", "https://www.linkedin.com/in/diya-sharma-329449237/"),
    ("x", "X", "x", "https://x.com/diyasharma1605"),
]

THEMES = {
    # deep plum terminal, pink phosphor text
    "dark": dict(screen="#14090f", edge="#3a1f31", text="#ffd6ec", label="#ff5fae", tree="#7a4569",
                 value="#ffc2e2", num="#ff6ec0", user="#ff7ccb", dim="#b07a9c",
                 px_a="#ff8fd0", px_b="#d79cff", shadow="#4a2140"),
    # pale pink paper terminal, magenta ink
    "light": dict(screen="#fff3f8", edge="#efc4d8", text="#4d1534", label="#c8186a", tree="#cf8fb0",
                  value="#7a1a4b", num="#c8186a", user="#b0125b", dim="#9c5a7e",
                  px_a="#e0317f", px_b="#8a2fb8", shadow="#f2c6da"),
}
# ───────────────────────────────────────────────────────────────────────────

FONT_FILE = ROOT / "fonts" / "vt323.woff2"   # VT323, SIL Open Font License (fonts/LICENSE)
FS, CW, LH = 20, 8.0, 21            # VT323 at 20px is 8px per glyph
PAD = 28                            # inner margin of the terminal
GAP = 48                            # space between the two columns
PX = 9                              # banner pixel size
FONT = "VT323,'Courier New',monospace"
USER, HOST = "diya", "sharma"
LEFT, RIGHT = ["SYSTEM", "IMPACT"], ["DEPLOYED", "SIDE QUESTS", "CONTACT"]

# 5x7 pixel letters for the banner
GLYPHS = {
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


def font_face():
    b64 = base64.b64encode(FONT_FILE.read_bytes()).decode()
    return f"@font-face {{ font-family: 'VT323'; src: url(data:font/woff2;base64,{b64}) format('woff2'); }}"


def esc(s):
    return html.escape(s, quote=False)


def banner(word, x, y, c):
    """Big pixel-block name: a soft offset shadow, then the pixels filled with a pink gradient."""
    cells, cx = [], 0
    for ch in word:
        g = GLYPHS[ch]
        for r, row in enumerate(g):
            for k, bit in enumerate(row):
                if bit == "1":
                    cells.append((x + (cx + k) * PX, y + r * PX))
        cx += len(g[0]) + 1
    shadow = "".join(f'<rect x="{a + 3}" y="{b + 3}" width="{PX}" height="{PX}"/>' for a, b in cells)
    body = "".join(f'<rect x="{a}" y="{b}" width="{PX - 1}" height="{PX - 1}"/>' for a, b in cells)
    return (f'<g fill="{c["shadow"]}">{shadow}</g><g fill="url(#g)">{body}</g>', cx * PX)


def column(names):
    secs = [s for s in SECTIONS if s[0] in names]
    keyw = max([len(k) for _, _, kind, items in secs if kind == "kv" for k, _ in items] or [0])
    numw = max([len(k) for _, _, kind, items in secs if kind == "num" for k, _ in items] or [0])
    rows, cols = [], 0
    for label, head, kind, items in secs:
        if rows:
            rows.append("")
        rows.append(f'<tspan class="label">[{label}]</tspan><tspan class="tree"> -&gt; </tspan>'
                    f'<tspan class="dim">{esc(head)}</tspan>')
        for j, (k, v) in enumerate(items):
            branch = "`--" if j == len(items) - 1 else "|--"
            if kind == "num":
                rows.append(f'<tspan class="tree">  {branch} </tspan><tspan class="num">{esc(k.ljust(numw))}</tspan>'
                            f'<tspan class="value">  {esc(v)}</tspan>')
                cols = max(cols, 6 + numw + 2 + len(v))
            else:
                rows.append(f'<tspan class="tree">  {branch} </tspan><tspan class="key">{esc(k.ljust(keyw))}</tspan>'
                            f'<tspan class="tree"> -&gt; </tspan><tspan class="value">{esc(v)}</tspan>')
                cols = max(cols, 6 + keyw + 4 + len(v))
    return rows, cols


def prompt(x, y, cmd=None, clip=None):
    p = f'<text x="{x}" y="{y}"><tspan class="user">{USER}@{HOST}</tspan><tspan class="dim">:~$</tspan></text>'
    if cmd:
        cx = x + (len(f"{USER}@{HOST}:~$") + 1) * CW
        attr = f' clip-path="url(#{clip})"' if clip else ""
        p += f'<text x="{cx:.1f}" y="{y}" class="key"{attr}>{esc(cmd)}</text>'
    return p


def render(theme):
    c = THEMES[theme]
    lrows, lcols = column(LEFT)
    rrows, rcols = column(RIGHT)
    rx = PAD + lcols * CW + GAP
    width = int(rx + rcols * CW + PAD)
    plen = len(f"{USER}@{HOST}:~$ ")
    cmd1, cmd2 = "figlet diya sharma", "neofetch --pink"

    y = PAD + 16
    out_rows = [prompt(PAD, y, cmd1, "t1")]
    by = y + 18
    art, bw = banner("DIYA SHARMA", PAD, by, c)
    y = by + 7 * PX + 30
    out_rows.append(f'<text x="{PAD}" y="{y}" class="dim">  {esc(TAGLINE)}</text>')
    y += LH * 2
    out_rows.append(prompt(PAD, y, cmd2, "t2"))
    y += 8
    out_rows.append(f'<text x="{PAD}" y="{y + LH - 6}" class="tree">{"-" * int((width - 2 * PAD) / CW)}</text>')
    y += LH * 2
    top = y
    for i, r in enumerate(lrows):
        if r:
            out_rows.append(f'<text x="{PAD}" y="{top + i * LH}">{r}</text>')
    for i, r in enumerate(rrows):
        if r:
            out_rows.append(f'<text x="{rx:.1f}" y="{top + i * LH}">{r}</text>')
    y = top + (max(len(lrows), len(rrows)) + 1) * LH
    out_rows.append(prompt(PAD, y))
    out_rows.append(f'<rect class="cursor" x="{PAD + plen * CW:.1f}" y="{y - 15}" width="{CW:.0f}" height="18" fill="{c["label"]}"/>')
    height = int(y + PAD)

    def typing(cid, n, begin):
        steps = ";".join(f"{i * CW:.1f}" for i in range(n + 1))
        x0 = PAD + plen * CW
        return (f'<clipPath id="{cid}"><rect x="{x0:.1f}" y="0" height="{height}" width="0">'
                f'<animate attributeName="width" values="{steps}" dur="{n * 0.06:.2f}s" begin="{begin}s" '
                f'fill="freeze" calcMode="discrete"/></rect></clipPath>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="{FONT}" font-size="{FS}px">
<defs>
<linearGradient id="g" y1="0" y2="0" gradientUnits="userSpaceOnUse" x1="{PAD}" x2="{PAD + bw}">
<stop offset="0" stop-color="{c['px_a']}"/><stop offset="1" stop-color="{c['px_b']}"/>
</linearGradient>
{typing("t1", len(cmd1), 0.3)}
{typing("t2", len(cmd2), 1.6)}
</defs>
<style>
{font_face()}
text, tspan {{ white-space: pre; }}
.user {{ fill: {c['user']}; }} .dim {{ fill: {c['dim']}; }} .tree {{ fill: {c['tree']}; }}
.label {{ fill: {c['label']}; }} .key {{ fill: {c['text']}; }} .value {{ fill: {c['value']}; }}
.num {{ fill: {c['num']}; }}
.cursor {{ animation: blink 1.06s steps(1) infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .cursor {{ animation: none; }} }}
</style>
<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="10" fill="{c['screen']}" stroke="{c['edge']}" stroke-width="1.5"/>
<g text-rendering="optimizeSpeed" shape-rendering="crispEdges">
{art}
{chr(10).join(out_rows)}
</g>
</svg>'''


def button(label, kind, theme):
    """A flat terminal key: [*] PHC Pulse >>  (live), [</>] MyRide >> (code), [@] Email >> (contact)."""
    c = THEMES[theme]
    icon = {"live": "[*]", "code": "[</>]", "mail": "[@]", "in": "[in]", "x": "[x]"}[kind]
    w = int(len(f"{icon} {label} >>") * CW + 28)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="32" viewBox="0 0 {w} 32" font-family="{FONT}" font-size="20px">
<style>{font_face()} text, tspan {{ white-space: pre; }}</style>
<rect x="1" y="1" width="{w - 2}" height="30" rx="6" fill="{c['screen']}" stroke="{c['label']}" stroke-width="1.5"/>
<text x="14" y="22" text-rendering="optimizeSpeed"><tspan fill="{c['label']}">{esc(icon)}</tspan><tspan fill="{c['value']}"> {esc(label)} </tspan><tspan fill="{c['dim']}">&gt;&gt;</tspan></text>
</svg>'''


def readme():
    raw = "https://raw.githubusercontent.com/diya-18/diya-18/main"
    parts = [f'''<a href="https://github.com/diya-18">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="{raw}/dark_mode.svg">
    <img alt="diya@sharma — Backend + AI. Go, distributed systems, LLM agents. Roles: Backend + AI, Forward-Deployed, Product Engineering." src="{raw}/light_mode.svg">
  </picture>
</a>

<p>''']
    for fid, label, kind, url in LINKS:
        parts.append(f'''  <a href="{url}"><picture><source media="(prefers-color-scheme: dark)" srcset="links/{fid}_dark.svg"><img alt="{label}" src="links/{fid}_light.svg"></picture></a>''')
    parts.append("</p>\n\n<p>")
    for fid, label, kind, url in CONTACT_LINKS:
        parts.append(f'''  <a href="{url}"><picture><source media="(prefers-color-scheme: dark)" srcset="links/{fid}_dark.svg"><img alt="{label}" src="links/{fid}_light.svg"></picture></a>''')
    parts.append("</p>\n")
    return "\n".join(parts)


def main():
    (ROOT / "links").mkdir(exist_ok=True)
    for t in THEMES:
        (ROOT / f"{t}_mode.svg").write_text(render(t), encoding="utf-8")
        for fid, label, kind, _ in LINKS + CONTACT_LINKS:
            (ROOT / "links" / f"{fid}_{t}.svg").write_text(button(label, kind, t), encoding="utf-8")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    print("built card, buttons and README")


if __name__ == "__main__":
    main()
