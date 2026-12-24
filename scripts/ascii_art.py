"""Renders the 4 chosen ASCII pieces directly from Mohit-Bhole/fastfetch-atelier as a crisp 2x2 Yoru SVG."""
import html
import json
import os
import re
import urllib.parse
import urllib.request

USERNAME = os.environ.get("GITHUB_ACTOR", "Mohit-Bhole")
REPO = "fastfetch-atelier"
SITE_URL = "https://mohit-bhole.github.io/fastfetch-atelier/"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
README_PATH = os.path.join(HERE, "..", "README.md")
os.makedirs(OUT, exist_ok=True)

START_MARKER = "<!-- ASCII:START -->"
END_MARKER = "<!-- ASCII:END -->"

INK, CARD, CRIMSON, DEEP, GOLD, PAPER, MUTED = (
    "#09090B", "#111115", "#D92128", "#7A0E16", "#F5B82E", "#EFE6D5", "#8C8478",
)
FONT_M = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Courier New',monospace"
FONT_S = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"

TEXT_EXTS = (".txt", ".ans", ".ascii", ".art")
EXCLUDE_NAMES = ("readme", "license", "requirements", "robots", "changelog", "contributing", "todo", "cname")
ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def api_get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mohit-Bhole-Profile"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def raw_get_text(branch, path):
    quoted = urllib.parse.quote(path)
    url = f"https://raw.githubusercontent.com/{USERNAME}/{REPO}/{branch}/{quoted}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mohit-Bhole-Profile"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _is_valid_ascii_name(path):
    stem = os.path.splitext(os.path.basename(path).lower())[0]
    return stem not in EXCLUDE_NAMES


def fetch_ascii_files():
    repo_info = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}")
    branch = repo_info.get("default_branch", "main")
    tree = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}/git/trees/{branch}?recursive=1")
    blobs = [item["path"] for item in tree.get("tree", []) if item.get("type") == "blob"]

    txt_in_ascii = sorted(
        p for p in blobs
        if "ascii" in p.lower()
        and p.lower().endswith(TEXT_EXTS)
        and _is_valid_ascii_name(p)
    )
    if txt_in_ascii:
        print(f"ascii source files found: {len(txt_in_ascii)} (sample: {txt_in_ascii[:6]})")
        return branch, txt_in_ascii

    txt_any = sorted(
        p for p in blobs
        if p.lower().endswith((".ans", ".ascii", ".art"))
        or (p.lower().endswith(".txt") and any(d in p.lower() for d in ("/art/", "/logo", "/logos/")) and _is_valid_ascii_name(p))
    )
    print(f"ascii fallback files found: {len(txt_any)}")
    return branch, txt_any


