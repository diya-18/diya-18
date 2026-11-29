"""
Builds the pink neofetch profile card (dark_mode.svg, light_mode.svg) and the clickable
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

THEMES = {
    # deep CRT screen with pink phosphor
    "dark": dict(bezel="#241320", bezel_edge="#3d2236", screen="#12080f", text="#ffd6ec", label="#ff5fae",
                 tree="#7a4569", value="#ffc2e2", num="#ff6ec0", user="#ff7ccb", dim="#b07a9c",
                 ascii_a="#ff8fd0", ascii_b="#d79cff", scan="#000000", scan_op=0.16, vignette=0.45),
    # pale pink LCD with magenta ink
    "light": dict(bezel="#f3d3e2", bezel_edge="#e6b3cb", screen="#fff0f7", text="#4d1534", label="#c8186a",
                  tree="#cf8fb0", value="#7a1a4b", num="#c8186a", user="#b0125b", dim="#9c5a7e",
                  ascii_a="#c8186a", ascii_b="#7b2ea8", scan="#c8186a", scan_op=0.05, vignette=0.10),
}
# ───────────────────────────────────────────────────────────────────────────

FONT_FILE = ROOT / "fonts" / "vt323.woff2"   # VT323, SIL Open Font License (fonts/LICENSE)
FS, CW, LH = 20, 8.0, 21            # info panel: VT323 at 20px is 8px per glyph
A_FS, A_CW, A_LH = 12.75, 5.1, 11.3  # portrait: same grid as make_portrait.py
PANEL_COLS = 66
BEZEL = 12                          # monitor frame around the screen
FONT = "VT323,'Courier New',monospace"
RAMP = ".:;!ijkmN@"                 # light ink -> heavy ink


def font_face():
    b64 = base64.b64encode(FONT_FILE.read_bytes()).decode()
    return f"@font-face {{ font-family: 'VT323'; src: url(data:font/woff2;base64,{b64}) format('woff2'); }}"


def esc(s):
    return html.escape(s, quote=False)


def portrait_row(line, theme):
    """Digits are the photo's brightness (0-9). Dark mode draws bright areas heavy so the face glows;
    light mode draws dark areas heavy, like ink on paper. Each run of equal digits shares one <tspan>."""
    out, i = [], 0
    while i < len(line):
        j = i
        while j < len(line) and line[j] == line[i]:
            j += 1
        run = line[i:j]
        if run[0] == " ":
            out.append(run)
        else:
            if theme == "dark":   # bright = heavy; dark hair gets a floor so it reads as a solid silhouette
                ink = max(3, round(9 * (int(run[0]) / 9) ** 0.65))
                op = 0.42 + 0.58 * ink / 9
            else:
                ink = 9 - int(run[0])
                op = 0.18 + 0.82 * ink / 9
            out.append(f'<tspan fill-opacity="{op:.2f}">{RAMP[ink] * len(run)}</tspan>')
        i = j
    return "".join(out)


def panel_rows():
    keyw = max(len(k) for _, _, kind, items in SECTIONS if kind == "kv" for k, _ in items)
    numw = max(len(k) for _, _, kind, items in SECTIONS if kind == "num" for k, _ in items)
    rows = ["HEADER", "RULE"]
    for label, head, kind, items in SECTIONS:
        rows.append(("SECTION", f'<tspan class="label">[{label}]</tspan>'
                                f'<tspan class="tree"> -&gt; </tspan>'
                                f'<tspan class="value">{esc(head)}</tspan>'))
        for j, (k, v) in enumerate(items):
            branch = "`--" if j == len(items) - 1 else "|--"
            if kind == "num":
                rows.append(f'<tspan class="tree">  {branch} </tspan>'
                            f'<tspan class="num">{esc(k.ljust(numw))}</tspan>'
                            f'<tspan class="value">  {esc(v)}</tspan>')
            else:
                rows.append(f'<tspan class="tree">  {branch} </tspan><tspan class="key">{esc(k.ljust(keyw))}</tspan>'
                            f'<tspan class="tree"> -&gt; </tspan><tspan class="value">{esc(v)}</tspan>')
        rows.append("")
    rows.append("PROMPT")
    return rows


def render(theme):
    c = THEMES[theme]
    art = (ROOT / "portrait.txt").read_text().splitlines()
    ax = BEZEL + 22
    tx = ax + max(len(l) for l in art) * A_CW + 30
    rows = panel_rows()
    height = int(max(len(rows) * LH, len(art) * A_LH) + 40 + 2 * BEZEL)
    longest = max(len(k) + len(v) for _, _, _, items in SECTIONS for k, v in items) + 20
    width = int(tx + max(PANEL_COLS, longest) * CW + 24 + BEZEL)
    sx, sy, sw, sh = BEZEL, BEZEL, width - 2 * BEZEL, height - 2 * BEZEL

    user, host = "diya", "sharma"
    head_chars = len(f"{user}@{host}")
    steps = ";".join(f"{i * CW:.1f}" for i in range(head_chars + 1))
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="{FONT}" font-size="{FS}px">
<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
<stop offset="0" stop-color="{c['ascii_a']}"/><stop offset="1" stop-color="{c['ascii_b']}"/>
</linearGradient>
<pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">
<rect width="4" height="1" fill="{c['scan']}" fill-opacity="{c['scan_op']}"/>
</pattern>
<radialGradient id="vig" cx="50%" cy="50%" r="75%">
<stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="{c['vignette']}"/>
</radialGradient>
<clipPath id="screen"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="22"/></clipPath>
<clipPath id="type"><rect x="{tx}" y="{sy}" height="34" width="0">
<animate attributeName="width" values="{steps}" dur="1.2s" begin="0.4s" fill="freeze" calcMode="discrete"/>
</rect></clipPath>
</defs>
<style>
{font_face()}
text, tspan {{ white-space: pre; }}
.user {{ fill: {c['user']}; }} .dim {{ fill: {c['dim']}; }} .tree {{ fill: {c['tree']}; }}
.label {{ fill: {c['label']}; }} .key {{ fill: {c['text']}; }} .value {{ fill: {c['value']}; }}
.num {{ fill: {c['num']}; }}
.cursor {{ animation: blink 1.06s steps(1) infinite; }}
.crt {{ animation: flicker 6s infinite; }}
@keyframes blink {{ 50% {{ opacity: 0; }} }}
@keyframes flicker {{ 0%, 100% {{ opacity: 1; }} 47% {{ opacity: 1; }} 48% {{ opacity: .94; }} 49% {{ opacity: 1; }} 82% {{ opacity: .97; }} 83% {{ opacity: 1; }} }}
@media (prefers-reduced-motion: reduce) {{ .cursor, .crt {{ animation: none; }} }}
</style>
<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="30" fill="{c['bezel']}" stroke="{c['bezel_edge']}"/>
<g clip-path="url(#screen)">
<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="{c['screen']}"/>
<g class="crt" text-rendering="optimizeSpeed">''']

    # ascii portrait, vertically centred on the screen
    top = sy + 18 + (sh - 30 - len(art) * A_LH) / 2
    out.append(f'<text fill="url(#g)" font-size="{A_FS}px">')
    for i, line in enumerate(art):
        out.append(f'<tspan x="{ax}" y="{top + i * A_LH:.1f}">{portrait_row(line, theme)}</tspan>')
    out.append("</text>")

    # info panel
    y = sy + 30
    for r in rows:
        if r == "HEADER":
            out.append(f'<text x="{tx}" y="{y}" clip-path="url(#type)"><tspan class="user">{user}</tspan>'
                       f'<tspan class="dim">@</tspan><tspan class="user">{host}</tspan></text>')
            out.append(f'<text x="{tx + (head_chars + 2) * CW:.1f}" y="{y}" class="dim">~ {esc(TAGLINE)}</text>')
        elif r == "RULE":
            out.append(f'<text x="{tx}" y="{y}" class="tree">{"=" * int((width - BEZEL - 24 - tx) / CW)}</text>')
        elif r == "PROMPT":
            out.append(f'<text x="{tx}" y="{y}"><tspan class="user">{user}@{host}</tspan><tspan class="dim">:~$ </tspan></text>')
            out.append(f'<rect class="cursor" x="{tx + (head_chars + 4) * CW:.1f}" y="{y - 15}" width="{CW:.0f}" height="18" fill="{c["label"]}"/>')
        elif isinstance(r, tuple):
            out.append(f'<text x="{tx}" y="{y}">{r[1]}</text>')
        elif r:
            out.append(f'<text x="{tx}" y="{y}">{r}</text>')
        y += LH

    out.append(f'''</g>
<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#scan)"/>
<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" fill="url(#vig)"/>
</g>
</svg>''')
    return "\n".join(out)


def button(label, kind, theme):
    """A small CRT-style key: [*] PHC Pulse >>  (live) or [</>] MyRide >> (code)."""
    c = THEMES[theme]
    icon = "[*]" if kind == "live" else "[</>]"
    w = int(len(f"{icon} {label} >>") * CW + 28)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="32" viewBox="0 0 {w} 32" font-family="{FONT}" font-size="20px">
<defs><pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="{c['scan']}" fill-opacity="{c['scan_op']}"/></pattern></defs>
<style>{font_face()} text, tspan {{ white-space: pre; }}</style>
<rect x="1" y="1" width="{w - 2}" height="30" rx="6" fill="{c['screen']}" stroke="{c['label']}" stroke-width="1.5"/>
<text x="14" y="22" text-rendering="optimizeSpeed"><tspan fill="{c['label']}">{esc(icon)}</tspan><tspan fill="{c['value']}"> {esc(label)} </tspan><tspan fill="{c['dim']}">&gt;&gt;</tspan></text>
<rect x="1" y="1" width="{w - 2}" height="30" rx="6" fill="url(#scan)"/>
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
    parts.append("</p>\n")
    return "\n".join(parts)


def main():
    (ROOT / "links").mkdir(exist_ok=True)
    for t in THEMES:
        (ROOT / f"{t}_mode.svg").write_text(render(t), encoding="utf-8")
        for fid, label, kind, _ in LINKS:
            (ROOT / "links" / f"{fid}_{t}.svg").write_text(button(label, kind, t), encoding="utf-8")
    (ROOT / "README.md").write_text(readme(), encoding="utf-8")
    print("built card, buttons and README")


if __name__ == "__main__":
    main()
