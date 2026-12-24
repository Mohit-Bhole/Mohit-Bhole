"""Captures live GitHub Pages website thumbnails with Yoru framing and updates README.md."""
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

INK = (9, 9, 11)
CRIMSON = (217, 33, 40)
DEEP = (122, 14, 22)
GOLD = (245, 184, 46)
PAPER = (239, 230, 213)
MUTED = (140, 132, 120)

SITES = [
    {
        "slug": "wallpaper-collection",
        "title": "Wallpaper Collection",
        "match": ["wallpaper-collection", "wallpapers-hyprland"],
        "fallback_url": "https://mohit-bhole.github.io/wallpaper-collection/",
        "fallback_repo": f"https://github.com/{USERNAME}/Wallpapers-hyprland",
    },
    {
        "slug": "fastfetch-atelier",
        "title": "Fastfetch Atelier",
        "match": ["fastfetch-atelier", "fastfetch-stickers"],
        "fallback_url": "https://mohit-bhole.github.io/fastfetch-atelier/",
        "fallback_repo": f"https://github.com/{USERNAME}/fastfetch-atelier",
    },
    {
        "slug": "zero-day-community",
        "title": "Zero Day Community",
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
        if matched_repo:
            repo_url = matched_repo.get("html_url", repo_url)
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
            "site_url": site_url,
            "repo_url": repo_url,
            "thumb": f"assets/thumb-{spec['slug']}.png",
        })
    return resolved


def _load_font(size, bold=False):
    from PIL import ImageFont

    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def frame_thumbnail(raw_path, out_path, title, site_url, idx):
    """Frames a raw 1280x720 screenshot in a Yoru-themed card matching pin-*.svg."""
    from PIL import Image, ImageDraw

    W, H = 760, 520
    shot_w, shot_h = 720, 405
    card = Image.new("RGB", (W, H), INK)
    draw = ImageDraw.Draw(card)

    shot = Image.open(raw_path).convert("RGB").resize((shot_w, shot_h), Image.Resampling.LANCZOS)
    card.paste(shot, (22, 16))

    # Screenshot inner border
    draw.rectangle([21, 15, 22 + shot_w, 16 + shot_h], outline=CRIMSON, width=2)

    # Outer crimson border + left accent bar
    draw.rectangle([0, 0, W - 1, H - 1], outline=CRIMSON, width=3)
    draw.rectangle([0, 0, 10, H], fill=CRIMSON)

    # Bottom info bar
    draw.line([(22, 434), (W - 22, 434)], fill=(122, 14, 22), width=2)
    font_title = _load_font(24, bold=True)
    font_sub = _load_font(15, bold=False)
    font_btn = _load_font(16, bold=True)

    draw.text((26, 446), title, fill=GOLD, font=font_title)
    short_url = site_url.replace("https://", "").rstrip("/")
    draw.text((26, 480), short_url, fill=MUTED, font=font_sub)

    # Top-right tag
    draw.polygon([(W - 96, 0), (W, 0), (W, 52), (W - 64, 52)], fill=DEEP)
    draw.text((W - 58, 12), f"L-0{idx}", fill=PAPER, font=font_btn)

    # Bottom-right slanted VISIT button
    bx, by, bw, bh = W - 148, 452, 124, 42
    draw.polygon([(bx + 10, by), (bx + bw, by), (bx + bw - 10, by + bh), (bx, by + bh)], fill=CRIMSON)
    draw.line([(bx, by + bh), (bx + bw - 10, by + bh)], fill=GOLD, width=3)
    draw.text((bx + 24, by + 11), "VISIT ↗", fill=PAPER, font=font_btn)

    card.save(out_path, format="PNG", optimize=True)


def capture_screenshots(sites):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("playwright not installed; skipping screenshot capture")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720}, color_scheme="dark")
        for idx, site in enumerate(sites, start=1):
            raw_path = os.path.join(OUT, f".raw-{site['slug']}.png")
            out_path = os.path.join(OUT, f"thumb-{site['slug']}.png")
            try:
                page.goto(site["site_url"], wait_until="networkidle", timeout=30000)
                page.wait_for_timeout(1500)
                page.screenshot(path=raw_path)
                try:
                    frame_thumbnail(raw_path, out_path, site["title"], site["site_url"], idx)
                except ImportError:
                    os.replace(raw_path, out_path)
                if os.path.exists(raw_path):
                    os.remove(raw_path)
                print(f"captured {site['site_url']} -> {out_path}")
            except Exception as exc:
                print(f"warning: failed to capture {site['site_url']}: {exc}")
        browser.close()


def build_block(sites):
    cards = []
    for s in sites:
        thumb_path = os.path.join(HERE, "..", s["thumb"])
        if os.path.exists(thumb_path):
            img_tag = f'<img src="{s["thumb"]}" width="32%" alt="{s["title"]}" />'
            cards.append(f'<a href="{s["site_url"]}">{img_tag}</a>')
        else:
            cards.append(f'<a href="{s["site_url"]}"><b>{s["title"]} ↗</b></a>')
    return '<div align="center">\n\n' + "\n".join(cards) + "\n\n</div>"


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
    capture_screenshots(sites)
    update_readme(build_block(sites))
    print("updated live site thumbnails in README.md")
