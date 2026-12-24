"""Fetches ASCII art collection from Mohit-Bhole/fastfetch-atelier and updates README.md."""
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
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".gif")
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
    base = os.path.basename(path).lower()
    stem = os.path.splitext(base)[0]
    return stem not in EXCLUDE_NAMES


def fetch_ascii():
    repo_info = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}")
    branch = repo_info.get("default_branch", "main")
    tree = api_get(f"https://api.github.com/repos/{USERNAME}/{REPO}/git/trees/{branch}?recursive=1")
    blobs = [item["path"] for item in tree.get("tree", []) if item.get("type") == "blob"]

    # Prefer text ASCII art inside an ascii/ folder
    txt_in_ascii = sorted(
        p for p in blobs
        if "ascii" in p.lower()
        and p.lower().endswith(TEXT_EXTS)
        and _is_valid_ascii_name(p)
    )
    if txt_in_ascii:
        print(f"ascii text files found: {len(txt_in_ascii)}")
        return branch, "text", txt_in_ascii

    # Next: any .ans/.ascii/.art or .txt in art/logos dirs
    txt_any = sorted(
        p for p in blobs
        if p.lower().endswith((".ans", ".ascii", ".art"))
        or (p.lower().endswith(".txt") and any(d in p.lower() for d in ("/art/", "/logo", "/logos/")) and _is_valid_ascii_name(p))
    )
    if txt_any:
        print(f"ascii text files (fallback) found: {len(txt_any)}")
        return branch, "text", txt_any

    # Fallback: image previews inside an ascii/ directory
    imgs_in_ascii = sorted(
        p for p in blobs
        if "ascii" in p.lower() and p.lower().endswith(IMAGE_EXTS)
    )
    if imgs_in_ascii:
        print(f"ascii image previews found: {len(imgs_in_ascii)}")
        return branch, "image", imgs_in_ascii

    print("no ascii files matched")
    return branch, "none", []


