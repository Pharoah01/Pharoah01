#!/usr/bin/env python3
"""
HexPh4r40h — Native Cyber-RE GitHub Telemetry SVG generator (zero dependencies).

Generates:
  assets/re/ptrace-streak.svg  (900x166)
  assets/re/ptrace-stats.svg   (436x224)
  assets/re/ptrace-langs.svg   (436x224)

Env vars:
  GH_TOKEN  GitHub token (default Actions github.token works for public data;
            optional GH_STATS_TOKEN PAT with read:user/repo includes private data)
  GH_USER   GitHub username (default: Pharoah01)

Flags:
  --init    Write honest "awaiting first ptrace sync" SVGs (no fake stats)
  --out DIR Override output directory (default: assets/re)
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.error
import urllib.request
from collections import defaultdict
from xml.sax.saxutils import escape as _esc

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.join(BASE_DIR, "assets", "re")

# ───────────────────────────── CYBER-RE PALETTE ─────────────────────────────
BG    = "#06090e"
PANEL = "#0b1119"
BAR   = "#111b27"
LINE  = "#1e2d3f"
ADDR  = "#5c6f84"
SYM   = "#00ff9c"
OP    = "#38bdf8"
STR   = "#fbbf24"
JMP   = "#ff2e63"
CFG   = "#c084fc"
TEXT  = "#e6edf3"

LANG_PALETTE = [SYM, OP, STR, JMP, CFG, "#2dd4bf", "#f97316", "#a3e635"]


def esc(s):
    return _esc(str(s), {'"': "&quot;"})


def chamfer(w, h, cut=12):
    return f"M{cut} 0 H{w - cut} L{w} {cut} V{h - cut} L{w - cut} {h} H{cut} L0 {h - cut} V{cut} Z"


def shared_defs(prefix, w, h):
    return (
        f'<pattern id="{prefix}crt" width="4" height="4" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="#000" fill-opacity="0.24"/></pattern>'
        f'<clipPath id="{prefix}clip"><path d="{chamfer(w, h, 10)}"/></clipPath>'
        f'<filter id="{prefix}glG" x="-25%" y="-25%" width="150%" height="150%">'
        f'<feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<filter id="{prefix}glR" x="-25%" y="-25%" width="150%" height="150%">'
        f'<feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        f'<filter id="{prefix}glB" x="-25%" y="-25%" width="150%" height="150%">'
        f'<feGaussianBlur stdDeviation="1.8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def write_svg(out_dir, name, w, h, body, label, defs):
    os.makedirs(out_dir, exist_ok=True)
    s = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{esc(label)}">\n'
        f"<defs>{defs}</defs>\n"
        f"<style>text{{font-family:'Courier New',Courier,monospace}}</style>\n"
        f"{body}\n</svg>\n"
    )
    path = os.path.join(out_dir, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print("wrote", path)


def fmt_num(n):
    if n >= 10000:
        return f"{n / 1000:.1f}k"
    return f"{n:,}"


def fmt_date(iso_str):
    if not iso_str:
        return "—"
    try:
        d = dt.date.fromisoformat(iso_str)
        return d.strftime("%b %d, %Y")
    except ValueError:
        return iso_str


def fmt_range(start, end):
    if not start or not end:
        return "no active window"
    try:
        ds, de = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
        if ds == de:
            return ds.strftime("%b %d, %Y")
        return f"{ds.strftime('%b %d')} – {de.strftime('%b %d, %Y')}"
    except ValueError:
        return f"{start} – {end}"


# ───────────────────────────── GITHUB GRAPHQL ─────────────────────────────
PROFILE_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositoriesContributedTo(contributionTypes: [COMMIT, ISSUE, PULL_REQUEST, REPOSITORY]) { totalCount }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

REPOS_QUERY = """
query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      pageInfo { hasNextPage endCursor }
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
  }
}
"""


def gql(token, query, variables):
    payload = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "hexph4r40h-ptrace-stats/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub GraphQL HTTP {e.code}: {err}") from e
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL errors: {data['errors']}")
    return data["data"]


def compute_streaks(days):
    """Given sorted list of {date, contributionCount}, return streak metrics."""
    days = sorted(days, key=lambda d: d["date"])
    if not days:
        return 0, None, None, 0, None, None

    # Longest streak
    best_len, best_s, best_e = 0, None, None
    cur_len, cur_s = 0, None
    for d in days:
        if d["contributionCount"] > 0:
            if cur_len == 0:
                cur_s = d["date"]
            cur_len += 1
            if cur_len > best_len:
                best_len, best_s, best_e = cur_len, cur_s, d["date"]
        else:
            cur_len, cur_s = 0, None

    # Current streak (walk backward; allow today with 0 if yesterday > 0)
    idx = len(days) - 1
    if days[idx]["contributionCount"] == 0 and idx > 0 and days[idx - 1]["contributionCount"] > 0:
        idx -= 1
    curr_len, curr_e, curr_s = 0, None, None
    if idx >= 0 and days[idx]["contributionCount"] > 0:
        curr_e = days[idx]["date"]
        while idx >= 0 and days[idx]["contributionCount"] > 0:
            curr_s = days[idx]["date"]
            curr_len += 1
            idx -= 1

    return curr_len, curr_s, curr_e, best_len, best_s, best_e


def compute_rank(commits, prs, issues, stars, repos, followers):
    """Lightweight deterministic grade inspired by github-readme-stats."""
    score = (
        min(commits, 2000) / 2000 * 35
        + min(prs, 100) / 100 * 20
        + min(issues, 80) / 80 * 10
        + min(stars, 150) / 150 * 20
        + min(repos, 30) / 30 * 10
        + min(followers, 100) / 100 * 5
    )
    pct = max(0.08, min(0.99, score / 100))
    if score >= 80:
        grade = "S"
    elif score >= 65:
        grade = "A+"
    elif score >= 50:
        grade = "A"
    elif score >= 35:
        grade = "A-"
    elif score >= 20:
        grade = "B+"
    elif score >= 10:
        grade = "B"
    else:
        grade = "C+"
    return grade, pct


def fetch_metrics(token, login):
    prof = gql(token, PROFILE_QUERY, {"login": login})["user"]
    if not prof:
        raise RuntimeError(f"User '{login}' not found")

    cc = prof["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    curr_len, curr_s, curr_e, best_len, best_s, best_e = compute_streaks(days)

    stars = 0
    lang_bytes = defaultdict(int)
    cursor = None
    while True:
        res = gql(token, REPOS_QUERY, {"login": login, "cursor": cursor})["user"]["repositories"]
        for node in res["nodes"]:
            stars += node["stargazerCount"]
            for edge in node["languages"]["edges"]:
                lang_bytes[edge["node"]["name"]] += edge["size"]
        if not res["pageInfo"]["hasNextPage"]:
            break
        cursor = res["pageInfo"]["endCursor"]

    commits = cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
    prs = prof["pullRequests"]["totalCount"]
    issues = prof["issues"]["totalCount"]
    contribs = prof["repositoriesContributedTo"]["totalCount"]
    followers = prof["followers"]["totalCount"]
    grade, pct = compute_rank(commits, prs, issues, stars, contribs, followers)

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = [
        (name, size, size / total_bytes * 100)
        for name, size in sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:6]
    ]

    return {
        "login": login,
        "updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%MZ"),
        "total_contribs": cal["totalContributions"],
        "win_start": days[0]["date"] if days else None,
        "win_end": days[-1]["date"] if days else None,
        "curr_streak": curr_len,
        "curr_range": fmt_range(curr_s, curr_e),
        "best_streak": best_len,
        "best_range": fmt_range(best_s, best_e),
        "commits": commits,
        "stars": stars,
        "prs": prs,
        "issues": issues,
        "contribs": contribs,
        "followers": followers,
        "grade": grade,
        "rank_pct": pct,
        "langs": top_langs,
        "total_bytes": sum(lang_bytes.values()),
    }


# ───────────────────────────── SVG RENDERERS ─────────────────────────────
def render_streak(out_dir, m, pending=False):
    w, h = 900, 168
    defs = shared_defs("ps", w, h)
    status = "AWAITING FIRST SYNC" if pending else f"SYNC {m['updated']}"
    st_col = STR if pending else SYM

    b = [f'<g clip-path="url(#psclip)"><rect width="{w}" height="{h}" fill="{PANEL}"/><rect width="{w}" height="{h}" fill="url(#pscrt)"/>']
    b.append(f'<rect x="0" y="0" width="{w}" height="34" fill="{BAR}"/><rect x="0" y="34" width="{w}" height="1" fill="{LINE}"/>')
    b.append(f'<rect x="0" y="0" width="5" height="34" fill="{JMP}"/>')
    b.append(f'<text x="18" y="21.5" font-size="11.5" font-weight="700" fill="{STR}" letter-spacing="1.4">PTRACE // CONTRIB_STREAK</text>')
    b.append(f'<circle cx="{w - 202}" cy="17" r="3.5" fill="{st_col}"><animate attributeName="opacity" values="1;0.2;1" dur="1.4s" repeatCount="indefinite"/></circle>')
    b.append(f'<text x="{w - 18}" y="21" font-size="10" fill="{st_col}" text-anchor="end" letter-spacing="1">{esc(status)}</text>')

    # dividers
    b.append(f'<line x1="300" y1="48" x2="300" y2="152" stroke="{LINE}"/>')
    b.append(f'<line x1="600" y1="48" x2="600" y2="152" stroke="{LINE}"/>')

    # Column 1: Total Contributions
    tot_v = "—" if pending else fmt_num(m["total_contribs"])
    tot_r = "run ptrace-stats workflow" if pending else fmt_range(m["win_start"], m["win_end"])
    b.append(f'<text x="150" y="70" font-size="10.5" fill="{ADDR}" text-anchor="middle" letter-spacing="1.5">TOTAL_EVENTS (1Y)</text>')
    b.append(f'<text x="150" y="114" font-size="38" font-weight="700" fill="{TEXT}" text-anchor="middle">{esc(tot_v)}</text>')
    b.append(f'<text x="150" y="142" font-size="10" fill="{OP}" text-anchor="middle">{esc(tot_r)}</text>')

    # Column 2: Current Streak + neon ring
    cur_v = "—" if pending else str(m["curr_streak"])
    cur_r = "pending workflow" if pending else m["curr_range"]
    b.append(f'<circle cx="450" cy="96" r="44" fill="{BG}" stroke="{LINE}" stroke-width="5"/>')
    b.append(f'<circle cx="450" cy="96" r="44" fill="none" stroke="{JMP}" stroke-width="5" stroke-dasharray="210 70" stroke-linecap="round" filter="url(#psglR)" transform="rotate(-90 450 96)"/>')
    b.append(f'<text x="450" y="102" font-size="30" font-weight="700" fill="{SYM}" text-anchor="middle" filter="url(#psglG)">{esc(cur_v)}</text>')
    b.append(f'<text x="450" y="118" font-size="8.8" font-weight="700" fill="{SYM}" text-anchor="middle" letter-spacing="1.2">DAYS</text>')
    b.append(f'<text x="450" y="156" font-size="10" fill="{STR}" text-anchor="middle">CURRENT_STREAK · {esc(cur_r)}</text>')

    # Column 3: Longest Streak
    best_v = "—" if pending else str(m["best_streak"])
    best_r = "pending workflow" if pending else m["best_range"]
    b.append(f'<text x="750" y="70" font-size="10.5" fill="{ADDR}" text-anchor="middle" letter-spacing="1.5">LONGEST_STREAK</text>')
    b.append(f'<text x="750" y="114" font-size="38" font-weight="700" fill="{STR}" text-anchor="middle">{esc(best_v)}</text>')
    b.append(f'<text x="750" y="142" font-size="10" fill="{CFG}" text-anchor="middle">{esc(best_r)}</text>')

    # scanline
    b.append(f'<rect x="0" y="35" width="{w}" height="2" fill="{OP}" opacity="0.1"><animate attributeName="y" values="35;{h - 4};35" dur="6s" repeatCount="indefinite"/></rect>')
    b.append(f'</g><path d="{chamfer(w, h, 10)}" fill="none" stroke="{OP}" stroke-opacity="0.45" stroke-width="1.2"/>')
    label = f"Contribution streak for {m['login']}: total {tot_v}, current {cur_v} days, longest {best_v} days."
    write_svg(out_dir, "ptrace-streak.svg", w, h, "\n".join(b), label, defs)


def render_stats(out_dir, m, pending=False):
    w, h = 436, 226
    defs = shared_defs("pg", w, h)
    b = [f'<g clip-path="url(#pgclip)"><rect width="{w}" height="{h}" fill="{PANEL}"/><rect width="{w}" height="{h}" fill="url(#pgcrt)"/>']
    b.append(f'<rect x="0" y="0" width="{w}" height="34" fill="{BAR}"/><rect x="0" y="34" width="{w}" height="1" fill="{LINE}"/>')
    b.append(f'<rect x="0" y="0" width="5" height="34" fill="{OP}"/>')
    b.append(f'<text x="16" y="21.5" font-size="11.5" font-weight="700" fill="{OP}" letter-spacing="1.4">PTRACE // GIT_STATS</text>')
    b.append(f'<text x="{w - 14}" y="21" font-size="9.5" fill="{ADDR}" text-anchor="end">@{esc(m["login"])}</text>')

    rows = [
        ("STARS_EARNED", "—" if pending else fmt_num(m["stars"]),     STR),
        ("COMMITS (1Y)", "—" if pending else fmt_num(m["commits"]),   SYM),
        ("PULL_REQS",    "—" if pending else fmt_num(m["prs"]),       OP),
        ("ISSUES",       "—" if pending else fmt_num(m["issues"]),    CFG),
        ("REPOS_HIT",    "—" if pending else fmt_num(m["contribs"]),  TEXT),
        ("FOLLOWERS",    "—" if pending else fmt_num(m["followers"]), TEXT),
    ]
    for i, (k, v, col) in enumerate(rows):
        y = 62 + i * 25
        b.append(f'<circle cx="20" cy="{y - 4}" r="2.6" fill="{col}"/>')
        b.append(f'<text x="32" y="{y}" font-size="11" fill="{ADDR}" letter-spacing="0.8">{k}</text>')
        b.append(f'<text x="272" y="{y}" font-size="13" font-weight="700" fill="{col}" text-anchor="end">{esc(v)}</text>')
        if i < len(rows) - 1:
            b.append(f'<line x1="18" y1="{y + 7}" x2="272" y2="{y + 7}" stroke="{LINE}" stroke-opacity="0.5"/>')

    # Rank ring
    cx, cy, r = 356, 122, 46
    circ = 2 * math.pi * r
    pct = 0.25 if pending else m["rank_pct"]
    dash = circ * pct
    grade = "—" if pending else m["grade"]
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BG}" stroke="{LINE}" stroke-width="6"/>')
    b.append(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{JMP}" stroke-width="6" '
        f'stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round" filter="url(#pgglR)" '
        f'transform="rotate(-90 {cx} {cy})"/>'
    )
    b.append(f'<text x="{cx}" y="{cy + 9}" font-size="26" font-weight="700" fill="{SYM}" text-anchor="middle" filter="url(#pgglG)">{esc(grade)}</text>')
    b.append(f'<text x="{cx}" y="{cy + 26}" font-size="8.5" fill="{ADDR}" text-anchor="middle" letter-spacing="1.2">RANK</text>')
    b.append(f'<text x="{cx}" y="196" font-size="9" fill="{ADDR}" text-anchor="middle" letter-spacing="1">{"PENDING SYNC" if pending else "ELF SCORE"}</text>')

    b.append(f'<rect x="0" y="35" width="{w}" height="2" fill="{SYM}" opacity="0.1"><animate attributeName="y" values="35;{h - 4};35" dur="5.5s" repeatCount="indefinite"/></rect>')
    b.append(f'</g><path d="{chamfer(w, h, 10)}" fill="none" stroke="{OP}" stroke-opacity="0.5" stroke-width="1.2"/>')
    label = f"GitHub stats for {m['login']}: rank {grade}."
    write_svg(out_dir, "ptrace-stats.svg", w, h, "\n".join(b), label, defs)


def render_langs(out_dir, m, pending=False):
    w, h = 436, 226
    defs = shared_defs("pl", w, h)
    b = [f'<g clip-path="url(#plclip)"><rect width="{w}" height="{h}" fill="{PANEL}"/><rect width="{w}" height="{h}" fill="url(#plcrt)"/>']
    b.append(f'<rect x="0" y="0" width="{w}" height="34" fill="{BAR}"/><rect x="0" y="34" width="{w}" height="1" fill="{LINE}"/>')
    b.append(f'<rect x="0" y="0" width="5" height="34" fill="{SYM}"/>')
    b.append(f'<text x="16" y="21.5" font-size="11.5" font-weight="700" fill="{SYM}" letter-spacing="1.4">SYMTAB // LANG_DIST</text>')
    kb_txt = "WAIT" if pending else f"{m['total_bytes'] // 1024} KB"
    b.append(f'<text x="{w - 14}" y="21" font-size="9.5" fill="{ADDR}" text-anchor="end">{kb_txt}</text>')

    # Segmented cyber stacked bar
    bx, by, bw, bh = 18, 50, 400, 14
    b.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="2" fill="{BG}" stroke="{LINE}"/>')

    if pending or not m["langs"]:
        b.append(f'<rect x="{bx + 2}" y="{by + 2}" width="120" height="{bh - 4}" rx="1" fill="{LINE}"/>')
        b.append(f'<text x="218" y="122" font-size="12" font-weight="700" fill="{STR}" text-anchor="middle" letter-spacing="1.2">AWAITING FIRST PTRACE RUN</text>')
        b.append(f'<text x="218" y="144" font-size="10" fill="{ADDR}" text-anchor="middle">trigger .github/workflows/ptrace-stats.yml</text>')
        b.append(f'<text x="218" y="162" font-size="10" fill="{OP}" text-anchor="middle">to pull live repository language bytes</text>')
    else:
        sx = bx
        for i, (lname, _sz, pct) in enumerate(m["langs"]):
            col = LANG_PALETTE[i % len(LANG_PALETTE)]
            sw = max(4, bw * (pct / 100))
            if sx + sw > bx + bw:
                sw = bx + bw - sx
            if sw > 0:
                b.append(f'<rect x="{sx:.1f}" y="{by}" width="{sw:.1f}" height="{bh}" fill="{col}"/>')
                sx += sw

        # 2-column monospace language breakdown
        for i, (lname, _sz, pct) in enumerate(m["langs"][:6]):
            col = LANG_PALETTE[i % len(LANG_PALETTE)]
            cx = 18 if i % 2 == 0 else 224
            cy = 90 + (i // 2) * 40
            bar_w = 186
            fill_w = max(3, int(bar_w * (pct / 100)))
            b.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="3.2" fill="{col}"/>')
            b.append(f'<text x="{cx + 15}" y="{cy}" font-size="11.5" font-weight="700" fill="{TEXT}">{esc(lname[:14])}</text>')
            b.append(f'<text x="{cx + bar_w}" y="{cy}" font-size="11" font-weight="700" fill="{col}" text-anchor="end">{pct:.1f}%</text>')
            b.append(f'<rect x="{cx}" y="{cy + 7}" width="{bar_w}" height="6" rx="1" fill="{BG}" stroke="{LINE}"/>')
            b.append(f'<rect x="{cx}" y="{cy + 7}" width="{fill_w}" height="6" rx="1" fill="{col}"/>')

    b.append(f'<text x="18" y="210" font-size="9" fill="{ADDR}" letter-spacing="0.8">NON-FORK OWNED REPOS · AUTO-SYNC 6H</text>')
    b.append(f'<rect x="0" y="35" width="{w}" height="2" fill="{CFG}" opacity="0.1"><animate attributeName="y" values="35;{h - 4};35" dur="6.2s" repeatCount="indefinite"/></rect>')
    b.append(f'</g><path d="{chamfer(w, h, 10)}" fill="none" stroke="{SYM}" stroke-opacity="0.5" stroke-width="1.2"/>')
    label = f"Top languages for {m['login']}."
    write_svg(out_dir, "ptrace-langs.svg", w, h, "\n".join(b), label, defs)


def blank_metrics(login):
    return {
        "login": login,
        "updated": "pending",
        "total_contribs": 0,
        "win_start": None,
        "win_end": None,
        "curr_streak": 0,
        "curr_range": "pending",
        "best_streak": 0,
        "best_range": "pending",
        "commits": 0,
        "stars": 0,
        "prs": 0,
        "issues": 0,
        "contribs": 0,
        "followers": 0,
        "grade": "—",
        "rank_pct": 0.25,
        "langs": [],
        "total_bytes": 0,
    }


def main():
    args = sys.argv[1:]
    init_mode = "--init" in args
    out_dir = DEFAULT_OUT
    if "--out" in args:
        idx = args.index("--out")
        out_dir = args[idx + 1]

    login = os.environ.get("GH_USER", "Pharoah01")
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")

    if init_mode:
        m = blank_metrics(login)
        render_streak(out_dir, m, pending=True)
        render_stats(out_dir, m, pending=True)
        render_langs(out_dir, m, pending=True)
        return

    if not token:
        print("Error: GH_TOKEN or GITHUB_TOKEN env var is required (or pass --init).", file=sys.stderr)
        sys.exit(1)

    m = fetch_metrics(token, login)
    render_streak(out_dir, m, pending=False)
    render_stats(out_dir, m, pending=False)
    render_langs(out_dir, m, pending=False)


if __name__ == "__main__":
    main()
