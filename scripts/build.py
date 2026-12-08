"""Generates the SVG assets for the profile README (original artwork, no third-party images)."""
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
os.makedirs(OUT, exist_ok=True)

RED, DEEP, INK, PAPER = "#ff4d1f", "#b3001b", "#0b0b0b", "#f1e7d0"
FONT_H = "Impact, 'Arial Black', 'Helvetica Neue', Arial, sans-serif"
FONT_M = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Courier New',monospace"
FONT_J = "'Hiragino Kaku Gothic ProN','Yu Gothic','Noto Sans JP','Noto Sans CJK JP','Meiryo',sans-serif"

CSS = """
<style>
.chain{animation:slide 1.1s linear infinite}
.chain-r{animation:slide 1.1s linear infinite reverse}
@keyframes slide{to{transform:translateX(28px)}}
.flick{animation:flick 3.2s steps(1,end) infinite}
@keyframes flick{0%,100%{opacity:.9}46%{opacity:.9}48%{opacity:.25}50%{opacity:.9}52%{opacity:.4}54%{opacity:.9}}
.pulse{animation:pulse 2.4s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.75}50%{opacity:1}}
</style>
"""


def teeth(width, base, h, p, up, fill=RED, cls="chain"):
    """Chainsaw-tooth strip along y=base. up=True -> teeth point up (strip below base)."""
    tip = base - h if up else base + h
    outer = base + h * 2 if up else base - h * 2
    x = -p * 2
    d = f"M{x},{base}"
    while x < width + p * 2:
        d += f" L{x + p / 2},{tip} L{x + p},{base}"
        x += p
    d += f" L{x},{outer} L{-p * 2},{outer} Z"
    return f'<g class="{cls}"><path d="{d}" fill="{fill}"/></g>'


def svg(w, h, body, defs="", extra_css=""):
    css = CSS if not extra_css else CSS.replace("</style>", f"{extra_css}</style>")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f"{css}<defs>{defs}</defs>{body}</svg>"
    )


def write(name, content):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(content)


# ---------------------------------------------------------------- banner
def banner():
    W, H = 1200, 380
    defs = f"""
<pattern id="dots" width="14" height="14" patternUnits="userSpaceOnUse">
  <circle cx="7" cy="7" r="2.4" fill="{RED}"/>
</pattern>
<linearGradient id="fade" x1="1" y1="0" x2="0" y2="0">
  <stop offset="0" stop-color="#fff" stop-opacity="0.55"/>
  <stop offset="0.7" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<mask id="halftone"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
<radialGradient id="lens" cx="50%" cy="50%" r="60%">
  <stop offset="0" stop-color="{RED}"/>
  <stop offset="0.55" stop-color="{DEEP}"/>
  <stop offset="1" stop-color="#1a0004"/>
</radialGradient>
"""
    body = f'<rect width="{W}" height="{H}" fill="{INK}"/>'
    body += f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#halftone)"/>'
    # slash behind glasses
    body += f'<polygon class="flick" points="690,{H} 1010,0 1075,0 765,{H}" fill="{DEEP}"/>'
    # glasses
    for cx in (845, 995):
        body += (
            f'<circle cx="{cx}" cy="205" r="66" fill="url(#lens)" stroke="{PAPER}" stroke-width="8"/>'
            f'<ellipse class="pulse" cx="{cx}" cy="205" rx="6" ry="30" fill="{INK}"/>'
            f'<ellipse cx="{cx - 24}" cy="178" rx="10" ry="6" fill="#fff" opacity="0.55" transform="rotate(-30 {cx - 24} {178})"/>'
        )
    body += (
        f'<path d="M911,198 Q920,178 929,198" fill="none" stroke="{PAPER}" stroke-width="8" stroke-linecap="round"/>'
        f'<line x1="779" y1="200" x2="740" y2="188" stroke="{PAPER}" stroke-width="8" stroke-linecap="round"/>'
        f'<line x1="1061" y1="200" x2="1100" y2="188" stroke="{PAPER}" stroke-width="8" stroke-linecap="round"/>'
        f'<polyline points="968,150 992,196 978,216 1004,262" fill="none" stroke="#fff" stroke-width="3" opacity="0.9"/>'
    )
    # vertical kanji (war devil)
    for i, ch in enumerate("戦争の悪魔"):
        body += (
            f'<text x="1152" y="{95 + i * 52}" font-family="{FONT_J}" font-size="40" font-weight="700" '
            f'fill="{PAPER}" opacity="0.85" text-anchor="middle">{ch}</text>'
        )
    # text block
    body += (
        f'<rect x="56" y="48" width="152" height="30" fill="{RED}"/>'
        f'<text x="68" y="70" font-family="{FONT_M}" font-size="17" font-weight="700" fill="{INK}" letter-spacing="3">WAR DEVIL</text>'
    )
    for txt, y in (("MOHIT", 175), ("BHOLE", 268)):
        body += (
            f'<text x="62" y="{y + 5}" font-family="{FONT_H}" font-size="104" fill="{DEEP}" letter-spacing="4">{txt}</text>'
            f'<text x="56" y="{y}" font-family="{FONT_H}" font-size="104" fill="{PAPER}" letter-spacing="4">{txt}</text>'
        )
    body += (
        f'<text x="58" y="322" font-family="{FONT_M}" font-size="19" font-weight="700" fill="{RED}" letter-spacing="4">'
        f"SYSTEMS · LINUX · ML</text>"
    )
    # chains
    body += teeth(W, 0, 16, 28, up=False)
    body += teeth(W, H, 16, 28, up=True, cls="chain-r")
    write("banner.svg", svg(W, H, body, defs))


