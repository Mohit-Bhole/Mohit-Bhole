"""Displays ONLY the 4 chosen ASCII pieces with a dynamic count from Mohit-Bhole/fastfetch-atelier."""
import html
import importlib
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
SOURCE_STRIP = os.path.join(OUT, "ascii-4.png")
os.makedirs(OUT, exist_ok=True)

START_MARKER = "<!-- ASCII:START -->"
END_MARKER = "<!-- ASCII:END -->"

INK_HEX, CARD_HEX, CRIMSON_HEX, DEEP_HEX, GOLD_HEX, PAPER_HEX, MUTED_HEX = (
    "#09090B", "#111115", "#D92128", "#7A0E16", "#F5B82E", "#EFE6D5", "#8C8478",
)
INK = (9, 9, 11)
CARD = (17, 17, 21)
CRIMSON = (217, 33, 40)
DEEP_BLEND = (59, 11, 16)
DIV_BLEND = (61, 15, 18)
GOLD = (245, 184, 46)
PAPER = (239, 230, 213)
MUTED = (140, 132, 120)

FONT_M = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Courier New',monospace"
FONT_S = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"

TEXT_EXTS = (".txt", ".ans", ".ascii", ".art")
EXCLUDE_NAMES = ("readme", "license", "requirements", "robots", "changelog", "contributing", "todo", "cname")
ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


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
        return branch, txt_in_ascii

    txt_any = sorted(
        p for p in blobs
        if p.lower().endswith((".ans", ".ascii", ".art"))
        or (p.lower().endswith(".txt") and any(d in p.lower() for d in ("/art/", "/logo", "/logos/")) and _is_valid_ascii_name(p))
    )
    return branch, txt_any


