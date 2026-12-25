#!/usr/bin/env python3
"""
HexPh4r40h — forensic case-file profile generator.

Run:  python3 build.py
Output: assets/forensic/*.svg   (commit these together with README.md)

Edit the CONFIG block below (skills, projects, interview, credits), re-run, push.
"""
import os
import random
import textwrap
from xml.sax.saxutils import escape as _esc

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "forensic")
os.makedirs(OUT, exist_ok=True)

# ───────────────────────────── CONFIG ─────────────────────────────

# Clearance levels (tier list) — Security Engineering, DevOps & Full-Stack
SKILLS = [
    (5, "SECURITY & RE", ["Python", "OWASP / VAPT", "Ghidra", "Binary Ninja", "Binary Pwn"]),
    (4, "CLOUD & OPS",   ["Docker / K8s", "AWS EC2", "Nginx / Traefik", "Linux / Bash", "Prometheus"]),
    (3, "FULL-STACK",    ["FastAPI", "Node.js / TS", "Django / DRF", "React", "PostgreSQL / Redis"]),
    (2, "NET & WIRELESS",["Wireshark", "Nmap", "802.11 / WIDPS", "Raspberry Pi 5", "JWT / RBAC"]),
]

# Exhibits (real projects & operations)
# (title, description, [tags], status)   status: SOLVED | ACTIVE | DEPLOYED | CLASSIFIED
PROJECTS = [
    ("Saptara // VAPT Suite",
     "4-service FastAPI microservices scanner covering 17 OWASP Top 10 vectors & multi-step exploits.",
     ["FastAPI", "Docker", "OWASP"], "DEPLOYED"),
    ("WIDPS // 802.11 IDS",
     "Real-time wireless IDS on Raspberry Pi 5 detecting deauth floods, evil twin & karma attacks.",
     ["802.11", "RPi 5", "React"], "ACTIVE"),
    ("HackThePlanet // Ops",
     "Hackathon platform for 500+ users with QR ticketing, SSE dashboards, 4-tier RBAC & WAF.",
     ["Node.js", "Redis", "AWS EC2"], "SOLVED"),
    ("MisfitBattle // Arena",
     "Full-stack CSS competition engine with live leaderboard, rate limiting & GeoIP blocking.",
     ["Django", "React", "Nginx"], "SOLVED"),
    ("OWASP Sathyabama Ops",
     "Led workshops for 250+ students; deployed CTF infra via Kubernetes, K3s, Traefik & Docker.",
     ["K3s", "Traefik", "CTF Ops"], "ACTIVE"),
    ("Op 0x06 // [REDACTED]",
     "Ongoing reverse engineering & offensive tooling research. Clearance verification pending.",
     ["Ghidra", "BinNinja", "Pwn"], "CLASSIFIED"),
]

# Interview transcript (timestamp, Q, A)
INTERVIEW = [
    ("00:04.12", "What do you hide inside encrypted network streams?", "Real flags. And decoys. Just to see who finds them."),
    ("00:11.84", "How long do your challenges usually hold people?",   "Days. I enjoy every second of it."),
    ("00:19.03", "Why do you break & build systems?",                "Break code to harden it. Ship platforms that survive."),
]

# End credits (role, name)
CREDITS = [
    ("SUBJECT",               "Elavarasan Thandapani (HexPh4r40h)"),
    ("PRIMARY DIRECTIVE",     "Security Engineering · DevOps · Reverse Engineering"),
    ("PORTFOLIO",             "hexpharoah.dev"),
    ("DISASSEMBLY",           "Ghidra · Binary Ninja · Wireshark · Nmap"),
    ("INFRASTRUCTURE",        "Docker · Kubernetes · K3s · AWS EC2 · Traefik"),
    ("CHAPTER LEADERSHIP",    "OWASP Sathyabama Student Chapter (Lead)"),
    ("CHALLENGE DESIGN",      "Real flags. Decoy flags."),
    ("SPECIAL THANKS",        "Every team stumped for days"),
    ("CASE STATUS",           "OPEN"),
]

# ───────────────────────────── PALETTE ─────────────────────────────
BG = "#0b0f14"
PANEL = "#111923"
PANEL_ALT = "#0f1620"
LINE = "#263241"
GREEN = "#39ff88"
RED = "#ff4d4d"
MANILA = "#c9a227"
TEXT = "#e6edf3"
DIM = "#7d8590"
CYAN = "#58c4ff"
ORANGE = "#ff7a59"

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
    """One-shot left-to-right reveal clip that freezes visible (never disappears)."""
    cid = uid("rv")
    d = (
        f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="0" height="{h}">'
        f'<animate attributeName="width" from="0" to="{w}" begin="{delay:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'
        f'</rect></clipPath>'
    )
    return cid, d


def fade_in_once(delay, dur=0.35):
    return f'<animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="{dur:.2f}s" fill="freeze"/>'