def render_ascii_preview(branch, paths):
    """Generates a Yoru-themed SVG preview card showing live ASCII art from the repo."""
    W, H = 1200, 320
    total = len(paths)
    sample_names = [os.path.splitext(os.path.basename(p))[0] for p in paths[:2]]
    samples = []
    for p in paths[:2]:
        try:
            txt = ANSI_RE.sub("", raw_get_text(branch, p))
            lines = [ln.rstrip() for ln in txt.splitlines()]
            # Trim leading/trailing empty lines
            while lines and not lines[0].strip():
                lines.pop(0)
            while lines and not lines[-1].strip():
                lines.pop()
            # Keep compact height & width
            lines = [ln[:62] for ln in lines[:13]]
            samples.append((os.path.basename(p), lines))
        except Exception as exc:
            print(f"warning: could not fetch ascii sample {p}: {exc}")

    body = f'<rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" fill="{INK}" stroke="{CRIMSON}" stroke-width="1.5"/>'
    body += f'<rect x="0" y="0" width="7" height="{H}" fill="{CRIMSON}"/>'
    body += f'<polygon points="{W - 88},0 {W},0 {W},68" fill="{DEEP}" opacity="0.45"/>'
    body += f'<text x="{W - 16}" y="22" text-anchor="end" font-family="{FONT_M}" font-size="11" font-weight="700" fill="{PAPER}" opacity="0.85">A-{total:02d}</text>'

    # Header bar inside card
    body += (
        f'<rect x="7" y="1" width="{W - 8}" height="40" fill="{CARD}"/>'
        f'<line x1="7" y1="41" x2="{W - 1}" y2="41" stroke="{CRIMSON}" stroke-opacity="0.35" stroke-width="1"/>'
        f'<text x="26" y="27" font-family="{FONT_S}" font-size="17" font-weight="700" fill="{GOLD}">ASCII Art Vault — {total} pieces</text>'
    )

    # Render up to 2 side-by-side ASCII samples
    if samples:
        col_w = (W - 64) // len(samples)
        for idx, (fname, lines) in enumerate(samples):
            x0 = 26 + idx * (col_w + 14)
            body += f'<text x="{x0}" y="66" font-family="{FONT_M}" font-size="11.5" font-weight="700" fill="{MUTED}">$ cat ascii/{html.escape(fname)}</text>'
            for li, ln in enumerate(lines):
                safe = html.escape(ln)
                body += (
                    f'<text x="{x0}" y="{88 + li * 14}" xml:space="preserve" '
                    f'font-family="{FONT_M}" font-size="10.5" fill="{PAPER}">{safe}</text>'
                )
            if idx == 0 and len(samples) > 1:
                vx = x0 + col_w + 4
                body += f'<line x1="{vx}" y1="54" x2="{vx}" y2="{H - 54}" stroke="{CRIMSON}" stroke-opacity="0.25" stroke-width="1"/>'
    else:
        preview_list = "  ·  ".join(sample_names) if sample_names else "Browse full collection"
        body += f'<text x="26" y="160" font-family="{FONT_M}" font-size="16" fill="{PAPER}">{html.escape(preview_list)}</text>'

    # Footer divider + OPEN button matching pin-*.svg
    body += f'<line x1="24" y1="{H - 48}" x2="{W - 24}" y2="{H - 48}" stroke="{CRIMSON}" stroke-opacity="0.25" stroke-width="1"/>'
    body += f'<text x="26" y="{H - 20}" font-family="{FONT_M}" font-size="12.5" fill="{MUTED}">fastfetch-atelier/ascii · mohit-bhole.github.io/fastfetch-atelier</text>'
    bx, by, bw, bh = W - 152, H - 40, 128, 30
    body += (
        f'<polygon points="{bx},{by} {bx + bw},{by} {bx + bw - 8},{by + bh} {bx - 8},{by + bh}" fill="{CRIMSON}"/>'
        f'<line x1="{bx - 8}" y1="{by + bh}" x2="{bx + bw - 8}" y2="{by + bh}" stroke="{GOLD}" stroke-width="2"/>'
        f'<text x="{bx + bw / 2 - 4}" y="{by + 20}" text-anchor="middle" font-family="{FONT_M}" font-size="12" font-weight="700" fill="{PAPER}" letter-spacing="1">BROWSE →</text>'
    )

    out_path = os.path.join(OUT, "ascii-preview.svg")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{body}</svg>')
    print(f"wrote {out_path}")


def build_block(branch, kind, paths):
    total = len(paths)
    repo_url = f"https://github.com/{USERNAME}/{REPO}"
    if kind == "text" and paths:
        render_ascii_preview(branch, paths)
        return (
            f'<div align="center">\n\n'
            f'<a href="{SITE_URL}"><img src="assets/ascii-preview.svg" width="100%" alt="ASCII Collection ({total} pieces)" /></a>\n\n'
            f'<p><sub>Curated showcase from <a href="{SITE_URL}">Fastfetch Atelier</a> ({total} ASCII art · <a href="{repo_url}">repo</a>)</sub></p>\n'
            f"</div>"
        )
    if kind == "image" and paths:
        picks = paths[:6]
        cells = []
        for path in picks:
            quoted = urllib.parse.quote(path)
            raw_url = f"https://raw.githubusercontent.com/{USERNAME}/{REPO}/{branch}/{quoted}"
            blob_url = f"{repo_url}/blob/{branch}/{quoted}"
            name = os.path.basename(path)
            cells.append(f'<a href="{blob_url}"><img src="{raw_url}" width="15%" alt="{name}" /></a>')
        return (
            f'<div align="center">\n\n'
            f'{" ".join(cells)}\n\n'
            f'<p><sub>Curated showcase from <a href="{SITE_URL}">Fastfetch Atelier</a> ({total} ASCII art · <a href="{repo_url}">repo</a>)</sub></p>\n'
            f"</div>"
        )
    return (
        f'<div align="center">\n\n'
        f'<p><sub>Curated showcase from <a href="{SITE_URL}">Fastfetch Atelier</a> · <a href="{repo_url}">repo</a></sub></p>\n'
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
    branch, kind, paths = fetch_ascii()
    update_readme(build_block(branch, kind, paths))
    print(f"updated ascii collection ({len(paths)} items)")
