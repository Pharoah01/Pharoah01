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

# Clearance levels (tier list). Self-assessed — edit freely.
SKILLS = [
    (5, "OPERATIONAL", ["Python", "C", "Reverse Engineering", "Binary Exploitation"]),
    (4, "FLUENT",      ["Ghidra", "IDA Pro", "Radare2", "Cryptography"]),
    (3, "WORKING",     ["Bash", "Wireshark", "Burp Suite", "Network Forensics"]),
    (2, "DEVELOPING",  ["Java", "Metasploit", "Arduino", "Raspberry Pi"]),
]

# Exhibits (projects). PLACEHOLDERS — replace with your real repos.
# (title, description, [tags], status)   status: SOLVED | ACTIVE | CLASSIFIED | DRAFT
PROJECTS = [
    ("Exhibit Title #1", "Replace me: one or two lines on what you built, broke or solved.", ["Python", "Ghidra"], "SOLVED"),
    ("Exhibit Title #2", "Replace me: a custom CTF challenge, exploit write-up or lab.", ["C", "Pwn"], "ACTIVE"),
    ("Exhibit Title #3", "Replace me: a network forensics puzzle with decoy flags.", ["Wireshark", "Crypto"], "SOLVED"),
    ("Exhibit Title #4", "Replace me: an embedded or wireless security experiment.", ["Arduino", "RF"], "ACTIVE"),
    ("Exhibit Title #5", "Replace me: a tool, script or automation you wrote.", ["Python", "Bash"], "SOLVED"),
    ("Exhibit Title #6", "Replace me: something not ready to be public yet.", ["???"], "CLASSIFIED"),
]

# Interview transcript (Q, A) pairs
INTERVIEW = [
    ("What do you hide inside encrypted network streams?", "Real flags. And decoys. Just to see who finds them."),
    ("How long do your challenges usually hold people?",   "Days. I enjoy every second of it."),
    ("Why do you break code?",                             "To protect the world."),
]

# End credits (role, name)
CREDITS = [
    ("DIRECTED BY", "HexPh4r40h"),
    ("LEAD REVERSE ENGINEER", "HexPh4r40h"),
    ("DISASSEMBLY", "Ghidra · IDA Pro · Radare2"),
    ("TRAFFIC ANALYSIS", "Wireshark"),
    ("CHALLENGE DESIGN", "Real flags. Decoy flags."),
    ("SPECIAL THANKS", "Every team stumped for days"),
    ("NO FLAGS WERE HARMED", "(some were hidden)"),
    ("CASE STATUS", "OPEN"),
]

# ───────────────────────────── PALETTE ─────────────────────────────
BG = "#0b0f14"
PANEL = "#111923"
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


def reveal(x, y, w, h, delay, dur, cycle):
    """Looping left-to-right reveal clip. Returns (clip_id, defs_xml)."""
    cid = uid("rv")
    a = delay / cycle
    b = min((delay + dur) / cycle, 0.999)
    d = (
        f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="0" height="{h}">'
        f'<animate attributeName="width" values="0;0;{w};{w}" keyTimes="0;{a:.4f};{b:.4f};1" '
        f'dur="{cycle}s" repeatCount="indefinite"/></rect></clipPath>'
    )
    return cid, d


def fade_in(delay, dur, cycle):
    a = delay / cycle
    b = min((delay + dur) / cycle, 0.999)
    return (
        f'<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{a:.4f};{b:.4f};1" '
        f'dur="{cycle}s" repeatCount="indefinite"/>'
    )


# ───────────────────────────── CHAPTER HEADERS ─────────────────────────────
def chapter(slug, num, title, sub, light=False):
    txt = "#1b2430" if light else TEXT
    dim = "#57606a" if light else DIM
    line = "#c9d1d9" if light else LINE
    green = "#1a7f37" if light else GREEN
    cyc = 12
    cid, d = reveal(146, 4, 560, 44, 0.3, 1.1, cyc)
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
    for i in range(1, 16):
        rx = 5 + i * 5.6
        ry = 7 + i * 7.4
        dash = f"{r.randint(18, 70)} {r.randint(3, 9)} {r.randint(10, 40)} {r.randint(3, 8)}"
        out.append(
            f'<ellipse cx="90" cy="115" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{GREEN}" '
            f'stroke-opacity="{0.35 + 0.03 * (i % 5):.2f}" stroke-width="1.6" stroke-dasharray="{dash}" '
            f'transform="rotate({r.randint(-6, 6)} 90 115)"/>'
        )
    return "\n".join(out)


