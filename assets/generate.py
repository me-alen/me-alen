#!/usr/bin/env python3
"""Builds every SVG in assets/ for the profile README. Run: python3 assets/generate.py

SVGs shown through <img> can't load web fonts or scripts, so everything here uses
system fonts and CSS keyframes, and each file stops moving under prefers-reduced-motion.
"""
import math
import random
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
BG, PANEL, LINE, TEXT, MUTED, DIM, RED, DEEP = (
    "#0A0A0A", "#101010", "#232323", "#EDEDED", "#8A8A8A", "#5A5A5A", "#E5484D", "#8F1D22")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
CALM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.motion{display:none}}"


def svg(w, h, title, style, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(title)}"><title>{escape(title)}</title>'
            f'<style>text{{font-family:{SANS}}}.m{{font-family:{MONO}}}{style}{CALM}</style>{body}</svg>')


# ---------------------------------------------------------------- hero: a name poured from sand
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
}
assert all(len(g) == 7 and all(len(r) == 5 for r in g) for g in FONT.values()), "glyphs must be 5x7"


def hero():
    rnd = random.Random(7)
    W, H, CELL, TOP = 1200, 400, 14, 112
    name = "ALEN FRANCIS"
    cols = sum(4 if ch == " " else 6 for ch in name) - 1
    left = (W - cols * CELL) / 2
    grains, x = [], 0
    for ch in name:
        if ch == " ":
            x += 4
            continue
        for r, row in enumerate(FONT[ch]):
            for c, on in enumerate(row):
                if on == "#":
                    col = x + c
                    # sand piles bottom-up and left to right
                    delay = 0.2 + col * 0.017 + (6 - r) * 0.07 + rnd.random() * 0.09
                    fill = RED if rnd.random() < 0.08 else rnd.choice([TEXT, TEXT, "#DADADA", "#C9C9C9"])
                    s = rnd.choice([11, 12, 12])
                    gx, gy = left + col * CELL + (12 - s) / 2, TOP + r * CELL + (12 - s) / 2
                    grains.append(f'<rect class="g" x="{gx:.1f}" y="{gy:.1f}" width="{s}" height="{s}" rx="2" '
                                  f'fill="{fill}" style="animation-delay:{delay:.2f}s"/>')
        x += 6
    right = left + cols * CELL
    pile = []  # where the endless trickle lands, right of the name
    for row, n in enumerate([5, 3, 1]):
        for i in range(n):
            px = right + 34 + (i - n / 2) * 9 + 1
            pile.append(f'<rect x="{px:.1f}" y="{TOP + 91 - row * 8}" width="7" height="7" rx="1.5" '
                        f'fill="{RED if (row + i) % 4 == 0 else MUTED}"/>')
    trickle = "".join(
        f'<rect class="t" x="{right + 31.5}" y="0" width="6" height="6" rx="1.5" fill="{TEXT}" '
        f'style="animation-delay:{3 + i * 0.45:.2f}s"/>' for i in range(4))
    style = (
        ".g{animation:fall .9s both}"
        "@keyframes fall{0%{transform:translateY(-330px);animation-timing-function:cubic-bezier(.5,0,1,1)}"
        "70%{transform:translateY(0);animation-timing-function:cubic-bezier(0,0,.5,1)}"
        "84%{transform:translateY(-7px);animation-timing-function:cubic-bezier(.5,0,1,1)}"
        "100%{transform:translateY(0)}}"
        ".t{opacity:0;animation:drip 1.8s linear infinite}"
        f"@keyframes drip{{0%{{opacity:1;transform:translateY(-10px)}}55%{{opacity:1;transform:translateY({TOP + 68}px)}}"
        f"56%,100%{{opacity:0;transform:translateY({TOP + 68}px)}}}}"
        ".fade{animation:in 1s 2.6s both}@keyframes in{from{opacity:0;transform:translateY(8px)}}")
    body = (
        f'<defs><pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1" fill="#1B1B1B"/></pattern></defs>'
        f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/><rect width="{W}" height="{H}" rx="18" fill="url(#dots)"/>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{LINE}"/>'
        f'<text class="m" x="40" y="50" font-size="14" fill="{DIM}" letter-spacing="2">GITHUB.COM/ME-ALEN</text>'
        f'<text class="m" x="{W - 40}" y="50" font-size="14" fill="{DIM}" letter-spacing="2" text-anchor="end">BUILDING SINCE 2019</text>'
        + "".join(grains) + "".join(pile) + f'<g class="motion">{trickle}</g>'
        + f'<line x1="{left}" y1="{TOP + 118}" x2="{right + 70}" y2="{TOP + 118}" stroke="{LINE}"/>'
        f'<g class="fade"><rect x="{left}" y="{TOP + 160}" width="10" height="10" rx="2" fill="{RED}"/>'
        f'<text class="m" x="{left + 24}" y="{TOP + 170}" font-size="18" fill="{TEXT}" letter-spacing="5">FULL-STACK DEVELOPER</text>'
        f'<text x="{left}" y="{TOP + 214}" font-size="21" fill="{MUTED}">Scalable web apps, playful interfaces, and the occasional sandbox you can pour an ocean into.</text></g>')
    return svg(W, H, "Alen Francis, full-stack developer", style, body)


