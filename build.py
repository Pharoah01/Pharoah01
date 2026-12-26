#!/usr/bin/env python3
"""
HexPh4r40h — Cyber Reverse Engineering (ELF64 Workbench) profile generator.

Run:    python3 build.py
Output: assets/re/*.svg   (commit these together with README.md)

Edit the CONFIG block below (symbols, callgraph, pseudocode, dtors), re-run, push.
"""
import os
import random
import textwrap
from xml.sax.saxutils import escape as _esc

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "re")
os.makedirs(OUT, exist_ok=True)

# ───────────────────────────── CONFIG ─────────────────────────────

# Symbol table / Dynamic imports (lvl, vaddr, bind, symtype, section, entropy, [symbols])
SYMTAB = [
    (5, "0x00402000", "GLOBAL", "FUNC", ".sec_re", "H:6.84", ["Python", "OWASP/VAPT", "Ghidra", "Binary Ninja", "Binary Pwn"]),
    (4, "0x00403000", "GLOBAL", "FUNC", ".devops", "H:5.92", ["Docker/K8s", "AWS EC2", "Nginx/Traefik", "Linux/Bash", "Prometheus"]),
    (3, "0x00404000", "GLOBAL", "OBJ",  ".webapi", "H:5.18", ["FastAPI", "Node.js/TS", "Django/DRF", "React", "Postgres/Redis"]),
    (2, "0x00405000", "WEAK",   "FUNC", ".net_rf", "H:6.41", ["Wireshark", "Nmap", "802.11/WIDPS", "RPi 5", "JWT/RBAC"]),
]

# Callgraph / Subroutine basic blocks
# (vaddr, signature, opcode_preview, description, [tags], status, xrefs, size_hex)
# status: EXPORTED | HOOKED | RET 0 | LOOP | PACKED
FUNCTIONS = [
    ("0x401200", "sym.saptara()",       "55 48 89 e5 48 83 ec 30 e8",
     "4-service FastAPI VAPT scanner covering 17 OWASP Top 10 vectors & multi-step exploits.",
     ["FastAPI", "Docker", "OWASP"], "EXPORTED", 14, "0x1a40"),
    ("0x401480", "sym.widps()",         "f3 0f 1e fa 41 57 41 56 41",
     "Real-time 802.11 IDS on Raspberry Pi 5 detecting deauth floods, evil twin & karma.",
     ["802.11", "RPi 5", "React"], "HOOKED", 9, "0x0f80"),
    ("0x401700", "sym.hacktheplanet()", "55 48 89 e5 41 55 41 54 53",
     "Hackathon ops platform (500+ users): QR ticketing, SSE dashboards, 4-tier RBAC & WAF.",
     ["Node.js", "Redis", "AWS"], "RET 0", 21, "0x2310"),
    ("0x401960", "sym.misfitbattle()",  "48 89 5c 24 08 48 89 74 24",
     "Full-stack CSS competition engine with live leaderboard, rate limits & GeoIP filter.",
     ["Django", "React", "Nginx"], "RET 0", 7, "0x11c0"),
    ("0x401bc0", "sym.owasp_ops()",     "55 48 89 e5 e8 b2 fe ff ff",
     "Led workshops for 250+ students; deployed CTF infra on K8s, K3s, Traefik & Docker.",
     ["K3s", "Traefik", "CTF"], "LOOP", 12, "0x0d20"),
    ("0x401e40", "sub_401e40()",        "30 37 48 ff c1 48 83 f9 1b",
     "Packed reverse engineering & offensive tooling research. Key material redacted.",
     ["Ghidra", "BinNinja", "0xCC"], "PACKED", 1, "0x0???"),
]

# Footer .fini_array destructor entries (dtor_idx, role, value)
DTORS = [
    ("__dtor_00", "SUBJECT",        "Elavarasan Thandapani (HexPh4r40h)"),
    ("__dtor_01", "DIRECTIVE",      "Security Eng · DevOps · Reverse Eng"),
    ("__dtor_02", "PORTFOLIO",      "hexpharoah.dev"),
    ("__dtor_03", "ARSENAL",        "Ghidra · Binary Ninja · Wireshark · Nmap"),
    ("__dtor_04", "INFRASTRUCTURE", "Docker · K8s · K3s · AWS EC2 · Traefik"),
    ("__dtor_05", "LEADERSHIP",     "OWASP Sathyabama Student Chapter (Lead)"),
    ("__dtor_06", "ANTI_ANALYSIS",  "ptrace(PTRACE_TRACEME) · decoys · XOR 0x37"),
    ("__dtor_07", "PROCESS_STATE",  "STILL_RESIDENT // PID 1337"),
]

# ───────────────────────────── CYBER-RE PALETTE ─────────────────────────────
BG    = "#06090e"   # deep obsidian canvas
PANEL = "#0b1119"   # elevated cyber panel
BAR   = "#111b27"   # header / tab bar
LINE  = "#1e2d3f"   # razor borders & grid
ADDR  = "#5c6f84"   # virtual addresses & muted telemetry
SYM   = "#00ff9c"   # electric phosphor mint (symbols, regs, active)
OP    = "#38bdf8"   # sharp cyber cyan (opcodes, mnemonics)
STR   = "#fbbf24"   # cyber amber (.rodata strings, sections)
JMP   = "#ff2e63"   # neon crimson (0xCC / INT3, breakpoints, threats)
CFG   = "#c084fc"   # cyber violet (comments, keywords, anti-debug)
TEXT  = "#e6edf3"   # crisp foreground

# ───────────────────────────── SHARED SVG DEFS ─────────────────────────────
def cyber_defs(w, h):
    """Subtle CRT scanlines + razor neon glow filters."""
    return (
        f'<pattern id="crt" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="#000" fill-opacity="0.24"/></pattern>'
        f'<pattern id="hexgrid" width="28" height="28" patternUnits="userSpaceOnUse">'
        f'<path d="M28 0H0V28" fill="none" stroke="#101b29" stroke-width="1"/></pattern>'
        f'<filter id="glowG" x="-25%" y="-25%" width="150%" height="150%">'
        f'<feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<filter id="glowR" x="-25%" y="-25%" width="150%" height="150%">'
        f'<feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<filter id="glowB" x="-25%" y="-25%" width="150%" height="150%">'
        f'<feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def chamfer(w, h, cut=14):
    """Chamfered cyber-panel polygon path."""
    return f"M{cut} 0 H{w - cut} L{w} {cut} V{h - cut} L{w - cut} {h} H{cut} L0 {h - cut} V{cut} Z"


def corner_ticks(w, h, col, inset=8, size=10, sw=1.4, x0=0, y0=0):
    x1, y1 = x0 + inset, y0 + inset
    x2, y2 = x0 + w - inset, y0 + h - inset
    return (
        f'<path d="M{x1} {y1 + size} V{y1} H{x1 + size} '
        f'M{x2 - size} {y1} H{x2} V{y1 + size} '
        f'M{x2} {y2 - size} V{y2} H{x2 - size} '
        f'M{x1 + size} {y2} H{x1} V{y2 - size}" '
        f'fill="none" stroke="{col}" stroke-width="{sw}" stroke-opacity="0.75"/>'
    )


# ───────────────────────────── HELPERS ─────────────────────────────
_uid = [0]


def uid(p="i"):
    _uid[0] += 1
    return f"{p}{_uid[0]}"


def esc(s):
    return _esc(s, {'"': "&quot;"})


def write(name, w, h, body, label, defs="", css=""):
    s = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(label)}">\n'
        f"<defs>{defs}</defs>\n"
        f"<style>text{{font-family:'Courier New',Courier,monospace}}{css}</style>\n"
        f"{body}\n</svg>\n"
    )
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(s)
    print("wrote", name)