# ---------------------------------------------------------------- typing animation
def typing():
    """Self-hosted animated tagline replacing readme-typing-svg."""
    W, H = 720, 44
    lines = [
        "Devil hunter. Bug hunter.",
        "Cyber Security x Linux x Systems x ML",
        "Linux fanboy. Asa Mitaka.",
        "Learning by doing, breaking, improving.",
    ]
    dur = 16  # total cycle seconds (4s per line)
    extra_css = (
        f".tline{{opacity:0;animation:tcycle {dur}s ease-in-out infinite}}"
        f"@keyframes tcycle{{0%,3%{{opacity:0;transform:translateY(6px)}}"
        f"6%,21%{{opacity:1;transform:translateY(0)}}"
        f"24%,100%{{opacity:0;transform:translateY(-6px)}}}}"
    )
    body = ""
    for idx, line in enumerate(lines):
        delay = idx * 4
        esc = html.escape(line)
        body += (
            f'<text class="tline" x="360" y="29" text-anchor="middle" '
            f'font-family="{FONT_M}" font-size="22" font-weight="700" fill="{RED}" '
            f'style="animation-delay:{delay}s">{esc}</text>'
        )
    write("typing.svg", svg(W, H, body, extra_css=extra_css))


# ---------------------------------------------------------------- badges
def badge(slug, left, right):
    """Self-hosted for-the-badge style SVG."""
    lw = max(72, len(left) * 11 + 24)
    rw = max(72, len(right) * 11 + 24)
    W, H = lw + rw, 30
    body = (
        f'<rect width="{lw}" height="{H}" fill="{INK}"/>'
        f'<rect x="{lw}" width="{rw}" height="{H}" fill="{RED}"/>'
        f'<text x="{lw / 2}" y="20" text-anchor="middle" font-family="{FONT_M}" '
        f'font-size="12" font-weight="700" fill="{PAPER}" letter-spacing="1.5">{html.escape(left)}</text>'
        f'<text x="{lw + rw / 2}" y="20" text-anchor="middle" font-family="{FONT_M}" '
        f'font-size="12" font-weight="700" fill="{INK}" letter-spacing="1.5">{html.escape(right)}</text>'
    )
    write(f"badge-{slug}.svg", svg(W, H, body))


# ---------------------------------------------------------------- divider
def divider():
    W, H = 1200, 26
    body = f'<rect width="{W}" height="{H}" fill="none"/>'
    body += f'<rect x="0" y="0" width="{W}" height="6" fill="{RED}"/>'
    body += teeth(W, 6, 14, 28, up=False)
    write("divider.svg", svg(W, H, body))


# ---------------------------------------------------------------- section headers
def header(slug, en, jp):
    W, H = 1200, 70
    body = f'<rect width="{W}" height="{H}" fill="{INK}"/>'
    body += f'<polygon points="0,0 230,0 196,{H} 0,{H}" fill="{RED}"/>'
    body += (
        f'<text x="30" y="49" font-family="{FONT_J}" font-size="36" font-weight="900" fill="{INK}">{jp}</text>'
        f'<text x="262" y="49" font-family="{FONT_H}" font-size="38" fill="{PAPER}" letter-spacing="7">{en}</text>'
    )
    body += f'<rect x="0" y="{H - 4}" width="{W}" height="4" fill="{DEEP}"/>'
    write(f"h-{slug}.svg", svg(W, H, body))


