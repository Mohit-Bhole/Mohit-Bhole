"""Fetches ONLY actual sticker images from Mohit-Bhole/fastfetch-atelier and updates README.md."""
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
README_PATH = os.path.join(HERE, "..", "README.md")

START_MARKER = "<!-- STICKERS:START -->"
END_MARKER = "<!-- STICKERS:END -->"

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif")

# Candidate directories in priority order (stickers only — NOT configs/screenshots/ascii)
STICKER_DIRS = (
    "images/",
    "stickers/",
    "assets/stickers/",
    "assets/images/",
    "public/stickers/",
    "public/images/",
    "static/stickers/",
    "static/images/",
)

# Paths/names that are config screenshots, ASCII previews, or site assets — never stickers
EXCLUDE_TOKENS = (
    "config",
    "screenshot",
    "preview",
    "preset",
    "demo",
    "banner",
    "ascii",
    "readme",
    "favicon",
    "social",
    "og-",
    "og_",
    "thumb",
    "logo",
    "shot",
    "showcase",
    "rice",
    "mockup",
)


def api_get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mohit-Bhole-Profile"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _is_excluded(path):
    low = path.lower()
    return any(tok in low for tok in EXCLUDE_TOKENS)


def fetch_stickers():
    repo_info = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}")
    branch = repo_info.get("default_branch", "main")
    tree = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}/git/trees/{branch}?recursive=1")
    all_imgs = [
        item["path"]
        for item in tree.get("tree", [])
        if item.get("type") == "blob"
        and item["path"].lower().endswith(IMAGE_EXTS)
    ]

    # Prefer the first matching dedicated sticker directory
    for prefix in STICKER_DIRS:
        matches = [p for p in all_imgs if p.lower().startswith(prefix) and not _is_excluded(p)]
        if matches:
            print(f"stickers source folder: {prefix} ({len(matches)} stickers, filtered from {len(all_imgs)} total images)")
            return branch, sorted(matches)

    # Fallback: any image not matching excluded config/screenshot/ascii tokens
    filtered = [p for p in all_imgs if not _is_excluded(p)]
    print(f"stickers fallback filter: {len(filtered)} stickers (from {len(all_imgs)} total images)")
    return branch, sorted(filtered)


def build_gallery(branch, imgs):
    total = len(imgs)
    repo_url = f"https://github.com/{USERNAME}/{REPO}"
    if not imgs:
        return (
            f'<div align="center">\n\n'
            f'<p><sub><a href="{SITE_URL}">Fastfetch Atelier</a> · <a href="{repo_url}">repo</a></sub></p>\n'
            f"</div>"
        )

    picks = imgs[:6]
    cells = []
    for path in picks:
        quoted = urllib.parse.quote(path)
        raw_url = f"https://raw.githubusercontent.com/{USERNAME}/{REPO}/{branch}/{quoted}"
        blob_url = f"{repo_url}/blob/{branch}/{quoted}"
        name = os.path.basename(path)
        cells.append(f'<a href="{blob_url}"><img src="{raw_url}" width="15%" alt="{name}" /></a>')

    gallery = " ".join(cells)
    return (
        f'<div align="center">\n\n'
        f"{gallery}\n\n"
        f'<p><sub>Curated showcase from <a href="{SITE_URL}">Fastfetch Atelier</a> ({total} stickers · <a href="{repo_url}">repo</a>)</sub></p>\n'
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
    branch, imgs = fetch_stickers()
    block = build_gallery(branch, imgs)
    update_readme(block)
    print(f"updated stickers gallery ({len(imgs)} stickers)")
