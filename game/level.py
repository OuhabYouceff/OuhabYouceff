#!/usr/bin/env python3
"""Turn a year of GitHub contributions into a tiny survival platformer.

Every column of ground is one week: the more I committed that week, the
higher the ruins. Coins sit on my busiest weeks, zombies wait in the empty
ones. An explorer with a flashlight runs across, jumps over the zombies,
grabs the coins and makes it to the safe room.

The output is one animated SVG that uses CSS animations only (no script),
so GitHub can show it in the README.

  GITHUB_TOKEN=... python3 game/level.py --user OuhabYouceff --out dist/level.svg
  python3 game/level.py --data contrib.json --out level.svg   # offline preview
"""

import argparse
import json
import os
import random
import urllib.request

W, H = 900, 300
X0 = 20  # left edge of the first week
COL = 15  # width of one week
BLOCK = 15  # height of one stone block
GROUND = 276  # bottom of the terrain
MAX_BLOCKS = 8
LOOP = 30  # seconds for one run
RUN_START, RUN_END = 6.0, 76.0  # share of the loop (%) spent crossing the level
PX = 2  # size of one sprite pixel

HERO_TOP = [
    "..HHHH..",
    ".HHHHHH.",
    "HHHSSES.",
    "H.HSSSS.",
    "H..SSS..",
    ".BTTTTSG",
    ".BTTTTS.",
    ".BTTTT..",
    "..PPPP..",
]
HERO_LEGS = (
    ["..PP.PP.", ".PP...PP", ".KK...KK"],
    ["...PP...", "...PP...", "...KK..."],
)
HERO_COLORS = {"H": "#5a3520", "S": "#e8b48a", "E": "#111111", "T": "#2e8b7a",
               "B": "#7a5230", "P": "#39404f", "K": "#241a12", "G": "#e6e6e6"}

ZOMBIE = [
    "...ZZZ..",
    "..ZZZZZ.",
    "..RZZRZ.",
    "..ZZZZZ.",
    "...ZDZ..",
    "ZZZCCCC.",
    "...CCCC.",
    "ZZZCDCC.",
    "...CCCC.",
    "...DD.D.",
    "..DD..D.",
    "..KK..KK",
]
ZOMBIE_COLORS = {"Z": "#8fae7a", "D": "#4b5d43", "R": "#ff4a4a", "C": "#5b4d6e", "K": "#1d1a22"}

COIN = [".YYYY.", "YWYYYY", "YWYYYO", "YYYYYO", "YYYYOO", ".OOOO."]
COIN_COLORS = {"Y": "#ffd23f", "W": "#fff6c2", "O": "#c98a00"}

HEART = [".RR.RR.", "RRRRRRR", "RRRRRRR", ".RRRRR.", "..RRR..", "...R..."]
HEART_COLORS = {"R": "#ff4d6d"}

MOSS = ["#0e4429", "#006d32", "#26a641", "#39d353"]  # GitHub's own greens


