"""Captures live GitHub Pages website thumbnails with Yoru borders matching pin-*.svg."""
import html
import importlib
import json
import os
import re
import urllib.request

USERNAME = os.environ.get("GITHUB_ACTOR", "Mohit-Bhole")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
README_PATH = os.path.join(HERE, "..", "README.md")
os.makedirs(OUT, exist_ok=True)

START_MARKER = "<!-- MISSIONS_SITES:START -->"
END_MARKER = "<!-- MISSIONS_SITES:END -->"

INK_HEX, CRIMSON_HEX, DEEP_HEX, GOLD_HEX, PAPER_HEX, MUTED_HEX = (
    "#09090B", "#D92128", "#7A0E16", "#F5B82E", "#EFE6D5", "#8C8478",
)
INK = (9, 9, 11)
CRIMSON = (217, 33, 40)
DEEP_BLEND = (59, 11, 16)  # #7A0E16 at 0.45 opacity over #09090B (matches pin-*.svg)
DIV_BLEND = (61, 15, 18)   # #D92128 at 0.25 opacity over #09090B (matches pin-*.svg)
GOLD = (245, 184, 46)
PAPER = (239, 230, 213)
MUTED = (140, 132, 120)

FONT_M = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Courier New',monospace"
FONT_S = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"

SITES = [
    {
        "slug": "wallpaper-collection",
        "title": "Wallpaper Collection",
        "desc": "Curated anime & Hyprland wallpapers web gallery.",
        "match": ["wallpaper-collection", "wallpapers-hyprland"],
        "fallback_url": "https://mohit-bhole.github.io/wallpaper-collection/",
        "fallback_repo": f"https://github.com/{USERNAME}/Wallpapers-hyprland",
    },
    {
        "slug": "fastfetch-atelier",
        "title": "Fastfetch Atelier",
        "desc": "Fastfetch configs, stickers & ASCII art gallery.",
        "match": ["fastfetch-atelier", "fastfetch-stickers"],
        "fallback_url": "https://mohit-bhole.github.io/fastfetch-atelier/",
        "fallback_repo": f"https://github.com/{USERNAME}/fastfetch-atelier",
    },
    {
        "slug": "zero-day-community",
        "title": "Zero Day Community",
        "desc": "Cyber security community portal and resources.",
        "match": ["zero-day-community", "zeroday", "zero-day"],
        "fallback_url": "https://mohit-bhole.github.io/zero-day-community/",
        "fallback_repo": f"https://github.com/{USERNAME}/zero-day-community",
    },
]


def api_get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mohit-Bhole-Profile"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def resolve_sites():
    try:
        repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")
    except Exception:
        repos = []

    by_name = {r["name"].lower(): r for r in repos}
    resolved = []

    for spec in SITES:
        matched_repo = None
        for key in spec["match"]:
            if key in by_name:
                matched_repo = by_name[key]
                break
        if not matched_repo:
            for rname, r in by_name.items():
                if any(m in rname for m in spec["match"]):
                    matched_repo = r
                    break

        site_url = spec["fallback_url"]
        repo_url = spec["fallback_repo"]
        desc = spec["desc"]
        if matched_repo:
            repo_url = matched_repo.get("html_url", repo_url)
            if matched_repo.get("description"):
                desc = matched_repo["description"].strip()
            if matched_repo.get("has_pages"):
                try:
                    pages = api_get(f"https://api.github.com/repos/{USERNAME}/{matched_repo['name']}/pages")
                    if pages.get("html_url"):
                        site_url = pages["html_url"]
                except Exception:
                    pass
            elif matched_repo.get("homepage"):
                site_url = matched_repo["homepage"]

        resolved.append({
            "slug": spec["slug"],
            "title": spec["title"],
            "desc": desc,
            "site_url": site_url,
            "repo_url": repo_url,
            "thumb": f"assets/thumb-{spec['slug']}.png",
            "svg_card": f"assets/site-{spec['slug']}.svg",
        })
    return resolved