def reveal_once(x, y, w, h, delay, dur):
    """One-shot left-to-right reveal clip that freezes visible."""
    cid = uid("rv")
    d = (
        f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="0" height="{h}">'
        f'<animate attributeName="width" from="0" to="{w}" begin="{delay:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'
        f'</rect></clipPath>'
    )
    return cid, d


def fade_in_once(delay, dur=0.35):
    return f'<animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'


# ───────────────────────────── HERO: ELF64 CYBER HEADER ─────────────────────────────
def hero():
    w, h = 900, 356
    defs = (
        cyber_defs(w, h)
        + f'<clipPath id="hframe"><path d="{chamfer(w, h, 14)}"/></clipPath>'
        + f'<clipPath id="hticker"><rect x="0" y="322" width="900" height="34"/></clipPath>'
        + f'<pattern id="hazard" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        + f'<rect width="5" height="12" fill="{JMP}" fill-opacity="0.32"/></pattern>'
    )
    cT, dT = reveal_once(38, 66, 610, 58, 0.10, 0.55)
    c1, d1 = reveal_once(38, 136, 610, 24, 0.36, 0.40)
    c2, d2 = reveal_once(38, 162, 610, 24, 0.56, 0.45)
    c3, d3 = reveal_once(38, 188, 610, 24, 0.76, 0.45)
    c4, d4 = reveal_once(38, 214, 610, 24, 0.96, 0.45)
    defs += dT + d1 + d2 + d3 + d4

    op_chunk = "f3 0f 1e fa  55  48 89 e5  48 83 ec 20  31 c0  e8 40 01 00 00  0f 05  90 cc  "
    op_str = op_chunk * 6

    # Memory map segments + tiny entropy bars
    segs = [
        (".text",   "0x401000", "r-x", OP,  23, 0.62),
        (".rodata", "0x402000", "r--", STR, 20, 0.48),
        (".symtab", "0x403000", "r--", SYM, 21, 0.54),
        (".data",   "0x404000", "rw-", CFG, 19, 0.44),
        (".got",    "0x405000", "rw-", OP,  18, 0.58),
        (".secret", "0x406000", "r-?", JMP, 22, 0.94),
    ]
    mem_svg = []
    my = 28
    for sname, saddr, sperm, scol, sh, ent in segs:
        ew = int(ent * 34)
        mem_svg.append(
            f'<rect x="10" y="{my}" width="194" height="{sh}" rx="2" fill="{BG}" stroke="{scol}" stroke-opacity="0.65"/>'
            f'<rect x="10" y="{my}" width="3.5" height="{sh}" fill="{scol}"/>'
            f'<text x="20" y="{my + sh / 2 + 3.5:.1f}" font-size="10" font-weight="700" fill="{scol}">{sname}</text>'
            f'<text x="155" y="{my + sh / 2 + 3.2:.1f}" font-size="9" fill="{ADDR}" text-anchor="end">{saddr} {sperm}</text>'
            f'<rect x="162" y="{my + sh / 2 - 2.5:.1f}" width="34" height="5" rx="1" fill="{LINE}"/>'
            f'<rect x="162" y="{my + sh / 2 - 2.5:.1f}" width="{ew}" height="5" rx="1" fill="{scol}"/>'
        )
        my += sh + 5

    # Checksec strip
    checks = [
        ("RELRO",  "FULL",     SYM),
        ("CANARY", "OK",       SYM),
        ("NX",     "ON",       OP),
        ("PIE",    "ON",       OP),
        ("ASLR",   "2",        CFG),
        ("STRIP",  "NO",       STR),
    ]
    ck_svg = []
    cx = 42
    for ck_k, ck_v, ck_col in checks:
        cw = int((len(ck_k) + len(ck_v) + 1) * 6.8 + 20)
        ck_svg.append(
            f'<rect x="{cx}" y="260" width="{cw}" height="24" rx="3" fill="{BAR}" stroke="{ck_col}" stroke-opacity="0.45"/>'
            f'<text x="{cx + 9}" y="275.5" font-size="10" font-weight="700" fill="{ADDR}">{ck_k}:</text>'
            f'<text x="{cx + 9 + len(ck_k) * 6.6 + 6:.0f}" y="275.5" font-size="10" font-weight="700" fill="{ck_col}">{ck_v}</text>'
        )
        cx += cw + 7

    body = f"""
<g clip-path="url(#hframe)">
  <rect width="{w}" height="{h}" fill="{BG}"/>
  <rect width="{w}" height="{h}" fill="url(#hexgrid)"/>
  <rect width="{w}" height="{h}" fill="url(#crt)"/>

  <!-- top loader bar + hazard corner -->
  <rect x="0" y="0" width="900" height="32" fill="{BAR}"/>
  <rect x="0" y="0" width="44" height="32" fill="url(#hazard)"/>
  <rect x="0" y="32" width="900" height="1.5" fill="{LINE}"/>
  <rect x="0" y="32" width="170" height="1.5" fill="{OP}" filter="url(#glowB)"/>
  <text x="54" y="20" font-size="11.5" font-weight="700" fill="{STR}" letter-spacing="1.2">7f 45 4c 46</text>
  <text x="154" y="20" font-size="11" fill="{ADDR}" letter-spacing="0.9">| ELF64 · x86-64 / ARM64 · PIE · ENTRY: <tspan fill="{SYM}">0x00401000</tspan></text>
  <circle cx="702" cy="16" r="4.5" fill="{JMP}" filter="url(#glowR)">
    <animate attributeName="opacity" values="1;0.15;1" dur="1.1s" repeatCount="indefinite"/>
  </circle>
  <text x="714" y="20" font-size="10.5" font-weight="700" fill="{JMP}" letter-spacing="1.4" filter="url(#glowR)">INT3 · GDB ATTACHED</text>

  <!-- razor corner reticles -->
  {corner_ticks(900, 320, SYM, inset=12, size=12, sw=1.3)}

  <!-- heading -->
  <text x="42" y="62" font-size="11" fill="{CFG}" letter-spacing="2.2">// ptrace(PTRACE_ATTACH, 1337) :: hexph4r40h.elf</text>
  <g clip-path="url(#{cT})">
    <text x="40" y="114" font-size="48" font-weight="700" fill="{TEXT}" letter-spacing="3.5" filter="url(#glowB)"><tspan fill="{OP}" font-size="28">sym.</tspan>HEXPH4R40H</text>
  </g>
  <rect x="42" y="124" width="180" height="2" fill="{SYM}" filter="url(#glowG)"/>
  <rect x="228" y="124" width="42" height="2" fill="{JMP}" opacity="0.8"/>

  <!-- ELF metadata fields -->
  <g clip-path="url(#{c1})">
    <text x="42" y="152" font-size="12.5" fill="{ADDR}" letter-spacing="1.3">IDENT</text>
    <text x="144" y="152" font-size="15" font-weight="700" fill="{SYM}">Elavarasan Thandapani</text>
    <text x="348" y="152" font-size="12" fill="{CFG}">; hexpharoah.dev</text>
  </g>
  <g clip-path="url(#{c2})">
    <text x="42" y="178" font-size="12.5" fill="{ADDR}" letter-spacing="1.3">TYPE</text>
    <text x="144" y="178" font-size="14.5" fill="{TEXT}">ET_DYN <tspan fill="{STR}">(Offensive Sec · DevOps · RE)</tspan></text>
  </g>
  <g clip-path="url(#{c3})">
    <text x="42" y="204" font-size="12.5" fill="{ADDR}" letter-spacing="1.3">VECTOR</text>
    <text x="144" y="204" font-size="14.5" fill="{TEXT}">Web VAPT · BinExploit · Cloud/K8s · 802.11</text>
  </g>
  <g clip-path="url(#{c4})">
    <text x="42" y="230" font-size="12.5" fill="{ADDR}" letter-spacing="1.3">EXEC</text>
    <text x="144" y="230" font-size="14.5" font-weight="700" fill="{SYM}" filter="url(#glowG)">ACTIVE</text>
    <text x="206" y="230" font-size="14" fill="{TEXT}">— reversing binaries, hardening infra</text>
  </g>
  <rect x="528" y="216" width="8.5" height="16" fill="{SYM}" opacity="0">
    <animate attributeName="opacity" values="0;0;1;0;1" keyTimes="0;0.1;0.4;0.7;1" begin="1.45s" dur="1.05s" repeatCount="indefinite"/>
  </rect>

  <!-- checksec strip -->
  {"".join(ck_svg)}
  <text x="42" y="303" font-size="10.5" fill="{ADDR}" letter-spacing="1.3">ORIGIN: CHENNAI, IN · OWASP SATHYABAMA LEAD · SIGTRAP READY</text>

  <!-- right memory map + entropy panel -->
  <g transform="translate(656 46)">
    <rect width="214" height="202" rx="6" fill="{PANEL}" stroke="{LINE}"/>
    <text x="10" y="18" font-size="9.5" font-weight="700" fill="{CFG}" letter-spacing="1.3">VMA MAP // SHANNON H</text>
    <text x="204" y="18" font-size="9" fill="{JMP}" text-anchor="end">H:7.81</text>
    {"".join(mem_svg)}
    <rect x="6" y="28" width="202" height="2" fill="{SYM}" opacity="0.28" filter="url(#glowG)">
      <animate attributeName="y" values="28;188;28" dur="3.8s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- UNSTRIPPED cyber stamp -->
  <g transform="translate(763 278) rotate(-6)">
    <g opacity="0">
      <set attributeName="opacity" to="1" begin="1.25s" fill="freeze"/>
      <animateTransform attributeName="transform" type="scale" values="2.5;0.94;1" keyTimes="0;0.7;1" dur="0.3s" begin="1.25s" fill="freeze"/>
      <rect x="-86" y="-17" width="172" height="34" rx="3" fill="{BG}" fill-opacity="0.88" stroke="{SYM}" stroke-width="2" filter="url(#glowG)"/>
      <text x="0" y="6" font-size="16.5" font-weight="700" fill="{SYM}" text-anchor="middle" letter-spacing="3">UNSTRIPPED</text>
    </g>
  </g>

  <!-- vertical cyber scanline -->
  <rect x="0" y="33" width="900" height="2" fill="{OP}" opacity="0.14">
    <animate attributeName="y" values="33;320;33" dur="6s" repeatCount="indefinite"/>
  </rect>

  <!-- bottom opcode ticker -->
  <rect x="0" y="322" width="900" height="34" fill="{BAR}"/>
  <rect x="0" y="322" width="900" height="1" fill="{LINE}"/>
  <g clip-path="url(#hticker)">
    <g>
      <text x="0" y="344" font-size="12.5" fill="{OP}" opacity="0.9" xml:space="preserve">{op_str}</text>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-560 0" dur="8.5s" repeatCount="indefinite"/>
    </g>
  </g>
  <rect x="646" y="323" width="254" height="33" fill="{BAR}"/>
  <rect x="646" y="323" width="1" height="33" fill="{LINE}"/>
  <text x="884" y="344" font-size="10.5" font-weight="700" fill="{STR}" text-anchor="end" letter-spacing="1.3">BASE 0x400000 · hexpharoah.dev</text>
</g>
<path d="{chamfer(w, h, 14)}" fill="none" stroke="{OP}" stroke-opacity="0.55" stroke-width="1.2"/>
"""

    write("elf_header.svg", w, h, body,
          "Cyber ELF64 header for hexph4r40h.elf, unstripped x86-64/ARM64 binary. Elavarasan Thandapani, Offensive Security, DevOps, Reverse Engineer. hexpharoah.dev.",
          defs)


