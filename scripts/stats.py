"""Generates self-hosted GitHub stats, streak, activity graph, and repo pin SVGs."""
import datetime as dt
import html
import json
import os
import textwrap
import urllib.error
import urllib.request

USERNAME = os.environ.get("GITHUB_ACTOR", "Mohit-Bhole")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
os.makedirs(OUT, exist_ok=True)

RED, DEEP, INK, PAPER, MUTED = "#FF4D1F", "#B3001B", "#0B0B0B", "#F1E7D0", "#888888"
FONT_M = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Courier New',monospace"
FONT_S = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"

LANG_COLORS = {
    "Python": "#3572A5",
    "Jupyter Notebook": "#DA5B0B",
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "QML": "#44A51C",
    "HTML": "#E34C26",
    "CSS": "#563D7C",
    "Shell": "#89E051",
    "C++": "#F34B7D",
    "C": "#555555",
    "Java": "#B07219",
}

PINNED_REPOS = [
    (
        "pin-asl.svg",
        "ASL-translator",
        "ML hand-sign prediction using MediaPipe Studio and custom architectures.",
    ),
    (
        "pin-loan.svg",
        "Loan-management-System",
        "ML-based bank loan eligibility predictor using CIBIL score and financial data.",
    ),
    (
        "pin-clock.svg",
        "Caelestia-desktop-clock",
        "Custom desktop clock widget built in QML for the Caelestia shell.",
    ),
    (
        "pin-rofi.svg",
        "RofiBasedPackageManager",
        "Manage Arch packages via Rofi GUI across pacman, yay, paru, flatpak, and snap.",
    ),
    (
        "pin-prometheus.svg",
        "Prometheus",
        "GHR Hacks 2.0 project (forked from ankushkhakale/Prometheus).",
    ),
]


