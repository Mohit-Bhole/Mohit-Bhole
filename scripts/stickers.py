"""Fetches stickers from Mohit-Bhole/fastfetch-stickers and updates README.md."""
import json
import os
import re
import urllib.parse
import urllib.request

USERNAME = os.environ.get("GITHUB_ACTOR", "Mohit-Bhole")
REPO = "fastfetch-stickers"
SITE_URL = "https://mohit-bhole.github.io/fastfetch-stickers/"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
README_PATH = os.path.join(HERE, "..", "README.md")

START_MARKER = "<!-- STICKERS:START -->"
END_MARKER = "<!-- STICKERS:END -->"


def api_get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mohit-Bhole-Profile"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_stickers():
    repo_info = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}")
    branch = repo_info.get("default_branch", "main")
    tree = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}/git/trees/{branch}?recursive=1")
    imgs = [
        item["path"]
        for item in tree.get("tree", [])
        if item.get("type") == "blob"
        and item["path"].lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif"))
    ]
    return branch, sorted(imgs)


def build_gallery(branch, imgs):
    total = len(imgs)
    if not imgs:
        return (
            f'<div align="center">\n'
            f'  <a href="{SITE_URL}">Browse Fastfetch Stickers</a>\n'
            f"</div>"
        )
    picks = imgs[:6]
    cells = []
    for path in picks:
        quoted = urllib.parse.quote(path)
        raw_url = f"https://raw.githubusercontent.com/{USERNAME}/{REPO}/{branch}/{quoted}"
        blob_url = f"https://github.com/{USERNAME}/{REPO}/blob/{branch}/{quoted}"
        name = os.path.basename(path)
        cells.append(f'<a href="{blob_url}"><img src="{raw_url}" width="15%" alt="{name}" /></a>')

    gallery = " ".join(cells)
    return (
        f'<div align="center">\n\n'
        f"{gallery}\n\n"
        f'<p><sub>Curated showcase from <a href="{SITE_URL}">Fastfetch Stickers</a> ({total} stickers · <a href="https://github.com/{USERNAME}/{REPO}">repo</a>)</sub></p>\n'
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
    print(f"updated stickers gallery ({len(imgs)} total images)")