# ───────────────────────────── SECTION HEADERS ─────────────────────────────
def section(slug, tag, title, sub, accent=CFG, light=False):
    txt = "#0f172a" if light else TEXT
    dim = "#475569" if light else ADDR
    line = "#cbd5e1" if light else LINE
    pulse = "#0284c7" if light else OP
    pill_fg = "#06090e"
    pill_w = int(len(tag) * 7.8 + 26)
    tx = pill_w + 18
    cid, d = reveal_once(tx - 4, 4, 520, 44, 0.1, 0.45)
    defs = d + (
        "" if light else
        f'<filter id="sg{slug}" x="-20%" y="-20%" width="140%" height="140%">'
        f'<feGaussianBlur stdDeviation="1.8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )
    glow = "" if light else f' filter="url(#sg{slug})"'
    body = f"""
<rect x="0" y="56" width="900" height="2" fill="{line}"/>
<rect x="-180" y="56" width="180" height="2" fill="{pulse}"{glow}>
  <animate attributeName="x" values="-180;900" dur="3.4s" repeatCount="indefinite"/>
</rect>
<path d="M8 8 H{pill_w - 8} L{pill_w} 16 V40 H0 V16 Z" fill="{accent}"/>
<text x="{pill_w / 2:.0f}" y="29" font-size="12.5" font-weight="700" fill="{pill_fg}" text-anchor="middle" letter-spacing="1.2">{esc(tag)}</text>
<g clip-path="url(#{cid})"><text x="{tx}" y="36" font-size="25" font-weight="700" fill="{txt}" letter-spacing="2">{esc(title)}</text></g>
<text x="896" y="35" font-size="12" fill="{dim}" text-anchor="end" letter-spacing="0.8">{esc(sub)}</text>
"""
    sfx = "-light" if light else ""
    write(f"sec-{slug}{sfx}.svg", 900, 62, body, f"{tag}: {title}", defs)


# ───────────────────────────── SECTION I: .text DISASM + CFG + STACK GUARD ─────────────────────────────
def profile():
    w, h = 900, 514
    defs = cyber_defs(w, h) + f'<clipPath id="pframe"><path d="{chamfer(w, h, 12)}"/></clipPath>'
    body = [f'<g clip-path="url(#pframe)"><rect width="{w}" height="{h}" fill="{PANEL}"/><rect width="{w}" height="{h}" fill="url(#crt)"/>']

    # header bar
    body.append(f'<rect x="0" y="0" width="900" height="42" fill="{BAR}"/><rect x="0" y="42" width="900" height="1" fill="{LINE}"/>')
    body.append(f'<rect x="0" y="0" width="6" height="42" fill="{OP}"/>')
    body.append(f'<text x="22" y="26" font-size="12" font-weight="700" fill="{STR}" letter-spacing="1.4">DISASSEMBLY — hexph4r40h.elf :: _start (0x00401000)</text>')
    body.append(f'<text x="876" y="26" font-size="10.5" fill="{SYM}" text-anchor="end" letter-spacing="1.2">x86-64 · INTEL · RING-3</text>')

    # ── LEFT PANE: MINI CFG ──
    body.append(f'<rect x="18" y="58" width="268" height="308" rx="4" fill="{BG}" stroke="{LINE}"/>')
    body.append(corner_ticks(268, 308, OP, inset=0, size=10, x0=18, y0=58))
    body.append(f'<text x="32" y="78" font-size="10" font-weight="700" fill="{CFG}" letter-spacing="1.5">CONTROL FLOW GRAPH</text>')

    # edges
    body.append(f'<path d="M152 126 V148" stroke="{ADDR}" stroke-width="1.6" fill="none"/>')
    body.append(f'<path d="M126 190 V206 H84 V224" stroke="{SYM}" stroke-width="1.6" fill="none"/>')
    body.append(f'<path d="M178 190 V206 H220 V224" stroke="{OP}" stroke-width="1.6" fill="none"/>')
    body.append(f'<path d="M84 268 V284 H126 V298" stroke="{SYM}" stroke-width="1.5" stroke-dasharray="4 3" fill="none"/>')
    body.append(f'<path d="M220 268 V284 H178 V298" stroke="{OP}" stroke-width="1.5" stroke-dasharray="4 3" fill="none"/>')
    for ax, ay, col in [(152, 148, ADDR), (84, 224, SYM), (220, 224, OP), (126, 298, SYM), (178, 298, OP)]:
        body.append(f'<path d="M{ax - 4} {ay - 6} L{ax} {ay} L{ax + 4} {ay - 6} Z" fill="{col}"/>')

    # glowing execution trace dots
    body.append(f'<circle r="3.4" fill="{SYM}" filter="url(#glowG)"><animateMotion dur="3.1s" repeatCount="indefinite" path="M152 126 V148 M126 190 V206 H84 V224 M84 268 V284 H126 V298"/></circle>')
    body.append(f'<circle r="3.2" fill="{OP}" filter="url(#glowB)"><animateMotion dur="3.1s" begin="1.55s" repeatCount="indefinite" path="M152 126 V148 M178 190 V206 H220 V224 M220 268 V284 H178 V298"/></circle>')

    nodes = [
        (78,  88,  148, 38, "0x401000",   "_start",         STR),
        (78,  148, 148, 42, "0x401040",   "sym.main()",     SYM),
        (28,  224, 112, 44, "jnz: taken", "offsec_vapt()",  SYM),
        (164, 224, 112, 44, "jz: fall",   "devops_k8s()",   OP),
        (72,  298, 160, 42, "merge",      "re_80211_lab()", CFG),
    ]
    for nx, ny, nw, nh, ntop, nbot, ncol in nodes:
        body.append(
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="3" fill="{PANEL}" stroke="{ncol}" stroke-opacity="0.8"/>'
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="15" fill="{BAR}"/>'
            f'<text x="{nx + 7}" y="{ny + 11}" font-size="8.8" fill="{ADDR}">{ntop}</text>'
            f'<text x="{nx + nw / 2:.0f}" y="{ny + nh - 10}" font-size="11" font-weight="700" fill="{ncol}" text-anchor="middle">{nbot}</text>'
        )
    body.append(f'<text x="152" y="356" font-size="9.5" fill="{JMP}" text-anchor="middle" letter-spacing="1">__stack_chk_guard: 0xdeadbeef</text>')

    # ── RIGHT PANE: ANNOTATED DISASSEMBLY ──
    body.append(f'<rect x="302" y="58" width="580" height="308" rx="4" fill="{BG}" stroke="{LINE}"/>')
    body.append(f'<text x="318" y="78" font-size="10.5" font-weight="700" fill="{OP}" letter-spacing="1.3">0x00401040 &lt;sym.main&gt;:</text>')
    body.append(f'<text x="866" y="78" font-size="9.5" fill="{JMP}" text-anchor="end">;; anti-tamper active</text>')

    disasm = [
        ("401040", "endbr64", "",                "; CET indirect branch guard",         OP,  TEXT),
        ("401044", "mov",     "rax, fs:0x28",    "; load stack canary",                 OP,  JMP),
        ("40104d", "lea",     "rdi, [s_ident]",  "; Elavarasan · HexPh4r40h",           OP,  SYM),
        ("401054", "lea",     "rsi, [s_edu]",    "; Sathyabama · CSE CyberSec · 8.66",  OP,  STR),
        ("40105b", "call",    "sym.owasp_lead",  "; OWASP Sathyabama · 250+ students",  JMP, SYM),
        ("401060", "lea",     "rdx, [s_arsenal]"," ; VAPT · Ghidra · BinNinja · 802.11",OP,  TEXT),
        ("401067", "call",    "sym.deploy_ops",  "; Docker · K8s · AWS EC2 · Traefik",  JMP, OP),
        ("40106c", "xor",     "eax, 0x37",       "; payload obfuscation check",         CFG, STR),
        ("40106f", "cmp",     "eax, 0x56",       "; attack_surface -> ELEVATED",        OP,  TEXT),
    ]
    for i, (addr, mnem, ops, cmt, mcol, ocol) in enumerate(disasm):
        y = 104 + i * 24
        cid, d = reveal_once(314, y - 14, 560, 20, 0.1 + i * 0.07, 0.35)
        defs += d
        body.append(
            f'<g clip-path="url(#{cid})">'
            f'<text xml:space="preserve" x="318" y="{y}" font-size="11.2">'
            f'<tspan fill="{ADDR}">{addr}:</tspan>  '
            f'<tspan fill="{mcol}" font-weight="700">{mnem:<7}</tspan> '
            f'<tspan fill="{ocol}">{esc(ops):<17}</tspan>'
            f'<tspan fill="{CFG}">{esc(cmt.lstrip())}</tspan>'
            f'</text></g>'
        )

    # Threat / surface meter
    body.append(f'<line x1="318" y1="322" x2="866" y2="322" stroke="{LINE}"/>')
    body.append(f'<text x="318" y="346" font-size="10.5" fill="{ADDR}" letter-spacing="1.2">THREAT_VEC:</text>')
    body.append(f'<rect x="406" y="336" width="320" height="12" rx="2" fill="{PANEL}" stroke="{LINE}"/>')
    body.append(
        f'<rect x="408" y="338" width="0" height="8" rx="1" fill="{JMP}" filter="url(#glowR)">'
        f'<animate attributeName="width" from="0" to="276" begin="0.75s" dur="0.6s" fill="freeze"/></rect>'
    )
    body.append(f'<text x="738" y="346" font-size="10.5" font-weight="700" fill="{JMP}" letter-spacing="1.2" opacity="0">0x56 / 0x64 · CRIT{fade_in_once(1.2, 0.3)}</text>')

    # ── BOTTOM PANE: DECOMPILED SUMMARY + DOMAIN FLAGS ──
    body.append(f'<rect x="18" y="380" width="864" height="114" rx="4" fill="{BG}" stroke="{LINE}"/>')
    body.append(f'<text x="34" y="402" font-size="11" font-weight="700" fill="{CFG}" letter-spacing="1.4">/* decompiled summary — hexph4r40h.c */</text>')
    c1, d1 = reveal_once(30, 408, 836, 20, 0.8, 0.5)
    c2, d2 = reveal_once(30, 428, 836, 20, 1.0, 0.5)
    defs += d1 + d2
    body.append(f'<g clip-path="url(#{c1})"><text x="34" y="424" font-size="12.5" fill="{TEXT}">Cybersecurity engineer building offensive security tools and production-grade web platforms.</text></g>')
    body.append(f'<g clip-path="url(#{c2})"><text x="34" y="444" font-size="12.5" fill="{TEXT}">Bridges web VAPT, binary reverse engineering &amp; 802.11 IDS with Docker, Kubernetes &amp; AWS EC2.</text></g>')

    flags = [
        ("OFFENSIVE_SEC",   SYM),
        ("CLOUD_DEVOPS",    OP),
        ("REVERSE_ENG",     STR),
        ("WIRELESS_802.11", JMP),
    ]
    fx = 34
    for flab, fcol in flags:
        fw = int(len(flab) * 7.2 + 30)
        body.append(
            f'<rect x="{fx}" y="458" width="{fw}" height="24" rx="3" fill="{PANEL}" stroke="{fcol}" stroke-opacity="0.7"/>'
            f'<circle cx="{fx + 12}" cy="470" r="3" fill="{fcol}"/>'
            f'<text x="{fx + 22}" y="474" font-size="10.5" font-weight="700" fill="{TEXT}" letter-spacing="0.8">{flab}</text>'
        )
        fx += fw + 12

    body.append(f'<rect x="0" y="43" width="900" height="2" fill="{OP}" opacity="0.1"><animate attributeName="y" values="43;{h - 4};43" dur="6.8s" repeatCount="indefinite"/></rect>')
    body.append(f'</g><path d="{chamfer(w, h, 12)}" fill="none" stroke="{OP}" stroke-opacity="0.45" stroke-width="1.2"/>')

    write("profile.svg", w, h, "\n".join(body),
          "Disassembly and CFG for hexph4r40h.elf main. Elavarasan Thandapani, Sathyabama Institute B.E. CSE Cyber Security, CGPA 8.66, OWASP Sathyabama Chapter Lead.",
          defs)


# ───────────────────────────── SECTION II: .symtab (SKILLS) ─────────────────────────────
def symtab():
    colors = {5: SYM, 4: OP, 3: STR, 2: CFG}
    w, h = 900, 88 + len(SYMTAB) * 84 + 18
    defs = cyber_defs(w, h) + f'<clipPath id="sframe"><path d="{chamfer(w, h, 12)}"/></clipPath>'
    body = [f'<g clip-path="url(#sframe)"><rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#crt)"/>']

    body.append(f'<rect x="0" y="0" width="900" height="42" fill="{BAR}"/><rect x="0" y="42" width="900" height="1" fill="{LINE}"/>')
    body.append(f'<rect x="0" y="0" width="6" height="42" fill="{SYM}"/>')
    body.append(f'<text x="22" y="26" font-size="12" font-weight="700" fill="{STR}" letter-spacing="1.4">$ readelf -sW --demangle hexph4r40h.elf</text>')
    body.append(f'<text x="876" y="26" font-size="10.5" fill="{SYM}" text-anchor="end" letter-spacing="1.2">20 EXPORTED · GOT/PLT READY</text>')

    body.append(
        f'<text x="34" y="68" font-size="10" font-weight="700" fill="{ADDR}" letter-spacing="1.2">VADDR / SHNDX</text>'
        f'<text x="134" y="68" font-size="10" font-weight="700" fill="{ADDR}" letter-spacing="1.2">BIND / H</text>'
        f'<text x="246" y="68" font-size="10" font-weight="700" fill="{ADDR}" letter-spacing="1.2">SYMBOLS &amp; DYNAMIC IMPORTS</text>'
    )
    body.append(f'<rect x="20" y="76" width="860" height="1" fill="{LINE}"/>')

    for ri, (lvl, vaddr, bind, stype, sec, ent, items) in enumerate(SYMTAB):
        y = 88 + ri * 84
        col = colors.get(lvl, SYM)
        body.append(f'<rect x="20" y="{y}" width="860" height="72" rx="4" fill="{PANEL}" stroke="{LINE}"/>')
        body.append(f'<rect x="20" y="{y}" width="5" height="72" fill="{col}"/>')

        body.append(f'<text x="34" y="{y + 27}" font-size="11.5" font-weight="700" fill="{OP}">{vaddr}</text>')
        body.append(f'<text x="34" y="{y + 45}" font-size="10.5" fill="{col}" letter-spacing="0.7">{sec}</text>')
        for p in range(5):
            glow_a = ' filter="url(#glowG)"' if p < lvl and lvl == 5 else ""
            body.append(f'<rect x="{34 + p * 12}" y="{y + 54}" width="9" height="4" rx="1" fill="{col if p < lvl else LINE}"{glow_a}/>')

        body.append(f'<text x="134" y="{y + 27}" font-size="11" font-weight="700" fill="{TEXT}">{bind}</text>')
        body.append(f'<text x="134" y="{y + 45}" font-size="10" fill="{ADDR}">STT_{stype}</text>')
        body.append(f'<text x="134" y="{y + 61}" font-size="10" fill="{STR}">{ent}</text>')

        body.append(f'<line x1="228" y1="{y + 12}" x2="228" y2="{y + 60}" stroke="{LINE}"/>')

        x = 244
        for ci, item in enumerate(items):
            pw = int(len(item) * 7.6 + 24)
            if x + pw > 872:
                raise ValueError(f"Symbol pill '{item}' overflows {sec}: x+pw={x + pw}")
            delay = 0.1 + ri * 0.14 + ci * 0.05
            body.append(
                f'<g opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.3s" fill="freeze"/>'
                f'<animateTransform attributeName="transform" type="translate" from="20 0" to="0 0" begin="{delay:.2f}s" dur="0.3s" fill="freeze"/>'
                f'<rect x="{x}" y="{y + 20}" width="{pw}" height="32" rx="3" fill="{BG}" stroke="{col}" stroke-opacity="0.72"/>'
                f'<text x="{x + pw / 2:.0f}" y="{y + 40}" font-size="12" fill="{TEXT}" text-anchor="middle">{esc(item)}</text>'
                f'</g>'
            )
            x += pw + 8

    body.append(f'<rect x="20" y="88" width="860" height="2" fill="{SYM}" opacity="0.16" filter="url(#glowG)"><animate attributeName="y" values="88;{h - 20};88" dur="5.2s" repeatCount="indefinite"/></rect>')
    body.append(f'</g><path d="{chamfer(w, h, 12)}" fill="none" stroke="{SYM}" stroke-opacity="0.4" stroke-width="1.2"/>')

    label = "ELF Symbol Table. " + " ".join(f"{sec}: {', '.join(items)}." for _, _, _, _, sec, _, items in SYMTAB)
    write("symtab.svg", w, h, "\n".join(body), label, defs)


# ───────────────────────────── SECTION III: CALLGRAPH BASIC BLOCKS ─────────────────────────────
def callgraph_cards():
    stat_col = {"EXPORTED": SYM, "HOOKED": OP, "RET 0": STR, "LOOP": CFG, "PACKED": JMP}
    for i, (vaddr, sig, op_hex, desc, tags, status, xrefs, sz) in enumerate(FUNCTIONS, 1):
        col = stat_col.get(status, ADDR)
        w, h = 290, 224
        lines = textwrap.wrap(desc, 34)[:3]
        defs = (
            f'<clipPath id="fc{i}"><path d="{chamfer(w, 212, 10)}"/></clipPath>'
            f'<filter id="gl{i}" x="-20%" y="-20%" width="140%" height="140%">'
            f'<feGaussianBlur stdDeviation="1.8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        )
        b = [f'<g clip-path="url(#fc{i})"><rect width="{w}" height="212" fill="{PANEL}"/>']

        # header bar
        b.append(f'<rect x="0" y="0" width="{w}" height="31" fill="{BAR}"/>')
        b.append(f'<rect x="0" y="31" width="{w}" height="1" fill="{LINE}"/>')
        b.append(f'<rect x="0" y="0" width="5" height="31" fill="{col}"/>')
        b.append(f'<text x="16" y="20" font-size="10.5" font-weight="700" fill="{ADDR}">loc_{vaddr[2:]}:</text>')

        pw = max(62, int(len(status) * 6.8 + 16))
        b.append(f'<rect x="{278 - pw}" y="7" width="{pw}" height="18" rx="2" fill="{BG}" stroke="{col}"/>')
        b.append(
            f'<text x="{278 - pw / 2:.0f}" y="19.5" font-size="9.2" font-weight="700" fill="{col}" text-anchor="middle" letter-spacing="1">{status}'
            f'<animate attributeName="opacity" values="1;1;0.45;1" keyTimes="0;0.7;0.85;1" dur="2.8s" begin="{i * 0.25}s" repeatCount="indefinite"/></text>'
        )

        # signature + xrefs
        b.append(f'<text x="16" y="58" font-size="15.5" font-weight="700" fill="{TEXT}">{esc(sig[:25])}</text>')
        b.append(f'<text x="16" y="74" font-size="9.8" fill="{CFG}">; xrefs:{xrefs}  sz:{sz}  {vaddr}</text>')

        # description
        for li, ln in enumerate(lines):
            b.append(f'<text x="16" y="{96 + li * 16}" font-size="11.2" fill="{ADDR}">{esc(ln)}</text>')

        # raw opcode preview strip
        b.append(f'<rect x="16" y="142" width="258" height="20" rx="2" fill="{BG}" stroke="{LINE}"/>')
        b.append(f'<text x="24" y="155.5" font-size="9.5" fill="{col}" opacity="0.9">&gt; {op_hex}</text>')

        # tags
        x = 16
        for t in tags[:3]:
            tw = int(len(t) * 6.8 + 18)
            if x + tw > 274:
                break
            b.append(
                f'<rect x="{x}" y="172" width="{tw}" height="22" rx="3" fill="{BG}" stroke="{col}" stroke-opacity="0.65"/>'
                f'<text x="{x + tw / 2:.0f}" y="187" font-size="10.2" fill="{TEXT}" text-anchor="middle">{esc(t)}</text>'
            )
            x += tw + 8

        # scanline
        b.append(
            f'<rect x="0" y="32" width="{w}" height="2" fill="{col}" opacity="0.16" filter="url(#gl{i})">'
            f'<animate attributeName="y" values="32;206;32" dur="4.4s" begin="{i * 0.4}s" repeatCount="indefinite"/></rect>'
        )
        b.append(f'</g><path d="{chamfer(w, 212, 10)}" fill="none" stroke="{col}" stroke-opacity="0.7" stroke-width="1.2"/>')

        # outgoing CFG branch connector
        b.append(f'<path d="M145 212 V221" stroke="{col}" stroke-width="1.8"/>')
        b.append(f'<path d="M141 217 L145 223 L149 217 Z" fill="{col}"/>')

        write(f"fn-{i:02d}.svg", w, h, "\n".join(b),
              f"Function {sig} at {vaddr}, status {status}: {desc} Tags: {', '.join(tags)}.", defs)


# ───────────────────────────── SECTION IV: .rodata DECOMPILED + GDB REGS ─────────────────────────────
def decompile():
    w, h = 900, 456
    defs = cyber_defs(w, h) + f'<clipPath id="dframe"><path d="{chamfer(w, h, 12)}"/></clipPath>'
    b = [f'<g clip-path="url(#dframe)"><rect width="{w}" height="{h}" fill="{PANEL}"/><rect width="{w}" height="{h}" fill="url(#crt)"/>']

    b.append(f'<rect x="0" y="0" width="900" height="42" fill="{BAR}"/><rect x="0" y="42" width="900" height="1" fill="{LINE}"/>')
    b.append(f'<rect x="0" y="0" width="6" height="42" fill="{CFG}"/>')
    b.append(f'<text x="22" y="26" font-size="12" font-weight="700" fill="{STR}" letter-spacing="1.4">DECOMPILER — hexph4r40h.c :: interrogate()</text>')
    b.append(f'<circle cx="758" cy="21" r="4.5" fill="{JMP}" filter="url(#glowR)"><animate attributeName="opacity" values="1;0.15;1" dur="1.1s" repeatCount="indefinite"/></circle>')
    b.append(f'<text x="770" y="25" font-size="10.2" font-weight="700" fill="{JMP}" letter-spacing="1.2">SIGTRAP ARMED</text>')

    code_lines = [
        [(CFG, "int32_t "), (SYM, "interrogate"), (TEXT, "("), (CFG, "const char "), (TEXT, "*q) {")],
        [(CFG, "  if ("), (OP, "ptrace"), (TEXT, "(PTRACE_TRACEME, "), (STR, "0, 0, 0"), (TEXT, ") &lt; 0) "), (JMP, "_exit(0xCC);")],
        [(CFG, "  /* Q1: What hides inside encrypted network streams? */")],
        [(CFG, "  if "), (TEXT, "("), (OP, "strstr"), (TEXT, "(q, "), (STR, '"streams"'), (TEXT, "))  "), (CFG, "return "), (STR, '"Real flags. And decoys."'), (TEXT, ";")],
        [(CFG, "  /* Q2: How long do your CTF challenges hold teams? */")],
        [(CFG, "  if "), (TEXT, "("), (OP, "strstr"), (TEXT, "(q, "), (STR, '"hold_time"'), (TEXT, ")) "), (CFG, "return "), (STR, '"Days. Every second."'), (TEXT, ";")],
        [(CFG, "  /* Q3: Why break binaries &amp; build platforms? */")],
        [(OP, "  puts"), (TEXT, "("), (STR, '"Break code to harden it. Ship infra that survives."'), (TEXT, ");")],
        [(CFG, "  return "), (SYM, "HARDEN"), (TEXT, " | "), (OP, "SHIP"), (TEXT, ";")],
        [(TEXT, "}")],
    ]
    b.append(f'<rect x="18" y="54" width="34" height="260" rx="2" fill="{BG}" stroke="{LINE}"/>')
    for idx, segs in enumerate(code_lines, 1):
        y = 77 + (idx - 1) * 24
        cid, d = reveal_once(58, y - 15, 816, 21, 0.08 + idx * 0.055, 0.32)
        defs += d
        # Note: keep raw < / & already escaped properly via esc()
        rendered = []
        for c, t in segs:
            safe = t.replace("&lt;", "<").replace("&amp;", "&")
            rendered.append(f'<tspan fill="{c}">{esc(safe)}</tspan>')
        b.append(f'<text x="35" y="{y}" font-size="11" fill="{ADDR}" text-anchor="middle">{idx:02d}</text>')
        b.append(f'<g clip-path="url(#{cid})"><text xml:space="preserve" x="62" y="{y}" font-size="12.5">{"".join(rendered)}</text></g>')

    # GDB registers watch pane
    b.append(f'<rect x="18" y="334" width="864" height="102" rx="4" fill="{BG}" stroke="{LINE}"/>')
    b.append(f'<text x="34" y="354" font-size="10.2" font-weight="700" fill="{CFG}" letter-spacing="1.4">GDB // REGISTERS</text>')
    b.append(f'<text x="866" y="354" font-size="10" fill="{SYM}" text-anchor="end" letter-spacing="1">EFLAGS: [ ZF=0 SF=0 PF=1 IF=1 TF=1 ]</text>')

    regs_row1 = [("RAX", "0x0000000000001337", SYM), ("RDI", "0x0000000000402040", OP), ("RSI", "0x00007fffffffde40", STR)]
    regs_row2 = [("RIP", "0x000000000040105b", JMP), ("RSP", "0x00007fffffffdd80", TEXT), ("RBP", "0x00007fffffffdda0", TEXT)]
    for ri, row in enumerate((regs_row1, regs_row2)):
        ry = 382 + ri * 30
        for ci, (rname, rval, rcol) in enumerate(row):
            rx = 34 + ci * 282
            b.append(f'<rect x="{rx}" y="{ry - 14}" width="268" height="22" rx="3" fill="{PANEL}" stroke="{LINE}"/>')
            b.append(f'<text x="{rx + 10}" y="{ry + 1}" font-size="11" font-weight="700" fill="{rcol}">{rname}</text>')
            b.append(f'<text x="{rx + 46}" y="{ry + 1}" font-size="11" fill="{TEXT}">{rval}</text>')
            if rname == "RIP":
                b.append(f'<circle cx="{rx + 253}" cy="{ry - 3}" r="3.2" fill="{JMP}" filter="url(#glowR)"><animate attributeName="opacity" values="1;0.15;1" dur="1.05s" repeatCount="indefinite"/></circle>')

    b.append(f'</g><path d="{chamfer(w, h, 12)}" fill="none" stroke="{CFG}" stroke-opacity="0.45" stroke-width="1.2"/>')
    write("decompile.svg", w, h, "\n".join(b),
          "Decompiled C pseudocode for hexph4r40h.c interrogate function with anti-debug ptrace check and GDB registers watch pane.",
          defs)


# ───────────────────────────── PLT / GOT ACTION BUTTONS ─────────────────────────────
def plt_buttons():
    icon_portfolio = (
        '<circle cx="34" cy="34" r="10" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<ellipse cx="34" cy="34" rx="4.5" ry="10" fill="none" stroke="{col}" stroke-width="1.4"/>'
        '<path d="M24.5 34 H43.5 M26 29 H42 M26 39 H42" fill="none" stroke="{col}" stroke-width="1.2"/>'
    )
    icon_blog = (
        '<rect x="25" y="23" width="18" height="22" rx="3" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<path d="M29 30 H39 M29 34.5 H39 M29 39 H35" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/>'
    )
    icon_linkedin = (
        '<rect x="24" y="24" width="20" height="20" rx="4" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<circle cx="29.5" cy="29.5" r="1.4" fill="{col}"/>'
        '<path d="M29.5 33 V39.5 M33.5 39.5 V33 M33.5 35.5 C33.5 33 38.5 33 38.5 35.5 V39.5" '
        'fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/>'
    )
    icon_github = (
        '<circle cx="30" cy="28" r="2.5" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<circle cx="30" cy="41" r="2.5" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<circle cx="39" cy="33" r="2.5" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<path d="M30 30.5 V38.5 M30 36.5 C30 34 39 36 39 35.5" fill="none" stroke="{col}" stroke-width="1.8"/>'
    )
    icon_exhibits = (
        '<rect x="24" y="24" width="8" height="8" rx="1.5" fill="none" stroke="{col}" stroke-width="1.6"/>'
        '<rect x="36" y="24" width="8" height="8" rx="1.5" fill="none" stroke="{col}" stroke-width="1.6"/>'
        '<rect x="24" y="36" width="8" height="8" rx="1.5" fill="none" stroke="{col}" stroke-width="1.6"/>'
        '<rect x="36" y="36" width="8" height="8" rx="1.5" fill="none" stroke="{col}" stroke-width="1.6"/>'
    )
    icon_notes = (
        '<path d="M26 22 H37 L42 27 V45 H26 Z" fill="none" stroke="{col}" stroke-width="1.8" stroke-linejoin="round"/>'
        '<path d="M37 22 V27 H42 M30 33 H38 M30 38 H36" fill="none" stroke="{col}" stroke-width="1.5" stroke-linecap="round"/>'
    )
    items = [
        ("plt-portfolio.svg", "PLT // PORTFOLIO", "jmp [got.hexpharoah_dev]", "0x400510", STR, icon_portfolio),
        ("plt-exhibits.svg",  "PLT // EXHIBITS",  "jmp [got.dev_exhibits]",   "0x400520", SYM, icon_exhibits),
        ("plt-reports.svg",   "PLT // REPORTS",   "jmp [got.dev_reports]",    "0x400530", JMP, icon_blog),
        ("plt-notes.svg",     "PLT // NOTES",     "jmp [got.dev_notes]",      "0x400540", CFG, icon_notes),
        ("plt-linkedin.svg",  "PLT // LINKEDIN",  "jmp [got.linkedin_in]",    "0x400550", OP,  icon_linkedin),
        ("plt-github.svg",    "PLT // GITHUB",    "jmp [got.pharoah01]",      "0x400560", SYM, icon_github),
    ]
    w, h = 436, 68
    for name, lab, sub, addr, col, ic in items:
        cid = uid("pl")
        defs = (
            f'<clipPath id="{cid}"><path d="{chamfer(w, h, 8)}"/></clipPath>'
            f'<linearGradient id="sh{cid}" x1="0" x2="1"><stop offset="0" stop-color="{col}" stop-opacity="0"/>'
            f'<stop offset="0.5" stop-color="{col}" stop-opacity="0.16"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>'
        )
        body = (
            f'<g clip-path="url(#{cid})"><rect width="{w}" height="{h}" fill="{PANEL}"/>'
            f'<rect width="6" height="{h}" fill="{col}"/>'
            f'{ic.format(col=col)}'
            f'<text x="60" y="30" font-size="15" font-weight="700" fill="{TEXT}" letter-spacing="1.6">{lab}</text>'
            f'<text x="{w - 50}" y="29" font-size="9.5" fill="{col}" text-anchor="end">{addr}@plt</text>'
            f'<text x="60" y="50" font-size="11" fill="{ADDR}" letter-spacing="0.6">{esc(sub)}</text>'
            f'<text x="{w - 26}" y="42" font-size="22" fill="{col}" text-anchor="middle">→'
            f'<animate attributeName="x" values="{w - 30};{w - 22};{w - 30}" dur="1.4s" repeatCount="indefinite"/></text>'
            f'<rect x="-110" y="0" width="90" height="{h}" fill="url(#sh{cid})" transform="skewX(-20)">'
            f'<animate attributeName="x" values="-110;{w + 80}" dur="3.4s" repeatCount="indefinite"/></rect>'
            f'</g><path d="{chamfer(w, h, 8)}" fill="none" stroke="{col}" stroke-opacity="0.72" stroke-width="1.2"/>'
        )
        write(name, w, h, body, f"{lab}: {sub}", defs)


# ───────────────────────────── EASTER EGG: .secret XOR STUB ─────────────────────────────
def secret_stub():
    rng = random.Random(1337)
    xor_key = 0x37
    real_plain = b"FLAG{r3v3rs3_3ng1n33r_0x37}"
    real_enc = bytes(c ^ xor_key for c in real_plain)
    assert bytes(c ^ xor_key for c in real_enc) == real_plain

    decoy1 = b"FLAG{n0t_th1s_0n3}"
    decoy2 = b"FLAG{n1c3_try}"

    data = bytearray(rng.randrange(256) for _ in range(160))
    data[18:18 + len(decoy1)] = decoy1
    data[66:66 + len(real_enc)] = real_enc
    data[132:132 + len(decoy2)] = decoy2
    real_rows = set(range(66 // 16, (66 + len(real_enc) - 1) // 16 + 1))

    w, h = 900, 424
    defs = cyber_defs(w, h) + f'<clipPath id="xframe"><path d="{chamfer(w, h, 12)}"/></clipPath>'
    defs += f'<pattern id="xhaz" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="12" fill="{JMP}" fill-opacity="0.28"/></pattern>'
    b = [f'<g clip-path="url(#xframe)"><rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#crt)"/>']

    b.append(f'<rect x="0" y="0" width="900" height="42" fill="{BAR}"/>')
    b.append(f'<rect x="0" y="0" width="38" height="42" fill="url(#xhaz)"/>')
    b.append(f'<rect x="0" y="42" width="900" height="1" fill="{LINE}"/>')
    b.append(f'<text x="48" y="26" font-size="12" font-weight="700" fill="{JMP}" letter-spacing="1.4" filter="url(#glowR)">SECTION .secret · 0xCC INT3 TRAP · SINGLE-BYTE XOR</text>')
    b.append(f'<text x="876" y="26" font-size="10.2" fill="{STR}" text-anchor="end">ENTROPY: 7.81 · HIGH</text>')

    stub = [
        ("4060a0", "lea", "rdi, [0x406042]",        "; ptr -> encrypted blob (27 bytes)"),
        ("4060a7", "xor", "ecx, ecx",               "; index i = 0"),
        ("4060a9", "xor", "byte [rdi+rcx], 0x37",   "; <-- decode routine"),
        ("4060ad", "inc", "rcx; cmp rcx, 0x1b; jl", "; loop back to 0x4060a9"),
    ]
    b.append(f'<rect x="24" y="56" width="852" height="86" rx="4" fill="{PANEL}" stroke="{JMP}" stroke-opacity="0.45"/>')
    for si, (sa, sm, so, sc) in enumerate(stub):
        sy = 77 + si * 18
        b.append(
            f'<text xml:space="preserve" x="38" y="{sy}" font-size="11.5">'
            f'<tspan fill="{ADDR}">{sa}:</tspan>  '
            f'<tspan fill="{OP}" font-weight="700">{sm:<4}</tspan> '
            f'<tspan fill="{SYM if si == 2 else TEXT}">{esc(so):<25}</tspan>'
            f'<tspan fill="{CFG}">{esc(sc)}</tspan></text>'
        )

    for i in range(10):
        y = 172 + i * 21
        chunk = data[i * 16:(i + 1) * 16]
        hx = " ".join(f"{c:02x}" for c in chunk)
        asc = "".join(chr(c) if 32 <= c < 127 else "." for c in chunk)
        if i in real_rows:
            b.append(f'<rect x="24" y="{y - 14}" width="852" height="19" rx="2" fill="{SYM}" opacity="0.1"><animate attributeName="opacity" values="0.06;0.2;0.06" dur="1.6s" repeatCount="indefinite"/></rect>')
        cid, d = reveal_once(24, y - 15, 852, 21, 0.08 + i * 0.055, 0.26)
        defs += d
        col = SYM if i in real_rows else ADDR
        b.append(f'<g clip-path="url(#{cid})"><text xml:space="preserve" x="38" y="{y}" font-size="12.5" fill="{col}">004060{i * 16:02x}  {hx}  |{esc(asc)}|</text></g>')

    b.append(f'<line x1="24" y1="382" x2="876" y2="382" stroke="{LINE}"/>')
    b.append(f'<text x="38" y="405" font-size="11.5" fill="{STR}">// hint: plaintext flags are decoys. xor the highlighted bytes at 0x406042 with 0x37.</text>')
    b.append(f'</g><path d="{chamfer(w, h, 12)}" fill="none" stroke="{JMP}" stroke-opacity="0.55" stroke-width="1.2"/>')
    write("secret-stub.svg", w, h, "\n".join(b),
          "Section .secret INT3 trap containing a single-byte XOR decode stub (key 0x37) and hex dump with two decoy flags and one XOR-encoded real flag.",
          defs)


# ───────────────────────────── FOOTER: .fini_array ─────────────────────────────
def fini():
    w, h = 900, 240
    step = 56
    block_h = len(DTORS) * step + 72

    def block(y_offset):
        items = []
        y = y_offset
        for dsym, role, val in DTORS:
            items.append(f'<text x="450" y="{y}" font-size="10.5" fill="{ADDR}" text-anchor="middle" letter-spacing="2.2"><tspan fill="{OP}">{dsym}</tspan>  //  {esc(role)}</text>')
            items.append(f'<text x="450" y="{y + 22}" font-size="17" font-weight="700" fill="{TEXT}" text-anchor="middle" letter-spacing="0.8">{esc(val)}</text>')
            y += step
        items.append(f'<text x="450" y="{y + 18}" font-size="13.5" font-weight="700" fill="{SYM}" text-anchor="middle" letter-spacing="1.6" filter="url(#glowG)">// ptrace detach — BREAK THE CODE, PROTECT THE WORLD</text>')
        return "".join(items)

    stream = block(78) + block(78 + block_h)
    defs = (
        cyber_defs(w, h)
        + f'<clipPath id="fc"><path d="{chamfer(w, h, 12)}"/></clipPath>'
        + f'<linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        + f'<linearGradient id="fb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
    )
    body = (
        f'<g clip-path="url(#fc)"><rect width="{w}" height="{h}" fill="{BG}"/><rect width="{w}" height="{h}" fill="url(#crt)"/>'
        f'<g><animateTransform attributeName="transform" type="translate" from="0 0" to="0 -{block_h}" dur="18s" repeatCount="indefinite"/>{stream}</g>'
        f'<rect width="900" height="62" fill="url(#ft)"/><rect y="{h - 54}" width="900" height="54" fill="url(#fb)"/>'
        f'<text x="26" y="28" font-size="11.5" font-weight="700" fill="{STR}" letter-spacing="2.2">.fini_array</text>'
        f'<text x="874" y="28" font-size="11" font-weight="700" fill="{SYM}" text-anchor="end" letter-spacing="1.8" filter="url(#glowG)">PID 1337 · RESIDENT</text>'
        f'</g><path d="{chamfer(w, h, 12)}" fill="none" stroke="{LINE}" stroke-width="1.2"/>'
    )
    write("fini.svg", w, h, body,
          "Section .fini_array teardown credits for Elavarasan Thandapani (HexPh4r40h). Portfolio hexpharoah.dev. PID 1337 resident.",
          defs)


# ───────────────────────────── RUN ─────────────────────────────
if __name__ == "__main__":
    hero()
    for slug, tag, title, sub, acc in [
        ("text",      "0x01 · .text",     "DISASSEMBLY",   "// _start -> sym.main",         OP),
        ("symtab",    "0x02 · .symtab",   "SYMBOL TABLE",  "// dynamic imports & entropy",  SYM),
        ("callgraph", "0x03 · CALLGRAPH", "SUBROUTINES",   "// real binaries & platforms",  STR),
        ("rodata",    "0x04 · .rodata",   "DECOMPILED",    "// hexph4r40h.c + gdb regs",    CFG),
        ("ptrace",    "0x05 · ptrace",    "TELEMETRY",     "// live runtime monitoring",    JMP),
    ]:
        section(slug, tag, title, sub, accent=acc, light=False)
        section(slug, tag, title, sub, accent=acc, light=True)
    profile()
    symtab()
    callgraph_cards()
    decompile()
    plt_buttons()
    secret_stub()
    fini()
    print("done →", OUT)