def api_get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mohit-Bhole-Profile"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def graphql(query, variables):
    if not TOKEN:
        return None
    body = json.dumps({"query": query, "variables": variables}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Mohit-Bhole-Profile",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


def fetch_data():
    repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")
    user = api_get(f"https://api.github.com/users/{USERNAME}")

    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    lang_bytes = {}
    for r in repos:
        if r.get("fork"):
            continue
        lang = r.get("language")
        size = r.get("size", 0) or 1
        if lang:
            lang_bytes[lang] = lang_bytes.get(lang, 0) + size

    # Try GraphQL for exact commits, PRs, issues, and contribution calendar
    commits = 0
    prs = 0
    issues = 0
    contributed_to = 0
    days = []

    if TOKEN:
        q = """
        query($login: String!) {
          user(login: $login) {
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
            pullRequests(first: 1) { totalCount }
            issues(first: 1) { totalCount }
            repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, ISSUE, PULL_REQUEST]) { totalCount }
          }
        }
        """
        res = graphql(q, {"login": USERNAME})
        if res and "data" in res and res["data"].get("user"):
            u = res["data"]["user"]
            cc = u["contributionsCollection"]
            commits = cc["totalCommitContributions"] + cc["restrictedContributionsCount"]
            prs = u["pullRequests"]["totalCount"]
            issues = u["issues"]["totalCount"]
            contributed_to = u["repositoriesContributedTo"]["totalCount"]
            for w in cc["contributionCalendar"]["weeks"]:
                days.extend(w["contributionDays"])

    # Unauthenticated fallback using public events
    if not days:
        try:
            events = api_get(f"https://api.github.com/users/{USERNAME}/events/public?per_page=100")
        except Exception:
            events = []
        counts_by_day = {}
        for ev in events:
            d = ev.get("created_at", "")[:10]
            if not d:
                continue
            inc = 1
            if ev.get("type") == "PushEvent":
                inc = max(1, len(ev.get("payload", {}).get("commits", [])))
                commits += inc
            elif ev.get("type") == "PullRequestEvent":
                prs += 1
            elif ev.get("type") == "IssuesEvent":
                issues += 1
            counts_by_day[d] = counts_by_day.get(d, 0) + inc

        today = dt.date.today()
        for i in range(29, -1, -1):
            d = (today - dt.timedelta(days=i)).isoformat()
            days.append({"date": d, "contributionCount": counts_by_day.get(d, 0)})
        contributed_to = len([r for r in repos if not r.get("fork")])

    return {
        "user": user,
        "repos": {r["name"]: r for r in repos},
        "total_stars": total_stars,
        "public_repos": user.get("public_repos", len(repos)),
        "commits": commits,
        "prs": prs,
        "issues": issues,
        "contributed_to": contributed_to,
        "lang_bytes": lang_bytes,
        "days": days,
    }


def compute_streaks(days):
    total = sum(d["contributionCount"] for d in days)
    longest = 0
    cur = 0
    longest_range = ("", "")
    run_start = ""
    for d in days:
        if d["contributionCount"] > 0:
            if cur == 0:
                run_start = d["date"]
            cur += 1
            if cur > longest:
                longest = cur
                longest_range = (run_start, d["date"])
        else:
            cur = 0

    # Current streak (allow today to be 0 if yesterday > 0)
    current = 0
    cur_range = ("", "")
    idx = len(days) - 1
    if idx >= 0 and days[idx]["contributionCount"] == 0:
        idx -= 1
    end_date = days[idx]["date"] if idx >= 0 else ""
    start_date = end_date
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        current += 1
        start_date = days[idx]["date"]
        idx -= 1
    if current > 0:
        cur_range = (start_date, end_date)

    first_date = days[0]["date"] if days else ""
    return total, current, cur_range, longest, longest_range, first_date


def fmt_date(iso):
    if not iso:
        return "—"
    try:
        return dt.date.fromisoformat(iso).strftime("%b %d, %Y")
    except ValueError:
        return iso


def render_stats(data):
    W, H = 495, 195
    score = data["commits"] + data["total_stars"] * 5 + data["prs"] * 3 + data["public_repos"] * 2
    rank = "S" if score >= 500 else "A+" if score >= 250 else "A" if score >= 120 else "B+" if score >= 50 else "B"
    rows = [
        ("Total Stars Earned:", str(data["total_stars"])),
        ("Total Commits:", str(data["commits"])),
        ("Total PRs:", str(data["prs"])),
        ("Total Issues:", str(data["issues"])),
        ("Public Repos:", str(data["public_repos"])),
    ]
    body = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK}" stroke="{RED}" stroke-width="1"/>'
    body += f'<text x="25" y="34" font-family="{FONT_S}" font-size="18" font-weight="700" fill="{RED}">Mohit Bhole\'s GitHub Stats</text>'
    y = 66
    for label, val in rows:
        body += (
            f'<circle cx="31" cy="{y - 5}" r="4" fill="{RED}"/>'
            f'<text x="45" y="{y}" font-family="{FONT_S}" font-size="14" font-weight="600" fill="{PAPER}">{html.escape(label)}</text>'
            f'<text x="275" y="{y}" font-family="{FONT_M}" font-size="14" font-weight="700" fill="{PAPER}">{html.escape(val)}</text>'
        )
        y += 25
    # Rank ring
    cx, cy, r = 405, 108, 42
    circ = 2 * 3.14159 * r
    dash = circ * 0.78
    body += (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#26120c" stroke-width="6"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{RED}" stroke-width="6" '
        f'stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 {cx} {cy})"/>'
        f'<text x="{cx}" y="{cy + 9}" text-anchor="middle" font-family="{FONT_S}" font-size="26" font-weight="800" fill="{PAPER}">{rank}</text>'
    )
    write("stats.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')


def render_top_langs(data):
    W, H = 350, 195
    items = sorted(data["lang_bytes"].items(), key=lambda x: x[1], reverse=True)[:6]
    total = sum(v for _, v in items) or 1

    body = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK}" stroke="{RED}" stroke-width="1"/>'
    body += f'<text x="22" y="34" font-family="{FONT_S}" font-size="18" font-weight="700" fill="{RED}">Most Used Languages</text>'

    # Progress bar
    bar_x, bar_y, bar_w, bar_h = 22, 52, W - 44, 10
    cur_x = bar_x
    for lang, val in items:
        seg_w = (val / total) * bar_w
        color = LANG_COLORS.get(lang, RED)
        body += f'<rect x="{cur_x:.2f}" y="{bar_y}" width="{seg_w:.2f}" height="{bar_h}" fill="{color}"/>'
        cur_x += seg_w

    # 2-column legend
    for idx, (lang, val) in enumerate(items):
        col = idx % 2
        row = idx // 2
        lx = 24 + col * 158
        ly = 88 + row * 32
        pct = (val / total) * 100
        color = LANG_COLORS.get(lang, RED)
        short_lang = lang if len(lang) <= 13 else lang[:12] + "…"
        body += (
            f'<circle cx="{lx}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 12}" y="{ly}" font-family="{FONT_S}" font-size="12" fill="{PAPER}">'
            f'{html.escape(short_lang)} {pct:.1f}%</text>'
        )

    write("top-langs.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')


def render_streak(data):
    W, H = 495, 195
    total, cur, cur_range, longest, longest_range, first_date = compute_streaks(data["days"])
    body = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK}" stroke="{RED}" stroke-width="1"/>'
    body += (
        f'<line x1="165" y1="28" x2="165" y2="{H - 28}" stroke="{RED}" stroke-opacity="0.35" stroke-width="1"/>'
        f'<line x1="330" y1="28" x2="330" y2="{H - 28}" stroke="{RED}" stroke-opacity="0.35" stroke-width="1"/>'
    )
    # Left: Total
    body += (
        f'<text x="82.5" y="76" text-anchor="middle" font-family="{FONT_S}" font-size="28" font-weight="700" fill="{PAPER}">{total}</text>'
        f'<text x="82.5" y="108" text-anchor="middle" font-family="{FONT_S}" font-size="13" fill="{PAPER}">Total Contributions</text>'
        f'<text x="82.5" y="132" text-anchor="middle" font-family="{FONT_S}" font-size="11" fill="{MUTED}">{fmt_date(first_date)} - Present</text>'
    )
    # Center: Current Streak
    cx, cy = 247.5, 70
    body += (
        f'<circle cx="{cx}" cy="{cy}" r="36" fill="none" stroke="{RED}" stroke-width="5"/>'
        f'<path d="M{cx},{cy - 46} C{cx + 8},{cy - 34} {cx - 6},{cy - 30} {cx},{cy - 22}" fill="none" stroke="{RED}" stroke-width="3" stroke-linecap="round"/>'
        f'<text x="{cx}" y="{cy + 9}" text-anchor="middle" font-family="{FONT_S}" font-size="26" font-weight="700" fill="{PAPER}">{cur}</text>'
        f'<text x="{cx}" y="132" text-anchor="middle" font-family="{FONT_S}" font-size="14" font-weight="700" fill="{RED}">Current Streak</text>'
        f'<text x="{cx}" y="154" text-anchor="middle" font-family="{FONT_S}" font-size="11" fill="{MUTED}">'
        f'{fmt_date(cur_range[0]) if cur else "No active streak"}</text>'
    )
    # Right: Longest
    l_text = f"{fmt_date(longest_range[0])} - {fmt_date(longest_range[1])}" if longest else "—"
    body += (
        f'<text x="412.5" y="76" text-anchor="middle" font-family="{FONT_S}" font-size="28" font-weight="700" fill="{PAPER}">{longest}</text>'
        f'<text x="412.5" y="108" text-anchor="middle" font-family="{FONT_S}" font-size="13" fill="{PAPER}">Longest Streak</text>'
        f'<text x="412.5" y="132" text-anchor="middle" font-family="{FONT_S}" font-size="10" fill="{MUTED}">{html.escape(l_text)}</text>'
    )
    write("streak.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')


def render_activity_graph(data):
    W, H = 1200, 300
    days = data["days"][-30:]
    if not days:
        days = [{"date": dt.date.today().isoformat(), "contributionCount": 0}]
    max_c = max((d["contributionCount"] for d in days), default=1) or 1

    pad_l, pad_r, pad_t, pad_b = 64, 36, 62, 48
    plot_w = W - pad_l - pad_r
    plot_h = H - pad_t - pad_b

    pts = []
    n = len(days)
    for i, d in enumerate(days):
        x = pad_l + (i / max(1, n - 1)) * plot_w
        y = pad_t + plot_h - (d["contributionCount"] / max_c) * plot_h
        pts.append((x, y, d))

    line_pts = " ".join(f"{x:.1f},{y:.1f}" for x, y, _ in pts)
    area_pts = f"{pts[0][0]:.1f},{pad_t + plot_h} {line_pts} {pts[-1][0]:.1f},{pad_t + plot_h}"

    defs = f"""
<linearGradient id="areaGrad" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="{RED}" stop-opacity="0.55"/>
  <stop offset="100%" stop-color="{RED}" stop-opacity="0.02"/>
</linearGradient>
"""
    body = f'<rect width="{W}" height="{H}" fill="{INK}"/>'
    body += f'<text x="{W / 2}" y="34" text-anchor="middle" font-family="{FONT_S}" font-size="18" font-weight="700" fill="{RED}">Mohit Bhole\'s Contribution Graph</text>'

    # Grid lines
    for step in range(5):
        gy = pad_t + (step / 4) * plot_h
        val = int(round(max_c * (1 - step / 4)))
        body += (
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{W - pad_r}" y2="{gy:.1f}" stroke="#222" stroke-width="1"/>'
            f'<text x="{pad_l - 10}" y="{gy + 4:.1f}" text-anchor="end" font-family="{FONT_M}" font-size="11" fill="{MUTED}">{val}</text>'
        )

    body += f'<polygon points="{area_pts}" fill="url(#areaGrad)"/>'
    body += f'<polyline points="{line_pts}" fill="none" stroke="{RED}" stroke-width="3" stroke-linejoin="round"/>'

    for i, (x, y, d) in enumerate(pts):
        body += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{PAPER}" stroke="{RED}" stroke-width="1.5"/>'
        if i % 5 == 0 or i == n - 1:
            lbl = d["date"][5:]
            body += f'<text x="{x:.1f}" y="{H - 18}" text-anchor="middle" font-family="{FONT_M}" font-size="11" fill="{MUTED}">{lbl}</text>'

    write("activity-graph.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}"><defs>{defs}</defs>{body}</svg>')


def render_pins(data):
    W, H = 390, 134
    for fname, repo_name, fallback_desc in PINNED_REPOS:
        repo = data["repos"].get(repo_name, {})
        lang = repo.get("language") or "Code"
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)
        desc = (repo.get("description") or fallback_desc).strip()
        lines = textwrap.wrap(desc, width=46)[:2]
        if len(textwrap.wrap(desc, width=46)) > 2:
            lines[-1] = lines[-1][:43] + "…"

        color = LANG_COLORS.get(lang, RED)
        body = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK}" stroke="{RED}" stroke-width="1"/>'
        # Repo icon + title
        body += (
            f'<rect x="18" y="20" width="12" height="15" rx="2" fill="none" stroke="{RED}" stroke-width="1.6"/>'
            f'<line x1="21" y1="24" x2="27" y2="24" stroke="{RED}" stroke-width="1.4"/>'
            f'<text x="38" y="32" font-family="{FONT_S}" font-size="16" font-weight="700" fill="{RED}">{html.escape(repo_name)}</text>'
        )
        # Description
        for i, ln in enumerate(lines):
            body += f'<text x="18" y="{58 + i * 20}" font-family="{FONT_S}" font-size="13" fill="{PAPER}">{html.escape(ln)}</text>'
        # Footer: lang + stars + forks
        body += (
            f'<circle cx="24" cy="109" r="5" fill="{color}"/>'
            f'<text x="35" y="113" font-family="{FONT_S}" font-size="12" fill="{PAPER}">{html.escape(lang)}</text>'
            f'<text x="200" y="113" font-family="{FONT_M}" font-size="12" fill="{PAPER}">★ {stars}   ⑂ {forks}</text>'
        )
        write(fname, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')


if __name__ == "__main__":
    info = fetch_data()
    render_stats(info)
    render_top_langs(info)
    render_streak(info)
    render_activity_graph(info)
    render_pins(info)
    print("stats and pin SVGs written to", os.path.abspath(OUT))
