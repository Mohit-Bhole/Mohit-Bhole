"""Fetches wallpaper count from Mohit-Bhole/Wallpapers-hyprland and writes curated gallery to README.md."""
import json
import os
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

CURATED_WALLPAPERS = [
    "wallpapers/red_eyes_yor_forger_with_red_rose_flower_4k_hd_spy_x_family-2560x1440-3528899075.jpg",
    "wallpapers/sakamoto-days-2025-3840x2160-23912.jpg",
    "wallpapers/gachiakuta-3840x2160-22842.jpg",
    "wallpapers/makimaeyes.jpg",
    "wallpapers/kusuriya-no-3840x2160-27222.jpg",
    "wallpapers/509169-Anime-Rascal-Does-Not-Dream-of-Bunny-Girl-Senpai-700257097.jpg",
]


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
    return branch, imgs


def build_gallery(branch, imgs):
    total = len(imgs)
    available = set(imgs)
    picks = [p for p in CURATED_WALLPAPERS if not available or p in available]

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
        f'<p><sub>Curated showcase from <a href="https://mohit-bhole.github.io/wallpaper-collection/">Wallpapers Collection</a> ({total} wallpapers)</sub></p>\n'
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
