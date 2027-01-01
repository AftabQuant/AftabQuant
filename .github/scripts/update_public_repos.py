"""Write the current public repo count into the About SVGs and their alt text."""
import json
import os
import re
import urllib.request
from pathlib import Path

API = "https://api.github.com/users/AftabQuant"
ROOT = Path(__file__).resolve().parents[2]

SVG_COUNT = r'(<text id="public-repos"[^>]*>)\d+(</text>)'
TARGETS = {
    "assets/profile/about.svg": SVG_COUNT,
    "assets/profile/phone/about.svg": SVG_COUNT,
    "README.md": r'(alt="About me: [^"]*?\b)\d+( public repos)',
}


def fetch_count():
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "AftabQuant-profile"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(API, headers=headers), timeout=30) as response:
        count = json.load(response)["public_repos"]
    if type(count) is not int or count < 0:
        raise ValueError(f"Unexpected public_repos value: {count!r}")
    return count


def update(count, root=ROOT):
    """Return the files that changed. Nothing is written unless every target matches."""
    pending = {}
    for name, pattern in TARGETS.items():
        old = (root / name).read_bytes().decode("utf-8")
        new, matches = re.subn(pattern, rf"\g<1>{count}\g<2>", old)
        if matches != 1:
            raise ValueError(f"{name}: expected one repo count, found {matches}")
        if new != old:
            pending[name] = new
    for name, text in pending.items():
        (root / name).write_bytes(text.encode("utf-8"))
    return list(pending)


if __name__ == "__main__":
    count = fetch_count()
    changed = update(count)
    print(f"Public repos: {count}. Updated: {', '.join(changed) or 'nothing, already current'}")
