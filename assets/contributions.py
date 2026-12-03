#!/usr/bin/env python3
"""Draws the last year of contributions as an isometric skyline.

Usage: GITHUB_TOKEN=... python3 assets/contributions.py [out.svg]
Runs daily in .github/workflows/contributions.yml, which publishes the result to the `output` branch.
"""
import json
import os
import sys
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

from generate import BG, DIM, LINE, MUTED, RED, TEXT, svg

LOGIN = "me-alen"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""
SHADES = ["#161616", "#4A1518", "#7A1E23", "#B3333A", RED]  # none -> most


def fetch(token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-contributions"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        sys.exit(f"GitHub API error: {body['errors']}")
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def streaks(days):
    """(current, longest) streak in days. Today with no contributions yet doesn't break the current one."""
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    tail = days[:-1] if days and not days[-1]["contributionCount"] else days
    current = 0
    for d in reversed(tail):
        if not d["contributionCount"]:
            break
        current += 1
    return current, longest


def shade(count, cap):
    if not count:
        return 0
    return min(4, 1 + int(3 * count / cap)) if count < cap else 4


def darken(hex_, f):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return f"#{int(r * f):02X}{int(g * f):02X}{int(b * f):02X}"


def draw(cal):
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    counts = sorted(d["contributionCount"] for d in days if d["contributionCount"])
    cap = max(1, counts[int(len(counts) * .95)] if counts else 1)  # one huge day shouldn't flatten the rest
    current, longest = streaks(days)
    best = max(days, key=lambda d: d["contributionCount"])
    total = cal["totalContributions"]

    W, H, CX, CY, MAXH = 1200, 600, 17, 7, 92
    ox, oy = (W - (len(weeks) + 7) * CX) / 2 + 7 * CX, 118

    def pt(w, d, lift=0.0):
        return ox + (w - d) * CX, oy + (w + d) * CY - lift

    def poly(points, fill, extra=""):
        return f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}"{extra}/>'

    cells = []
    for wi, week in enumerate(weeks):
        for day in week["contributionDays"]:
            cells.append((wi + day["weekday"], wi, day["weekday"], day))
    cells.sort(key=lambda c: c[0])  # painter's order: back to front

    shapes, inset = [], 0.13
    for _, wi, di, day in cells:
        n = day["contributionCount"]
        lvl = shade(n, cap)
        w0, d0, w1, d1 = wi + inset, di + inset, wi + 1 - inset, di + 1 - inset
        h = 0 if not n else max(4, MAXH * min(1, n / cap))
        top = [pt(w0, d0, h), pt(w1, d0, h), pt(w1, d1, h), pt(w0, d1, h)]
        tip = ' class="today"' if day is days[-1] else ""
        if not h:
            shapes.append(poly(top, SHADES[0], tip))
            continue
        c = SHADES[lvl]
        left = [pt(w0, d1, h), pt(w1, d1, h), pt(w1, d1), pt(w0, d1)]
        right = [pt(w1, d1, h), pt(w1, d0, h), pt(w1, d0), pt(w1, d1)]
        delay = wi * 0.022 + di * 0.012
        shapes.append(f'<g class="bar" style="animation-delay:{delay:.2f}s"><title>{escape(day["date"])}: {n}</title>'
                      + poly(left, darken(c, .62)) + poly(right, darken(c, .42)) + poly(top, c, tip) + "</g>")

    months, seen = [], set()
    for wi, week in enumerate(weeks):
        first = week["contributionDays"][0]["date"]
        m = first[:7]
        if m not in seen and wi:  # skip the partial first week
            seen.add(m)
            x, y = pt(wi, 7)
            months.append(f'<text class="m" x="{x - 4:.1f}" y="{y + 22:.1f}" font-size="12" fill="{DIM}" '
                          f'text-anchor="end">{date.fromisoformat(first).strftime("%b").upper()}</text>')

    def stat(x, value, label):
        return (f'<text x="{x}" y="226" font-size="30" font-weight="650" fill="{TEXT}" text-anchor="end">{value}</text>'
                f'<text class="m" x="{x}" y="250" font-size="11" fill="{DIM}" text-anchor="end" letter-spacing="1.5">{label}</text>')

    bd = date.fromisoformat(best["date"])
    best_day = f"{bd.strftime('%b').upper()} {bd.day}"
    info = (f'<text x="1150" y="112" font-size="74" font-weight="700" fill="{TEXT}" text-anchor="end">{total}</text>'
            f'<text class="m" x="1150" y="142" font-size="13" fill="{MUTED}" text-anchor="end" letter-spacing="2">CONTRIBUTIONS IN THE LAST YEAR</text>'
            f'<line x1="770" y1="168" x2="1150" y2="168" stroke="{LINE}"/>'
            + stat(1150, best["contributionCount"], f"BEST DAY / {best_day}")
            + stat(975, f'{longest}<tspan font-size="16" fill="{MUTED}"> d</tspan>', "LONGEST")
            + stat(870, f'{current}<tspan font-size="16" fill="{RED}"> d</tspan>', "STREAK NOW"))
    legend = (f'<text class="m" x="50" y="478" font-size="13" fill="{MUTED}" letter-spacing="2">ONE YEAR, ONE COLUMN A DAY</text>'
              f'<text class="m" x="50" y="530" font-size="12" fill="{DIM}">LESS</text>'
              + "".join(f'<rect x="{92 + i * 22}" y="519" width="14" height="14" rx="3" fill="{c}"/>' for i, c in enumerate(SHADES))
              + f'<text class="m" x="{92 + 5 * 22 + 4}" y="530" font-size="12" fill="{DIM}">MORE</text>')
    style = (".bar{transform-box:fill-box;transform-origin:50% 100%;animation:rise .7s cubic-bezier(.2,.8,.3,1.2) both}"
             "@keyframes rise{from{transform:scaleY(0)}}"
             f".today{{stroke:{TEXT};stroke-width:1.5;animation:pulse 1.6s ease-in-out infinite alternate}}"
             "@keyframes pulse{from{stroke-opacity:1}to{stroke-opacity:.15}}")
    body = (f'<rect width="{W}" height="{H}" rx="18" fill="{BG}"/>'
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="17.5" fill="none" stroke="{LINE}"/>'
            + "".join(months) + "".join(shapes) + info + legend)
    return svg(W, H, f"{total} contributions in the last year, drawn as an isometric skyline. "
                     f"Current streak {current} days, longest {longest} days.", style, body)


def _self_check():
    d = lambda n: {"contributionCount": n}
    assert streaks([d(1), d(1), d(0), d(2), d(3)]) == (2, 2)
    assert streaks([d(1), d(1), d(1), d(0)]) == (3, 3), "an empty today keeps yesterday's streak"
    assert streaks([d(0), d(0)]) == (0, 0)
    assert shade(0, 10) == 0 and shade(1, 10) == 1 and shade(10, 10) == 4 and shade(99, 10) == 4


if __name__ == "__main__":
    _self_check()
    token = os.environ.get("GITHUB_TOKEN") or sys.exit("set GITHUB_TOKEN")
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "contributions.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(draw(fetch(token)))
    print("wrote", out)