# ---------------------------------------------------------------- project cards
def wrap(text, width):
    lines, cur = [], ""
    for word in text.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur]


MX, MY, MW, MH = 384, 28, 188, 244  # motif box inside each 600x300 card
BOX = f'<rect x="{MX}" y="{MY}" width="{MW}" height="{MH}" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
CLIP = f'<clipPath id="box"><rect x="{MX}" y="{MY}" width="{MW}" height="{MH}" rx="12"/></clipPath>'
BLINK = ".caret{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"


def motif_ocean():
    def wave(y, amp):  # two wavelengths wide, so sliding one width loops seamlessly
        pts = " ".join(f"{'M' if i == 0 else 'L'}{MX - MW + i * 4},{y + amp * math.sin(i * 4 / MW * 2 * math.pi):.1f}"
                       for i in range(MW // 2 + 1))
        return f"{pts} L{MX + MW},{MY + MH} L{MX - MW},{MY + MH} Z"
    rnd = random.Random(3)
    sand = "".join(
        f'<rect x="{MX + 6 + c * 9}" y="{MY + MH - 14 - h * 8}" width="7" height="7" rx="1.5" fill="{TEXT if rnd.random() > .15 else RED}"/>'
        for c in range(20) for h in range(int(2 + 2.2 * abs(math.sin(c / 3.2)))))
    drops = "".join(
        f'<rect class="drop" x="{MX + 40 + i * 52}" y="{MY}" width="6" height="6" rx="1.5" fill="{TEXT}" style="animation-delay:{i * .6}s"/>'
        for i in range(3))
    return (f'<g clip-path="url(#box)">{BOX}'
            f'<path class="wave" d="{wave(MY + 120, 9)}" fill="{DEEP}" opacity=".55"/>'
            f'<path class="wave slow" d="{wave(MY + 132, 7)}" fill="{DEEP}" opacity=".9"/>'
            f'{sand}<g class="motion">{drops}</g></g>',
            f".wave{{animation:sway 4s linear infinite}}.slow{{animation-duration:7s}}"
            f"@keyframes sway{{to{{transform:translateX({MW}px)}}}}"
            f".drop{{opacity:0;animation:drop 1.8s ease-in infinite}}"
            f"@keyframes drop{{0%{{opacity:1;transform:translateY(0)}}70%{{opacity:1;transform:translateY(118px)}}71%,100%{{opacity:0}}}}")


def motif_equalizer():
    bars = "".join(
        f'<rect class="bar" x="{MX + 22 + i * 21}" y="{MY + 40}" width="12" height="150" rx="3" '
        f'fill="{RED if i == 3 else TEXT}" style="animation-duration:{.7 + (i * 37 % 9) / 10:.1f}s;animation-delay:-{i * .23:.2f}s"/>'
        for i in range(7))
    return (f'{BOX}{bars}<rect x="{MX + 22}" y="{MY + 214}" width="138" height="3" rx="1.5" fill="{LINE}"/>'
            f'<rect class="prog" x="{MX + 22}" y="{MY + 214}" width="138" height="3" rx="1.5" fill="{RED}"/>',
            ".bar{transform-box:fill-box;transform-origin:50% 100%;animation:eq 1s ease-in-out infinite alternate}"
            "@keyframes eq{from{transform:scaleY(.18)}to{transform:scaleY(1)}}"
            ".prog{transform-box:fill-box;transform-origin:0 50%;animation:prog 12s linear infinite}"
            "@keyframes prog{from{transform:scaleX(0)}to{transform:scaleX(1)}}")


def motif_quiz():
    rows = ""
    for i, label in enumerate("ABCD"):
        y = MY + 34 + i * 50
        rows += (f'<rect x="{MX + 16}" y="{y}" width="156" height="36" rx="8" fill="{BG}" stroke="{LINE}"/>'
                 f'<circle cx="{MX + 36}" cy="{y + 18}" r="7" fill="none" stroke="{DIM}" stroke-width="2"/>'
                 f'<text class="m" x="{MX + 54}" y="{y + 23}" font-size="14" fill="{MUTED}">{label}</text>'
                 f'<rect x="{MX + 74}" y="{y + 14}" width="{80 - i * 11}" height="8" rx="4" fill="{LINE}"/>')
    pick = (f'<g class="pick"><rect x="{MX + 16}" y="{MY + 84}" width="156" height="36" rx="8" fill="none" stroke="{RED}" stroke-width="2"/>'
            f'<circle cx="{MX + 36}" cy="{MY + 102}" r="4" fill="{RED}"/></g>')
    return (f'{BOX}{rows}{pick}',
            ".pick{animation:pick 3.2s steps(1) infinite}"
            "@keyframes pick{0%{transform:translateY(0)}25%{transform:translateY(100px)}50%{transform:translateY(-50px)}75%{transform:translateY(50px)}}")


def motif_code():
    grid = "".join(f'<line x1="{MX + x}" y1="{MY}" x2="{MX + x}" y2="{MY + MH}" stroke="#191919"/>' for x in range(24, MW, 24))
    grid += "".join(f'<line x1="{MX}" y1="{MY + y}" x2="{MX + MW}" y2="{MY + y}" stroke="#191919"/>' for y in range(24, MH, 24))
    return (f'<g clip-path="url(#box)">{BOX}{grid}</g>'
            f'<text class="m" x="{MX + MW / 2}" y="{MY + 140}" font-size="58" font-weight="700" fill="{TEXT}" text-anchor="middle">&lt;<tspan fill="{RED}">/</tspan>&gt;</text>'
            f'<rect class="caret" x="{MX + 152}" y="{MY + 96}" width="4" height="54" fill="{RED}"/>'
            f'<text class="m" x="{MX + MW / 2}" y="{MY + 206}" font-size="12" fill="{DIM}" text-anchor="middle" letter-spacing="2">PRERENDERED</text>',
            BLINK)


def motif_dvd():
    lw, lh = 64, 34
    return (f'{BOX}<g class="bx"><g class="by"><g class="hue">'
            f'<rect x="{MX + 10}" y="{MY + 10}" width="{lw}" height="{lh}" rx="17"/>'
            f'<text class="m" x="{MX + 10 + lw / 2}" y="{MY + 32}" font-size="14" font-weight="700" fill="{BG}" text-anchor="middle">DVD</text>'
            f'</g></g></g>',
            # the x and y periods differ, so it wanders like the real thing; colour flips on each side-wall hit
            f".bx{{animation:bx 3.1s linear infinite alternate}}@keyframes bx{{to{{transform:translateX({MW - lw - 20}px)}}}}"
            f".by{{animation:by 2.3s linear infinite alternate}}@keyframes by{{to{{transform:translateY({MH - lh - 20}px)}}}}"
            f".hue rect{{fill:{RED};animation:hue 6.2s steps(1) infinite}}@keyframes hue{{50%{{fill:{TEXT}}}}}")


def motif_theme():
    lines = [[(18, RED), (34, TEXT)], [(12, DIM), (46, MUTED)], [(24, RED), (20, TEXT), (30, DIM)],
             [(40, MUTED)], [(18, RED), (54, TEXT)], [(30, DIM), (22, RED)], [(46, TEXT)], [(14, RED), (36, MUTED)]]
    out = ""
    for i, segs in enumerate(lines):
        y = MY + 26 + i * 24
        out += f'<text class="m" x="{MX + 14}" y="{y + 8}" font-size="11" fill="{DIM}">{i + 1}</text>'
        x = MX + 36 + (12 if i in (1, 3, 5) else 0)
        for w, c in segs:
            out += f'<rect x="{x}" y="{y}" width="{w}" height="8" rx="4" fill="{c}"/>'
            x += w + 6
    return (f'{BOX}{out}<rect class="caret" x="{MX + 36 + 46 + 6}" y="{MY + 26 + 6 * 24 - 3}" width="2" height="14" fill="{RED}"/>'
            f'<rect x="{MX + 14}" y="{MY + MH - 30}" width="18" height="18" rx="4" fill="#000" stroke="{LINE}"/>'
            f'<rect x="{MX + 38}" y="{MY + MH - 30}" width="18" height="18" rx="4" fill="{RED}"/>'
            f'<rect x="{MX + 62}" y="{MY + MH - 30}" width="18" height="18" rx="4" fill="{TEXT}"/>',
            BLINK)


PROJECTS = [
    ("pour-an-ocean", "01", "BROWSER SANDBOX", "Pour an Ocean",
     "Pour sand, flood it with water, and watch a living seabed take hold under a day and night sky.",
     "React / TypeScript", "pour-an-ocean.vercel.app", motif_ocean),
    ("earworm", "02", "VS CODE EXTENSION", "Earworm",
     "Control Spotify without leaving the editor, through the desktop app or the Web API.",
     "TypeScript / VS Code API", "VS Code Marketplace", motif_equalizer),
    ("preproute", "03", "ADMIN CONSOLE", "PrepRoute",
     "Build MCQ tests end to end: marking schemes, questions, preview and publish.",
     "React 19 / TanStack Query / Zod", "github.com/me-alen/PrepRoute", motif_quiz),
    ("codart", "04", "LANDING PAGE", "Codart",
     "Engineering the Future. A fully static, prerendered site for a software studio.",
     "Next.js 16 / Tailwind v4", "codart-ten.vercel.app", motif_code),
    ("dvd-bounce", "05", "TINY TOY", "DVD Bounce",
     "The screensaver everyone waited on, rebuilt. New colour on every wall it hits.",
     "React", "dvd-bounce-mu.vercel.app", motif_dvd),
    ("blackred", "06", "COLOUR THEME", "BlackRed",
     "Pure black with a tint of red. The theme this whole page is wearing.",
     "VS Code theme", "github.com/me-alen", motif_theme),
]


def card(num, tag, title, desc, stack, link, motif):
    art, style = motif()
    lines = wrap(desc, 31)
    assert len(lines) <= 3, f"{title}: description too long for the card"
    desc_lines = "".join(f'<text x="36" y="{150 + i * 27}" font-size="19" fill="#A3A3A3">{escape(l)}</text>'
                         for i, l in enumerate(lines))
    body = (f'<defs>{CLIP}</defs><rect width="600" height="300" rx="16" fill="{BG}"/>'
            f'<rect x=".5" y=".5" width="599" height="299" rx="15.5" fill="none" stroke="{LINE}"/>'
            f'<text class="m" x="36" y="56" font-size="14" fill="{RED}">{num}</text>'
            f'<text class="m" x="66" y="56" font-size="12" fill="{DIM}" letter-spacing="2.5">{tag}</text>'
            f'<text x="36" y="108" font-size="34" font-weight="650" fill="{TEXT}">{escape(title)}</text>'
            f'{desc_lines}'
            f'<text class="m" x="36" y="246" font-size="13" fill="{MUTED}">{escape(stack)}</text>'
            f'<text class="m" x="36" y="270" font-size="13" fill="{RED}">&#8594; {escape(link)}</text>{art}')
    return svg(600, 300, f"{title}: {desc}", style, body)


# ---------------------------------------------------------------- stack as a periodic table
STACK = [  # symbol, name, group (0 language, 1 framework, 2 platform)
    ("Ts", "TypeScript", 0), ("Js", "JavaScript", 0), ("Dt", "Dart", 0), ("Kt", "Kotlin", 0),
    ("Py", "Python", 0), ("Cs", "C#", 0), ("Sh", "Bash", 0),
    ("Re", "React", 1), ("Nx", "Next.js", 1), ("Tw", "Tailwind", 1), ("Fl", "Flutter", 1),
    ("No", "Node.js", 2), ("Sb", "Supabase", 2), ("Vc", "Vercel", 2),
]


def stack():
    W, TW, TH, GAP = 1200, 156, 140, 12
    colors = [RED, TEXT, MUTED]
    left = (W - (7 * TW + 6 * GAP)) / 2
    tiles = ""
    for i, (sym, name, grp) in enumerate(STACK):
        x, y = left + (i % 7) * (TW + GAP), 36 + (i // 7) * (TH + GAP)
        tiles += (f'<g class="tile" style="animation-delay:{i * .06:.2f}s">'
                  f'<rect x="{x}" y="{y}" width="{TW}" height="{TH}" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
                  f'<text class="m" x="{x + 14}" y="{y + 26}" font-size="13" fill="{DIM}">{i + 1:02d}</text>'
                  f'<text x="{x + 14}" y="{y + 90}" font-size="50" font-weight="650" fill="{colors[grp]}">{sym}</text>'
                  f'<text x="{x + 14}" y="{y + 122}" font-size="15" fill="{MUTED}">{escape(name)}</text></g>')
    ly = 36 + 2 * TH + GAP + 44
    legend = "".join(
        f'<rect x="{left + i * 190}" y="{ly - 11}" width="12" height="12" rx="2" fill="{c}"/>'
        f'<text class="m" x="{left + i * 190 + 22}" y="{ly}" font-size="13" fill="{MUTED}" letter-spacing="1.5">{t}</text>'
        for i, (c, t) in enumerate(zip(colors, ["LANGUAGES", "FRAMEWORKS", "PLATFORMS"])))
    H = ly + 32
    body = (f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>'
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{LINE}"/>{tiles}{legend}')
    return svg(W, H, "Stack: " + ", ".join(n for _, n, _ in STACK),
               ".tile{animation:in .6s both}@keyframes in{from{opacity:0;transform:translateY(10px)}}", body)


if __name__ == "__main__":
    (OUT / "hero.svg").write_text(hero())
    (OUT / "stack.svg").write_text(stack())
    for slug, *rest in PROJECTS:
        (OUT / f"card-{slug}.svg").write_text(card(*rest))
    print("wrote", len(PROJECTS) + 2, "svgs")