def fetch(user, token):
    query = """query($login: String!) { user(login: $login) { contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount } } } } } }"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-level"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def parse(data):
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    return weeks, cal["totalContributions"]


def sprite(rows, colors, px=PX):
    out = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            c = row[x]
            if c == ".":
                x += 1
                continue
            run = 1
            while x + run < len(row) and row[x + run] == c:
                run += 1
            out.append(f'<rect x="{x * px}" y="{y * px}" width="{run * px}" height="{px}" fill="{colors[c]}"/>')
            x += run
    return "".join(out)


def pct(v):
    return f"{max(0.0, min(100.0, v)):.3f}%"


def window(name, start, end, prop="opacity", on="1", off="0", eps=0.01):
    """Keyframes that show something between start% and end% of the loop."""
    return (f"@keyframes {name}{{0%{{{prop}:{off}}}{pct(start)}{{{prop}:{off}}}"
            f"{pct(start + eps)}{{{prop}:{on}}}{pct(end)}{{{prop}:{on}}}"
            f"{pct(end + eps)}{{{prop}:{off}}}100%{{{prop}:{off}}}}}")


def build(weeks, total, year_label):
    rng = random.Random(42)
    n = len(weeks)
    active = sorted(w for w in weeks if w > 0) or [1]
    cap = active[int(0.9 * (len(active) - 1))] or 1
    heights = [1 + round(min(w, cap) / cap * (MAX_BLOCKS - 1)) if w > 0 else 1 for w in weeks]
    tops = [GROUND - h * BLOCK for h in heights]
    xs = [X0 + i * COL for i in range(n)]

    # Zombies wait in the quiet weeks, spaced out so the run stays readable.
    zombies = []
    for i in sorted(range(3, n - 3), key=lambda i: (weeks[i], i)):
        if heights[i] == 1 and all(abs(i - z) >= 6 for z in zombies):
            zombies.append(i)
        if len(zombies) == 4:
            break
    zombies.sort()

    # Coins on the busiest weeks.
    ranked = sorted((i for i in range(n) if weeks[i] > 0 and i not in zombies), key=lambda i: -weeks[i])
    coins = sorted(ranked[:16])

    def t_col(i):
        return RUN_START + i * (RUN_END - RUN_START) / max(1, n - 1)

    # Hero path: (time %, x, feet y). It jumps high over zombies.
    def feet(i):
        return tops[i] - (36 if i in zombies else 0)

    door_x = X0 + n * COL + 24
    platform_top = GROUND - BLOCK
    path = [(0.0, X0 - 22, platform_top), (RUN_START, xs[0], feet(0))]
    for i in range(1, n):
        a, b = feet(i - 1), feet(i)
        if a != b:
            path.append(((t_col(i - 1) + t_col(i)) / 2, (xs[i - 1] + xs[i]) / 2, min(a, b) - 12))
        path.append((t_col(i), xs[i], b))
    t_door = RUN_END + 3.5
    last = feet(n - 1)
    path.append(((RUN_END + t_door) / 2, (xs[-1] + door_x) / 2, min(last, platform_top) - 14))
    path.append((t_door, door_x + 3, platform_top))
    path.append((100.0, door_x + 3, platform_top))

    css = [
        "text{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:700}",
        ".lin{animation-timing-function:linear}",
        f"#hero{{animation:hero {LOOP}s linear infinite}}",
        "@keyframes hero{" + "".join(
            f"{pct(t)}{{transform:translate({x - 1:.1f}px,{y - 24:.1f}px)}}" for t, x, y in path) + "}",
        f"#heroFade{{animation:heroFade {LOOP}s linear infinite}}",
        window("heroFade", 1.0, t_door + 0.6),
        ".fa{animation:fa .36s steps(1) infinite}.fb{animation:fb .36s steps(1) infinite}",
        "@keyframes fa{0%{opacity:1}50%{opacity:0}100%{opacity:0}}",
        "@keyframes fb{0%{opacity:0}50%{opacity:1}100%{opacity:1}}",
        ".beam{animation:beam 2.3s steps(1) infinite}",
        "@keyframes beam{0%{opacity:.9}7%{opacity:.35}9%{opacity:.9}52%{opacity:.9}54%{opacity:.5}57%{opacity:.9}}",
        ".tw{animation:tw 3s ease-in-out infinite}",
        "@keyframes tw{0%,100%{opacity:.9}50%{opacity:.15}}",
        ".fog1{animation:fog 38s linear infinite}.fog2{animation:fog 61s linear infinite}",
        "@keyframes fog{from{transform:translateX(0)}to{transform:translateX(-900px)}}",
        ".sh{animation:sh 1.1s ease-in-out infinite}",
        "@keyframes sh{0%,100%{transform:translateX(0)}50%{transform:translateX(-2px)}}",
        ".spin{transform-box:fill-box;transform-origin:center;animation:spin .9s ease-in-out infinite}",
        "@keyframes spin{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.2)}}",
        ".flick{animation:flick 4s steps(1) infinite}",
        "@keyframes flick{0%{opacity:1}40%{opacity:.3}43%{opacity:1}75%{opacity:.6}78%{opacity:1}}",
        ".lamp{animation:lamp 1.2s ease-in-out infinite}",
        "@keyframes lamp{0%,100%{opacity:1}50%{opacity:.45}}",
        f".door{{transform-box:fill-box;transform-origin:left;animation:door {LOOP}s linear infinite}}",
        f"@keyframes door{{0%,{pct(t_door - 3)}{{transform:scaleX(1)}}{pct(t_door - 1.5)},{pct(t_door + 0.8)}"
        f"{{transform:scaleX(.12)}}{pct(t_door + 2)},100%{{transform:scaleX(1)}}}}",
        f"#ready{{animation:ready {LOOP}s linear infinite}}",
        window("ready", 0.0, RUN_START - 0.5),
        f"#saved{{animation:saved {LOOP}s linear infinite}}",
        window("saved", t_door + 2, 99.0),
        f"#clear{{animation:clear {LOOP}s linear infinite}}",
        window("clear", t_door + 4.5, 99.0),
    ]

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'shape-rendering="crispEdges" role="img" aria-labelledby="t">',
        f"<title id=\"t\">A year of my contributions as a survival platformer: {total} contributions</title>",
        "<defs>",
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a16"/>'
        '<stop offset=".7" stop-color="#1a1433"/><stop offset="1" stop-color="#2a1a3a"/></linearGradient>',
        '<radialGradient id="puff"><stop offset="0" stop-color="#cfd8ff" stop-opacity=".10"/>'
        '<stop offset="1" stop-color="#cfd8ff" stop-opacity="0"/></radialGradient>',
        '<linearGradient id="beam" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff3b0" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#fff3b0" stop-opacity="0"/></linearGradient>',
        '<radialGradient id="glow"><stop offset="0" stop-color="#f3e9c6" stop-opacity=".35"/>'
        '<stop offset="1" stop-color="#f3e9c6" stop-opacity="0"/></radialGradient>',
        '<radialGradient id="safe"><stop offset="0" stop-color="#39d353" stop-opacity=".5"/>'
        '<stop offset="1" stop-color="#39d353" stop-opacity="0"/></radialGradient>',
        "</defs>",
        "<style>" + "".join(css) + "</style>",
        f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
    ]

    # Stars.
    for k in range(48):
        x, y = rng.randrange(0, W), rng.randrange(28, 150)
        s = rng.choice((1, 1, 2))
        svg.append(f'<rect class="tw" style="animation-delay:-{rng.uniform(0, 3):.2f}s" x="{x}" y="{y}" '
                   f'width="{s}" height="{s}" fill="#dfe6ff"/>')

    # Moon.
    svg.append('<circle cx="770" cy="70" r="60" fill="url(#glow)"/>'
               '<circle cx="770" cy="70" r="22" fill="#f3e9c6" shape-rendering="auto"/>'
               '<rect x="760" y="60" width="6" height="6" fill="#d9cda6"/><rect x="776" y="74" width="8" height="6" fill="#d9cda6"/>'
               '<rect x="768" y="82" width="4" height="4" fill="#d9cda6"/>')

    # Overgrown ruins on the skyline.
    x = -10
    while x < W:
        bw = rng.randrange(34, 70)
        bh = rng.randrange(60, 135)
        top = GROUND - bh
        svg.append(f'<rect x="{x}" y="{top}" width="{bw}" height="{bh}" fill="#141a30"/>')
        for _ in range(rng.randrange(1, 4)):  # broken roof
            nx = x + rng.randrange(0, max(1, bw - 10))
            svg.append(f'<rect x="{nx}" y="{top}" width="{rng.randrange(6, 14)}" height="{rng.randrange(4, 12)}" fill="url(#sky)"/>')
        for wy in range(top + 12, GROUND - 20, 14):
            for wx in range(x + 6, x + bw - 8, 12):
                r = rng.random()
                if r < 0.06:
                    flick = ' class="flick"' if rng.random() < 0.4 else ""
                    svg.append(f'<rect{flick} x="{wx}" y="{wy}" width="4" height="6" fill="#f5c95c"/>')
                elif r < 0.5:
                    svg.append(f'<rect x="{wx}" y="{wy}" width="4" height="6" fill="#0d1124"/>')
        for _ in range(rng.randrange(1, 4)):  # vines
            vx = x + rng.randrange(0, bw - 2)
            svg.append(f'<rect x="{vx}" y="{top}" width="2" height="{rng.randrange(10, 50)}" fill="#1f4d2c"/>')
        x += bw + rng.randrange(4, 20)

    # Fog: soft puffs drifting left, drawn twice so the loop is seamless.
    for cls, y0, count in (("fog1", 190, 7), ("fog2", 235, 6)):
        puffs = []
        for _ in range(count):
            px, py = rng.randrange(0, 900), y0 + rng.randrange(-18, 18)
            rx, ry = rng.randrange(70, 150), rng.randrange(12, 24)
            for dx in (0, 900):
                puffs.append(f'<ellipse cx="{px + dx}" cy="{py}" rx="{rx}" ry="{ry}" fill="url(#puff)"/>')
        svg.append(f'<g class="{cls}" shape-rendering="auto">{"".join(puffs)}</g>')

    # Ground under everything.
    svg.append(f'<rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#0f0c17"/>')

    def stone(x, y, w, k, moss=None):
        fill = "#2d3249" if k % 2 == 0 else "#33395a"
        out = [f'<rect x="{x}" y="{y}" width="{w}" height="{BLOCK}" fill="{fill}"/>',
               f'<rect x="{x}" y="{y + BLOCK - 1}" width="{w}" height="1" fill="#1b1f33"/>',
               f'<rect x="{x + w - 1}" y="{y}" width="1" height="{BLOCK}" fill="#1b1f33"/>']
        if rng.random() < 0.35:
            out.append(f'<rect x="{x + rng.randrange(2, w - 4)}" y="{y + rng.randrange(3, BLOCK - 4)}" width="2" height="2" fill="#20243a"/>')
        if moss:
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="4" fill="{moss}"/>')
            for _ in range(2):
                out.append(f'<rect x="{x + rng.randrange(0, w - 2)}" y="{y + 4}" width="2" height="{rng.randrange(2, 7)}" fill="{moss}"/>')
        return "".join(out)

    # Starting ledge and the safe-room platform.
    svg.append(stone(0, GROUND - BLOCK, X0, 0, "#0e4429"))
    svg.append(stone(X0 + n * COL, GROUND - BLOCK, W - X0 - n * COL, 1, "#0e4429"))

    # The weeks.
    q = sorted(weeks)
    for i, w in enumerate(weeks):
        level = 0
        if w > 0:
            level = 1 + sum(w > q[int(f * (n - 1))] for f in (0.5, 0.75, 0.9))
        for k in range(heights[i]):
            top_block = k == heights[i] - 1
            svg.append(stone(xs[i], GROUND - (k + 1) * BLOCK, COL, k + i,
                             MOSS[level - 1] if top_block and level else None))

    # Safe room door.
    dy = platform_top - 34
    svg.append(f'<circle cx="{door_x + 11}" cy="{dy - 8}" r="22" fill="url(#safe)" class="lamp"/>'
               f'<rect x="{door_x - 3}" y="{dy - 3}" width="28" height="37" fill="#3a2a1c"/>'
               f'<rect x="{door_x}" y="{dy}" width="22" height="34" fill="#050608"/>'
               f'<g class="door"><rect x="{door_x}" y="{dy}" width="22" height="34" fill="#6b4423"/>'
               f'<rect x="{door_x + 5}" y="{dy}" width="1" height="34" fill="#4e3018"/>'
               f'<rect x="{door_x + 11}" y="{dy}" width="1" height="34" fill="#4e3018"/>'
               f'<rect x="{door_x + 16}" y="{dy}" width="1" height="34" fill="#4e3018"/>'
               f'<rect x="{door_x + 17}" y="{dy + 17}" width="3" height="3" fill="#e8c35a"/></g>'
               f'<rect class="lamp" x="{door_x + 8}" y="{dy - 10}" width="6" height="5" fill="#39d353"/>'
               f'<text x="{door_x + 11}" y="{dy - 16}" font-size="8" fill="#7ee787" text-anchor="middle">SAFE</text>')

    # Coins and their "+N" pop-ups, collected when the hero passes.
    collect_times = []
    for c in coins:
        t = t_col(c) - 0.4
        collect_times.append(t)
        cx, cy = xs[c] + (COL - 12) / 2, tops[c] - 20
        css.append(window(f"c{c}", -1, t))
        css.append(f"#c{c}{{animation:c{c} {LOOP}s linear infinite}}")
        css.append(f"@keyframes p{c}{{0%,{pct(t)}{{opacity:0;transform:translateY(0)}}{pct(t + 0.2)}{{opacity:1}}"
                   f"{pct(t + 3)}{{opacity:0;transform:translateY(-16px)}}100%{{opacity:0}}}}")
        css.append(f"#p{c}{{animation:p{c} {LOOP}s linear infinite}}")
        svg.append(f'<g id="c{c}"><g transform="translate({cx:.1f},{cy})"><g class="spin">'
                   f'{sprite(COIN, COIN_COLORS)}</g></g></g>')
        svg.append(f'<text id="p{c}" x="{xs[c] + COL / 2:.1f}" y="{cy - 2}" font-size="9" fill="#ffd23f" '
                   f'text-anchor="middle">+{weeks[c]}</text>')

    # Zombies in the quiet weeks, with a "?!" when the hero jumps over them.
    for z in zombies:
        t = t_col(z)
        css.append(window(f"q{z}", t - 0.6, t + 4))
        css.append(f"#q{z}{{animation:q{z} {LOOP}s linear infinite}}")
        svg.append(f'<g transform="translate({xs[z] - 1},{tops[z] - 24})"><g class="sh" '
                   f'style="animation-delay:-{rng.uniform(0, 1):.2f}s">{sprite(ZOMBIE, ZOMBIE_COLORS)}</g></g>')
        svg.append(f'<text id="q{z}" x="{xs[z] + 7}" y="{tops[z] - 30}" font-size="10" fill="#ff4a4a" '
                   f'text-anchor="middle">?!</text>')

    # The hero, with a flickering flashlight.
    legs = [sprite(HERO_TOP + rows, HERO_COLORS) for rows in HERO_LEGS]
    svg.append('<g id="hero"><g id="heroFade">'
               '<polygon class="beam" points="16,11 90,-8 90,34" fill="url(#beam)"/>'
               f'<g class="fa">{legs[0]}</g><g class="fb">{legs[1]}</g></g></g>')

    # HUD: name, lives, level and a coin counter that goes up as coins are picked.
    svg.append(f'<rect x="0" y="0" width="{W}" height="24" fill="#000" opacity=".35"/>'
               '<text x="14" y="16" font-size="12" fill="#e6edf3">YOUCEF</text>')
    for k in range(3):
        svg.append(f'<g transform="translate({68 + k * 18},6)">{sprite(HEART, HEART_COLORS)}</g>')
    svg.append(f'<text x="{W / 2}" y="16" font-size="12" fill="#e6edf3" text-anchor="middle">'
               f'LEVEL {year_label} · {total} CONTRIBUTIONS</text>')
    svg.append(f'<g transform="translate({W - 92},6)">{sprite(COIN, COIN_COLORS)}</g>')
    bounds = [0.0] + collect_times + [100.0]
    for k in range(len(bounds) - 1):
        start, end = bounds[k], bounds[k + 1]
        css.append(window(f"n{k}", start - 0.01 if k else -1, end))
        css.append(f"#n{k}{{animation:n{k} {LOOP}s linear infinite}}")
        svg.append(f'<text id="n{k}" x="{W - 74}" y="16" font-size="12" fill="#ffd23f">x {k:02d}</text>')

    # Messages.
    mid = H / 2 - 10
    svg.append(f'<g id="ready"><text x="{W / 2}" y="{mid}" font-size="22" fill="#e6edf3" text-anchor="middle">PLAYER 1</text>'
               f'<text x="{W / 2}" y="{mid + 24}" font-size="13" fill="#ffd23f" text-anchor="middle">READY?</text></g>')
    svg.append(f'<text id="saved" x="{door_x + 11}" y="{dy - 30}" font-size="10" fill="#7ee787" '
               f'text-anchor="middle">GAME SAVED</text>')
    svg.append(f'<g id="clear"><rect x="0" y="{mid - 34}" width="{W}" height="66" fill="#000" opacity=".6"/>'
               f'<text x="{W / 2}" y="{mid}" font-size="26" fill="#ffd23f" text-anchor="middle">LEVEL CLEAR</text>'
               f'<text x="{W / 2}" y="{mid + 22}" font-size="12" fill="#e6edf3" text-anchor="middle">'
               f'{total} contributions survived · {len(coins)} coins · no zombies were harmed</text></g>')

    # The style block is filled in last so the coin and zombie keyframes are included.
    style_at = next(i for i, s in enumerate(svg) if s.startswith("<style>"))
    svg[style_at] = "<style>" + "".join(css) + "</style>"
    svg.append("</svg>")
    return "\n".join(svg)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER", "OuhabYouceff"))
    ap.add_argument("--data", help="contribution JSON from the GraphQL API (offline preview)")
    ap.add_argument("--year", default=None, help="label shown in the HUD")
    ap.add_argument("--out", default="dist/level.svg")
    args = ap.parse_args()

    if args.data:
        with open(args.data, encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = fetch(args.user, os.environ["GITHUB_TOKEN"])
    weeks, total = parse(data)
    year = args.year or __import__("datetime").date.today().year
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(build(weeks, total, year))
    print(f"{args.out}: {len(weeks)} weeks, {total} contributions")


if __name__ == "__main__":
    main()
