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
<linearGradient id="skyFade" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0%" stop-color="{INK}"/>
  <stop offset="55%" stop-color="{INK}"/>
  <stop offset="100%" stop-color="#15151b"/>
</linearGradient>
<radialGradient id="owlAura" cx="50%" cy="42%" r="55%">
  <stop offset="0%" stop-color="{GOLD}" stop-opacity="0.16"/>
  <stop offset="55%" stop-color="{CRIMSON}" stop-opacity="0.09"/>
  <stop offset="100%" stop-color="{INK}" stop-opacity="0"/>
</radialGradient>
<linearGradient id="faceShade" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0%" stop-color="#dfd7ca"/>
  <stop offset="100%" stop-color="#a8a095"/>
</linearGradient>
"""
    body = f'<rect width="{W}" height="{H}" fill="url(#skyFade)"/>'

    # Diagonal manga rain streaks across the sky
    rain_lines = ""
    for rx in range(440, 1180, 38):
        rain_lines += f'<line x1="{rx}" y1="-40" x2="{rx - 105}" y2="{H + 40}" stroke="{PAPER}" stroke-width="1" opacity="0.08"/>'
    body += f'<g class="rain">{rain_lines}</g>'

    # Bomber planes & falling bombs/nukes in the background (preserving dark ink/paper/crimson palette)
    bombers = [
        (470, 56, 0.75, -14, 0.20),
        (585, 118, 0.58, -18, 0.16),
        (695, 44, 0.92, -12, 0.24),
        (1045, 58, 0.88, -16, 0.24),
        (1095, 148, 0.62, -12, 0.18),
        (730, 210, 0.55, -15, 0.15),
    ]
    for bx, by, sc, rot, op in bombers:
        body += (
            f'<g transform="translate({bx},{by}) scale({sc}) rotate({rot})" opacity="{op}" fill="{PAPER}">'
            f'<path d="M-28,0 L28,0 L32,3 L28,6 L-28,6 Z"/>'
            f'<path d="M-5,-20 L5,-20 L8,24 L-8,24 Z"/>'
            f'<path d="M-13,17 L13,17 L11,22 L-11,22 Z"/>'
            # Falling bombs/nukes beneath bomber
            f'<ellipse cx="-4" cy="34" rx="2.2" ry="5" fill="{CRIMSON}" opacity="0.9"/>'
            f'<ellipse cx="5" cy="44" rx="2" ry="4.5" fill="{PAPER}" opacity="0.8"/>'
            f'<ellipse cx="-2" cy="54" rx="1.8" ry="4" fill="{CRIMSON}" opacity="0.75"/>'
            f"</g>"
        )

    # Extra falling nuke silhouettes in mid-sky
    for nx, ny, sc, op in ((645, 92, 0.9, 0.22), (668, 128, 0.75, 0.18), (1030, 112, 0.85, 0.22), (1062, 186, 0.7, 0.18)):
        body += (
            f'<g transform="translate({nx},{ny}) scale({sc}) rotate(12)" opacity="{op}">'
            f'<polygon points="-3,-10 3,-10 0,-4" fill="{PAPER}"/>'
            f'<ellipse cx="0" cy="2" rx="3.2" ry="8" fill="{CRIMSON}"/>'
            f"</g>"
        )

    # Subtle crimson slash & aura behind the Owl + Yoru composition
    body += f'<polygon class="flick" points="705,{H} 985,0 1040,0 765,{H}" fill="{DEEP}" opacity="0.5"/>'
    body += f'<ellipse cx="895" cy="185" rx="200" ry="170" fill="url(#owlAura)"/>'

    # ── RIGHT SIDE ILLUSTRATION: War Devil Owl + Yoru / Asa Mitaka (from reference art) ──
    ox, oy = 895, 132
    body += (
        f'<g id="yoru-owl">'
        # 1. War Devil Owl (looming behind Yoru)
        f'<path d="M{ox - 128},{H} Q{ox - 124},{oy + 40} {ox - 88},{oy - 10} '
        f'Q{ox - 92},{oy - 68} {ox - 46},{oy - 96} Q{ox},{oy - 112} {ox + 46},{oy - 96} '
        f'Q{ox + 92},{oy - 68} {ox + 88},{oy - 10} Q{ox + 124},{oy + 40} {ox + 128},{H} Z" '
        f'fill="#16161c" stroke="{PAPER}" stroke-opacity="0.28" stroke-width="1.6"/>'
        # Shaggy owl brow & feather strokes
        f'<path d="M{ox - 54},{oy - 92} L{ox - 42},{oy - 72} M{ox - 20},{oy - 104} L{ox - 15},{oy - 80} '
        f'M{ox + 20},{oy - 104} L{ox + 15},{oy - 80} M{ox + 54},{oy - 92} L{ox + 42},{oy - 72}" '
        f'stroke="#2c2c38" stroke-width="3" stroke-linecap="round"/>'
        f'<path d="M{ox - 76},{oy - 16} Q{ox - 44},{oy - 48} {ox},{oy - 52} Q{ox + 44},{oy - 48} {ox + 76},{oy - 16}" '
        f'fill="none" stroke="#24242f" stroke-width="4" stroke-linecap="round"/>'
        # Huge wide-set neon-yellow owl eyes with crimson concentric Horsemen rings
        + horsemen_eye(ox - 40, oy - 48, 25, iris="#ffea00", ring=CRIMSON, pupil=INK)
        + horsemen_eye(ox + 40, oy - 48, 25, iris="#ffea00", ring=CRIMSON, pupil=INK)
        + f'<rect class="owl-lid" x="{ox - 70}" y="{oy - 76}" width="140" height="56" rx="20" fill="#16161c"/>'
        # Owl beak
        f'<polygon points="{ox - 8},{oy - 26} {ox + 8},{oy - 26} {ox},{oy - 6}" fill="#0a0a0e" stroke="{PAPER}" stroke-opacity="0.3" stroke-width="1.2"/>'
    )

    # 2. Yoru / Asa Mitaka in foreground (matching uploaded reference pose)
    yx, yy = 892, 238
    body += (
        # Back hair flowing to the right in the wind
        f'<path d="M{yx - 52},{yy - 24} Q{yx - 46},{yy - 82} {yx},{yy - 86} '
        f'Q{yx + 58},{yy - 86} {yx + 135},{yy - 18} Q{yx + 165},{yy + 24} {yx + 188},{yy + 92} '
        f'L{yx + 96},{H} L{yx - 68},{H} Q{yx - 64},{yy + 30} {yx - 52},{yy - 24} Z" '
        f'fill="#0c0c10" stroke="{PAPER}" stroke-opacity="0.22" stroke-width="1.2"/>'
        # Wind-swept hair highlights
        f'<path d="M{yx + 34},{yy - 64} Q{yx + 96},{yy - 32} {yx + 158},{yy + 42} '
        f'M{yx + 44},{yy - 42} Q{yx + 102},{yy - 8} {yx + 162},{yy + 68}" '
        f'fill="none" stroke="#282832" stroke-width="2.5" stroke-linecap="round"/>'
        # School uniform shoulders & white blouse + dark pinafore dress + ribbon tie
        f'<path d="M{yx - 58},{H} L{yx - 48},{yy + 62} Q{yx - 30},{yy + 48} {yx},{yy + 48} '
        f'Q{yx + 30},{yy + 48} {yx + 48},{yy + 62} L{yx + 58},{H} Z" fill="#cfc7ba"/>'
        f'<path d="M{yx - 44},{H} L{yx - 38},{yy + 58} L{yx - 18},{yy + 58} L{yx - 10},{yy + 92} '
        f'L{yx + 10},{yy + 92} L{yx + 18},{yy + 58} L{yx + 38},{yy + 58} L{yx + 44},{H} Z" fill="#15151b"/>'
        f'<polygon points="{yx - 8},{yy + 78} {yx + 8},{yy + 78} {yx + 12},{yy + 128} {yx},{yy + 136} {yx - 12},{yy + 128}" fill="#0a0a0d"/>'
        # Neck & face (tilted slightly forward)
        f'<rect x="{yx - 12}" y="{yy + 32}" width="24" height="28" fill="#a8a095"/>'
        f'<path d="M{yx - 36},{yy - 26} Q{yx - 38},{yy + 14} {yx - 18},{yy + 36} '
        f'Q{yx},{yy + 48} {yx + 18},{yy + 36} Q{yx + 38},{yy + 14} {yx + 36},{yy - 26} '
        f'Q{yx},{yy - 54} {yx - 36},{yy - 26} Z" fill="url(#faceShade)" stroke="#111" stroke-width="1.5"/>'
        # Yoru's crimson concentric Horsemen eyes
        f'<path d="M{yx - 28},{yy - 4} Q{yx - 18},{yy - 11} {yx - 8},{yy - 4} Q{yx - 18},{yy + 3} {yx - 28},{yy - 4} Z" fill="#1a0508"/>'
        f'<path d="M{yx + 8},{yy - 4} Q{yx + 18},{yy - 11} {yx + 28},{yy - 4} Q{yx + 18},{yy + 3} {yx + 8},{yy - 4} Z" fill="#1a0508"/>'
        + horsemen_eye(yx - 18, yy - 4, 5.2, iris=CRIMSON, ring="#ff5555", pupil=INK)
        + horsemen_eye(yx + 18, yy - 4, 5.2, iris=CRIMSON, ring="#ff5555", pupil=INK)
        # Yoru's iconic cross-shaped scar (nose bridge + left cheek)
        + f'<path d="M{yx - 29},{yy + 8} Q{yx},{yy + 6} {yx + 29},{yy + 10}" fill="none" stroke="{CRIMSON}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<path d="M{yx + 22},{yy - 12} L{yx + 15},{yy + 32}" fill="none" stroke="{CRIMSON}" stroke-width="2" stroke-linecap="round"/>'
        f'<path d="M{yx + 8},{yy + 20} L{yx + 26},{yy + 14}" fill="none" stroke="{CRIMSON}" stroke-width="1.5" stroke-linecap="round"/>'
        # Nose shadow & smirk
        f'<path d="M{yx - 2},{yy + 14} L{yx},{yy + 18} L{yx + 3},{yy + 16}" fill="none" stroke="#5a544c" stroke-width="1.4" stroke-linecap="round"/>'
        f'<path d="M{yx - 11},{yy + 26} Q{yx},{yy + 30} {yx + 12},{yy + 24}" fill="none" stroke="#18161a" stroke-width="2" stroke-linecap="round"/>'
        # Front bangs framing her face
        f'<path d="M{yx - 42},{yy - 34} Q{yx - 26},{yy - 76} {yx + 6},{yy - 74} Q{yx + 38},{yy - 72} {yx + 44},{yy - 24} '
        f'L{yx + 34},{yy - 14} Q{yx + 22},{yy - 44} {yx + 12},{yy - 16} L{yx + 4},{yy - 44} '
        f'L{yx - 6},{yy - 16} Q{yx - 18},{yy - 44} {yx - 28},{yy - 14} L{yx - 38},{yy - 20} Z" fill="#0c0c10"/>'
        # Flowing front hair strands across shoulders
        f'<path d="M{yx - 44},{yy - 10} Q{yx - 38},{yy + 62} {yx - 16},{H} M{yx + 42},{yy - 8} Q{yx + 56},{yy + 58} {yx + 92},{H}" '
        f'fill="none" stroke="#0c0c10" stroke-width="9" stroke-linecap="round"/>'
        f"</g>"
    )

    # Vertical kanji (War Devil)
    for i, ch in enumerate("戦争の悪魔"):
        body += (
            f'<text x="1152" y="{95 + i * 52}" font-family="{FONT_J}" font-size="40" font-weight="700" '
            f'fill="{PAPER}" opacity="0.85" text-anchor="middle">{ch}</text>'
        )

    # Clean left typography block (no owl behind text)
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
def _tech_icon(name, accent):
    """Crisp 24x24 centered SVG logo for each Arsenal item (drawn around 0,0)."""
    icons = {
        "C": f'<polygon points="0,-11 10,-5.5 10,5.5 0,11 -10,5.5 -10,-5.5" fill="{accent}"/><text y="4" text-anchor="middle" font-family="{FONT_M}" font-size="11" font-weight="800" fill="{INK}">C</text>',
        "C++": f'<polygon points="0,-11 10,-5.5 10,5.5 0,11 -10,5.5 -10,-5.5" fill="{accent}"/><text y="3.5" text-anchor="middle" font-family="{FONT_M}" font-size="8.5" font-weight="800" fill="#fff">C++</text>',
        "Java": f'<path d="M-5,-2 H5 V5 C5,8 -5,8 -5,5 Z" fill="none" stroke="{accent}" stroke-width="1.8"/><path d="M5,0 H7 C8.5,0 8.5,4 7,4 H5" fill="none" stroke="{accent}" stroke-width="1.5"/><path d="M-2,-5 Q0,-8 -2,-10 M2,-5 Q4,-8 2,-10" fill="none" stroke="{CRIMSON}" stroke-width="1.4" stroke-linecap="round"/>',
        "Python": f'<path d="M-7,-2 C-7,-9 0,-9 0,-9 H4 C7,-9 7,-5 7,-2 H-1 V0 H7 C7,5 4,9 0,9 H-4 C-7,9 -7,5 -7,2 Z" fill="none" stroke="{accent}" stroke-width="1.8"/><circle cx="-3" cy="-5" r="1.3" fill="{GOLD}"/><circle cx="3" cy="5" r="1.3" fill="{GOLD}"/>',
        "JS": f'<rect x="-10" y="-10" width="20" height="20" rx="2.5" fill="{accent}"/><text x="1" y="6" text-anchor="middle" font-family="{FONT_M}" font-size="10.5" font-weight="800" fill="{INK}">JS</text>',
        "TS": f'<rect x="-10" y="-10" width="20" height="20" rx="2.5" fill="{accent}"/><text x="1" y="6" text-anchor="middle" font-family="{FONT_M}" font-size="10.5" font-weight="800" fill="#fff">TS</text>',
        "HTML5": f'<polygon points="-9,-10 9,-10 7,8 0,11 -7,8" fill="{accent}"/><text y="4" text-anchor="middle" font-family="{FONT_M}" font-size="10" font-weight="800" fill="#fff">5</text>',
        "CSS3": f'<polygon points="-9,-10 9,-10 7,8 0,11 -7,8" fill="{accent}"/><text y="4" text-anchor="middle" font-family="{FONT_M}" font-size="10" font-weight="800" fill="#fff">3</text>',
        "Next.js": f'<circle r="10" fill="#000" stroke="{PAPER}" stroke-width="1.4"/><path d="M-4,5 V-5 L6,7" fill="none" stroke="{PAPER}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/><line x1="4" y1="-5" x2="4" y2="1" stroke="{PAPER}" stroke-width="1.8" stroke-linecap="round"/>',
        "React": f'<circle r="2.2" fill="{accent}"/><ellipse rx="10" ry="4" fill="none" stroke="{accent}" stroke-width="1.4"/><ellipse rx="10" ry="4" fill="none" stroke="{accent}" stroke-width="1.4" transform="rotate(60)"/><ellipse rx="10" ry="4" fill="none" stroke="{accent}" stroke-width="1.4" transform="rotate(-60)"/>',
        "Tailwind": f'<path d="M-9,-2 Q-4,-8 0,-2 T9,-2 M-9,4 Q-4,-2 0,4 T9,4" fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round"/>',
        "Node.js": f'<polygon points="0,-11 10,-5.5 10,5.5 0,11 -10,5.5 -10,-5.5" fill="none" stroke="{accent}" stroke-width="2"/><text y="3.5" text-anchor="middle" font-family="{FONT_M}" font-size="8.5" font-weight="800" fill="{accent}">JS</text>',
        "Linux": f'<ellipse cx="0" cy="2" rx="6.5" ry="8" fill="{PAPER}"/><circle cx="0" cy="-5" r="4.5" fill="#222" stroke="{PAPER}" stroke-width="1"/><polygon points="-2,-4 2,-4 0,-1" fill="{accent}"/><ellipse cx="-3" cy="9" rx="3" ry="1.5" fill="{accent}"/><ellipse cx="3" cy="9" rx="3" ry="1.5" fill="{accent}"/>',
        "Arch": f'<path d="M0,-10 L9,9 Q3,5 0,6 Q-3,5 -9,9 Z" fill="{accent}"/><polygon points="0,0 -2.5,5.5 2.5,5.5" fill="{CARD}"/>',
        "Bash": f'<rect x="-10" y="-8" width="20" height="16" rx="2" fill="none" stroke="{accent}" stroke-width="1.8"/><path d="M-6,-3 L-2,0 L-6,3 M0,3 H5" fill="none" stroke="{accent}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
        "Git": f'<line x1="-5" y1="-7" x2="-5" y2="7" stroke="{accent}" stroke-width="2"/><path d="M-5,-2 Q4,-2 4,4" fill="none" stroke="{accent}" stroke-width="2"/><circle cx="-5" cy="-7" r="2.3" fill="{accent}"/><circle cx="-5" cy="7" r="2.3" fill="{accent}"/><circle cx="4" cy="4" r="2.3" fill="{accent}"/>',
        "GitHub": f'<path d="M0,-10 C-6,-10 -10,-5.5 -10,0.5 C-10,5 -7,8.8 -3,10 V7 C-5,7.4 -5.8,5.8 -6,5.2 C-6.3,4.5 -7,4.2 -7,4.2 C-7.7,3.7 -6.9,3.7 -6.9,3.7 C-6.1,3.8 -5.6,4.6 -5.6,4.6 C-4.9,5.8 -3.8,5.5 -3,5.3 C-2.9,4.7 -2.6,4.2 -2.3,4 C-4.5,3.7 -6.8,2.9 -6.8,-0.8 C-6.8,-1.9 -6.4,-2.8 -5.7,-3.5 C-5.8,-3.8 -6.2,-4.9 -5.6,-6.4 C-5.6,-6.4 -4.7,-6.7 -2.7,-5.3 C-1.9,-5.5 -1,-5.6 0,-5.6 C1,-5.6 1.9,-5.5 2.7,-5.3 C4.7,-6.7 5.6,-6.4 5.6,-6.4 C6.2,-4.9 5.8,-3.8 5.7,-3.5 C6.4,-2.8 6.8,-1.9 6.8,-0.8 C6.8,2.9 4.5,3.7 2.3,4 C2.7,4.3 3,5 3,6 V10 C7,8.8 10,5 10,0.5 C10,-5.5 6,-10 0,-10 Z" fill="{accent}"/>',
        "VS Code": f'<path d="M4,-9 L10,-6 V6 L4,9 L-8,-1 L-5,-4 L4,3 V-3 L-5,4 L-8,1 Z" fill="{accent}"/>',
        "Neovim": f'<polygon points="-8,-9 -3,-9 -3,9 -8,9" fill="#57A143"/><polygon points="3,-9 8,-9 8,9 3,9" fill="#2396F3"/><polygon points="-8,-9 -3,-9 8,9 3,9" fill="#81C784"/>',
        "Docker": f'<path d="M-9,1 H9 C9,6 4,8 -1,8 C-6,8 -9,5 -9,1 Z" fill="{accent}"/><rect x="-6" y="-4" width="3.5" height="3.5" fill="{accent}"/><rect x="-1.5" y="-4" width="3.5" height="3.5" fill="{accent}"/><rect x="3" y="-4" width="3.5" height="3.5" fill="{accent}"/><rect x="-1.5" y="-8.5" width="3.5" height="3.5" fill="{accent}"/>',
        "MongoDB": f'<path d="M0,-10 C5,-5 6,2 0,9 C-6,2 -5,-5 0,-10 Z" fill="{accent}"/><line x1="0" y1="-2" x2="0" y2="10" stroke="{CARD}" stroke-width="1.4"/>',
        "Postgres": f'<circle cx="0" cy="-1" r="7.5" fill="none" stroke="{accent}" stroke-width="2"/><path d="M-4,-2 Q0,-6 4,-2 M2,4 Q6,8 3,10" fill="none" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/>',
        "Qt": f'<polygon points="-9,-8 6,-8 9,-5 9,8 -6,8 -9,5" fill="{accent}"/><text y="3.5" text-anchor="middle" font-family="{FONT_M}" font-size="9.5" font-weight="800" fill="{INK}">Qt</text>',
        "TensorFlow": f'<polygon points="0,-10 9,-5 9,0 3,-3.5 3,8 -1,10 -1,-3.5 -9,1 -9,-5" fill="{accent}"/>',
    }
    return icons.get(name, f'<circle r="6" fill="{accent}"/>')


def arsenal():
    """Self-hosted Yoru-themed Arsenal grid with vector tech logos."""
    W, H = 1200, 216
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
    ch = 78

    for r_idx, items in enumerate(rows):
        y = 22 + r_idx * (ch + 16)
        for c_idx, (name, accent) in enumerate(items):
            x = pad_x + c_idx * (cw + gap)
            cx = x + cw / 2
            body += (
                f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="{ch}" rx="3" fill="{CARD}" stroke="{CRIMSON}" stroke-opacity="0.45" stroke-width="1"/>'
                f'<rect x="{x:.1f}" y="{y}" width="{cw:.1f}" height="3" rx="1" fill="{accent}"/>'
                f'<g transform="translate({cx:.1f},{y + 31}) scale(1.35)">{_tech_icon(name, accent)}</g>'
                f'<text x="{cx:.1f}" y="{y + 66}" text-anchor="middle" font-family="{FONT_M}" font-size="11.5" font-weight="700" fill="{PAPER}">{html.escape(name)}</text>'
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
