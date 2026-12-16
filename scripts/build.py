"""Generates the Yoru (War Devil) themed SVG assets for the profile README."""
import html
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
os.makedirs(OUT, exist_ok=True)

# Yoru (War Devil) palette: pitch ink, crimson scar, Horsemen gold-amber, manga bone
INK = "#09090b"
CARD = "#111115"
CRIMSON = "#d92128"
DEEP = "#7a0e16"
GOLD = "#f5b82e"
PAPER = "#efe6d5"

FONT_H = "Impact, 'Arial Black', 'Helvetica Neue', Arial, sans-serif"
FONT_M = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Courier New',monospace"
FONT_J = "'Hiragino Kaku Gothic ProN','Yu Gothic','Noto Sans JP','Noto Sans CJK JP','Meiryo',sans-serif"

CSS = """
<style>
.flick{animation:flick 3.6s steps(1,end) infinite}
@keyframes flick{0%,100%{opacity:.92}46%{opacity:.92}48%{opacity:.3}50%{opacity:.92}52%{opacity:.45}54%{opacity:.92}}
.epulse{animation:epulse 2.8s ease-in-out infinite}
@keyframes epulse{0%,100%{opacity:.85;transform:scale(1)}50%{opacity:1;transform:scale(1.03)}}
.rain{animation:rain 1.8s linear infinite}
@keyframes rain{from{transform:translate(0,0)}to{transform:translate(-18px,36px)}}
.owl{animation:owlBob 3.4s ease-in-out infinite}
@keyframes owlBob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}
.owl-lid{animation:owlBlink 5s steps(1,end) infinite}
@keyframes owlBlink{0%,92%,100%{opacity:0}94%,97%{opacity:1}}
</style>
"""


def horsemen_eye(cx, cy, r, iris=GOLD, ring=CRIMSON, pupil=INK):
    """Yoru / War Devil concentric ringed Horsemen eye."""
    return (
        f'<g class="epulse" style="transform-origin:{cx}px {cy}px">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{iris}" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r * 0.78:.1f}" fill="none" stroke="{ring}" stroke-width="{max(1.5, r * 0.08):.1f}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r * 0.56:.1f}" fill="none" stroke="{INK}" stroke-width="{max(1.2, r * 0.06):.1f}" opacity="0.85"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r * 0.36:.1f}" fill="{ring}"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r * 0.19:.1f}" fill="{pupil}"/>'
        f'<circle cx="{cx - r * 0.28:.1f}" cy="{cy - r * 0.28:.1f}" r="{max(2, r * 0.11):.1f}" fill="#ffffff" opacity="0.85"/>'
        f"</g>"
    )


def blade_trim(width, y, up=False):
    """Sleek weaponized spine-blade border along y."""
    step = 48
    h = 10
    tip = y - h if up else y + h
    base = y + 3 if up else y - 3
    d = f"M0,{base}"
    for x in range(0, width, step):
        d += f" L{x + step * 0.65:.1f},{base} L{x + step * 0.85:.1f},{tip} L{x + step},{base}"
    d += f" L{width},{base} Z"
    return f'<path d="{d}" fill="{CRIMSON}" opacity="0.9"/>'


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
<pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse">
  <circle cx="6" cy="6" r="1.9" fill="{CRIMSON}"/>
</pattern>
<linearGradient id="fade" x1="1" y1="0" x2="0" y2="0">
  <stop offset="0" stop-color="#fff" stop-opacity="0.45"/>
  <stop offset="0.65" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<mask id="halftone"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
<radialGradient id="eyeGlow" cx="50%" cy="50%" r="55%">
  <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.32"/>
  <stop offset="55%" stop-color="{CRIMSON}" stop-opacity="0.14"/>
  <stop offset="100%" stop-color="{INK}" stop-opacity="0"/>
</radialGradient>
<radialGradient id="irisGrad" cx="50%" cy="50%" r="55%">
  <stop offset="0%" stop-color="{GOLD}"/>
  <stop offset="65%" stop-color="#e07b1a"/>
  <stop offset="100%" stop-color="{CRIMSON}"/>