# ───────────────────────────── HERO DOSSIER ─────────────────────────────
def hero():
    defs = (
        '<pattern id="hgrid" width="30" height="30" patternUnits="userSpaceOnUse">'
        '<path d="M30 0H0V30" fill="none" stroke="#16202c" stroke-width="1"/></pattern>'
        '<clipPath id="hframe"><rect width="900" height="336" rx="12"/></clipPath>'
        '<clipPath id="hphoto"><rect x="0" y="0" width="172" height="142"/></clipPath>'
        '<clipPath id="hticker"><rect x="0" y="302" width="900" height="34"/></clipPath>'
    )
    cT, dT = reveal_once(44, 68, 610, 56, 0.15, 0.65)
    c1, d1 = reveal_once(44, 134, 610, 26, 0.45, 0.45)
    c2, d2 = reveal_once(44, 162, 610, 26, 0.70, 0.55)
    c3, d3 = reveal_once(44, 190, 610, 26, 0.95, 0.55)
    c4, d4 = reveal_once(44, 218, 610, 26, 1.20, 0.55)
    defs += dT + d1 + d2 + d3 + d4

    hex_chunk = "48 65 78 50 68 34 72 34 30 68   "
    hex_str = hex_chunk * 10

    body = f"""
<g clip-path="url(#hframe)">
  <rect width="900" height="336" fill="{BG}"/>
  <rect width="900" height="336" fill="url(#hgrid)"/>

  <!-- corner registration marks -->
  <path d="M14 48 H26 M14 48 V60 M886 48 H874 M886 48 V60 M14 290 H26 M14 290 V278 M886 290 H874 M886 290 V278"
        stroke="{LINE}" stroke-width="1.2" fill="none"/>

  <!-- manila folder tab -->
  <rect x="0" y="30" width="900" height="4" fill="{MANILA}"/>
  <path d="M24 30 V6 Q24 0 30 0 H306 Q312 0 315 6 L328 30 Z" fill="{MANILA}"/>
  <text x="40" y="20" font-size="13" font-weight="700" fill="#1a1405" letter-spacing="1.5">CASE FILE // No. 0x50483430</text>

  <!-- top-right telemetry & REC -->
  <text x="780" y="20" font-size="11" fill="{DIM}" text-anchor="end" letter-spacing="1.5">UNIT: SEC-ENG · DEVOPS</text>
  <circle cx="808" cy="16" r="5" fill="{RED}">
    <animate attributeName="opacity" values="1;0.15;1" dur="1.2s" repeatCount="indefinite"/>
  </circle>
  <text x="820" y="20" font-size="12" font-weight="700" fill="{RED}" letter-spacing="2">REC</text>

  <!-- heading -->
  <text x="48" y="64" font-size="12" fill="{RED}" letter-spacing="3">// SUBJECT DOSSIER · TOP SECRET</text>
  <g clip-path="url(#{cT})">
    <text x="46" y="114" font-size="50" font-weight="700" fill="{TEXT}" letter-spacing="5">HEXPH4R40H</text>
  </g>
  <rect x="48" y="123" width="120" height="2" fill="{GREEN}" opacity="0.7"/>

  <!-- typed data rows -->
  <g clip-path="url(#{c1})">
    <text x="48" y="152" font-size="14" fill="{DIM}" letter-spacing="1.5">SUBJECT</text>
    <text x="190" y="152" font-size="16" font-weight="700" fill="{GREEN}">Elavarasan Thandapani (HexPh4r40h)</text>
  </g>
  <g clip-path="url(#{c2})">
    <text x="48" y="180" font-size="14" fill="{DIM}" letter-spacing="1.5">ROLE</text>
    <text x="190" y="180" font-size="16" fill="{TEXT}">Security Engineer · DevOps · Reverse Engineer</text>
  </g>
  <g clip-path="url(#{c3})">
    <text x="48" y="208" font-size="14" fill="{DIM}" letter-spacing="1.5">DISCIPLINE</text>
    <text x="190" y="208" font-size="16" fill="{TEXT}">Web VAPT · Cloud/K8s · 802.11 Wireless · CTF</text>
  </g>
  <g clip-path="url(#{c4})">
    <text x="48" y="236" font-size="14" fill="{DIM}" letter-spacing="1.5">STATUS</text>
    <text x="190" y="236" font-size="16" fill="{GREEN}">ACTIVE — breaking systems, shipping platforms</text>
  </g>
  <rect x="618" y="222" width="9" height="16" fill="{GREEN}" opacity="0">
    <animate attributeName="opacity" values="0;0;1;0;1" keyTimes="0;0.1;0.4;0.7;1" begin="1.75s" dur="1.1s" repeatCount="indefinite"/>
  </rect>

  <!-- micro metadata strip -->
  <rect x="48" y="256" width="580" height="1" fill="{LINE}"/>
  <text x="48" y="276" font-size="11" fill="{DIM}" letter-spacing="1.4">PORTFOLIO: hexpharoah.dev · CHENNAI, IN · CLEARANCE: LVL-5</text>

  <!-- subject photo -->
  <g transform="translate(686 54)">
    <rect width="172" height="142" fill="{PANEL_ALT}" stroke="{GREEN}" stroke-opacity="0.45"/>
    <g clip-path="url(#hphoto)">
      <circle cx="86" cy="58" r="26" fill="#1c2735"/>
      <path d="M30 142 C30 96 142 96 142 142 Z" fill="#1c2735"/>
      <rect x="57" y="52" width="58" height="12" fill="#000"/>
      <text x="86" y="61" font-size="9" font-weight="700" fill="{RED}" text-anchor="middle" letter-spacing="2">REDACTED</text>
      <rect x="0" y="0" width="172" height="3" fill="{GREEN}" opacity="0.55">
        <animate attributeName="y" values="0;139;0" dur="3.2s" repeatCount="indefinite"/>
      </rect>
      <g>
        <circle cx="86" cy="71" r="50" fill="none" stroke="{RED}" stroke-width="1.2" stroke-dasharray="6 8" opacity="0.8"/>
        <animateTransform attributeName="transform" type="rotate" from="0 86 71" to="360 86 71" dur="9s" repeatCount="indefinite"/>
      </g>
      <path d="M86 15 V35 M86 107 V127 M20 71 H40 M132 71 H152" stroke="{RED}" stroke-width="1" opacity="0.7"/>
    </g>
    <path d="M0 14 V0 H14 M158 0 H172 V14 M172 128 V142 H158 M14 142 H0 V128" fill="none" stroke="{GREEN}" stroke-width="2"/>
    <text x="86" y="160" font-size="10.5" fill="{DIM}" text-anchor="middle" letter-spacing="1">EXHIBIT 00 · IDENTITY [REDACTED]</text>
  </g>

  <!-- CLASSIFIED stamp -->
  <g transform="translate(772 254) rotate(-11)">
    <g opacity="0">
      <set attributeName="opacity" to="1" begin="1.45s" fill="freeze"/>
      <animateTransform attributeName="transform" type="scale" values="2.6;0.94;1" keyTimes="0;0.7;1" dur="0.35s" begin="1.45s" fill="freeze"/>
      <rect x="-82" y="-20" width="164" height="40" rx="4" fill="{BG}" fill-opacity="0.75" stroke="{RED}" stroke-width="3"/>
      <rect x="-76" y="-14" width="152" height="28" rx="2" fill="none" stroke="{RED}" stroke-width="1"/>
      <text x="0" y="8" font-size="22" font-weight="700" fill="{RED}" text-anchor="middle" letter-spacing="4">CLASSIFIED</text>
    </g>
  </g>

  <!-- global scanline -->
  <rect x="0" y="34" width="900" height="2" fill="{GREEN}" opacity="0.12">
    <animate attributeName="y" values="34;300;34" dur="6s" repeatCount="indefinite"/>
  </rect>

  <!-- bottom hex ticker -->
  <rect x="0" y="302" width="900" height="34" fill="{PANEL}"/>
  <rect x="0" y="302" width="900" height="1" fill="{LINE}"/>
  <g clip-path="url(#hticker)">
    <g>
      <text x="0" y="324" font-size="13" fill="{GREEN}" opacity="0.8" textLength="2640" lengthAdjust="spacing" xml:space="preserve">{hex_str}</text>
      <animateTransform attributeName="transform" type="translate" from="0 0" to="-264 0" dur="5s" repeatCount="indefinite"/>
    </g>
  </g>
  <rect x="628" y="303" width="272" height="33" fill="{PANEL}"/>
  <rect x="628" y="303" width="1" height="33" fill="{LINE}"/>
  <text x="884" y="324" font-size="11" font-weight="700" fill="{MANILA}" text-anchor="end" letter-spacing="1.5">OPENED 2026 · CLEARANCE LVL-5</text>
</g>
<rect x="0.5" y="0.5" width="899" height="335" rx="12" fill="none" stroke="{LINE}"/>
"""

    write("hero.svg", 900, 336, body,
          "Case File No. 0x50483430. Elavarasan Thandapani, alias HexPh4r40h: security engineer, DevOps, reverse engineer. Status active. Classified.",
          defs)