def subject():
    cyc = 16
    rows = [
        ("ALIAS", "HexPh4r40h", GREEN),
        ("ROLE", "Cybersecurity Researcher · Reverse Engineer", TEXT),
        ("SCHOOL", "Sathyabama Institute of Science & Technology", TEXT),
        ("PROGRAMME", "B.E. CSE · Cybersecurity", TEXT),
        ("FOCUS", "Binary exploitation · RE · Embedded · Wireless", TEXT),
        ("ARSENAL", "Ghidra · IDA Pro · Radare2 · Wireshark", TEXT),
    ]
    defs = '<clipPath id="fp"><ellipse cx="90" cy="115" rx="90" ry="115"/></clipPath>'
    body = [f'<rect width="900" height="450" rx="12" fill="{PANEL}" stroke="{LINE}"/>']
    # header strip
    body.append(f'<rect x="0" y="0" width="900" height="44" rx="12" fill="#0f1620"/><rect x="0" y="30" width="900" height="14" fill="#0f1620"/>')
    body.append(f'<text x="28" y="28" font-size="13" fill="{MANILA}" letter-spacing="2">CASE FILE 001 · SUBJECT PROFILE</text>')
    body.append(f'<text x="872" y="28" font-size="12" fill="{DIM}" text-anchor="end" letter-spacing="2">PAGE 1 / 1</text>')
    body.append(f'<rect x="0" y="44" width="900" height="1" fill="{LINE}"/>')
    # fingerprint
    body.append(f'<g transform="translate(60 76)"><ellipse cx="90" cy="115" rx="92" ry="117" fill="#0d141d" stroke="{GREEN}" stroke-opacity="0.4"/>'
                f'<g clip-path="url(#fp)">{fingerprint()}'
                f'<rect x="0" y="0" width="180" height="5" fill="{GREEN}" opacity="0.75"><animate attributeName="y" values="0;226;0" dur="2.6s" repeatCount="indefinite"/></rect>'
                f'</g></g>')
    body.append(f'<text x="150" y="330" font-size="11" fill="{GREEN}" text-anchor="middle" letter-spacing="2">PRINT MATCH: CONFIRMED'
                f'<animate attributeName="opacity" values="1;1;0.35;1" keyTimes="0;0.7;0.85;1" dur="2.4s" repeatCount="indefinite"/></text>')
    # rows
    for i, (k, v, col) in enumerate(rows):
        y = 100 + i * 36
        cid, d = reveal(326, y - 20, 560, 28, 0.5 + i * 0.8, 0.7, cyc)
        defs += d
        body.append(f'<g clip-path="url(#{cid})"><text x="330" y="{y}" font-size="13" fill="{DIM}" letter-spacing="1.5">{k}</text>'
                    f'<text x="450" y="{y}" font-size="15" fill="{col}">{esc(v)}</text></g>')
    # threat bar
    ty = 100 + 6 * 36
    body.append(f'<text x="330" y="{ty}" font-size="13" fill="{DIM}" letter-spacing="1.5">THREAT LEVEL</text>')
    body.append(f'<rect x="450" y="{ty - 13}" width="300" height="14" rx="3" fill="#0d141d" stroke="{LINE}"/>')
    a = 5.5 / cyc
    b = 7.5 / cyc
    body.append(f'<rect x="452" y="{ty - 11}" width="0" height="10" rx="2" fill="{RED}">'
                f'<animate attributeName="width" values="0;0;258;258" keyTimes="0;{a:.4f};{b:.4f};1" dur="{cyc}s" repeatCount="indefinite"/></rect>')
    body.append(f'<text x="766" y="{ty}" font-size="13" font-weight="700" fill="{RED}" letter-spacing="2">ELEVATED{fade_in(7.5, 0.4, cyc)}</text>')
    # statement
    body.append(f'<rect x="28" y="362" width="844" height="1" fill="{LINE}"/>')
    body.append(f'<text x="40" y="392" font-size="11" fill="{MANILA}" letter-spacing="2">// STATEMENT</text>')
    c1, d1 = reveal(36, 398, 820, 20, 8.2, 1.6, cyc)
    c2, d2 = reveal(36, 420, 820, 20, 9.8, 1.4, cyc)
    defs += d1 + d2
    body.append(f'<g clip-path="url(#{c1})"><text x="40" y="412" font-size="13" fill="{TEXT}">Undergraduate CSE student specialising in cybersecurity. Focus: offensive security research,</text></g>')
    body.append(f'<g clip-path="url(#{c2})"><text x="40" y="434" font-size="13" fill="{TEXT}">from binary exploitation and reverse engineering to embedded systems and wireless security.</text></g>')
    # scanline
    body.append(f'<rect x="0" y="45" width="900" height="2" fill="{GREEN}" opacity="0.1"><animate attributeName="y" values="45;448;45" dur="7s" repeatCount="indefinite"/></rect>')
    write("subject.svg", 900, 450, "\n".join(body),
          "Case file 001, subject profile. Alias HexPh4r40h. Cybersecurity researcher and reverse engineer. "
          "Sathyabama Institute of Science and Technology, B.E. CSE, cybersecurity specialisation. "
          "Focus: binary exploitation, reverse engineering, embedded systems, wireless security. Threat level elevated.", defs)