</radialGradient>
"""
    body = f'<rect width="{W}" height="{H}" fill="{INK}"/>'
    body += f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#halftone)"/>'

    # Diagonal manga rain streaks on the right
    rain_lines = ""
    for rx in range(660, 1180, 42):
        rain_lines += f'<line x1="{rx}" y1="-40" x2="{rx - 95}" y2="{H + 40}" stroke="{PAPER}" stroke-width="1" opacity="0.09"/>'
    body += f'<g class="rain">{rain_lines}</g>'

    # Subtle bomber silhouettes (Yoru + Owl reference)
    for bx, by, sc in ((735, 62, 0.9), (985, 48, 0.72), (1055, 112, 0.55)):
        body += (
            f'<g transform="translate({bx},{by}) scale({sc}) rotate(-14)" opacity="0.28" fill="{PAPER}">'
            f'<path d="M-26,0 L26,0 L30,3 L26,6 L-26,6 Z"/>'
            f'<path d="M-4,-18 L4,-18 L7,22 L-7,22 Z"/>'
            f'<path d="M-12,16 L12,16 L10,21 L-10,21 Z"/>'
            f"</g>"
        )

    # Crimson slash behind Yoru's eyes
    body += f'<polygon class="flick" points="695,{H} 990,0 1045,0 755,{H}" fill="{DEEP}" opacity="0.65"/>'

    # Ambient eye glow
    body += f'<ellipse cx="890" cy="200" rx="220" ry="135" fill="url(#eyeGlow)"/>'

    # Yoru's twin concentric Horsemen eyes (golden-amber + crimson rings)
    # Left eye (slightly angled almond frame)
    for cx, cy in ((808, 198), (976, 198)):
        body += (
            f'<path d="M{cx - 64},{cy} Q{cx},{cy - 54} {cx + 64},{cy} Q{cx},{cy + 52} {cx - 64},{cy} Z" '
            f'fill="#160709" stroke="{PAPER}" stroke-width="2.5" opacity="0.95"/>'
        )
        body += horsemen_eye(cx, cy, 42, iris="url(#irisGrad)", ring=CRIMSON, pupil=INK)

    # Yoru's iconic cross-shaped facial scar (nose bridge + left cheek slash)
    body += (
        f'<g stroke="{CRIMSON}" stroke-linecap="round">'
        f'<path d="M742,238 Q845,232 948,238 L1046,246" fill="none" stroke-width="5" opacity="0.95"/>'
        f'<path d="M976,144 L962,318" fill="none" stroke-width="4.5" opacity="0.9"/>'
        f'<path d="M944,274 L988,256" fill="none" stroke-width="3" opacity="0.85"/>'
        f"</g>"
    )

    # Vertical kanji (War Devil)
    for i, ch in enumerate("戦争の悪魔"):
        body += (
            f'<text x="1152" y="{95 + i * 52}" font-family="{FONT_J}" font-size="40" font-weight="700" '
            f'fill="{PAPER}" opacity="0.85" text-anchor="middle">{ch}</text>'
        )

    # Left typography block
    body += (
        f'<rect x="56" y="48" width="156" height="30" fill="{CRIMSON}"/>'
        f'<rect x="56" y="75" width="156" height="3" fill="{GOLD}"/>'
        f'<text x="68" y="70" font-family="{FONT_M}" font-size="17" font-weight="700" fill="{PAPER}" letter-spacing="3">WAR DEVIL</text>'
    )
    for txt, y in (("MOHIT", 175), ("BHOLE", 268)):
        body += (
            f'<text x="62" y="{y + 5}" font-family="{FONT_H}" font-size="104" fill="{DEEP}" letter-spacing="4">{txt}</text>'
            f'<text x="56" y="{y}" font-family="{FONT_H}" font-size="104" fill="{PAPER}" letter-spacing="4">{txt}</text>'
        )
    # Animated War Devil Owl perched on top of MOHIT
    ox, oy = 338, 94
    body += (
        f'<g class="owl" transform-origin="{ox}px {oy}px">'
        # Tail & dark feathered body
        f'<path d="M{ox - 12},{oy - 2} L{ox - 24},{oy + 18} L{ox - 6},{oy + 12} Z" fill="#18181f" stroke="{PAPER}" stroke-opacity="0.35" stroke-width="1"/>'
        f'<ellipse cx="{ox}" cy="{oy - 24}" rx="25" ry="28" fill="#18181f" stroke="{PAPER}" stroke-opacity="0.45" stroke-width="1.5"/>'
        # Wing feathers
        f'<path d="M{ox - 22},{oy - 26} Q{ox - 28},{oy - 6} {ox - 12},{oy + 2} Q{ox - 4},{oy - 14} {ox - 14},{oy - 30} Z" fill="#111116" stroke="{CRIMSON}" stroke-opacity="0.6" stroke-width="1.2"/>'
        f'<path d="M{ox + 22},{oy - 26} Q{ox + 28},{oy - 6} {ox + 12},{oy + 2} Q{ox + 4},{oy - 14} {ox + 14},{oy - 30} Z" fill="#111116" stroke="{CRIMSON}" stroke-opacity="0.6" stroke-width="1.2"/>'
        # Owl head & ear tufts
        f'<circle cx="{ox}" cy="{oy - 48}" r="21" fill="#1d1d25" stroke="{PAPER}" stroke-opacity="0.5" stroke-width="1.5"/>'
        f'<polygon points="{ox - 18},{oy - 58} {ox - 24},{oy - 72} {ox - 8},{oy - 64}" fill="#1d1d25"/>'
        f'<polygon points="{ox + 18},{oy - 58} {ox + 24},{oy - 72} {ox + 8},{oy - 64}" fill="#1d1d25"/>'
        # Huge glowing Horsemen owl eyes
        + horsemen_eye(ox - 8, oy - 48, 8.5, iris=GOLD, ring=CRIMSON, pupil=INK)
        + horsemen_eye(ox + 8, oy - 48, 8.5, iris=GOLD, ring=CRIMSON, pupil=INK)
        # Blink eyelids
        + f'<rect class="owl-lid" x="{ox - 18}" y="{oy - 58}" width="36" height="20" rx="6" fill="#1d1d25"/>'
        # Beak & talons gripping MOHIT
        f'<polygon points="{ox - 3},{oy - 42} {ox + 3},{oy - 42} {ox},{oy - 35}" fill="{GOLD}"/>'
        f'<path d="M{ox - 10},{oy - 1} L{ox - 13},{oy + 5} M{ox - 8},{oy - 1} L{ox - 8},{oy + 6} M{ox + 8},{oy - 1} L{ox + 8},{oy + 6} M{ox + 10},{oy - 1} L{ox + 13},{oy + 5}" stroke="{GOLD}" stroke-width="2" stroke-linecap="round"/>'
        f"</g>"
    )
    body += (
        f'<text x="58" y="322" font-family="{FONT_M}" font-size="19" font-weight="700" fill="{GOLD}" letter-spacing="4">'
        f"SYSTEMS · LINUX · ML</text>"
    )

    # Top and bottom weaponized spine-blade trim
    body += f'<rect x="0" y="0" width="{W}" height="4" fill="{CRIMSON}"/>'
    body += f'<rect x="0" y="{H - 4}" width="{W}" height="4" fill="{CRIMSON}"/>'
    body += blade_trim(W, 4, up=False)
    body += blade_trim(W, H - 4, up=True)
    write("banner.svg", svg(W, H, body, defs))


# ---------------------------------------------------------------- typing animation
def typing():
    """Self-hosted animated tagline."""
    W, H = 720, 44
    lines = [
        "Devil hunter. Bug hunter.",
        "Cyber Security x Linux x Systems x ML",
        "Linux fanboy. Asa Mitaka.",
        "Learning by doing, breaking, improving.",
    ]
    dur = 16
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
            f'font-family="{FONT_M}" font-size="22" font-weight="700" fill="{GOLD}" '
            f'style="animation-delay:{delay}s">{esc}</text>'
        )
    write("typing.svg", svg(W, H, body, extra_css=extra_css))


# ---------------------------------------------------------------- badges
def badge(slug, left, right):
    """Self-hosted for-the-badge style SVG in Yoru's palette."""
    lw = max(72, len(left) * 11 + 24)
    rw = max(72, len(right) * 11 + 24)
    W, H = lw + rw, 30
    body = (
        f'<rect width="{lw}" height="{H}" fill="{CARD}"/>'
        f'<rect x="{lw}" width="{rw}" height="{H}" fill="{CRIMSON}"/>'
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="none" stroke="{GOLD}" stroke-opacity="0.45" stroke-width="1"/>'
        f'<text x="{lw / 2}" y="20" text-anchor="middle" font-family="{FONT_M}" '
        f'font-size="12" font-weight="700" fill="{PAPER}" letter-spacing="1.5">{html.escape(left)}</text>'
        f'<text x="{lw + rw / 2}" y="20" text-anchor="middle" font-family="{FONT_M}" '
        f'font-size="12" font-weight="700" fill="{PAPER}" letter-spacing="1.5">{html.escape(right)}</text>'
    )
    write(f"badge-{slug}.svg", svg(W, H, body))


