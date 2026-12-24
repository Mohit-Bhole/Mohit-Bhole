"""Captures live GitHub Pages + README repo screenshots with unified Yoru card framing."""
import base64
import html
import importlib
import json
import os
import re
import urllib.parse
import urllib.request

USERNAME = os.environ.get("GITHUB_ACTOR", "Mohit-Bhole")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
README_PATH = os.path.join(HERE, "..", "README.md")
os.makedirs(OUT, exist_ok=True)

SITES_START = "<!-- MISSIONS_SITES:START -->"
SITES_END = "<!-- MISSIONS_SITES:END -->"
REPOS_START = "<!-- MISSIONS_REPOS:START -->"
REPOS_END = "<!-- MISSIONS_REPOS:END -->"

INK_HEX, CRIMSON_HEX, DEEP_HEX, GOLD_HEX, PAPER_HEX, MUTED_HEX, LIVE_HEX = (
    "#09090B", "#D92128", "#7A0E16", "#F5B82E", "#EFE6D5", "#8C8478", "#22C55E",
)
INK = (9, 9, 11)
CRIMSON = (217, 33, 40)
DEEP_BLEND = (59, 11, 16)  # #7A0E16 at 0.45 opacity over #09090B
DIV_BLEND = (61, 15, 18)   # #D92128 at 0.25 opacity over #09090B
GOLD = (245, 184, 46)
PAPER = (239, 230, 213)
MUTED = (140, 132, 120)
LIVE_GREEN = (34, 197, 94)

FONT_M = "'JetBrains Mono','Fira Code','SFMono-Regular',Consolas,'Courier New',monospace"
FONT_S = "'Segoe UI',Ubuntu,'Helvetica Neue',Arial,sans-serif"

SITES = [
    {
        "slug": "wallpaper-collection",
        "title": "Wallpaper Collection",
        "desc": "Curated anime & Hyprland wallpapers web gallery.",
        "match": ["wallpaper-collection", "wallpapers-hyprland"],
        "fallback_url": "https://mohit-bhole.github.io/wallpaper-collection/",
        "fallback_repo": f"https://github.com/{USERNAME}/wallpaper-collection",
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
        "match": ["zeroday-community", "zero-day-community", "zeroday", "zero-day"],
        "fallback_url": "https://mohit-bhole.github.io/zeroday-community/",
        "fallback_repo": f"https://github.com/{USERNAME}/zeroday-community",
    },
]

REPO_PROJECTS = [
    (
        "asl",
        "ASL-translator",
        "assets/pin-asl.svg",
        "https://raw.githubusercontent.com/Mohit-Bhole/ASL-translator/4254737d4868ca31206be92b6a75c38b7486793a/file_00000000e9dc8211964556106aef03cf.png",
    ),
    ("loan", "Loan-management-System", "assets/pin-loan.svg", None),
    (
        "clock",
        "Caelestia-desktop-clock",
        "assets/pin-clock.svg",
        "https://raw.githubusercontent.com/Mohit-Bhole/Caelestia-desktop-clock/main/assets/screenshots/control-centre.png",
    ),
    ("rofi", "RofiBasedPackageManager", "assets/pin-rofi.svg", None),
    ("prometheus", "Prometheus", "assets/pin-prometheus.svg", None),
]

SKIP_IMG_TOKENS = (
    "shields.io", "badge", "komarev", "skillicons", "typing-svg", "demolab.com",
    "readme-stats", "streak-stats", "activity-graph", "star-history", "visitor",
    "buymeacoffee", "ko-fi", "patreon", "contrib.rocks", "snake", "avatar",
)
IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp")
MD_IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)")
HTML_IMG_RE = re.compile(r'<img[^>]+src=["\']([^"\']+)["\']', re.IGNORECASE)


def api_get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mohit-Bhole-Profile"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_bytes(url):
    headers = {"User-Agent": "Mohit-Bhole-Profile"}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read()