def _clean_lines(raw):
    text = ANSI_RE.sub("", raw)
    # Remove any fastfetch/shell color placeholders like $1, $2
    text = re.sub(r"\$[0-9]", "", text)
    lines = [ln.rstrip() for ln in text.splitlines()]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _pick_four_ascii(branch, paths):
    """Matches the 4 exact requested ASCII pieces from fastfetch-atelier:
    1. adelie (Linux penguin: 'refined.' / 'reliable.' / 'ready.')
    2. hourglass (narrow-waist grid/braille/block hourglass)
    3. crescent ring (hollow arc made of 'o' and '0' only — NOT fedora)
    4. arch triangle (exact arch / archlinux / arch-small — NOT anarchy)
    """
    loaded = []
    for p in paths:
        try:
            lines = _clean_lines(raw_get_text(branch, p))
            if lines:
                loaded.append((p, lines, "\n".join(lines)))
        except Exception as exc:
            print(f"warning: could not read {p}: {exc}")

    def _stem(p):
        return os.path.splitext(os.path.basename(p).lower())[0]

    def _is_hourglass(p, lines, text):
        if any(k in _stem(p) for k in ("hourglass", "sandglass", "timer")):
            return True
        if len(lines) < 10:
            return False
        # Must be composed overwhelmingly of uniform grid/braille/block glyphs (no letters/digits)
        non_ws = [ch for ch in text if not ch.isspace()]
        if not non_ws:
            return False
        if sum(1 for ch in non_ws if ch.isalnum()) > len(non_ws) * 0.05:
            return False
        # Hourglass shape: top and bottom rows are wider than the middle rows
        widths = [len(ln.strip()) for ln in lines if ln.strip()]
        if len(widths) < 8:
            return False
        top_w = max(widths[: len(widths) // 4])
        mid_w = min(widths[len(widths) // 3 : 2 * len(widths) // 3])
        bot_w = max(widths[-len(widths) // 4 :])
        return top_w >= 8 and bot_w >= 8 and mid_w <= min(top_w, bot_w) * 0.65

    def _is_ring(p, lines, text):
        # Match ONLY hollow arc of spaces, 'o', and '0' (like the screenshot: "ooo 000 000 ooo")
        non_ws = [ch for ch in text if not ch.isspace()]
        if not non_ws:
            return False
        allowed = set("oO0")
        o0_ratio = sum(1 for ch in non_ws if ch in allowed) / len(non_ws)
        return o0_ratio >= 0.90 and "000" in text and "ooo" in text.lower()

    def _is_arch_tri(p, lines, text):
        st = _stem(p)
        if "anarchy" in st:
            return False
        if st in ("arch", "archlinux", "arch_small", "arch-small", "arch-duo", "arch2", "arch_linux"):
            return True
        return st.startswith("arch") and ("+++" in text or ":::" in text)

    def _is_arch_content(p, lines, text):
        if "anarchy" in _stem(p) or "refined." in text.lower():
            return False
        # Two-tone Arch triangle uses . : - + = with hollow interior (NOT solid # blocks)
        return (
            "#" not in text
            and "-+++++-" in text
            and ("=+++=" in text or ":+++=" in text)
            and "...." in text
        )

    matchers = [
        ("penguin", lambda p, l, t: _stem(p) == "adelie" or ("refined." in t.lower() and "reliable." in t.lower())),
        ("hourglass", _is_hourglass),
        ("ring", _is_ring),
        ("arch", _is_arch_tri),
    ]

    picked = []
    used = set()
    for label, fn in matchers:
        for p, lines, text in loaded:
            if p not in used and fn(p, lines, text):
                picked.append((p, lines))
                used.add(p)
                print(f"matched {label}: {p}")
                break

    # Content-based fallback for Arch triangle if filename differed
    if len(picked) < 4:
        for p, lines, text in loaded:
            if p not in used and _is_arch_content(p, lines, text):
                picked.append((p, lines))
                used.add(p)
                print(f"matched arch (content): {p}")
                break

    return picked[:4]


def _fit_font_size(lines, box_w, box_h):
    """Computes monospace font size so the full ASCII piece fits cleanly without clipping."""
    max_cols = max((len(ln) for ln in lines), default=1)
    n_rows = max(len(lines), 1)
    # Approximate monospace glyph width ~= 0.61 * font_size, line height ~= 1.18 * font_size
    fs_w = (box_w - 28) / max(1.0, max_cols * 0.62)
    fs_h = (box_h - 38) / max(1.0, n_rows * 1.18)
    return max(5.2, min(11.5, fs_w, fs_h))


def render_ascii_preview(branch, paths):
    """Renders a crisp 2x2 Yoru-themed SVG (zero blue/obscured screenshots)."""
    W, H = 1200, 560
    total = len(paths)
    picked = _pick_four_ascii(branch, paths)

    body = f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" fill="{INK}" stroke="{CRIMSON}" stroke-width="1.5"/>'
    body += f'<rect x="0" y="0" width="7" height="{H}" fill="{CRIMSON}"/>'
    body += f'<polygon points="{W - 92},0 {W},0 {W},68" fill="{DEEP}" opacity="0.45"/>'
    badge_txt = f"A-{total:02d}" if total else "A-04"
    body += f'<text x="{W - 16}" y="22" text-anchor="end" font-family="{FONT_M}" font-size="11" font-weight="700" fill="{PAPER}" opacity="0.85">{badge_txt}</text>'

    # Card Header
    label = f"ASCII Art Vault — {total} pieces" if total else "ASCII Art Vault"
    body += (
        f'<rect x="7" y="1" width="{W - 8}" height="44" fill="{CARD}"/>'
        f'<line x1="7" y1="45" x2="{W - 1}" y2="45" stroke="{CRIMSON}" stroke-opacity="0.4" stroke-width="1"/>'
        f'<text x="26" y="29" font-family="{FONT_S}" font-size="18" font-weight="700" fill="{GOLD}">{html.escape(label)}</text>'
    )

    # 2x2 grid of crisp dark panels
    pad_x, top_y, gap_x, gap_y = 26, 62, 18, 16
    cell_w = (W - pad_x * 2 - gap_x) // 2  # 565
    cell_h = 208

    for idx, (path, lines) in enumerate(picked):
        col = idx % 2
        row = idx // 2
        cx = pad_x + col * (cell_w + gap_x)
        cy = top_y + row * (cell_h + gap_y)
        fname = os.path.splitext(os.path.basename(path))[0]

        body += (
            f'<rect x="{cx}" y="{cy}" width="{cell_w}" height="{cell_h}" rx="3" fill="{CARD}" stroke="{CRIMSON}" stroke-opacity="0.35" stroke-width="1"/>'
            f'<rect x="{cx}" y="{cy}" width="3" height="{cell_h}" fill="{CRIMSON}"/>'
            f'<text x="{cx + 14}" y="{cy + 22}" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{GOLD}">{html.escape(fname)}</text>'
            f'<line x1="{cx + 12}" y1="{cy + 30}" x2="{cx + cell_w - 12}" y2="{cy + 30}" stroke="{CRIMSON}" stroke-opacity="0.2" stroke-width="1"/>'
        )

        fs = _fit_font_size(lines, cell_w - 12, cell_h - 14)
        lh = fs * 1.18
        art_w = max((len(ln) for ln in lines), default=1) * fs * 0.60
        art_h = len(lines) * lh
        start_x = cx + max(14, (cell_w - art_w) / 2)
        start_y = cy + 38 + max(fs, (cell_h - 46 - art_h) / 2 + fs * 0.85)

        for li, ln in enumerate(lines):
            # Subtle Yoru color accent on text-only lines vs art lines
            col_hex = PAPER
            body += (
                f'<text x="{start_x:.1f}" y="{start_y + li * lh:.1f}" xml:space="preserve" '
                f'font-family="{FONT_M}" font-size="{fs:.2f}" fill="{col_hex}">{html.escape(ln)}</text>'
            )

    # Footer bar matching pin-*.svg
    fy = H - 52
    body += f'<line x1="26" y1="{fy}" x2="{W - 26}" y2="{fy}" stroke="{CRIMSON}" stroke-opacity="0.25" stroke-width="1"/>'
    body += f'<text x="26" y="{fy + 31}" font-family="{FONT_M}" font-size="13" fill="{MUTED}">fastfetch-atelier/ascii · mohit-bhole.github.io/fastfetch-atelier</text>'
    bx, by, bw, bh = W - 154, fy + 11, 128, 32
    body += (
        f'<polygon points="{bx},{by} {bx + bw},{by} {bx + bw - 8},{by + bh} {bx - 8},{by + bh}" fill="{CRIMSON}"/>'
        f'<line x1="{bx - 8}" y1="{by + bh}" x2="{bx + bw - 8}" y2="{by + bh}" stroke="{GOLD}" stroke-width="2"/>'
        f'<text x="{bx + bw / 2 - 4}" y="{by + 21}" text-anchor="middle" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{PAPER}" letter-spacing="1">BROWSE →</text>'
    )

    out_path = os.path.join(OUT, "ascii-preview.svg")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')
    print(f"wrote {out_path} ({len(picked)} pieces, total={total})")


def build_block(branch, paths):
    total = len(paths)
    repo_url = f"https://github.com/{USERNAME}/{REPO}"
    count_txt = f" ({total} ASCII art · " if total else " ("

    render_ascii_preview(branch, paths)
    return (
        f'<div align="center">\n\n'
        f'<a href="{SITE_URL}"><img src="assets/ascii-preview.svg" width="100%" alt="ASCII Collection" /></a>\n\n'
        f'<p><sub>Curated showcase from <a href="{SITE_URL}">Fastfetch Atelier</a>{count_txt}<a href="{repo_url}">repo</a>)</sub></p>\n'
        f"</div>"
    )


def update_readme(block):
    with open(README_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{block}\n{END_MARKER}"
    if pattern.search(content):
        new_content = pattern.sub(replacement, content)
    else:
        new_content = content + "\n" + replacement + "\n"
    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(new_content)


if __name__ == "__main__":
    branch, paths = fetch_ascii_files()
    update_readme(build_block(branch, paths))
    print(f"updated ascii collection ({len(paths)} total ascii files)")