# ---------------------------------------------------------------- contract card
def contract():
    W, H = 1200, 368
    rows = [
        ("NAME", "Mohit Bhole"),
        ("RANK", "3rd year"),
        ("DEPARTMENT", "Cyber Security"),
        ("TRAINING", "Machine Learning"),
        ("DAILY DRIVER", "Linux fanboy"),
        ("SPECIALTIES", "Systems · Linux admin · Security"),
        ("RULE", "build → break → understand → fix"),
    ]
    defs = f"""
<pattern id="paperdots" width="10" height="10" patternUnits="userSpaceOnUse">
  <circle cx="5" cy="5" r="1" fill="{INK}" opacity="0.07"/>
</pattern>
"""
    body = f'<rect width="{W}" height="{H}" fill="{PAPER}"/><rect width="{W}" height="{H}" fill="url(#paperdots)"/>'
    body += f'<rect x="8" y="8" width="{W - 16}" height="{H - 16}" fill="none" stroke="{INK}" stroke-width="6"/>'
    body += f'<rect x="22" y="22" width="{W - 44}" height="{H - 44}" fill="none" stroke="{DEEP}" stroke-width="2" stroke-dasharray="10 6"/>'
    body += f'<rect x="8" y="8" width="{W - 16}" height="64" fill="{INK}"/>'
    body += (
        f'<text x="50" y="54" font-family="{FONT_H}" font-size="34" fill="{PAPER}" letter-spacing="6">DEVIL HUNTER CONTRACT</text>'
        f'<text x="{W - 50}" y="54" font-family="{FONT_J}" font-size="34" font-weight="900" fill="{RED}" text-anchor="end">契約書</text>'
    )
    y = 118
    for label, val in rows:
        body += (
            f'<text x="60" y="{y}" font-family="{FONT_M}" font-size="19" font-weight="700" fill="{DEEP}" letter-spacing="2">{label}</text>'
            f'<line x1="{60 + len(label) * 15 + 12}" y1="{y - 5}" x2="318" y2="{y - 5}" stroke="{INK}" stroke-width="1" stroke-dasharray="2 5" opacity="0.5"/>'
            f'<text x="330" y="{y}" font-family="{FONT_M}" font-size="21" fill="{INK}">{html.escape(val)}</text>'
        )
        y += 33
    # stamp
    body += (
        f'<g transform="rotate(-14 1030 215)" opacity="0.88">'
        f'<circle cx="1030" cy="215" r="82" fill="none" stroke="{DEEP}" stroke-width="7"/>'
        f'<circle cx="1030" cy="215" r="68" fill="none" stroke="{DEEP}" stroke-width="2"/>'
        f'<text x="1030" y="212" font-family="{FONT_H}" font-size="30" fill="{DEEP}" text-anchor="middle" letter-spacing="3">APPROVED</text>'
        f'<text x="1030" y="248" font-family="{FONT_J}" font-size="30" font-weight="900" fill="{DEEP}" text-anchor="middle">承認</text>'
        f"</g>"
    )
    body += (
        f'<line x1="780" y1="330" x2="1120" y2="330" stroke="{INK}" stroke-width="2"/>'
        f'<text x="950" y="324" font-family="Georgia, \'Times New Roman\', serif" font-size="28" font-style="italic" fill="{INK}" text-anchor="middle">Mohit Bhole</text>'
    )
    write("contract.svg", svg(W, H, body, defs))