def resolve_sites(repos_by_name):
    resolved = []
    for spec in SITES:
        matched_repo = None
        for key in spec["match"]:
            if key in repos_by_name:
                matched_repo = repos_by_name[key]
                break
        if not matched_repo:
            for rname, r in repos_by_name.items():
                if any(m in rname for m in spec["match"]):
                    matched_repo = r
                    break

        site_url = spec["fallback_url"]
        repo_url = spec["fallback_repo"]
        repo_name = repo_url.rstrip("/").split("/")[-1]
        branch = "main"
        lang = "Web"
        stars = 0
        forks = 0
        desc = spec["desc"]

        if matched_repo:
            repo_name = matched_repo.get("name", repo_name)
            repo_url = matched_repo.get("html_url", repo_url)
            branch = matched_repo.get("default_branch", "main")
            lang = matched_repo.get("language") or "Web"
            stars = matched_repo.get("stargazers_count", 0)
            forks = matched_repo.get("forks_count", 0)
            if matched_repo.get("description"):
                desc = matched_repo["description"].strip()
            if matched_repo.get("has_pages"):
                try:
                    pages = api_get(f"https://api.github.com/repos/{USERNAME}/{repo_name}/pages")
                    if pages.get("html_url"):
                        site_url = pages["html_url"]
                except Exception:
                    pass
            elif matched_repo.get("homepage"):
                site_url = matched_repo["homepage"]

        subtitle = f"{lang}  ·  {stars} stars  ·  {forks} forks"
        resolved.append({
            "slug": spec["slug"],
            "title": spec["title"],
            "repo_name": repo_name,
            "branch": branch,
            "desc": desc,
            "lang": lang,
            "stars": stars,
            "forks": forks,
            "subtitle": subtitle,
            "site_url": site_url,
            "repo_url": repo_url,
            "thumb": f"assets/thumb-{spec['slug']}.png",
            "svg_card": f"assets/site-{spec['slug']}.svg",
        })
    return resolved