# ───────────────────────────── CHAPTER HEADERS ─────────────────────────────
def chapter(slug, num, title, sub, light=False):
    txt = "#1b2430" if light else TEXT
    dim = "#57606a" if light else DIM
    line = "#c9d1d9" if light else LINE
    green = "#1a7f37" if light else GREEN
    cid, d = reveal_once(142, 4, 560, 44, 0.1, 0.55)
    body = f"""
<rect x="0" y="56" width="900" height="2" fill="{line}"/>
<rect x="-140" y="56" width="140" height="2" fill="{green}">
  <animate attributeName="x" values="-140;900" dur="3.6s" repeatCount="indefinite"/>
</rect>
<rect x="0" y="8" width="128" height="32" rx="4" fill="{MANILA}"/>
<text x="64" y="29" font-size="13" font-weight="700" fill="#1a1405" text-anchor="middle" letter-spacing="1.5">CHAPTER {num}</text>
<g clip-path="url(#{cid})"><text x="146" y="37" font-size="28" font-weight="700" fill="{txt}" letter-spacing="2">{esc(title)}</text></g>
<text x="896" y="36" font-size="12" fill="{dim}" text-anchor="end" letter-spacing="1">{esc(sub)}</text>
"""
    sfx = "-light" if light else ""
    write(f"chap-{slug}{sfx}.svg", 900, 62, body, f"Chapter {num}: {title}", d)


# ───────────────────────────── SUBJECT FILE ─────────────────────────────
def fingerprint():
    r = random.Random(11)
    out = []
    for i in range(1, 15):
        rx = 5 + i * 5.2
        ry = 7 + i * 6.9
        dash = f"{r.randint(18, 70)} {r.randint(3, 9)} {r.randint(10, 40)} {r.randint(3, 8)}"
        out.append(
            f'<ellipse cx="86" cy="108" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{GREEN}" '
            f'stroke-opacity="{0.35 + 0.03 * (i % 5):.2f}" stroke-width="1.6" stroke-dasharray="{dash}" '
            f'transform="rotate({r.randint(-6, 6)} 86 108)"/>'
        )
    return "\n".join(out)