# ---------------------------------------------------------------- terminal
def terminal():
    """Animated Chainsaw Man themed terminal as username asamitaka."""
    W, H = 1200, 420
    extra_css = (
        ".tstep{opacity:0;animation:trev 0.4s ease-out forwards}"
        "@keyframes trev{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}"
        ".cur{animation:blink 1s steps(1,end) infinite}"
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
    )
    prompt = (
        f'<tspan fill="{RED}" font-weight="700">asamitaka@archlinux</tspan>'
        f'<tspan fill="{PAPER}">:~</tspan>'
        f'<tspan fill="{RED}" font-weight="700">$ </tspan>'
    )

    body = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" fill="{INK}" stroke="{RED}" stroke-width="2"/>'
    body += f'<rect x="0" y="0" width="7" height="{H}" fill="{RED}"/>'
    # Top title bar
    body += (
        f'<rect x="2" y="2" width="{W - 4}" height="38" fill="#141414"/>'
        f'<line x1="2" y1="40" x2="{W - 2}" y2="40" stroke="{RED}" stroke-opacity="0.4" stroke-width="1"/>'
        f'<circle cx="28" cy="21" r="6" fill="{RED}"/>'
        f'<circle cx="48" cy="21" r="6" fill="{DEEP}"/>'
        f'<circle cx="68" cy="21" r="6" fill="{PAPER}" opacity="0.8"/>'
        f'<text x="600" y="26" text-anchor="middle" font-family="{FONT_M}" font-size="14" font-weight="700" fill="{PAPER}" letter-spacing="2">asamitaka@archlinux — zsh</text>'
        f'<rect x="{W - 134}" y="9" width="114" height="24" fill="{RED}"/>'
        f'<text x="{W - 77}" y="25" text-anchor="middle" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{INK}" letter-spacing="1">WAR DEVIL</text>'
    )

    repo_rows = [
        (1.6, 164, ("ASL-translator/", "AgentDesk/", "Attendance-management-system/")),
        (1.75, 188, ("BharatNexus/", "Caelestia-desktop-clock/", "Grampanchayat-Expense-Tracker/")),
        (1.9, 212, ("Heart-Disease-Prediction/", "KumbhNet/", "Loan-management-System/")),
        (2.05, 236, ("Mohit-Bhole/", "PracticePrograms/", "Prometheus/")),
        (2.2, 260, ("RofiBasedPackageManager/", "Wallpapers-hyprland/", "caelestia-desktop-hud/")),
    ]

    lines = [
        (0.2, 76, f'{prompt}<tspan fill="{PAPER}">whoami</tspan>'),
        (0.6, 102, f'<tspan fill="{PAPER}">Mohit Bhole — 3rd year · Cyber Security · Linux &amp; ML</tspan>'),
        (1.2, 138, f'{prompt}<tspan fill="{PAPER}">ls ~/repos</tspan>'),
        (2.8, 296, f'{prompt}<tspan fill="{PAPER}">uname -a</tspan>'),
        (3.2, 322, f'<tspan fill="{PAPER}">Linux archlinux 6.12-zen #1 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux</tspan>'),
        (3.7, 358, f'{prompt}<tspan fill="{PAPER}">cat motto.txt</tspan>'),
        (4.1, 384, f'<tspan fill="{PAPER}">build → break → understand → fix  |  99% bug extermination rate</tspan>'),
    ]
    for delay, y, content in lines:
        body += (
            f'<text class="tstep" x="28" y="{y}" font-family="{FONT_M}" font-size="16" fill="{PAPER}" '
            f'style="animation-delay:{delay}s">{content}</text>'
        )

    for delay, y, cols in repo_rows:
        body += (
            f'<text class="tstep" y="{y}" font-family="{FONT_M}" font-size="15" fill="{PAPER}" '
            f'style="animation-delay:{delay}s">'
            f'<tspan x="28">{cols[0]}</tspan>'
            f'<tspan x="410">{cols[1]}</tspan>'
            f'<tspan x="792">{cols[2]}</tspan>'
            f'</text>'
        )

    # Active prompt + blinking cursor
    body += (
        f'<text class="tstep" x="28" y="408" font-family="{FONT_M}" font-size="16" fill="{PAPER}" '
        f'style="animation-delay:4.5s">{prompt}<tspan class="cur" fill="{RED}">█</tspan></text>'
    )
    write("terminal.svg", svg(W, H, body, extra_css=extra_css))


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1200, 170
    body = f'<rect width="{W}" height="{H}" fill="{INK}"/>'
    body += (
        f'<text x="605" y="95" font-family="{FONT_H}" font-size="52" fill="{DEEP}" text-anchor="middle" letter-spacing="5">99% BUG EXTERMINATION RATE.</text>'
        f'<text x="600" y="90" font-family="{FONT_H}" font-size="52" fill="{PAPER}" text-anchor="middle" letter-spacing="5">99% BUG EXTERMINATION RATE.</text>'
        f'<text x="600" y="128" font-family="{FONT_M}" font-size="17" font-weight="700" fill="{RED}" text-anchor="middle" letter-spacing="5">'
        f"KEEP BUILDING · KEEP BREAKING · KEEP SHIPPING</text>"
    )
    body += teeth(W, 0, 16, 28, up=False)
    body += teeth(W, H, 16, 28, up=True, cls="chain-r")
    write("footer.svg", svg(W, H, body))


if __name__ == "__main__":
    banner()
    typing()
    badge("rank", "DEVIL HUNTER", "3RD YEAR")
    badge("os", "DAILY DRIVER", "LINUX FANBOY")
    badge("location", "NASHIK", "INDIA")
    divider()
    for slug, en, jp in [
        ("contract", "CONTRACT", "契約"),
        ("terminal", "TERMINAL", "端末"),
        ("arsenal", "ARSENAL", "武器"),
        ("missions", "MISSIONS", "任務"),
        ("wallpapers", "WALLPAPER COLLECTION", "壁紙"),
        ("record", "BATTLE RECORD", "戦績"),
        ("chain", "THE CHAIN", "鎖"),
    ]:
        header(slug, en, jp)
    contract()
    terminal()
    footer()
    print("assets written to", os.path.abspath(OUT))