def render_svg_fallback(site, idx):
    """Generates a Yoru-themed SVG card identical to pin-*.svg when no PNG screenshot exists yet."""
    W, H = 580, 175
    desc = site["desc"]
    if len(desc) > 58:
        desc = desc[:55] + "…"
    short_url = site["site_url"].replace("https://", "").rstrip("/")

    body = (
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK_HEX}" stroke="{CRIMSON_HEX}" stroke-width="1.5"/>'
        f'<rect x="0" y="0" width="7" height="{H}" fill="{CRIMSON_HEX}"/>'
        f'<polygon points="{W - 70},0 {W},0 {W},70" fill="{DEEP_HEX}" opacity="0.45"/>'
        f'<text x="{W - 14}" y="22" text-anchor="end" font-family="{FONT_M}" font-size="11" font-weight="700" fill="{PAPER_HEX}" opacity="0.85">L-0{idx}</text>'
        f'<circle cx="30" cy="31" r="6" fill="none" stroke="{GOLD_HEX}" stroke-width="1.8"/>'
        f'<ellipse cx="30" cy="31" rx="2.8" ry="6" fill="none" stroke="{GOLD_HEX}" stroke-width="1.2"/>'
        f'<line x1="24" y1="31" x2="36" y2="31" stroke="{GOLD_HEX}" stroke-width="1.2"/>'
        f'<text x="46" y="37" font-family="{FONT_S}" font-size="20" font-weight="700" fill="{GOLD_HEX}">{html.escape(site["title"])}</text>'
        f'<text x="24" y="74" font-family="{FONT_S}" font-size="15" fill="{PAPER_HEX}">{html.escape(desc)}</text>'
        f'<text x="24" y="98" font-family="{FONT_M}" font-size="12.5" fill="{MUTED_HEX}">{html.escape(short_url)}</text>'
        f'<line x1="24" y1="118" x2="{W - 24}" y2="118" stroke="{CRIMSON_HEX}" stroke-opacity="0.25" stroke-width="1"/>'
        f'<circle cx="30" cy="144" r="5" fill="{GOLD_HEX}"/>'
        f'<text x="43" y="149" font-family="{FONT_S}" font-size="13.5" fill="{PAPER_HEX}">GitHub Pages · Live</text>'
    )
    bx, by, bw, bh = W - 126, 128, 106, 32
    body += (
        f'<polygon points="{bx},{by} {bx + bw},{by} {bx + bw - 8},{by + bh} {bx - 8},{by + bh}" fill="{CRIMSON_HEX}"/>'
        f'<line x1="{bx - 8}" y1="{by + bh}" x2="{bx + bw - 8}" y2="{by + bh}" stroke="{GOLD_HEX}" stroke-width="2"/>'
        f'<text x="{bx + bw / 2 - 4}" y="{by + 21}" text-anchor="middle" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{PAPER_HEX}" letter-spacing="1">OPEN →</text>'
    )
    out_path = os.path.join(OUT, f"site-{site['slug']}.svg")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')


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