def subject():
    rows = [
        ("IDENTITY",  "Elavarasan Thandapani · HexPh4r40h",          GREEN),
        ("INSTITUTE", "Sathyabama Institute of Science & Tech",      TEXT),
        ("PROGRAMME", "B.E. CSE (Cyber Security) · 2023–2027 · 8.66",TEXT),
        ("SERVICE",   "OWASP Sathyabama Chapter · Management Lead",  CYAN),
        ("SECURITY",  "Web VAPT · Ghidra · Binary Ninja · 802.11",   TEXT),
        ("PLATFORM",  "FastAPI · Node.js · Django · Docker · K8s",   TEXT),
    ]
    h = 500
    defs = '<clipPath id="fp"><ellipse cx="86" cy="108" rx="86" ry="108"/></clipPath>'
    body = [f'<rect width="900" height="{h}" rx="12" fill="{PANEL}" stroke="{LINE}"/>']

    # header strip
    body.append(f'<rect x="0" y="0" width="900" height="44" rx="12" fill="{PANEL_ALT}"/><rect x="0" y="30" width="900" height="14" fill="{PANEL_ALT}"/>')
    body.append(f'<text x="28" y="28" font-size="13" font-weight="700" fill="{MANILA}" letter-spacing="2">CASE FILE 001 · SUBJECT PROFILE</text>')
    body.append(f'<text x="872" y="28" font-size="12" fill="{DIM}" text-anchor="end" letter-spacing="2">ID: 0x50483430 · CHENNAI, IN</text>')
    body.append(f'<rect x="0" y="44" width="900" height="1" fill="{LINE}"/>')

    # fingerprint column
    body.append(
        f'<g transform="translate(56 70)">'
        f'<ellipse cx="86" cy="108" rx="88" ry="110" fill="#0d141d" stroke="{GREEN}" stroke-opacity="0.45"/>'
        f'<g clip-path="url(#fp)">{fingerprint()}'
        f'<rect x="0" y="0" width="172" height="5" fill="{GREEN}" opacity="0.75">'
        f'<animate attributeName="y" values="0;212;0" dur="2.6s" repeatCount="indefinite"/></rect>'
        f'</g></g>'
    )
    body.append(
        f'<text x="142" y="314" font-size="11" font-weight="700" fill="{GREEN}" text-anchor="middle" letter-spacing="2">PRINT MATCH: CONFIRMED'
        f'<animate attributeName="opacity" values="1;1;0.45;1" keyTimes="0;0.7;0.85;1" dur="2.4s" repeatCount="indefinite"/></text>'
    )

    # vertical divider
    body.append(f'<rect x="274" y="64" width="1" height="270" fill="{LINE}"/>')

    # profile rows
    for i, (k, v, col) in enumerate(rows):
        y = 90 + i * 34
        cid, d = reveal_once(300, y - 18, 576, 26, 0.15 + i * 0.14, 0.4)
        defs += d
        body.append(
            f'<g clip-path="url(#{cid})">'
            f'<text x="304" y="{y}" font-size="12" fill="{DIM}" letter-spacing="1.5">{k}</text>'
            f'<text x="414" y="{y}" font-size="14" fill="{col}">{esc(v)}</text></g>'
        )

    # threat bar
    ty = 90 + len(rows) * 34
    body.append(f'<text x="304" y="{ty}" font-size="12" fill="{DIM}" letter-spacing="1.5">THREAT LVL</text>')
    body.append(f'<rect x="414" y="{ty - 13}" width="320" height="14" rx="3" fill="#0d141d" stroke="{LINE}"/>')
    body.append(
        f'<rect x="416" y="{ty - 11}" width="0" height="10" rx="2" fill="{RED}">'
        f'<animate attributeName="width" from="0" to="276" begin="0.9s" dur="0.7s" fill="freeze"/></rect>'
    )
    body.append(
        f'<text x="748" y="{ty}" font-size="13" font-weight="700" fill="{RED}" letter-spacing="2" opacity="0">ELEVATED'
        f'{fade_in_once(1.4, 0.35)}</text>'
    )

    # statement + domain chips
    body.append(f'<rect x="28" y="348" width="844" height="1" fill="{LINE}"/>')
    body.append(f'<text x="40" y="374" font-size="11" font-weight="700" fill="{MANILA}" letter-spacing="2">// EXECUTIVE DOSSIER</text>')
    c1, d1 = reveal_once(36, 380, 824, 22, 0.9, 0.6)
    c2, d2 = reveal_once(36, 402, 824, 22, 1.2, 0.6)
    defs += d1 + d2
    body.append(f'<g clip-path="url(#{c1})"><text x="40" y="396" font-size="13" fill="{TEXT}">Cybersecurity engineer building offensive security tools and production-grade web platforms.</text></g>')
    body.append(f'<g clip-path="url(#{c2})"><text x="40" y="418" font-size="13" fill="{TEXT}">Bridges web VAPT, reverse engineering &amp; 802.11 wireless IDS with Docker, Kubernetes &amp; AWS EC2.</text></g>')

    domains = [
        ("OFFENSIVE SECURITY", GREEN),
        ("DEVOPS & CLOUD",     CYAN),
        ("REVERSE ENGINEERING",MANILA),
        ("WIRELESS / 802.11",  ORANGE),
    ]
    dx = 40
    for dlabel, dcol in domains:
        dw = int(len(dlabel) * 7.2 + 34)
        body.append(
            f'<rect x="{dx}" y="442" width="{dw}" height="28" rx="6" fill="{PANEL_ALT}" stroke="{dcol}" stroke-opacity="0.55"/>'
            f'<circle cx="{dx + 14}" cy="456" r="3.5" fill="{dcol}"/>'
            f'<text x="{dx + 25}" y="460" font-size="11" font-weight="700" fill="{TEXT}" letter-spacing="1">{esc(dlabel)}</text>'
        )
        dx += dw + 12

    # ambient scanline
    body.append(f'<rect x="0" y="45" width="900" height="2" fill="{GREEN}" opacity="0.1"><animate attributeName="y" values="45;{h - 4};45" dur="7s" repeatCount="indefinite"/></rect>')
    write("subject.svg", 900, h, "\n".join(body),
          "Case file 001, subject profile. Elavarasan Thandapani, HexPh4r40h. Sathyabama Institute of Science and Technology, B.E. CSE Cyber Security, CGPA 8.66. OWASP Sathyabama Student Chapter Lead.", defs)