# ───────────────────────────── CLEARANCE LEVELS (SKILLS) ─────────────────────────────
def locker():
    cyc = 16
    colors = {5: GREEN, 4: CYAN, 3: MANILA, 2: ORANGE}
    h = 70 + len(SKILLS) * 92 + 20
    body = [f'<rect width="900" height="{h}" rx="12" fill="{BG}" stroke="{LINE}"/>']
    body.append(f'<text x="28" y="34" font-size="13" fill="{MANILA}" letter-spacing="2">EVIDENCE LOCKER · CLEARANCE LEVELS</text>')
    body.append(f'<text x="872" y="34" font-size="11" fill="{DIM}" text-anchor="end" letter-spacing="1">SELF-ASSESSED</text>')
    for ri, (lvl, name, items) in enumerate(SKILLS):
        y = 56 + ri * 92
        col = colors.get(lvl, GREEN)
        body.append(f'<rect x="20" y="{y}" width="860" height="76" rx="8" fill="{PANEL}" stroke="{LINE}"/>')
        body.append(f'<rect x="20" y="{y}" width="6" height="76" rx="3" fill="{col}"/>')
        body.append(f'<text x="46" y="{y + 34}" font-size="26" font-weight="700" fill="{col}" letter-spacing="2">LVL {lvl}</text>')
        body.append(f'<text x="46" y="{y + 54}" font-size="11" fill="{DIM}" letter-spacing="2">{name}</text>')
        for p in range(5):
            on = p < lvl
            body.append(f'<rect x="{46 + p * 14}" y="{y + 62}" width="10" height="4" fill="{col if on else LINE}"/>')
        x = 196
        for ci, item in enumerate(items):
            w = len(item) * 9 + 34
            delay = 0.5 + ri * 1.1 + ci * 0.45
            a = delay / cyc
            b = (delay + 0.5) / cyc
            body.append(
                f'<g opacity="0">'
                f'<animate attributeName="opacity" values="0;0;1;1" keyTimes="0;{a:.4f};{b:.4f};1" dur="{cyc}s" repeatCount="indefinite"/>'
                f'<animateTransform attributeName="transform" type="translate" values="70 0;70 0;0 0;0 0" keyTimes="0;{a:.4f};{b:.4f};1" dur="{cyc}s" repeatCount="indefinite"/>'
                f'<rect x="{x}" y="{y + 21}" width="{w}" height="34" rx="6" fill="#0f1620" stroke="{col}" stroke-opacity="0.7"/>'
                f'<circle cx="{x + 14}" cy="{y + 38}" r="4" fill="{BG}" stroke="{col}"/>'
                f'<text x="{x + 28}" y="{y + 43}" font-size="14" fill="{TEXT}">{esc(item)}</text>'
                f'</g>'
            )
            x += w + 12
    body.append(f'<rect x="20" y="56" width="860" height="2" fill="{GREEN}" opacity="0.12"><animate attributeName="y" values="56;{h - 24};56" dur="6s" repeatCount="indefinite"/></rect>')
    label = "Skill clearance levels. " + " ".join(f"Level {l} {n}: {', '.join(i)}." for l, n, i in SKILLS)
    write("locker.svg", 900, h, "\n".join(body), label)