# ---------------------------------------------------------------- divider
def divider():
    """Yoru scar & Horsemen eye divider."""
    W, H = 1200, 34
    body = f'<rect width="{W}" height="{H}" fill="none"/>'
    body += f'<line x1="0" y1="17" x2="555" y2="17" stroke="{CRIMSON}" stroke-width="3"/>'
    body += f'<line x1="645" y1="17" x2="{W}" y2="17" stroke="{CRIMSON}" stroke-width="3"/>'
    body += f'<line x1="0" y1="21" x2="545" y2="21" stroke="{GOLD}" stroke-width="1" opacity="0.6"/>'
    body += f'<line x1="655" y1="21" x2="{W}" y2="21" stroke="{GOLD}" stroke-width="1" opacity="0.6"/>'
    body += horsemen_eye(600, 17, 14, iris=GOLD, ring=CRIMSON, pupil=INK)
    write("divider.svg", svg(W, H, body))


# ---------------------------------------------------------------- section headers
def header(slug, en, jp):
    W, H = 1200, 70
    body = f'<rect width="{W}" height="{H}" fill="{INK}"/>'
    body += f'<polygon points="0,0 232,0 196,{H} 0,{H}" fill="{CRIMSON}"/>'
    body += f'<line x1="232" y1="0" x2="196" y2="{H}" stroke="{GOLD}" stroke-width="2.5"/>'
    body += (
        f'<text x="30" y="49" font-family="{FONT_J}" font-size="36" font-weight="900" fill="{PAPER}">{jp}</text>'
        f'<text x="262" y="49" font-family="{FONT_H}" font-size="38" fill="{PAPER}" letter-spacing="7">{en}</text>'
    )
    body += horsemen_eye(W - 44, 35, 16, iris=GOLD, ring=CRIMSON, pupil=INK)
    body += f'<rect x="0" y="{H - 3}" width="{W}" height="3" fill="{CRIMSON}"/>'
    write(f"h-{slug}.svg", svg(W, H, body))