# ───────────────────────────── CLEARANCE LEVELS (SKILLS) ─────────────────────────────
def locker():
    colors = {5: GREEN, 4: CYAN, 3: MANILA, 2: ORANGE}
    h = 70 + len(SKILLS) * 90 + 18
    body = [f'<rect width="900" height="{h}" rx="12" fill="{BG}" stroke="{LINE}"/>']
    body.append(f'<text x="28" y="34" font-size="13" font-weight="700" fill="{MANILA}" letter-spacing="2">EVIDENCE LOCKER · CLEARANCE LEVELS</text>')
    body.append(f'<text x="872" y="34" font-size="11" fill="{DIM}" text-anchor="end" letter-spacing="1.5">SECURITY · CLOUD · FULL-STACK</text>')
    body.append(f'<rect x="0" y="46" width="900" height="1" fill="{LINE}"/>')

    for ri, (lvl, name, items) in enumerate(SKILLS):
        y = 60 + ri * 90
        col = colors.get(lvl, GREEN)
        body.append(f'<rect x="20" y="{y}" width="860" height="76" rx="8" fill="{PANEL}" stroke="{LINE}"/>')
        body.append(f'<rect x="20" y="{y}" width="6" height="76" rx="3" fill="{col}"/>')
        body.append(f'<text x="44" y="{y + 33}" font-size="24" font-weight="700" fill="{col}" letter-spacing="2">LVL {lvl}</text>')
        body.append(f'<text x="44" y="{y + 52}" font-size="10.5" fill="{DIM}" letter-spacing="1.5">{esc(name)}</text>')
        for p in range(5):
            on = p < lvl
            body.append(f'<rect x="{44 + p * 14}" y="{y + 60}" width="10" height="4" rx="1" fill="{col if on else LINE}"/>')

        x = 186
        for ci, item in enumerate(items):
            w = int(len(item) * 8.2 + 30)
            if x + w > 872:
                raise ValueError(f"Skill pill '{item}' overflows row {name}: x+w={x + w}")
            delay = 0.15 + ri * 0.20 + ci * 0.07
            body.append(
                f'<g opacity="0">'
                f'<animate attributeName="opacity" from="0" to="1" begin="{delay:.2f}s" dur="0.35s" fill="freeze"/>'
                f'<animateTransform attributeName="transform" type="translate" from="24 0" to="0 0" begin="{delay:.2f}s" dur="0.35s" fill="freeze"/>'
                f'<rect x="{x}" y="{y + 21}" width="{w}" height="34" rx="6" fill="{PANEL_ALT}" stroke="{col}" stroke-opacity="0.65"/>'
                f'<circle cx="{x + 12}" cy="{y + 38}" r="3.5" fill="{BG}" stroke="{col}" stroke-width="1.5"/>'
                f'<text x="{x + 22}" y="{y + 42.5}" font-size="13" fill="{TEXT}">{esc(item)}</text>'
                f'</g>'
            )
            x += w + 9

    body.append(f'<rect x="20" y="60" width="860" height="2" fill="{GREEN}" opacity="0.12"><animate attributeName="y" values="60;{h - 22};60" dur="6s" repeatCount="indefinite"/></rect>')
    label = "Skill clearance levels. " + " ".join(f"Level {l} {n}: {', '.join(i)}." for l, n, i in SKILLS)
    write("locker.svg", 900, h, "\n".join(body), label)