# ───────────────────────────── EXHIBIT CARDS ─────────────────────────────
def exhibit_cards():
    stat_col = {"SOLVED": GREEN, "ACTIVE": CYAN, "CLASSIFIED": RED, "DRAFT": DIM}
    for i, (title, desc, tags, status) in enumerate(PROJECTS, 1):
        col = stat_col.get(status, DIM)
        lines = textwrap.wrap(desc, 33)[:3]
        b = [f'<rect x="0.5" y="12.5" width="289" height="187" rx="10" fill="{PANEL}" stroke="{LINE}"/>']
        b.append(f'<path d="M14 12 V6 Q14 0 20 0 H104 Q110 0 113 6 L120 12 Z" fill="{MANILA}"/>')
        b.append(f'<text x="22" y="10" font-size="10" font-weight="700" fill="#1a1405" letter-spacing="1.5">EXHIBIT {i:02d}</text>')
        b.append(f'<g transform="translate(236 34) rotate(-8)"><rect x="-42" y="-11" width="84" height="22" rx="3" fill="none" stroke="{col}" stroke-width="2"/>'
                 f'<text x="0" y="5" font-size="11" font-weight="700" fill="{col}" text-anchor="middle" letter-spacing="2">{status}</text>'
                 f'<animate attributeName="opacity" values="1;1;0.55;1" keyTimes="0;0.7;0.85;1" dur="3s" begin="{i * 0.3}s" repeatCount="indefinite"/></g>')
        b.append(f'<text x="22" y="72" font-size="17" font-weight="700" fill="{TEXT}">{esc(title[:24])}</text>')
        for li, ln in enumerate(lines):
            b.append(f'<text x="22" y="{96 + li * 18}" font-size="12" fill="{DIM}">{esc(ln)}</text>')
        b.append(f'<rect x="22" y="150" width="246" height="1" fill="{LINE}"/>')
        x = 22
        for t in tags[:4]:
            w = int(len(t) * 6.8 + 18)
            b.append(f'<rect x="{x}" y="160" width="{w}" height="22" rx="4" fill="#0f1620" stroke="{col}" stroke-opacity="0.6"/>'
                     f'<text x="{x + w / 2:.0f}" y="175" font-size="11" fill="{TEXT}" text-anchor="middle">{esc(t)}</text>')
            x += w + 8
        b.append(f'<rect x="1" y="14" width="288" height="2" fill="{GREEN}" opacity="0.18">'
                 f'<animate attributeName="y" values="14;196;14" dur="4.5s" begin="{i * 0.5}s" repeatCount="indefinite"/></rect>')
        b.append(f'<path d="M6 30 V16 H20 M270 16 H284 V30 M284 184 V198 H270 M20 198 H6 V184" fill="none" stroke="{GREEN}" stroke-width="1.5">'
                 f'<animate attributeName="opacity" values="0.3;1;0.3" dur="2.8s" begin="{i * 0.4}s" repeatCount="indefinite"/></path>')
        write(f"exhibit-{i:02d}.svg", 290, 200, "\n".join(b),
              f"Exhibit {i:02d}, status {status}: {title}. {desc} Tags: {', '.join(tags)}.")


