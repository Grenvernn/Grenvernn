"""Render the profile chart from GitHub's public activity and release data."""
import json
from datetime import date
from pathlib import Path
import os

MONTHS = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()


def apk_downloads(pages):
    return sum(
        asset["download_count"]
        for page in pages
        for release in page
        if not release["draft"]
        for asset in release["assets"]
        if asset["name"].lower().endswith(".apk")
    )


def short_date(day):
    d = date.fromisoformat(day["date"])
    return f"{d.day} {MONTHS[d.month - 1]}"


def chart(user, purewave, gametrans, *, mobile=False):
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]][-30:]
    counts = [day["contributionCount"] for day in days]
    peak = max(counts)
    period = f"{short_date(days[0])} – {short_date(days[-1])} {days[-1]['date'][:4]}"
    metrics = [
        (user["repositories"]["totalCount"], "Repo publik"),
        (user["followers"]["totalCount"], "Pengikut"),
        (apk_downloads(purewave), "APK PureWave"),
        (apk_downloads(gametrans), "APK GameTrans"),
    ]
    width, height = (480, 372) if mobile else (720, 294)
    columns = 2 if mobile else 4
    step = (width - 60) / 30
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        f'<title>{sum(counts)} kontribusi · {period}</title>',
        '<desc>' + ', '.join(f'{label} {n}' for n, label in metrics) + '</desc>',
        f'<rect width="{width}" height="{height}" rx="16" fill="#111f33"/>',
        '<g font-family="Arial, sans-serif" fill="#fff7e5">',
        f'<text x="30" y="48" font-size="26" font-weight="bold">{sum(counts)} kontribusi</text>',
        f'<text x="{width - 30}" y="47" text-anchor="end" font-size="21" fill="#d2deec">{period}</text>',
    ]
    for i, day in enumerate(days):
        n = day["contributionCount"]
        bar_height = max(5, round(n * 92 / max(peak, 1)))
        color = "#40516b" if not n else "#ffac8c" if n == peak else "#94ccc6"
        svg.append(
            f'<rect x="{32 + i * step:g}" y="{168 - bar_height}" width="{step - 4:g}" height="{bar_height}" '
            f'rx="2" fill="{color}"><title>{day["date"]} · {n}</title></rect>'
        )
    svg.append(f'<path d="M30 191H{width - 30}" stroke="#41536b"/>')
    for i, (number, label) in enumerate(metrics):
        x = (i % columns + 0.5) * (width - 20) / columns + 10
        y = 235 + (i // columns) * 82
        svg.append(
            f'<g transform="translate({x} {y})" text-anchor="middle">'
            f'<text font-size="32" font-weight="bold">{number}</text>'
            f'<text y="31" font-size="20" fill="#d2deec">{label}</text></g>'
        )
    svg.append('</g></svg>')
    return "\n".join(svg) + "\n"


if __name__ == "__main__":
    temp = Path(os.environ["RUNNER_TEMP"])
    user = json.loads((temp / "profile.json").read_text())["data"]["user"]
    purewave = json.loads((temp / "purewave.json").read_text())
    gametrans = json.loads((temp / "gametrans.json").read_text())
    for filename, mobile in [("stats.svg", False), ("stats-mobile.svg", True)]:
        Path("assets", filename).write_text(chart(user, purewave, gametrans, mobile=mobile))