# ───────────────────────────── EXHIBIT CARDS ─────────────────────────────
def exhibit_cards():
    stat_col = {"SOLVED": GREEN, "ACTIVE": CYAN, "DEPLOYED": MANILA, "CLASSIFIED": RED, "DRAFT": DIM}
    for i, (title, desc, tags, status) in enumerate(PROJECTS, 1):
        col = stat_col.get(status, DIM)
        lines = textwrap.wrap(desc, 34)[:3]
        b = [f'<rect x="0.5" y="12.5" width="289" height="193" rx="10" fill="{PANEL}" stroke="{LINE}"/>']
        # folder tab
        b.append(f'<path d="M14 12 V6 Q14 0 20 0 H108 Q114 0 117 6 L124 12 Z" fill="{MANILA}"/>')
        b.append(f'<text x="22" y="10" font-size="10" font-weight="700" fill="#1a1405" letter-spacing="1.5">EXHIBIT {i:02d}</text>')
        b.append(f'<text x="22" y="34" font-size="10" fill="{DIM}" letter-spacing="1.2">CASE // 0x{i:02X}</text>')

        # stamp
        stamp_w = 96 if len(status) >= 8 else 86
        b.append(
            f'<g transform="translate(232 34) rotate(-8)">'
            f'<rect x="{-stamp_w // 2}" y="-11" width="{stamp_w}" height="22" rx="3" fill="{BG}" fill-opacity="0.7" stroke="{col}" stroke-width="1.8"/>'
            f'<text x="0" y="4.5" font-size="10.5" font-weight="700" fill="{col}" text-anchor="middle" letter-spacing="1.6">{status}</text>'
            f'<animate attributeName="opacity" values="1;1;0.6;1" keyTimes="0;0.7;0.85;1" dur="3.2s" begin="{i * 0.3}s" repeatCount="indefinite"/></g>'
        )

        # title & description
        b.append(f'<text x="22" y="68" font-size="15.5" font-weight="700" fill="{TEXT}">{esc(title[:26])}</text>')
        for li, ln in enumerate(lines):
            b.append(f'<text x="22" y="{92 + li * 18}" font-size="12" fill="{DIM}">{esc(ln)}</text>')

        # tags
        b.append(f'<rect x="22" y="156" width="246" height="1" fill="{LINE}"/>')
        x = 22
        for t in tags[:4]:
            w = int(len(t) * 6.8 + 18)
            if x + w > 272:
                break
            b.append(
                f'<rect x="{x}" y="166" width="{w}" height="22" rx="4" fill="{PANEL_ALT}" stroke="{col}" stroke-opacity="0.6"/>'
                f'<text x="{x + w / 2:.0f}" y="181" font-size="11" fill="{TEXT}" text-anchor="middle">{esc(t)}</text>'
            )
            x += w + 8

        # scanline & target brackets
        b.append(
            f'<rect x="1" y="14" width="288" height="2" fill="{col}" opacity="0.16">'
            f'<animate attributeName="y" values="14;202;14" dur="4.5s" begin="{i * 0.5}s" repeatCount="indefinite"/></rect>'
        )
        b.append(
            f'<path d="M6 30 V16 H20 M270 16 H284 V30 M284 190 V204 H270 M20 204 H6 V190" fill="none" stroke="{col}" stroke-width="1.5">'
            f'<animate attributeName="opacity" values="0.35;0.95;0.35" dur="2.8s" begin="{i * 0.4}s" repeatCount="indefinite"/></path>'
        )
        write(f"exhibit-{i:02d}.svg", 290, 206, "\n".join(b),
              f"Exhibit {i:02d}, status {status}: {title}. {desc} Tags: {', '.join(tags)}.")


# ───────────────────────────── INTERVIEW TRANSCRIPT ─────────────────────────────
def notes():
    defs = ""
    h = 424
    b = [f'<rect width="900" height="{h}" rx="12" fill="{PANEL}" stroke="{LINE}"/>']
    b.append(f'<rect width="900" height="44" rx="12" fill="{PANEL_ALT}"/><rect y="30" width="900" height="14" fill="{PANEL_ALT}"/>')
    b.append(f'<text x="28" y="28" font-size="13" font-weight="700" fill="{MANILA}" letter-spacing="2">INTERVIEW TRANSCRIPT · TAPE 07 · SUBJECT: HEXPH4R40H</text>')
    b.append(f'<circle cx="836" cy="22" r="5" fill="{RED}"><animate attributeName="opacity" values="1;0.15;1" dur="1.2s" repeatCount="indefinite"/></circle>')
    b.append(f'<text x="848" y="27" font-size="12" font-weight="700" fill="{RED}" letter-spacing="2">REC</text>')
    b.append(f'<rect x="0" y="44" width="900" height="1" fill="{LINE}"/>')

    t = 0.15
    y = 84
    for ts, q, a in INTERVIEW:
        for who, msg, col in (("INVESTIGATOR", q, DIM), ("HEXPH4R40H  ", a, GREEN)):
            cid, d = reveal_once(36, y - 18, 836, 26, t, 0.45)
            defs += d
            tag = f"[{ts}]" if who == "INVESTIGATOR" else "          "
            b.append(
                f'<g clip-path="url(#{cid})">'
                f'<text xml:space="preserve" x="38" y="{y}" font-size="14" fill="{TEXT}">'
                f'<tspan fill="{DIM}" font-size="12">{tag}</tspan> '
                f'<tspan fill="{col}" font-weight="700">{who}:</tspan> {esc(msg)}</text></g>'
            )
            t += 0.25
            y += 28
        y += 18

    # oscilloscope / waveform container
    b.append(f'<rect x="28" y="316" width="844" height="86" rx="8" fill="{BG}" stroke="{LINE}"/>')
    b.append(f'<text x="44" y="336" font-size="11" font-weight="700" fill="{MANILA}" letter-spacing="2">AUDIO STREAM // 44.1kHz · ENCRYPTED CHANNEL</text>')
    b.append(f'<text x="856" y="336" font-size="11" fill="{GREEN}" text-anchor="end" letter-spacing="1.5">SIGNAL: LOCKED</text>')
    b.append(f'<line x1="44" y1="368" x2="856" y2="368" stroke="{LINE}" stroke-width="1" stroke-dasharray="4 4"/>')

    r = random.Random(3)
    for i in range(68):
        x = 44 + i * 12
        vals = [r.randint(6, 36) for _ in range(4)]
        vals.append(vals[0])
        hs = ";".join(str(v) for v in vals)
        ys = ";".join(f"{368 - v / 2:.1f}" for v in vals)
        dur = r.uniform(0.9, 1.7)
        b.append(
            f'<rect x="{x}" y="{368 - vals[0] / 2:.1f}" width="5" height="{vals[0]}" rx="2" fill="{GREEN}" opacity="0.6">'
            f'<animate attributeName="height" values="{hs}" dur="{dur:.2f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="y" values="{ys}" dur="{dur:.2f}s" repeatCount="indefinite"/></rect>'
        )

    label = "Interview transcript. " + " ".join(f"Investigator: {q} HexPh4r40h: {a}" for _, q, a in INTERVIEW)
    write("notes.svg", 900, h, "\n".join(b), label, defs)