def _load_font(image_font_mod, size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/TTF/DejaVuSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return image_font_mod.truetype(path, size)
    return image_font_mod.load_default()


def frame_ascii_strip(total):
    """Wraps assets/ascii-4.png (the 4 chosen ASCII pieces) in a Yoru-themed card matching pin-*.svg."""
    pil_image = importlib.import_module("PIL.Image")
    pil_draw = importlib.import_module("PIL.ImageDraw")
    pil_font = importlib.import_module("PIL.ImageFont")

    strip = pil_image.open(SOURCE_STRIP).convert("RGB")
    W = 1200
    inner_w = W - 48
    ratio = inner_w / strip.width
    inner_h = max(140, int(strip.height * ratio))
    resampler = getattr(getattr(pil_image, "Resampling", pil_image), "LANCZOS")
    strip_resized = strip.resize((inner_w, inner_h), resampler)

    header_h = 48
    footer_h = 60
    H = header_h + 16 + inner_h + 16 + footer_h

    card = pil_image.new("RGB", (W, H), INK)
    draw = pil_draw.Draw(card)

    # Header bar
    draw.rectangle([8, 2, W - 2, header_h], fill=CARD)
    draw.line([(8, header_h), (W - 2, header_h)], fill=DIV_BLEND, width=2)

    font_title = _load_font(pil_font, 20, bold=True)
    font_sub = _load_font(pil_font, 15, bold=False)
    font_btn = _load_font(pil_font, 14, bold=True)

    label = f"ASCII Art Vault — {total} pieces" if total else "ASCII Art Vault"
    draw.text((28, 13), label, fill=GOLD, font=font_title)

    # Top-right tag
    draw.polygon([(W - 96, 0), (W, 0), (W, 52), (W - 56, 52)], fill=DEEP_BLEND)
    badge_txt = f"A-{total:02d}" if total else "A-04"
    draw.text((W - 58, 14), badge_txt, fill=PAPER, font=font_btn)

    # Paste the 4 exact ASCII pieces
    card.paste(strip_resized, (26, header_h + 16))

    # Footer bar
    fy = H - footer_h
    draw.line([(26, fy), (W - 26, fy)], fill=DIV_BLEND, width=2)
    draw.text((28, fy + 21), "fastfetch-atelier/ascii · mohit-bhole.github.io/fastfetch-atelier", fill=MUTED, font=font_sub)

    bx, by, bw, bh = W - 168, fy + 13, 140, 36
    draw.polygon([(bx + 10, by), (bx + bw, by), (bx + bw - 10, by + bh), (bx, by + bh)], fill=CRIMSON)
    draw.line([(bx, by + bh), (bx + bw - 10, by + bh)], fill=GOLD, width=3)
    draw.text((bx + 26, by + 10), "BROWSE →", fill=PAPER, font=font_btn)

    # Outer border + 8px left crimson accent bar
    draw.rectangle([1, 1, W - 2, H - 2], outline=CRIMSON, width=2)
    draw.rectangle([0, 0, 8, H], fill=CRIMSON)

    out_path = os.path.join(OUT, "ascii-showcase.png")
    card.save(out_path, format="PNG", optimize=True)
    print(f"wrote {out_path}")
    return True


def _pick_four_ascii(branch, paths):
    """Selects the 4 requested ASCII pieces by signature when rendering from text files."""
    if not paths:
        return []
    signatures = [
        lambda t: "refined." in t.lower() and "reliable." in t.lower(),
        lambda t: any(ch in t for ch in ("⣿", "⣾", "⣷", "▓", "█")) and "refined" not in t.lower(),
        lambda t: "ooo" in t.lower() and "000" in t,
        lambda t: "-++++-" in t or "=+++" in t or "+++++" in t,
    ]
    loaded = []
    for p in paths:
        try:
            raw = ANSI_RE.sub("", raw_get_text(branch, p))
            loaded.append((p, raw))
        except Exception:
            continue

    picked = []
    used = set()
    for match in signatures:
        for p, raw in loaded:
            if p not in used and match(raw):
                picked.append((p, raw))
                used.add(p)
                break
    for p, raw in loaded:
        if len(picked) >= 4:
            break
        if p not in used:
            picked.append((p, raw))
            used.add(p)
    return picked[:4]


def render_svg_fallback(branch, paths):
    W, H = 1200, 300
    total = len(paths)
    picked = _pick_four_ascii(branch, paths)

    body = f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" fill="{INK_HEX}" stroke="{CRIMSON_HEX}" stroke-width="1.5"/>'
    body += f'<rect x="0" y="0" width="7" height="{H}" fill="{CRIMSON_HEX}"/>'
    body += f'<polygon points="{W - 88},0 {W},0 {W},68" fill="{DEEP_HEX}" opacity="0.45"/>'
    badge_txt = f"A-{total:02d}" if total else "A-04"
    body += f'<text x="{W - 16}" y="22" text-anchor="end" font-family="{FONT_M}" font-size="11" font-weight="700" fill="{PAPER_HEX}" opacity="0.85">{badge_txt}</text>'

    label = f"ASCII Art Vault — {total} pieces" if total else "ASCII Art Vault"
    body += (
        f'<rect x="7" y="1" width="{W - 8}" height="40" fill="{CARD_HEX}"/>'
        f'<line x1="7" y1="41" x2="{W - 1}" y2="41" stroke="{CRIMSON_HEX}" stroke-opacity="0.35" stroke-width="1"/>'
        f'<text x="26" y="27" font-family="{FONT_S}" font-size="17" font-weight="700" fill="{GOLD_HEX}">{html.escape(label)}</text>'
    )

    if picked:
        col_w = (W - 60) // len(picked)
        for idx, (p, raw) in enumerate(picked):
            x0 = 24 + idx * (col_w + 6)
            lines = [ln.rstrip() for ln in raw.splitlines()]
            while lines and not lines[0].strip():
                lines.pop(0)
            while lines and not lines[-1].strip():
                lines.pop()
            lines = [ln[:38] for ln in lines[:16]]
            for li, ln in enumerate(lines):
                body += (
                    f'<text x="{x0}" y="{66 + li * 11}" xml:space="preserve" '
                    f'font-family="{FONT_M}" font-size="8.5" fill="{PAPER_HEX}">{html.escape(ln)}</text>'
                )

    body += f'<line x1="24" y1="{H - 48}" x2="{W - 24}" y2="{H - 48}" stroke="{CRIMSON_HEX}" stroke-opacity="0.25" stroke-width="1"/>'
    body += f'<text x="26" y="{H - 20}" font-family="{FONT_M}" font-size="12.5" fill="{MUTED_HEX}">fastfetch-atelier/ascii · mohit-bhole.github.io/fastfetch-atelier</text>'
    bx, by, bw, bh = W - 152, H - 40, 128, 30
    body += (
        f'<polygon points="{bx},{by} {bx + bw},{by} {bx + bw - 8},{by + bh} {bx - 8},{by + bh}" fill="{CRIMSON_HEX}"/>'
        f'<line x1="{bx - 8}" y1="{by + bh}" x2="{bx + bw - 8}" y2="{by + bh}" stroke="{GOLD_HEX}" stroke-width="2"/>'
        f'<text x="{bx + bw / 2 - 4}" y="{by + 20}" text-anchor="middle" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{PAPER_HEX}" letter-spacing="1">BROWSE →</text>'
    )
    out_path = os.path.join(OUT, "ascii-preview.svg")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')
    print(f"wrote {out_path}")


def build_block(branch, paths):
    total = len(paths)
    repo_url = f"https://github.com/{USERNAME}/{REPO}"
    count_txt = f" ({total} ASCII art · " if total else " ("

    if os.path.exists(SOURCE_STRIP):
        try:
            frame_ascii_strip(total)
            img_src = "assets/ascii-showcase.png"
        except Exception as exc:
            print(f"warning: could not frame ascii-4.png ({exc}); using raw strip")
            img_src = "assets/ascii-4.png"
    else:
        render_svg_fallback(branch, paths)
        img_src = "assets/ascii-preview.svg"

    return (
        f'<div align="center">\n\n'
        f'<a href="{SITE_URL}"><img src="{img_src}" width="100%" alt="ASCII Collection" /></a>\n\n'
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