def frame_thumbnail(raw_path, out_path, title, site_url, idx):
    """Frames a 1280x720 screenshot in the exact Yoru card style of pin-*.svg."""
    pil_image = importlib.import_module("PIL.Image")
    pil_draw = importlib.import_module("PIL.ImageDraw")
    pil_font = importlib.import_module("PIL.ImageFont")

    # Match pin-*.svg proportions (580px wide feel, sharp 2x resolution: 1160x780)
    W, H = 1160, 780
    shot_w, shot_h = 1104, 621  # exact 16:9
    shot_x, shot_y = 32, 22

    card = pil_image.new("RGB", (W, H), INK)
    draw = pil_draw.Draw(card)

    resampler = getattr(getattr(pil_image, "Resampling", pil_image), "LANCZOS")
    shot = pil_image.open(raw_path).convert("RGB").resize((shot_w, shot_h), resampler)
    card.paste(shot, (shot_x, shot_y))

    # Inner screenshot border
    draw.rectangle([shot_x - 2, shot_y - 2, shot_x + shot_w + 1, shot_y + shot_h + 1], outline=DIV_BLEND, width=2)

    # Outer border + 14px left crimson accent bar (exact 7px @ 580px ratio)
    draw.rectangle([1, 1, W - 2, H - 2], outline=CRIMSON, width=3)
    draw.rectangle([0, 0, 14, H], fill=CRIMSON)

    # Top-right corner slash matching pin-*.svg
    draw.polygon([(W - 110, 0), (W, 0), (W, 110)], fill=DEEP_BLEND)
    font_tag = _load_font(pil_font, 22, bold=True)
    draw.text((W - 64, 18), f"L-0{idx}", fill=PAPER, font=font_tag)

    # Horizontal divider line matching pin-*.svg
    draw.line([(34, 668), (W - 34, 668)], fill=DIV_BLEND, width=2)

    font_title = _load_font(pil_font, 36, bold=True)
    font_sub = _load_font(pil_font, 22, bold=False)
    font_btn = _load_font(pil_font, 22, bold=True)

    draw.text((38, 682), title, fill=GOLD, font=font_title)
    short_url = site_url.replace("https://", "").rstrip("/")
    draw.text((38, 728), short_url, fill=MUTED, font=font_sub)

    # Bottom-right slanted OPEN -> button with gold bottom hairline
    bx, by, bw, bh = W - 244, 690, 206, 62
    draw.polygon([(bx + 14, by), (bx + bw, by), (bx + bw - 14, by + bh), (bx, by + bh)], fill=CRIMSON)
    draw.line([(bx, by + bh), (bx + bw - 14, by + bh)], fill=GOLD, width=4)
    draw.text((bx + 44, by + 18), "OPEN →", fill=PAPER, font=font_btn)

    card.save(out_path, format="PNG", optimize=True)


def capture_screenshots(sites):
    try:
        pw_mod = importlib.import_module("playwright.sync_api")
        sync_playwright = pw_mod.sync_playwright
    except Exception:
        print("playwright not installed; generating Yoru SVG fallback cards only")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720}, color_scheme="dark")
        for idx, site in enumerate(sites, start=1):
            raw_path = os.path.join(OUT, f".raw-{site['slug']}.png")
            out_path = os.path.join(OUT, f"thumb-{site['slug']}.png")
            try:
                try:
                    page.goto(site["site_url"], wait_until="networkidle", timeout=35000)
                except Exception:
                    page.goto(site["site_url"], wait_until="domcontentloaded", timeout=35000)
                page.wait_for_timeout(2500)
                page.screenshot(path=raw_path)
                try:
                    frame_thumbnail(raw_path, out_path, site["title"], site["site_url"], idx)
                except Exception as f_exc:
                    print(f"warning: framing failed ({f_exc}); saving raw screenshot")
                    os.replace(raw_path, out_path)
                if os.path.exists(raw_path):
                    os.remove(raw_path)
                print(f"captured {site['site_url']} -> {out_path}")
            except Exception as exc:
                print(f"warning: failed to capture {site['site_url']}: {exc}")
        browser.close()


def _card_img(site):
    thumb_path = os.path.join(HERE, "..", site["thumb"])
    if os.path.exists(thumb_path):
        return f'<a href="{site["site_url"]}"><img src="{site["thumb"]}" width="49%" alt="{site["title"]}" /></a>'
    return f'<a href="{site["site_url"]}"><img src="{site["svg_card"]}" width="49%" alt="{site["title"]}" /></a>'


def _card_links(site):
    return f'<b>{site["title"]}</b> (<a href="{site["site_url"]}">Live ↗</a> · <a href="{site["repo_url"]}">Repo</a>)'


def build_block(sites):
    """2-per-row layout matching pin-*.svg widths, with Live & Repo links always visible."""
    lines = ['<div align="center">', ""]
    for i in range(0, len(sites), 2):
        row = sites[i : i + 2]
        lines.append("\n".join(_card_img(s) for s in row))
        lines.append("<br/>")
        lines.append("<sub>" + " &nbsp;&nbsp;|&nbsp;&nbsp; ".join(_card_links(s) for s in row) + "</sub>")
        if i + 2 < len(sites):
            lines.append("<br/><br/>")
    lines.extend(["", "</div>"])
    return "\n".join(lines)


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
    sites = resolve_sites()
    for idx, site in enumerate(sites, start=1):
        render_svg_fallback(site, idx)
    capture_screenshots(sites)
    update_readme(build_block(sites))
    print("updated live site cards and thumbnails in README.md")