# ───────────────────────────── INTERVIEW TRANSCRIPT ─────────────────────────────
def notes():
    cyc = 18
    defs = ""
    h = 400
    b = [f'<rect width="900" height="{h}" rx="12" fill="{PANEL}" stroke="{LINE}"/>']
    b.append(f'<rect width="900" height="44" rx="12" fill="#0f1620"/><rect y="30" width="900" height="14" fill="#0f1620"/>')
    b.append(f'<text x="28" y="28" font-size="13" fill="{MANILA}" letter-spacing="2">INTERVIEW TRANSCRIPT · TAPE 07 · SUBJECT: HEXPH4R40H</text>')
    b.append(f'<circle cx="836" cy="22" r="5" fill="{RED}"><animate attributeName="opacity" values="1;0.1;1" dur="1.2s" repeatCount="indefinite"/></circle>')
    b.append(f'<text x="848" y="27" font-size="12" fill="{RED}" letter-spacing="2">REC</text>')
    b.append(f'<rect x="0" y="44" width="900" height="1" fill="{LINE}"/>')
    t = 0.6
    y = 92
    for q, a in INTERVIEW:
        for who, msg, col in (("INVESTIGATOR", q, DIM), ("HEXPH4R40H", a, GREEN)):
            wpx = int((len(who) + len(msg) + 3) * 9.3)
            cid, d = reveal(36, y - 18, min(wpx, 830), 26, t, 0.5 + len(msg) * 0.018, cyc)
            defs += d
            b.append(f'<g clip-path="url(#{cid})"><text x="40" y="{y}" font-size="15" fill="{TEXT}">'
                     f'<tspan fill="{col}" font-weight="700">{who}:</tspan> {esc(msg)}</text></g>')
            t += 0.9 + len(msg) * 0.02
            y += 30
        y += 18
    # waveform
    base = h - 40
    r = random.Random(3)
    b.append(f'<text x="40" y="{base - 36}" font-size="11" fill="{DIM}" letter-spacing="2">AUDIO</text>')
    for i in range(70):
        x = 40 + i * 12
        vals = [r.randint(4, 26) for _ in range(4)]
        vals.append(vals[0])
        hs = ";".join(str(v) for v in vals)
        ys = ";".join(str(base - v // 2 - 14 + 0) for v in vals)
        b.append(f'<rect x="{x}" y="{base - 14}" width="5" height="{vals[0]}" rx="2" fill="{GREEN}" opacity="0.55">'
                 f'<animate attributeName="height" values="{hs}" dur="{r.uniform(0.9, 1.7):.2f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{ys}" dur="{r.uniform(0.9, 1.7):.2f}s" repeatCount="indefinite"/></rect>')
    label = "Interview transcript. " + " ".join(f"Investigator: {q} HexPh4r40h: {a}" for q, a in INTERVIEW)
    write("notes.svg", 900, h, "\n".join(b), label, defs)


# ───────────────────────────── BUTTONS ─────────────────────────────
def buttons():
    items = [
        ("btn-linkedin.svg", "LINKEDIN", "open a secure channel", CYAN),
        ("btn-blog.svg", "CASE NOTES", "read the write-ups", MANILA),
        ("btn-github.svg", "GITHUB", "browse the evidence", GREEN),
    ]
    for name, lab, sub, col in items:
        cid = uid("bt")
        defs = (f'<clipPath id="{cid}"><rect width="280" height="60" rx="10"/></clipPath>'
                '<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset="0.5" stop-color="#fff" stop-opacity="0.16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        body = (f'<g clip-path="url(#{cid})"><rect width="280" height="60" rx="10" fill="{PANEL}"/>'
                f'<rect width="6" height="60" fill="{col}"/>'
                f'<text x="28" y="27" font-size="17" font-weight="700" fill="{TEXT}" letter-spacing="2">{lab}</text>'
                f'<text x="28" y="46" font-size="11" fill="{DIM}" letter-spacing="1">{sub}</text>'
                f'<text x="250" y="38" font-size="22" fill="{col}" text-anchor="middle">→<animate attributeName="x" values="246;254;246" dur="1.4s" repeatCount="indefinite"/></text>'
                f'<rect x="-90" y="0" width="70" height="60" fill="url(#sh)" transform="skewX(-20)"><animate attributeName="x" values="-90;340" dur="3.2s" repeatCount="indefinite"/></rect>'
                f'</g><rect x="0.5" y="0.5" width="279" height="59" rx="10" fill="none" stroke="{col}" stroke-opacity="0.6"/>')
        write(name, 280, 60, body, f"{lab.title()}: {sub}", defs)


# ───────────────────────────── EASTER EGG ─────────────────────────────
def egg():
    rng = random.Random(7)
    data = bytearray(rng.randrange(256) for _ in range(160))
    decoy1, real, decoy2 = b"FLAG{n0t_th1s_0n3}", b"FLAG{y0u_f0und_th3_3nv3l0p3}", b"FLAG{n1c3_try}"
    data[20:20 + len(decoy1)] = decoy1
    data[78:78 + len(real)] = real
    data[134:134 + len(decoy2)] = decoy2
    real_rows = set(range(78 // 16, (78 + len(real) - 1) // 16 + 1))
    cyc = 12
    h = 70 + 10 * 22 + 50
    defs = ""
    b = [f'<rect width="900" height="{h}" rx="12" fill="{BG}" stroke="{LINE}"/>']
    b.append(f'<text x="28" y="32" font-size="13" fill="{RED}" letter-spacing="2">EXHIBIT #000 · RAW STREAM CAPTURE · 3 FLAGS DETECTED · 1 REAL</text>')
    b.append(f'<rect x="0" y="44" width="900" height="1" fill="{LINE}"/>')
    for i in range(10):
        y = 74 + i * 22
        chunk = data[i * 16:(i + 1) * 16]
        hx = " ".join(f"{c:02x}" for c in chunk)
        asc = "".join(chr(c) if 32 <= c < 127 else "." for c in chunk)
        if i in real_rows:
            b.append(f'<rect x="28" y="{y - 15}" width="700" height="20" fill="{GREEN}" opacity="0.1"><animate attributeName="opacity" values="0.04;0.2;0.04" dur="1.6s" repeatCount="indefinite"/></rect>')
        cid, d = reveal(28, y - 16, 760, 22, 0.3 + i * 0.35, 0.4, cyc)
        defs += d
        col = GREEN if i in real_rows else DIM
        b.append(f'<g clip-path="url(#{cid})"><text xml:space="preserve" x="40" y="{y}" font-size="13" fill="{col}">{i * 16:08x}  {hx}  |{esc(asc)}|</text></g>')
    b.append(f'<text x="40" y="{h - 18}" font-size="12" fill="{DIM}">you opened it. no half measures. the real one is never where the stream says it is.</text>')
    write("evidence.svg", 900, h, "\n".join(b),
          "Exhibit 000, raw stream capture. Three flags detected, one real, two decoys. You opened it. Nicely done.", defs)


# ───────────────────────────── END CREDITS ─────────────────────────────
def footer():
    h = 320
    n = len(CREDITS)
    total = n * 64 + 150
    items = []
    y = 0
    for role, name in CREDITS:
        items.append(f'<text x="450" y="{y}" font-size="12" fill="{DIM}" text-anchor="middle" letter-spacing="3">{esc(role)}</text>')
        items.append(f'<text x="450" y="{y + 26}" font-size="19" fill="{TEXT}" text-anchor="middle" letter-spacing="1">{esc(name)}</text>')
        y += 64
    items.append(f'<text x="450" y="{y + 30}" font-size="15" fill="{GREEN}" text-anchor="middle" letter-spacing="2">BREAKING THE CODE TO PROTECT THE WORLD.</text>')
    defs = (f'<clipPath id="fc"><rect x="0" y="0" width="900" height="{h}" rx="12"/></clipPath>'
            f'<linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
            f'<linearGradient id="fb" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>')
    body = (f'<g clip-path="url(#fc)"><rect width="900" height="{h}" fill="{BG}"/>'
            f'<g><animateTransform attributeName="transform" type="translate" values="0 {h};0 {-total}" dur="20s" repeatCount="indefinite"/>{"".join(items)}</g>'
            f'<rect width="900" height="70" fill="url(#ft)"/><rect y="{h - 70}" width="900" height="70" fill="url(#fb)"/>'
            f'<text x="28" y="30" font-size="12" fill="{MANILA}" letter-spacing="3">END CREDITS</text>'
            f'<text x="872" y="30" font-size="12" fill="{RED}" text-anchor="end" letter-spacing="3">CASE STATUS: OPEN</text>'
            f'</g><rect x="0.5" y="0.5" width="899" height="{h - 1}" rx="12" fill="none" stroke="{LINE}"/>')
    write("footer.svg", 900, h, body, "End credits. Directed by HexPh4r40h. Case status open. Breaking the code to protect the world.", defs)


# ───────────────────────────── RUN ─────────────────────────────
if __name__ == "__main__":
    for slug, num, title, sub in [
        ("subject", "I", "THE SUBJECT", "// identity confirmed"),
        ("locker", "II", "THE LOCKER", "// clearance levels"),
        ("exhibits", "III", "THE EXHIBITS", "// evidence on file"),
        ("notes", "IV", "FIELD NOTES", "// transcript recovered"),
        ("surveillance", "V", "SURVEILLANCE", "// live monitoring"),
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
