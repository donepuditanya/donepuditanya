"""Draws assets/streak.svg from your GitHub contributions. Run daily by .github/workflows/streak.yml."""
import datetime as dt
import json
import os
import urllib.request

BG, ROAD, WHITE, YELLOW, SOFT = "#0F2F5C", "#2E5C99", "#FFFFFF", "#FFC233", "#BDD3F0"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount}}}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "User-Agent": login},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(d["date"], d["contributionCount"]) for w in cal["weeks"] for d in w["contributionDays"]]
    return sorted(days), cal["totalContributions"]


def streaks(days):
    """Return (current, longest). A quiet today does not break the current streak."""
    longest = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)
    past = days[:-1] if days and days[-1][1] == 0 else days
    current = 0
    for _, n in reversed(past):
        if not n:
            break
        current += 1
    return current, longest


def text(x, y, s, size, fill=WHITE, weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>')


def auto(x, y):
    """A little auto-rickshaw whose wheels stand on y."""
    return f"""<g transform="translate({x} {y})"><g class="auto">
<path d="M-52 -18V-62Q-52 -78 -36 -78H14Q28 -78 34 -64L44 -40Q58 -38 58 -24V-18Z" fill="#1E9E6A"/>
<path d="M-52 -50V-62Q-52 -78 -36 -78H14Q28 -78 34 -64L40 -50Z" fill="{YELLOW}"/>
<path d="M-38 -34V-62H-10V-34ZM0 -34V-62H18Q24 -62 27 -55L35 -34Z" fill="#DDF1FF"/>
<circle cx="14" cy="-48" r="3.5" fill="{BG}"/><circle cx="25" cy="-48" r="3.5" fill="{BG}"/>
<path d="M14 -41Q19 -36 25 -41" stroke="{BG}" stroke-width="2.5" fill="none" stroke-linecap="round"/>
<circle cx="55" cy="-28" r="4" fill="#FFF3C4"/></g>
<g fill="#0A1C38" stroke="{WHITE}" stroke-width="4"><circle cx="-32" cy="-13" r="11"/><circle cx="38" cy="-13" r="11"/></g></g>"""


def draw(days, total):
    current, longest = streaks(days)
    week = days[-7:]
    body = ""
    for i, (num, label) in enumerate([(current, "day streak"), (longest, "longest this year"), (total, "contributions this year")]):
        x = [44, 250, 490][i]
        body += text(x, 74, f"{num:,}", 52, YELLOW if i == 0 else WHITE, 700) + text(x, 108, label, 23, SOFT)
    body += f'<path d="M44 236H756" stroke="{ROAD}" stroke-width="16" stroke-linecap="round"/>'
    for i, (date, n) in enumerate(week):
        x = 100 + i * 100
        body += (f'<circle cx="{x}" cy="236" r="12" fill="{YELLOW if n else BG}" '
                 f'stroke="{YELLOW if n else SOFT}" stroke-width="4"/>')
        body += text(x, 280, dt.date.fromisoformat(date).strftime("%a"), 22, SOFT, 400, "middle")
    active = [i for i, (_, n) in enumerate(week) if n]
    body += auto(100 + 100 * (active[-1] if active else 0), 222)
    alt = f"{current} day streak, longest {longest}, {total} contributions in the last year"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 306" width="800" height="306" role="img" '
            f'aria-label="{alt}" font-family="Segoe UI,Inter,Helvetica,Arial,sans-serif"><style>'
            ".auto{animation:b .5s ease-in-out infinite alternate}@keyframes b{to{transform:translateY(-3px)}}"
            "@media (prefers-reduced-motion:reduce){.auto{animation:none}}</style>"
            f'<rect width="800" height="306" rx="20" fill="{BG}"/>{body}</svg>\n')


if __name__ == "__main__":
    svg = draw(*fetch(os.environ["GH_LOGIN"], os.environ["GITHUB_TOKEN"]))
    with open("assets/streak.svg", "w", encoding="utf-8") as f:
        f.write(svg)
