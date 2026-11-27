#!/usr/bin/env python3
"""Render assets/activity.svg from the public contribution calendar.

Source of truth is the same calendar a signed-out visitor sees at
github.com/<user>, so every number on the card matches the profile itself
(private contributions included when the account setting is on).
No token needed. Run: python3 scripts/activity.py [username]
"""
import datetime as dt
import html
import re
import sys
import urllib.request
from pathlib import Path

USER = sys.argv[1] if len(sys.argv) > 1 else "semajzandrews"
WINDOW_DAYS = 183  # about 6 months; the card shows this window only
OUT = Path(__file__).resolve().parent.parent / "assets" / "activity.svg"

BG, PANEL, GOLD, INK, MUTED = "#0d1421", "#141d2e", "#b8924a", "#f7f5f0", "#8a93a6"
LEVELS = ["#1b2538", "#4a3d25", "#7a6232", "#a4823f", "#d9b56a"]


def fetch_days(user):
    req = urllib.request.Request(
        f"https://github.com/users/{user}/contributions",
        headers={"User-Agent": "Mozilla/5.0 (profile-activity-card)"},
    )
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    cells = dict(re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*?id="([^"]+)"', page))
    counts = {}
    for cid, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', page):
        m = re.match(r"(\d+|No) contribution", text.strip())
        counts[cid] = 0 if not m or m.group(1) == "No" else int(m.group(1))
    days = {d: counts.get(cid, 0) for d, cid in cells.items()}
    if not days:
        raise SystemExit("calendar not found; GitHub markup changed")
    days = dict(sorted(days.items()))
    cutoff = (dt.date.fromisoformat(max(days)) - dt.timedelta(days=WINDOW_DAYS - 1)).isoformat()
    return {d: v for d, v in days.items() if d >= cutoff}


def stats(days):
    dates = list(days)
    total = sum(days.values())
    active = sum(1 for v in days.values() if v)
    longest = run = 0
    for d in dates:
        run = run + 1 if days[d] else 0
        longest = max(longest, run)
    months = {}
    for d, v in days.items():
        months[d[:7]] = months.get(d[:7], 0) + v
    best_m = max(months, key=months.get)
    best_d = max(days, key=days.get)
    return {
        "total": total,
        "active": active,
        "span": len(dates),
        "longest": longest,
        "best_month": (best_m, months[best_m]),
        "best_day": (best_d, days[best_d]),
        "months": months,
        "first": dates[0],
        "last": dates[-1],
    }


def level(v, peak):
    if v == 0:
        return 0
    for i, cut in enumerate((0.05, 0.15, 0.4), start=1):
        if v <= peak * cut:
            return i
    return 4


def render(days, s):
    W, H = 900, 440
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        'font-family="-apple-system,Segoe UI,Helvetica,Arial,sans-serif">',
        f'<rect width="{W}" height="{H}" rx="14" fill="{BG}"/>',
        f'<text x="24" y="38" font-family="\'SF Mono\',Menlo,Consolas,monospace" font-size="12" '
        f'letter-spacing="3" fill="{GOLD}">CONTRIBUTION ACTIVITY</text>',
        f'<text x="{W-24}" y="38" text-anchor="end" font-family="\'SF Mono\',Menlo,Consolas,monospace" '
        f'font-size="11" letter-spacing="3" fill="{MUTED}">LAST 6 MONTHS</text>',
    ]
    bm = dt.date.fromisoformat(s["best_month"][0] + "-01").strftime("%b %Y")
    tiles = [
        (f'{s["total"]:,}', "contributions, last 6 months"),
        (f'{s["active"]}', f'active days of {s["span"]}'),
        (f'{s["longest"]} days', "longest streak"),
        (f'{s["best_month"][1]:,}', f"in the busiest month ({bm})"),
    ]
    tw, gap, x0 = 201, 12, 24
    for i, (big, small) in enumerate(tiles):
        x = x0 + i * (tw + gap)
        out.append(f'<rect x="{x}" y="54" width="{tw}" height="84" rx="10" fill="{PANEL}"/>')
        out.append(f'<rect x="{x}" y="70" width="3" height="52" rx="1.5" fill="{GOLD}"/>')
        out.append(f'<text x="{x+18}" y="95" font-family="Georgia,\'Times New Roman\',serif" font-size="30" fill="{INK}">{html.escape(big)}</text>')
        out.append(f'<text x="{x+18}" y="120" font-size="13" fill="{MUTED}">{html.escape(small)}</text>')

    # heatmap: columns are weeks starting Sunday, like GitHub's own
    first = dt.date.fromisoformat(s["first"])
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    peak = max(days.values()) or 1
    cell, step, hx, hy = 26, 30, 64, 182
    last_month = None
    for d, v in days.items():
        day = dt.date.fromisoformat(d)
        col = (day - start).days // 7
        row = (day.weekday() + 1) % 7
        x, y = hx + col * step, hy + row * step
        if row == 0 or d == s["first"]:
            if day.month != last_month and day.day <= 7:
                out.append(f'<text x="{x}" y="{hy-8}" font-size="11" fill="{MUTED}">{day.strftime("%b")}</text>')
                last_month = day.month
        out.append(
            f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{LEVELS[level(v, peak)]}">'
            f'<title>{v} on {day.strftime("%b %-d, %Y")}</title></rect>'
        )
    for row, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="24" y="{hy + row*step + 18}" font-size="11" fill="{MUTED}">{lab}</text>')

    upd = dt.date.fromisoformat(s["last"]).strftime("%b %-d, %Y")
    out.append(
        f'<text x="24" y="{H-16}" font-size="12" fill="{MUTED}">Public and private work combined, '
        f'from the GitHub calendar on this profile. Updated daily, last {upd}.</text>'
    )
    lx = W - 24 - 5 * 17 - 70
    out.append(f'<text x="{lx}" y="{H-16}" font-size="12" fill="{MUTED}">Less</text>')
    for i, c in enumerate(LEVELS):
        out.append(f'<rect x="{lx + 32 + i*17}" y="{H-27}" width="13" height="13" rx="3" fill="{c}"/>')
    out.append(f'<text x="{lx + 32 + 5*17 + 4}" y="{H-16}" font-size="12" fill="{MUTED}">More</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    days = fetch_days(USER)
    s = stats(days)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(days, s))
    print({k: v for k, v in s.items() if k != "months"})