# ---------------------------------------------------------------- contract card
def contract():
    W, H = 1200, 368
    rows = [
        ("NAME", "Mohit Bhole"),
        ("RANK", "3rd year"),
        ("DEPARTMENT", "Cyber Security"),
        ("TRAINING", "Machine Learning"),
        ("DAILY DRIVER", "Arch btw"),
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
    body += f'<rect x="22" y="22" width="{W - 44}" height="{H - 44}" fill="none" stroke="{CRIMSON}" stroke-width="2" stroke-dasharray="10 6"/>'
    body += f'<rect x="8" y="8" width="{W - 16}" height="64" fill="{INK}"/>'
    body += (
        f'<text x="50" y="54" font-family="{FONT_H}" font-size="34" fill="{PAPER}" letter-spacing="6">DEVIL HUNTER CONTRACT</text>'
        f'<text x="{W - 50}" y="54" font-family="{FONT_J}" font-size="34" font-weight="900" fill="{GOLD}" text-anchor="end">契約書</text>'
    )
    y = 118
    for label, val in rows:
        body += (
            f'<text x="60" y="{y}" font-family="{FONT_M}" font-size="19" font-weight="700" fill="{DEEP}" letter-spacing="2">{label}</text>'
            f'<line x1="{60 + len(label) * 15 + 12}" y1="{y - 5}" x2="318" y2="{y - 5}" stroke="{INK}" stroke-width="1" stroke-dasharray="2 5" opacity="0.5"/>'
            f'<text x="330" y="{y}" font-family="{FONT_M}" font-size="21" fill="{INK}">{html.escape(val)}</text>'
        )
        y += 33
    # Yoru Horsemen Eye + Approved Stamp
    body += (
        f'<g transform="rotate(-14 1030 210)" opacity="0.88">'
        f'<circle cx="1030" cy="210" r="82" fill="none" stroke="{CRIMSON}" stroke-width="6"/>'
        f'<circle cx="1030" cy="210" r="68" fill="none" stroke="{CRIMSON}" stroke-width="2"/>'
        f'<circle cx="1030" cy="210" r="54" fill="none" stroke="{GOLD}" stroke-width="1.5" opacity="0.7"/>'
        f'<text x="1030" y="207" font-family="{FONT_H}" font-size="30" fill="{CRIMSON}" text-anchor="middle" letter-spacing="3">APPROVED</text>'
        f'<text x="1030" y="243" font-family="{FONT_J}" font-size="30" font-weight="900" fill="{CRIMSON}" text-anchor="middle">承認</text>'
        f"</g>"
    )
    body += (
        f'<line x1="780" y1="330" x2="1120" y2="330" stroke="{INK}" stroke-width="2"/>'
        f'<text x="950" y="324" font-family="Georgia, \'Times New Roman\', serif" font-size="28" font-style="italic" fill="{INK}" text-anchor="middle">Mohit Bhole</text>'
    )
    write("contract.svg", svg(W, H, body, defs))


# ---------------------------------------------------------------- terminal
def terminal():
    """Animated Yoru-themed terminal as username asamitaka."""
    W, H = 1200, 420
    extra_css = (
        ".tstep{opacity:0;animation:trev 0.4s ease-out forwards}"
        "@keyframes trev{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:translateY(0)}}"
        ".cur{animation:blink 1s steps(1,end) infinite}"
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
    )
    prompt = (
        f'<tspan fill="{GOLD}" font-weight="700">asamitaka@archlinux</tspan>'
        f'<tspan fill="{PAPER}">:~</tspan>'
        f'<tspan fill="{CRIMSON}" font-weight="700">$ </tspan>'
    )

    body = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" fill="{INK}" stroke="{CRIMSON}" stroke-width="2"/>'
    body += f'<rect x="0" y="0" width="7" height="{H}" fill="{CRIMSON}"/>'
    body += (
        f'<rect x="2" y="2" width="{W - 4}" height="38" fill="{CARD}"/>'
        f'<line x1="2" y1="40" x2="{W - 2}" y2="40" stroke="{CRIMSON}" stroke-opacity="0.45" stroke-width="1"/>'
        f'<circle cx="28" cy="21" r="6" fill="{CRIMSON}"/>'
        f'<circle cx="48" cy="21" r="6" fill="{GOLD}"/>'
        f'<circle cx="68" cy="21" r="6" fill="{PAPER}" opacity="0.8"/>'
        f'<text x="600" y="26" text-anchor="middle" font-family="{FONT_M}" font-size="14" font-weight="700" fill="{PAPER}" letter-spacing="2">asamitaka@archlinux — zsh</text>'
        f'<rect x="{W - 134}" y="9" width="114" height="24" fill="{CRIMSON}"/>'
        f'<text x="{W - 77}" y="25" text-anchor="middle" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{PAPER}" letter-spacing="1">WAR DEVIL</text>'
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
        (0.6, 102, f'<tspan fill="{PAPER}">Mohit Bhole</tspan>'),
        (1.2, 138, f'{prompt}<tspan fill="{PAPER}">ls ~/repos</tspan>'),
        (2.8, 296, f'{prompt}<tspan fill="{PAPER}">uname -a</tspan>'),
        (3.2, 322, f'<tspan fill="{PAPER}">Linux archlinux 6.12-zen #1 SMP PREEMPT_DYNAMIC x86_64 GNU/Linux</tspan>'),
        (3.7, 358, f'{prompt}<tspan fill="{PAPER}">cat motto.txt</tspan>'),
        (4.1, 384, f'<tspan fill="{PAPER}">Live freely, death is better than being slave to a system</tspan>'),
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
            f"</text>"
        )

    body += (
        f'<text class="tstep" x="28" y="408" font-family="{FONT_M}" font-size="16" fill="{PAPER}" '
        f'style="animation-delay:4.5s">{prompt}<tspan class="cur" fill="{GOLD}">█</tspan></text>'
    )
    write("terminal.svg", svg(W, H, body, extra_css=extra_css))


# ---------------------------------------------------------------- arsenal
def arsenal():
    """Self-hosted Yoru-themed Arsenal grid (replaces external skillicons.dev)."""
    W, H = 1200, 176
    rows = [
        [
            ("C", "#A8B9CC"), ("C++", "#00599C"), ("Java", "#ED8B00"), ("Python", "#3776AB"),
            ("JS", "#F7DF1E"), ("TS", "#3178C6"), ("HTML5", "#E34F26"), ("CSS3", "#1572B6"),
            ("Next.js", "#EFE6D5"), ("React", "#61DAFB"), ("Tailwind", "#06B6D4"), ("Node.js", "#339933"),
        ],
        [
            ("Linux", "#FCC624"), ("Arch", "#1793D1"), ("Bash", "#4EAA25"), ("Git", "#F05032"),
            ("GitHub", "#EFE6D5"), ("VS Code", "#007ACC"), ("Neovim", "#57A143"), ("Docker", "#2496ED"),
            ("MongoDB", "#47A248"), ("Postgres", "#4169E1"), ("Qt", "#41CD52"), ("TensorFlow", "#FF6F00"),
        ],
    ]
    body = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" fill="{INK}" stroke="{CRIMSON}" stroke-width="1.5"/>'
    body += f'<rect x="0" y="0" width="6" height="{H}" fill="{CRIMSON}"/>'

    pad_x = 24
    gap = 10
    cols = 12
    cw = (W - pad_x * 2 - gap * (cols - 1)) / cols
    ch = 58

    for r_idx, items in enumerate(rows):
        y = 22 + r_idx * (ch + 16)
        for c_idx, (name, accent) in enumerate(items):
            x = pad_x + c_idx * (cw + gap)
            body += (
                f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="3" fill="{CARD}" stroke="{CRIMSON}" stroke-opacity="0.45" stroke-width="1"/>'
                f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="4" rx="1" fill="{accent}"/>'
                f'<circle cx="{x + cw / 2:.1f}" cy="{y + 23}" r="5" fill="{accent}"/>'
                f'<text x="{x + cw / 2:.1f}" y="{y + 45}" text-anchor="middle" font-family="{FONT_M}" font-size="11.5" font-weight="700" fill="{PAPER}">{html.escape(name)}</text>'
            )
    write("arsenal.svg", svg(W, H, body))


# ---------------------------------------------------------------- footer
def footer():
    W, H = 1200, 170
    body = f'<rect width="{W}" height="{H}" fill="{INK}"/>'
    body += horsemen_eye(110, 85, 32, iris=GOLD, ring=CRIMSON, pupil=INK)
    body += horsemen_eye(W - 110, 85, 32, iris=GOLD, ring=CRIMSON, pupil=INK)
    body += (
        f'<text x="605" y="95" font-family="{FONT_H}" font-size="50" fill="{DEEP}" text-anchor="middle" letter-spacing="5">99% BUG EXTERMINATION RATE.</text>'
        f'<text x="600" y="90" font-family="{FONT_H}" font-size="50" fill="{PAPER}" text-anchor="middle" letter-spacing="5">99% BUG EXTERMINATION RATE.</text>'
        f'<text x="600" y="128" font-family="{FONT_M}" font-size="17" font-weight="700" fill="{GOLD}" text-anchor="middle" letter-spacing="5">'
        f"KEEP BUILDING · KEEP BREAKING · KEEP SHIPPING</text>"
    )
    body += f'<rect x="0" y="0" width="{W}" height="4" fill="{CRIMSON}"/>'
    body += f'<rect x="0" y="{H - 4}" width="{W}" height="4" fill="{CRIMSON}"/>'
    body += blade_trim(W, 4, up=False)
    body += blade_trim(W, H - 4, up=True)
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
        ("arsenal", "ARSENAL", "武器"),
        ("missions", "MISSIONS", "任務"),
        ("wallpapers", "WALLPAPER COLLECTION", "壁紙"),
        ("record", "BATTLE RECORD", "戦績"),
        ("chain", "THE CHAIN", "鎖"),
    ]:
        header(slug, en, jp)
    contract()
    arsenal()
    terminal()
    footer()
    print("assets written to", os.path.abspath(OUT))