def render_svg_fallback(site, idx):
    """Yoru-themed SVG card identical to pin-*.svg with identical stars/forks/lang + LIVE badge."""
    W, H = 580, 175
    desc = site["desc"]
    if len(desc) > 58:
        desc = desc[:55] + "…"

    body = (
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="{INK_HEX}" stroke="{CRIMSON_HEX}" stroke-width="1.5"/>'
        f'<rect x="0" y="0" width="7" height="{H}" fill="{CRIMSON_HEX}"/>'
        f'<polygon points="{W - 70},0 {W},0 {W},70" fill="{DEEP_HEX}" opacity="0.45"/>'
        f'<text x="{W - 14}" y="22" text-anchor="end" font-family="{FONT_M}" font-size="11" font-weight="700" fill="{PAPER_HEX}" opacity="0.85">L-0{idx}</text>'
        f'<circle cx="30" cy="31" r="6" fill="none" stroke="{GOLD_HEX}" stroke-width="1.8"/>'
        f'<ellipse cx="30" cy="31" rx="2.8" ry="6" fill="none" stroke="{GOLD_HEX}" stroke-width="1.2"/>'
        f'<line x1="24" y1="31" x2="36" y2="31" stroke="{GOLD_HEX}" stroke-width="1.2"/>'
        f'<text x="46" y="37" font-family="{FONT_S}" font-size="20" font-weight="700" fill="{GOLD_HEX}">{html.escape(site["title"])}</text>'
        f'<text x="24" y="76" font-family="{FONT_S}" font-size="15" fill="{PAPER_HEX}">{html.escape(desc)}</text>'
        f'<line x1="24" y1="118" x2="{W - 24}" y2="118" stroke="{CRIMSON_HEX}" stroke-opacity="0.25" stroke-width="1"/>'
        f'<circle cx="30" cy="144" r="5" fill="{LIVE_HEX}"/>'
        f'<text x="43" y="149" font-family="{FONT_S}" font-size="13.5" fill="{PAPER_HEX}">LIVE  ·  {html.escape(site["subtitle"])}</text>'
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
        # Debian / Ubuntu
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf" if bold else "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
        # Arch Linux
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Bold.ttf" if bold else "/usr/share/fonts/TTF/JetBrainsMonoNerdFont-Regular.ttf",
        "/usr/share/fonts/TTF/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/TTF/LiberationSans-Regular.ttf",
        "/usr/share/fonts/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
        "/usr/share/fonts/noto/NotoSans-Bold.ttf" if bold else "/usr/share/fonts/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/gnu-free/FreeSansBold.ttf" if bold else "/usr/share/fonts/gnu-free/FreeSans.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return image_font_mod.truetype(path, size)

    if os.path.isdir("/usr/share/fonts"):
        preferred = ("bold", "bd", "-b") if bold else ("regular", "medium", "-r")
        fallback_ttf = None
        for root, _, files in os.walk("/usr/share/fonts"):
            for fn in sorted(files):
                low = fn.lower()
                if not low.endswith((".ttf", ".otf")):
                    continue
                if "emoji" in low or "symbol" in low or "math" in low:
                    continue
                full = os.path.join(root, fn)
                if fallback_ttf is None:
                    fallback_ttf = full
                if any(k in low for k in ("sans", "mono", "jetbrains", "inter", "roboto", "noto", "dejavu", "liberation")):
                    if any(p in low for p in preferred):
                        try:
                            return image_font_mod.truetype(full, size)
                        except Exception:
                            continue
        if fallback_ttf:
            try:
                return image_font_mod.truetype(fallback_ttf, size)
            except Exception:
                pass

    try:
        return image_font_mod.load_default(size=size)
    except TypeError:
        return image_font_mod.load_default()


def frame_thumbnail(raw_path, out_path, title, subtitle, tag, is_live=False):
    """Frames any screenshot into a unified 1160x820 Yoru card.
    Live cards show a green dot + LIVE tag in the subtitle; repo cards do not.
    """
    pil_image = importlib.import_module("PIL.Image")
    pil_draw = importlib.import_module("PIL.ImageDraw")
    pil_font = importlib.import_module("PIL.ImageFont")

    W, H = 1160, 820
    shot_w, shot_h = 1104, 621
    shot_x, shot_y = 32, 22

    card = pil_image.new("RGB", (W, H), INK)
    draw = pil_draw.Draw(card)

    resampler = getattr(getattr(pil_image, "Resampling", pil_image), "LANCZOS")
    img = pil_image.open(raw_path).convert("RGB")

    src_ratio = img.width / max(1, img.height)
    dst_ratio = shot_w / shot_h
    if src_ratio > dst_ratio * 1.15:
        fit_w = shot_w
        fit_h = max(1, int(shot_w / src_ratio))
        resized = img.resize((fit_w, fit_h), resampler)
        card.paste(resized, (shot_x, shot_y + (shot_h - fit_h) // 2))
    elif src_ratio < dst_ratio * 0.72:
        fit_h = shot_h
        fit_w = max(1, int(shot_h * src_ratio))
        resized = img.resize((fit_w, fit_h), resampler)
        card.paste(resized, (shot_x + (shot_w - fit_w) // 2, shot_y))
    else:
        if src_ratio > dst_ratio:
            new_w = int(img.height * dst_ratio)
            left = (img.width - new_w) // 2
            img = img.crop((left, 0, left + new_w, img.height))
        else:
            new_h = int(img.width / dst_ratio)
            top = (img.height - new_h) // 2
            img = img.crop((0, top, img.width, top + new_h))
        card.paste(img.resize((shot_w, shot_h), resampler), (shot_x, shot_y))

    # Inner screenshot border
    draw.rectangle([shot_x - 2, shot_y - 2, shot_x + shot_w + 1, shot_y + shot_h + 1], outline=DIV_BLEND, width=3)

    # Outer border + 14px left crimson accent bar
    draw.rectangle([1, 1, W - 2, H - 2], outline=CRIMSON, width=4)
    draw.rectangle([0, 0, 14, H], fill=CRIMSON)

    # Top-right corner slash with tag
    draw.polygon([(W - 140, 0), (W, 0), (W, 92), (W - 44, 92)], fill=DEEP_BLEND)
    font_tag = _load_font(pil_font, 28, bold=True)
    draw.text((W - 100, 16), tag, fill=PAPER, font=font_tag)

    # Divider line
    draw.line([(34, 668), (W - 34, 668)], fill=DIV_BLEND, width=2)

    font_title = _load_font(pil_font, 46, bold=True)
    font_sub = _load_font(pil_font, 27, bold=False)
    font_live = _load_font(pil_font, 24, bold=True)
    font_btn = _load_font(pil_font, 28, bold=True)

    # Title
    display_title = title if len(title) <= 26 else title[:25] + "…"
    draw.text((40, 686), display_title, fill=GOLD, font=font_title)

    # Subtitle (ONLY difference: live cards prefix a green dot + LIVE badge)
    sub_x = 40
    sub_y = 748
    if is_live:
        draw.ellipse([sub_x, sub_y + 7, sub_x + 18, sub_y + 25], fill=LIVE_GREEN)
        draw.text((sub_x + 28, sub_y + 2), "LIVE", fill=LIVE_GREEN, font=font_live)
        live_w = draw.textbbox((0, 0), "LIVE", font=font_live)[2]
        sep_x = sub_x + 28 + live_w + 14
        draw.text((sep_x, sub_y), f"·  {subtitle}", fill=PAPER, font=font_sub)
    else:
        draw.text((sub_x, sub_y), subtitle, fill=PAPER, font=font_sub)

    # Slanted OPEN button with gold bottom hairline and crisp centered text + drawn arrow
    bx, by, bw, bh = W - 270, 702, 230, 76
    draw.polygon([(bx + 16, by), (bx + bw, by), (bx + bw - 16, by + bh), (bx, by + bh)], fill=CRIMSON)
    draw.line([(bx, by + bh), (bx + bw - 16, by + bh)], fill=GOLD, width=5)

    btn_label = "OPEN"
    tb = draw.textbbox((0, 0), btn_label, font=font_btn)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    tx = bx + (bw - tw - 34) // 2
    ty = by + (bh - th) // 2 - tb[1] - 2
    draw.text((tx, ty), btn_label, fill=PAPER, font=font_btn)

    ax = tx + tw + 14
    ay = by + bh // 2 - 2
    draw.line([(ax, ay), (ax + 24, ay)], fill=PAPER, width=4)
    draw.polygon([(ax + 18, ay - 9), (ax + 30, ay), (ax + 18, ay + 9)], fill=PAPER)

    card.save(out_path, format="PNG", optimize=True)


def _normalize_readme_img_url(repo_name, branch, raw_src):
    src = raw_src.strip().split("?")[0] if "raw.githubusercontent.com" not in raw_src else raw_src.strip()
    low = src.lower()
    if any(tok in low for tok in SKIP_IMG_TOKENS):
        return None
    if low.endswith(".svg") or low.endswith(".gif"):
        return None
    if raw_src.startswith("http://") or raw_src.startswith("https://"):
        m = re.match(r"https://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)", raw_src)
        if m:
            u, r, br, path = m.groups()
            return f"https://raw.githubusercontent.com/{u}/{r}/{br}/{path}"
        return raw_src
    clean = raw_src.lstrip("./")
    quoted = urllib.parse.quote(clean, safe="/")
    return f"https://raw.githubusercontent.com/{USERNAME}/{repo_name}/{branch}/{quoted}"


def _find_readme_screenshot(repo_name, branch):
    try:
        readme_data = api_get(f"https://api.github.com/repos/{USERNAME}/{repo_name}/readme")
        md = base64.b64decode(readme_data.get("content", "")).decode("utf-8", errors="replace")
        candidates = MD_IMG_RE.findall(md) + HTML_IMG_RE.findall(md)
        for src in candidates:
            norm = _normalize_readme_img_url(repo_name, branch, src)
            if norm:
                return norm
    except Exception:
        pass

    try:
        tree = api_get(f"https://api.github.com/repos/{USERNAME}/{repo_name}/git/trees/{branch}?recursive=1")
        imgs = [
            item["path"]
            for item in tree.get("tree", [])
            if item.get("type") == "blob"
            and item["path"].lower().endswith(IMG_EXTS)
            and not any(tok in item["path"].lower() for tok in SKIP_IMG_TOKENS)
        ]
        preferred = [
            p for p in imgs
            if any(k in p.lower() for k in ("screenshot", "preview", "demo", "docs/", "assets/", "images/", "media/"))
        ]
        chosen = sorted(preferred or imgs)
        if chosen:
            quoted = urllib.parse.quote(chosen[0], safe="/")
            return f"https://raw.githubusercontent.com/{USERNAME}/{repo_name}/{branch}/{quoted}"
    except Exception:
        pass
    return None


def capture_site_screenshots(sites):
    """Captures real live GitHub Pages screenshots via Playwright when available;
    otherwise keeps any existing thumb-*.png or falls back to README screenshot.
    """
    sync_playwright = None
    try:
        pw_mod = importlib.import_module("playwright.sync_api")
        sync_playwright = pw_mod.sync_playwright
    except Exception:
        print("playwright not installed; preserving existing live thumbnails or using README screenshot fallback")

    if sync_playwright is not None:
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage"])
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
                        frame_thumbnail(raw_path, out_path, site["title"], site["subtitle"], f"L-0{idx}", is_live=True)
                        if os.path.exists(raw_path):
                            os.remove(raw_path)
                        print(f"captured live site {site['site_url']} -> {out_path}")
                    except Exception as exc:
                        print(f"warning: failed to capture {site['site_url']}: {exc}")
                        if os.path.exists(raw_path):
                            os.remove(raw_path)
                browser.close()
            return
        except Exception as exc:
            print(f"warning: playwright launch failed ({exc}); using fallback screenshots")

    # Fallback when Playwright isn't installed locally
    for idx, site in enumerate(sites, start=1):
        out_path = os.path.join(OUT, f"thumb-{site['slug']}.png")
        if os.path.exists(out_path):
            print(f"kept existing live thumbnail: {out_path}")
            continue
        raw_path = os.path.join(OUT, f".raw-{site['slug']}.png")
        img_url = _find_readme_screenshot(site["repo_name"], site["branch"])
        if img_url:
            try:
                data = download_bytes(img_url)
                with open(raw_path, "wb") as f:
                    f.write(data)
                frame_thumbnail(raw_path, out_path, site["title"], site["subtitle"], f"L-0{idx}", is_live=True)
                if os.path.exists(raw_path):
                    os.remove(raw_path)
                print(f"framed fallback README screenshot for live site {site['title']} -> {out_path}")
            except Exception as exc:
                print(f"warning: fallback screenshot failed for {site['title']}: {exc}")
                if os.path.exists(raw_path):
                    os.remove(raw_path)


def capture_repo_screenshots(repos_by_name):
    resolved = []
    for idx, (slug, repo_name, fallback_svg, override_url) in enumerate(REPO_PROJECTS, start=1):
        meta = repos_by_name.get(repo_name.lower(), {})
        branch = meta.get("default_branch", "main")
        lang = meta.get("language") or "Code"
        stars = meta.get("stargazers_count", 0)
        forks = meta.get("forks_count", 0)
        subtitle = f"{lang}  ·  {stars} stars  ·  {forks} forks"
        repo_url = meta.get("html_url", f"https://github.com/{USERNAME}/{repo_name}")
        out_path = os.path.join(OUT, f"thumb-{slug}.png")
        raw_path = os.path.join(OUT, f".raw-{slug}.png")

        img_url = override_url or _find_readme_screenshot(repo_name, branch)
        if img_url:
            try:
                data = download_bytes(img_url)
                with open(raw_path, "wb") as f:
                    f.write(data)
                frame_thumbnail(raw_path, out_path, repo_name, subtitle, f"M-0{idx}", is_live=False)
                if os.path.exists(raw_path):
                    os.remove(raw_path)
                print(f"framed repo screenshot {repo_name} ({img_url}) -> {out_path}")
            except Exception as exc:
                print(f"warning: failed to frame {repo_name} ({img_url}): {exc}")
                if os.path.exists(raw_path):
                    os.remove(raw_path)
        else:
            print(f"no README screenshot found for {repo_name}; keeping {fallback_svg}")

        resolved.append({
            "slug": slug,
            "title": repo_name,
            "repo_url": repo_url,
            "thumb": f"assets/thumb-{slug}.png",
            "svg_card": fallback_svg,
        })
    return resolved


def _site_card_img(site):
    thumb_path = os.path.join(HERE, "..", site["thumb"])
    img = site["thumb"] if os.path.exists(thumb_path) else site["svg_card"]
    return f'<a href="{site["site_url"]}"><img src="{img}" width="49%" alt="{site["title"]}" /></a>'


def _site_links(site):
    return f'<b>{site["title"]}</b> (<a href="{site["site_url"]}">Live ↗</a> · <a href="{site["repo_url"]}">Repo</a>)'


def build_sites_block(sites):
    lines = ['<div align="center">', ""]
    for i in range(0, len(sites), 2):
        row = sites[i : i + 2]
        lines.append("\n".join(_site_card_img(s) for s in row))
        lines.append("<br/>")
        lines.append("<sub>" + " &nbsp;&nbsp;|&nbsp;&nbsp; ".join(_site_links(s) for s in row) + "</sub>")
        if i + 2 < len(sites):
            lines.append("<br/><br/>")
    lines.extend(["", "</div>"])
    return "\n".join(lines)


def _repo_card_img(repo):
    thumb_path = os.path.join(HERE, "..", repo["thumb"])
    img = repo["thumb"] if os.path.exists(thumb_path) else repo["svg_card"]
    return f'<a href="{repo["repo_url"]}"><img src="{img}" width="49%" alt="{repo["title"]}" /></a>'


def build_repos_block(repos):
    lines = ['<div align="center">', ""]
    for i in range(0, len(repos), 2):
        row = repos[i : i + 2]
        lines.append("\n".join(_repo_card_img(r) for r in row))
        if i + 2 < len(repos):
            lines.append("\n<br/>\n")
    lines.extend(["", "</div>"])
    return "\n".join(lines)


def replace_section(content, start_marker, end_marker, block):
    pattern = re.compile(
        rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}",
        re.DOTALL,
    )
    replacement = f"{start_marker}\n{block}\n{end_marker}"
    if pattern.search(content):
        return pattern.sub(replacement, content)
    return content + "\n" + replacement + "\n"


if __name__ == "__main__":
    try:
        all_repos = api_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")
    except Exception:
        all_repos = []
    repos_by_name = {r["name"].lower(): r for r in all_repos}

    sites = resolve_sites(repos_by_name)
    for idx, site in enumerate(sites, start=1):
        render_svg_fallback(site, idx)
    capture_site_screenshots(sites)
    repo_cards = capture_repo_screenshots(repos_by_name)

    with open(README_PATH, "r", encoding="utf-8") as f:
        readme = f.read()
    readme = replace_section(readme, SITES_START, SITES_END, build_sites_block(sites))
    readme = replace_section(readme, REPOS_START, REPOS_END, build_repos_block(repo_cards))
    with open(README_PATH, "w", encoding="utf-8") as f:
        f.write(readme)
    print("updated live site and repo screenshot cards in README.md")
