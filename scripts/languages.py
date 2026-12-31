"""Draws assets/languages.svg from the public repositories. Standard library only."""
import json
import os
import sys
import urllib.request
from collections import Counter
from pathlib import Path

USER = "DionesxD"
OUT = Path(__file__).resolve().parent.parent / "assets" / "languages.svg"
COLORS = ["#3B82FF", "#38D9F5", "#FFB454", "#7C93F5", "#2FA4A0", "#5F7596"]


def get(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-languages"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


total = Counter()
for repo in get(f"https://api.github.com/users/{USER}/repos?per_page=100"):
    if not repo["fork"] and repo["name"] != USER:
        total.update(get(repo["languages_url"]))
if not total:
    sys.exit("No language data; keeping the current image.")

size = sum(total.values())
top = total.most_common(5)
if (rest := size - sum(n for _, n in top)) > 0:
    top.append(("Other", rest))

W, H, x, bar, legend = 840, 150, 32.0, [], []
for i, (name, n) in enumerate(top):
    w = 776 * n / size
    bar.append(f'<rect x="{x:.1f}" y="32" width="{max(w - 3, 1):.1f}" height="16" fill="{COLORS[i]}"/>')
    x += w
    cx, cy = 32 + (i % 3) * 262, 86 + (i // 3) * 34
    legend.append(f'<circle cx="{cx + 7}" cy="{cy - 6}" r="7" fill="{COLORS[i]}"/>'
                  f'<text x="{cx + 24}" y="{cy}" fill="#E6EEFB">{name} <tspan fill="#8CA0BF">{100 * n / size:.1f}%</tspan></text>')

OUT.write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img">'
    f'<title>Languages in public repositories: {", ".join(f"{k} {100 * n / size:.1f}%" for k, n in top)}</title>'
    f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="#0B1424" stroke="#1C2C47" stroke-width="2"/>'
    f'{"".join(bar)}<g font-family="ui-monospace,Cascadia Mono,Consolas,Menlo,monospace" font-size="19">{"".join(legend)}</g></svg>\n',
    encoding="utf-8",
)
print(top)
