"""Fetches wallpapers from Mohit-Bhole/Wallpapers-hyprland and updates README.md."""
import datetime as dt
import json
import os
import random
import re
import urllib.parse
import urllib.request

USERNAME = os.environ.get("GITHUB_ACTOR", "Mohit-Bhole")
REPO = "Wallpapers-hyprland"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
HERE = os.path.dirname(os.path.abspath(__file__))
README_PATH = os.path.join(HERE, "..", "README.md")

START_MARKER = "<!-- WALLPAPERS:START -->"
END_MARKER = "<!-- WALLPAPERS:END -->"


def api_get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "Mohit-Bhole-Profile"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_wallpapers():
    repo_info = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}")
    branch = repo_info.get("default_branch", "main")
    tree = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}/git/trees/{branch}?recursive=1")
    imgs = [
        item["path"]
        for item in tree.get("tree", [])
        if item.get("type") == "blob"
        and item["path"].lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
    ]
    return branch, sorted(imgs)


def build_gallery(branch, imgs):
    total = len(imgs)
    if not imgs:
        return (
            f'<div align="center">\n'
            f'  <a href="https://github.com/{USERNAME}/{REPO}">Browse Wallpapers-hyprland</a>\n'
            f'</div>'
        )
    iso_year, iso_week, _ = dt.date.today().isocalendar()
    rng = random.Random(f"{iso_year}-W{iso_week}")
    picks = rng.sample(imgs, min(6, total))

    rows = []
    for i in range(0, len(picks), 3):
        cells = []
        for path in picks[i : i + 3]:
            quoted = urllib.parse.quote(path)
            raw_url = f"https://raw.githubusercontent.com/{USERNAME}/{REPO}/{branch}/{quoted}"
            blob_url = f"https://github.com/{USERNAME}/{REPO}/blob/{branch}/{quoted}"
            name = os.path.basename(path)
            cells.append(f'<a href="{blob_url}"><img src="{raw_url}" width="31%" alt="{name}" /></a>')
        rows.append(" ".join(cells))

    gallery = "\n<br/>\n".join(rows)
    return (
        f'<div align="center">\n\n'
        f"{gallery}\n\n"
        f'<p><sub>Rotating weekly showcase from <a href="https://mohit-bhole.github.io/Wallpapers-hyprland/">Wallpapers Collection</a> ({total} wallpapers)</sub></p>\n'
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
    branch, imgs = fetch_wallpapers()
    block = build_gallery(branch, imgs)
    update_readme(block)
    print(f"updated wallpapers gallery ({len(imgs)} total images)")
