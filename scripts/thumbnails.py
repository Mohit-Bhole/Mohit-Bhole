"""Captures live GitHub Pages website thumbnails and updates Missions in README.md."""
import json
import os
import re
import urllib.error
import urllib.request

USERNAME = os.environ.get("GITHUB_ACTOR", "Mohit-Bhole")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
README_PATH = os.path.join(HERE, "..", "README.md")
os.makedirs(OUT, exist_ok=True)

START_MARKER = "<!-- MISSIONS_SITES:START -->"
END_MARKER = "<!-- MISSIONS_SITES:END -->"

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
        "fallback_url": "https://mohit-bhole.github.io/fastfetch-stickers/",
        "fallback_repo": f"https://github.com/{USERNAME}/fastfetch-stickers",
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


def capture_screenshots(sites):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("playwright not installed; skipping screenshot capture")
        return

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 720}, color_scheme="dark")
        for site in sites:
            out_path = os.path.join(OUT, f"thumb-{site['slug']}.png")
            try:
                page.goto(site["site_url"], wait_until="networkidle", timeout=30000)
                page.wait_for_timeout(1500)
                page.screenshot(path=out_path)
                print(f"captured {site['site_url']} -> {out_path}")
            except Exception as exc:
                print(f"warning: failed to capture {site['site_url']}: {exc}")
        browser.close()


def build_block(sites):
    cells = []
    for s in sites:
        thumb_path = os.path.join(HERE, "..", s["thumb"])
        if os.path.exists(thumb_path):
            img_tag = f'<img src="{s["thumb"]}" width="100%" alt="{s["title"]}" />'
        else:
            img_tag = f'<b>{s["title"]}</b>'
        cells.append(
            f'<td width="33%" align="center">\n'
            f'  <a href="{s["site_url"]}">{img_tag}</a><br/>\n'
            f'  <b>{s["title"]}</b> · <a href="{s["site_url"]}">Live ↗</a> · <a href="{s["repo_url"]}">Repo</a>\n'
            f'</td>'
        )
    return (
        '<div align="center">\n'
        '<table><tr>\n'
        + "\n".join(cells)
        + "\n</tr></table>\n"
        "</div>"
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
    sites = resolve_sites()
    capture_screenshots(sites)
    update_readme(build_block(sites))
    print("updated live site thumbnails in README.md")