# ───────────────────────────── BUTTONS ─────────────────────────────
def buttons():
    icon_portfolio = (
        '<circle cx="32" cy="32" r="10" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<ellipse cx="32" cy="32" rx="4.5" ry="10" fill="none" stroke="{col}" stroke-width="1.5"/>'
        '<path d="M22.5 32 H41.5 M24 27 H40 M24 37 H40" fill="none" stroke="{col}" stroke-width="1.2"/>'
    )
    icon_linkedin = (
        '<rect x="22" y="22" width="20" height="20" rx="4" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<circle cx="27.5" cy="27.5" r="1.4" fill="{col}"/>'
        '<path d="M27.5 31 V37.5 M31.5 37.5 V31 M31.5 33.5 C31.5 31 36.5 31 36.5 33.5 V37.5" '
        'fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/>'
    )
    icon_blog = (
        '<rect x="23" y="21" width="18" height="22" rx="3" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<path d="M27 28 H37 M27 32.5 H37 M27 37 H33" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/>'
    )
    icon_github = (
        '<circle cx="28" cy="26" r="2.5" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<circle cx="28" cy="39" r="2.5" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<circle cx="37" cy="31" r="2.5" fill="none" stroke="{col}" stroke-width="1.8"/>'
        '<path d="M28 28.5 V36.5 M28 34.5 C28 32 37 34 37 33.5" fill="none" stroke="{col}" stroke-width="1.8"/>'
    )
    items = [
        ("btn-portfolio.svg", "PORTFOLIO",  "hexpharoah.dev · full dossier", ORANGE, icon_portfolio),
        ("btn-blog.svg",      "CASE NOTES", "hexpharoah.info · write-ups",   MANILA, icon_blog),
        ("btn-linkedin.svg",  "LINKEDIN",   "open a secure channel",         CYAN,   icon_linkedin),
        ("btn-github.svg",    "GITHUB",     "browse the evidence",           GREEN,  icon_github),
    ]
    w, h = 436, 66
    for name, lab, sub, col, ic in items:
        cid = uid("bt")
        defs = (
            f'<clipPath id="{cid}"><rect width="{w}" height="{h}" rx="10"/></clipPath>'
            f'<linearGradient id="sh{cid}" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="0.5" stop-color="#fff" stop-opacity="0.14"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        )
        body = (
            f'<g clip-path="url(#{cid})"><rect width="{w}" height="{h}" rx="10" fill="{PANEL}"/>'
            f'<rect width="6" height="{h}" fill="{col}"/>'
            f'{ic.format(col=col)}'
            f'<text x="58" y="30" font-size="16" font-weight="700" fill="{TEXT}" letter-spacing="2">{lab}</text>'
            f'<text x="58" y="49" font-size="11.5" fill="{DIM}" letter-spacing="0.8">{esc(sub)}</text>'
            f'<text x="{w - 28}" y="41" font-size="22" fill="{col}" text-anchor="middle">→'
            f'<animate attributeName="x" values="{w - 32};{w - 24};{w - 32}" dur="1.4s" repeatCount="indefinite"/></text>'
            f'<rect x="-110" y="0" width="90" height="{h}" fill="url(#sh{cid})" transform="skewX(-20)">'
            f'<animate attributeName="x" values="-110;{w + 80}" dur="3.6s" repeatCount="indefinite"/></rect>'
            f'</g><rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="none" stroke="{col}" stroke-opacity="0.65"/>'
        )
        write(name, w, h, body, f"{lab.title()}: {sub}", defs)


# ───────────────────────────── EASTER EGG ─────────────────────────────
def egg():
    rng = random.Random(7)
    data = bytearray(rng.randrange(256) for _ in range(160))
    decoy1, real, decoy2 = b"FLAG{n0t_th1s_0n3}", b"FLAG{y0u_f0und_th3_3nv3l0p3}", b"FLAG{n1c3_try}"
    data[20:20 + len(decoy1)] = decoy1
    data[78:78 + len(real)] = real
    data[134:134 + len(decoy2)] = decoy2
    real_rows = set(range(78 // 16, (78 + len(real) - 1) // 16 + 1))

    h = 70 + 10 * 22 + 54
    defs = ""
    b = [f'<rect width="900" height="{h}" rx="12" fill="{BG}" stroke="{LINE}"/>']
    b.append(f'<text x="28" y="32" font-size="13" font-weight="700" fill="{RED}" letter-spacing="2">EXHIBIT #000 · RAW STREAM CAPTURE · 3 FLAGS DETECTED · 1 REAL</text>')
    b.append(f'<text x="872" y="32" font-size="11" fill="{DIM}" text-anchor="end" letter-spacing="1.5">OFFSET 0x00..0x9F</text>')
    b.append(f'<rect x="0" y="44" width="900" height="1" fill="{LINE}"/>')

    for i in range(10):
        y = 74 + i * 22
        chunk = data[i * 16:(i + 1) * 16]
        hx = " ".join(f"{c:02x}" for c in chunk)
        asc = "".join(chr(c) if 32 <= c < 127 else "." for c in chunk)
        if i in real_rows:
            b.append(f'<rect x="28" y="{y - 15}" width="844" height="20" rx="3" fill="{GREEN}" opacity="0.1"><animate attributeName="opacity" values="0.05;0.18;0.05" dur="1.8s" repeatCount="indefinite"/></rect>')
        cid, d = reveal_once(28, y - 16, 844, 22, 0.1 + i * 0.08, 0.3)
        defs += d
        col = GREEN if i in real_rows else DIM
        b.append(f'<g clip-path="url(#{cid})"><text xml:space="preserve" x="40" y="{y}" font-size="13" fill="{col}">{i * 16:08x}  {hx}  |{esc(asc)}|</text></g>')

    b.append(f'<rect x="28" y="{h - 42}" width="844" height="1" fill="{LINE}"/>')
    b.append(f'<text x="40" y="{h - 18}" font-size="12" fill="{MANILA}">// you opened it. no half measures. the real one is never where the stream says it is.</text>')
    write("evidence.svg", 900, h, "\n".join(b),
          "Exhibit 000, raw stream capture. Three flags detected, one real, two decoys. You opened it. No half measures.", defs)


# ───────────────────────────── END CREDITS ─────────────────────────────
def footer():
    h = 240
    step = 56
    block_h = len(CREDITS) * step + 72

    def credit_block(y_offset):
        items = []
        y = y_offset
        for role, name in CREDITS:
            items.append(f'<text x="450" y="{y}" font-size="11" fill="{DIM}" text-anchor="middle" letter-spacing="3">{esc(role)}</text>')
            items.append(f'<text x="450" y="{y + 22}" font-size="18" font-weight="700" fill="{TEXT}" text-anchor="middle" letter-spacing="1">{esc(name)}</text>')
            y += step
        items.append(f'<text x="450" y="{y + 18}" font-size="14" font-weight="700" fill="{GREEN}" text-anchor="middle" letter-spacing="2">BREAKING THE CODE TO PROTECT THE WORLD.</text>')
        return "".join(items)

    stream = credit_block(78) + credit_block(78 + block_h)

    defs = (
        f'<clipPath id="fc"><rect x="0" y="0" width="900" height="{h}" rx="12"/></clipPath>'
        f'<linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="fb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
    )
    body = (
        f'<g clip-path="url(#fc)"><rect width="900" height="{h}" fill="{BG}"/>'
        f'<g><animateTransform attributeName="transform" type="translate" from="0 0" to="0 -{block_h}" dur="18s" repeatCount="indefinite"/>{stream}</g>'
        f'<rect width="900" height="64" fill="url(#ft)"/><rect y="{h - 56}" width="900" height="56" fill="url(#fb)"/>'
        f'<text x="28" y="28" font-size="12" font-weight="700" fill="{MANILA}" letter-spacing="3">END CREDITS</text>'
        f'<text x="872" y="28" font-size="12" font-weight="700" fill="{RED}" text-anchor="end" letter-spacing="3">CASE STATUS: OPEN</text>'
        f'</g><rect x="0.5" y="0.5" width="899" height="{h - 1}" rx="12" fill="none" stroke="{LINE}"/>'
    )
    write("footer.svg", 900, h, body, "End credits. Directed by HexPh4r40h. Case status open. Breaking the code to protect the world.", defs)


# ───────────────────────────── RUN ─────────────────────────────
if __name__ == "__main__":
    hero()
    for slug, num, title, sub in [
        ("subject",      "I",   "THE SUBJECT",  "// identity confirmed"),
        ("locker",       "II",  "THE LOCKER",   "// clearance levels"),
        ("exhibits",     "III", "THE EXHIBITS", "// real ops & platforms"),
        ("notes",        "IV",  "FIELD NOTES",  "// transcript recovered"),
        ("surveillance", "V",   "SURVEILLANCE", "// live monitoring"),
    ]:
        chapter(slug, num, title, sub, light=False)
        chapter(slug, num, title, sub, light=True)
    subject()
    locker()
    exhibit_cards()
    notes()
    buttons()
    egg()
    footer()
    print("done →", OUT)
