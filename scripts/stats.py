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

RED, DEEP, INK, PAPER, GOLD, MUTED = "#D92128", "#7A0E16", "#09090B", "#EFE6D5", "#F5B82E", "#8C8478"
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
    W, H = 590, 210
    score = data["commits"] + data["total_stars"] * 5 + data["prs"] * 3 + data["public_repos"] * 2
    rank = "S" if score >= 500 else "A+" if score >= 250 else "A" if score >= 120 else "B+" if score >= 50 else "B"
    rows = [
        ("Total Stars Earned:", str(data["total_stars"])),
        ("Total Commits:", str(data["commits"])),
        ("Total PRs:", str(data["prs"])),
        ("Total Issues:", str(data["issues"])),
        ("Public Repos:", str(data["public_repos"])),
    ]
    body = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK}" stroke="{RED}" stroke-width="1.5"/>'
    body += f'<rect x="0" y="0" width="6" height="{H}" fill="{RED}"/>'
    body += f'<text x="28" y="38" font-family="{FONT_S}" font-size="20" font-weight="700" fill="{GOLD}">Mohit Bhole\'s GitHub Stats</text>'
    y = 74
    for label, val in rows:
        body += (
            f'<circle cx="34" cy="{y - 5}" r="4" fill="{RED}"/>'
            f'<text x="48" y="{y}" font-family="{FONT_S}" font-size="15" font-weight="600" fill="{PAPER}">{html.escape(label)}</text>'
            f'<text x="315" y="{y}" font-family="{FONT_M}" font-size="15" font-weight="700" fill="{PAPER}">{html.escape(val)}</text>'
        )
        y += 27
    # Rank ring
    cx, cy, r = 485, 114, 48
    circ = 2 * 3.14159 * r
    dash = circ * 0.78
    body += (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#220c10" stroke-width="7"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GOLD}" stroke-width="7" '
        f'stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 {cx} {cy})"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r - 9}" fill="none" stroke="{RED}" stroke-width="1.5" opacity="0.7"/>'
        f'<text x="{cx}" y="{cy + 10}" text-anchor="middle" font-family="{FONT_S}" font-size="30" font-weight="800" fill="{PAPER}">{rank}</text>'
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
    W, H = 590, 210
    total, cur, cur_range, longest, longest_range, first_date = compute_streaks(data["days"])
    body = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK}" stroke="{RED}" stroke-width="1.5"/>'
    body += f'<rect x="0" y="0" width="6" height="{H}" fill="{RED}"/>'
    body += (
        f'<line x1="196" y1="28" x2="196" y2="{H - 28}" stroke="{RED}" stroke-opacity="0.35" stroke-width="1"/>'
        f'<line x1="394" y1="28" x2="394" y2="{H - 28}" stroke="{RED}" stroke-opacity="0.35" stroke-width="1"/>'
    )
    # Left: Total
    body += (
        f'<text x="98" y="82" text-anchor="middle" font-family="{FONT_S}" font-size="30" font-weight="700" fill="{PAPER}">{total}</text>'
        f'<text x="98" y="116" text-anchor="middle" font-family="{FONT_S}" font-size="14" fill="{PAPER}">Total Contributions</text>'
        f'<text x="98" y="142" text-anchor="middle" font-family="{FONT_S}" font-size="12" fill="{MUTED}">{fmt_date(first_date)} - Present</text>'
    )
    # Center: Current Streak
    cx, cy = 295, 76
    body += (
        f'<circle cx="{cx}" cy="{cy}" r="38" fill="none" stroke="{GOLD}" stroke-width="5.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="29" fill="none" stroke="{RED}" stroke-width="1.5" opacity="0.75"/>'
        f'<path d="M{cx},{cy - 48} C{cx + 9},{cy - 35} {cx - 6},{cy - 31} {cx},{cy - 23}" fill="none" stroke="{RED}" stroke-width="3" stroke-linecap="round"/>'
        f'<text x="{cx}" y="{cy + 10}" text-anchor="middle" font-family="{FONT_S}" font-size="28" font-weight="700" fill="{PAPER}">{cur}</text>'
        f'<text x="{cx}" y="140" text-anchor="middle" font-family="{FONT_S}" font-size="15" font-weight="700" fill="{GOLD}">Current Streak</text>'
        f'<text x="{cx}" y="164" text-anchor="middle" font-family="{FONT_S}" font-size="12" fill="{MUTED}">'
        f'{fmt_date(cur_range[0]) if cur else "No active streak"}</text>'
    )
    # Right: Longest
    l_text = f"{fmt_date(longest_range[0])} - {fmt_date(longest_range[1])}" if longest else "—"
    body += (
        f'<text x="492" y="82" text-anchor="middle" font-family="{FONT_S}" font-size="30" font-weight="700" fill="{PAPER}">{longest}</text>'
        f'<text x="492" y="116" text-anchor="middle" font-family="{FONT_S}" font-size="14" fill="{PAPER}">Longest Streak</text>'
        f'<text x="492" y="142" text-anchor="middle" font-family="{FONT_S}" font-size="11" fill="{MUTED}">{html.escape(l_text)}</text>'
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
    body += f'<text x="{W / 2}" y="34" text-anchor="middle" font-family="{FONT_S}" font-size="18" font-weight="700" fill="{GOLD}">Mohit Bhole\'s Contribution Graph</text>'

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
    W, H = 580, 175
    for idx, (fname, repo_name, fallback_desc) in enumerate(PINNED_REPOS, start=1):
        repo = data["repos"].get(repo_name, {})
        lang = repo.get("language") or "Code"
        stars = repo.get("stargazers_count", 0)
        forks = repo.get("forks_count", 0)
        desc = (repo.get("description") or fallback_desc).strip()
        wrapped = textwrap.wrap(desc, width=54)
        lines = wrapped[:2]
        if len(wrapped) > 2:
            lines[-1] = lines[-1][:51] + "…"

        color = LANG_COLORS.get(lang, RED)
        body = f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK}" stroke="{RED}" stroke-width="1.5"/>'
        # Chainsaw Man theming: left accent bar, corner slash, mission tag
        body += f'<rect x="0" y="0" width="7" height="{H}" fill="{RED}"/>'
        body += f'<polygon points="{W - 70},0 {W},0 {W},70" fill="{DEEP}" opacity="0.45"/>'
        body += f'<text x="{W - 14}" y="22" text-anchor="end" font-family="{FONT_M}" font-size="11" font-weight="700" fill="{PAPER}" opacity="0.85">M-0{idx}</text>'
        # Repo icon + title
        body += (
            f'<rect x="24" y="23" width="13" height="16" rx="2" fill="none" stroke="{GOLD}" stroke-width="1.8"/>'
            f'<line x1="27" y1="28" x2="34" y2="28" stroke="{GOLD}" stroke-width="1.5"/>'
            f'<text x="46" y="37" font-family="{FONT_S}" font-size="20" font-weight="700" fill="{GOLD}">{html.escape(repo_name)}</text>'
        )
        # Description
        for i, ln in enumerate(lines):
            body += f'<text x="24" y="{72 + i * 24}" font-family="{FONT_S}" font-size="15" fill="{PAPER}">{html.escape(ln)}</text>'
        # Divider line
        body += f'<line x1="24" y1="118" x2="{W - 24}" y2="118" stroke="{RED}" stroke-opacity="0.25" stroke-width="1"/>'
        # Footer: lang + stars + forks
        body += (
            f'<circle cx="30" cy="144" r="5.5" fill="{color}"/>'
            f'<text x="43" y="149" font-family="{FONT_S}" font-size="13.5" fill="{PAPER}">{html.escape(lang)}</text>'
            f'<text x="210" y="149" font-family="{FONT_M}" font-size="13.5" fill="{PAPER}">★ {stars}   ⑂ {forks}</text>'
        )
        # Arrow button to open repository
        bx, by, bw, bh = W - 126, 128, 106, 32
        body += (
            f'<polygon points="{bx},{by} {bx + bw},{by} {bx + bw - 8},{by + bh} {bx - 8},{by + bh}" fill="{RED}"/>'
            f'<line x1="{bx - 8}" y1="{by + bh}" x2="{bx + bw - 8}" y2="{by + bh}" stroke="{GOLD}" stroke-width="2"/>'
            f'<text x="{bx + bw / 2 - 4}" y="{by + 21}" text-anchor="middle" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{PAPER}" letter-spacing="1">OPEN →</text>'
        )
        write(fname, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')


def render_terminal(data):
    """Generates dynamic Yoru-themed terminal.svg using live GitHub repos."""
    W = 1200
    CARD = "#111115"
    repo_names = sorted(data["repos"].keys(), key=str.lower)
    repo_rows = [repo_names[i : i + 3] for i in range(0, len(repo_names), 3)]
    row_h = 24
    extra_h = max(0, (len(repo_rows) - 5) * row_h)
    H = 420 + extra_h

    extra_css = (
        "<style>"
        ".tstep{opacity:0;animation:trev 0.4s ease-out forwards}"
        "@keyframes trev{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}"
        ".cur{animation:blink 1s steps(1,end) infinite}"
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
        "</style>"
    )
    prompt = (
        f'<tspan fill="{GOLD}" font-weight="700">asamitaka@archlinux</tspan>'
        f'<tspan fill="{PAPER}">:~</tspan>'
        f'<tspan fill="{RED}" font-weight="700">$ </tspan>'
    )

    body = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" fill="{INK}" stroke="{RED}" stroke-width="2"/>'
    body += f'<rect x="0" y="0" width="7" height="{H}" fill="{RED}"/>'
    body += (
        f'<rect x="2" y="2" width="{W - 4}" height="38" fill="{CARD}"/>'
        f'<line x1="2" y1="40" x2="{W - 2}" y2="40" stroke="{RED}" stroke-opacity="0.45" stroke-width="1"/>'
        f'<circle cx="28" cy="21" r="6" fill="{RED}"/>'
        f'<circle cx="48" cy="21" r="6" fill="{GOLD}"/>'
        f'<circle cx="68" cy="21" r="6" fill="{PAPER}" opacity="0.8"/>'
        f'<text x="600" y="26" text-anchor="middle" font-family="{FONT_M}" font-size="14" font-weight="700" fill="{PAPER}" letter-spacing="2">asamitaka@archlinux — zsh</text>'
        f'<rect x="{W - 134}" y="9" width="114" height="24" fill="{RED}"/>'
        f'<text x="{W - 77}" y="25" text-anchor="middle" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{PAPER}" letter-spacing="1">WAR DEVIL</text>'
    )

    base_y = 164
    for r_i, cols in enumerate(repo_rows):
        y = base_y + r_i * row_h
        delay = 1.6 + r_i * 0.15
        spans = "".join(
            f'<tspan x="{28 + c_i * 382}">{html.escape(name)}/</tspan>'
            for c_i, name in enumerate(cols)
        )
        body += (
            f'<text class="tstep" y="{y}" font-family="{FONT_M}" font-size="15" fill="{PAPER}" '
            f'style="animation-delay:{delay:.2f}s">{spans}</text>'
        )

    after_y = base_y + len(repo_rows) * row_h + 12
    lines = [
        (0.2, 76, f'{prompt}<tspan fill="{PAPER}">whoami</tspan>'),
        (0.6, 102, f'<tspan fill="{PAPER}">Mohit Bhole</tspan>'),
        (1.2, 138, f'{prompt}<tspan fill="{PAPER}">ls ~/repos</tspan>'),
        (2.8, after_y, f'{prompt}<tspan fill="{PAPER}">uname -a</tspan>'),
        (3.2, after_y + 26, f'<tspan fill="{PAPER}">Linux archlinux 6.12-zen #1 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux</tspan>'),
        (3.7, after_y + 62, f'{prompt}<tspan fill="{PAPER}">cat motto.txt</tspan>'),
        (4.1, after_y + 88, f'<tspan fill="{PAPER}">Live freely, death is better than being slave to a system</tspan>'),
    ]
    for delay, y, content in lines:
        body += (
            f'<text class="tstep" x="28" y="{y}" font-family="{FONT_M}" font-size="16" fill="{PAPER}" '
            f'style="animation-delay:{delay}s">{content}</text>'
        )

    body += (
        f'<text class="tstep" x="28" y="{after_y + 112}" font-family="{FONT_M}" font-size="16" fill="{PAPER}" '
        f'style="animation-delay:4.5s">{prompt}<tspan class="cur" fill="{GOLD}">█</tspan></text>'
    )
    write("terminal.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{extra_css}{body}</svg>')


if __name__ == "__main__":
    info = fetch_data()
    render_stats(info)
    render_streak(info)
    render_activity_graph(info)
    render_pins(info)
    render_terminal(info)
    print("stats, pin, and terminal SVGs written to", os.path.abspath(OUT))
