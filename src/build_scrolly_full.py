"""
Generates scrolly/standalone-full.html: the scrollytelling page 100%
self-contained — CSVs embedded (via build_scrolly.py), D3 and
topojson-client embedded in place of the CDN scripts, and the TopoJSON
of the states (us-atlas) embedded for the map chapter. Works
offline, from a local file, with no fetch beyond the font (which degrades
to the system font).

Usage: python src/build_scrolly_full.py  (downloads the libraries from jsDelivr)
"""

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SCROLLY = BASE / "scrolly"
CDN = {
    "d3": "https://cdn.jsdelivr.net/npm/d3@7/dist/d3.min.js",
    "topojson": "https://cdn.jsdelivr.net/npm/topojson-client@3/dist/topojson-client.min.js",
    "states": "https://cdn.jsdelivr.net/npm/us-atlas@3/states-10m.json",
}


def fetch(url: str) -> str:
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read().decode("utf-8")


def main() -> None:
    subprocess.run([sys.executable, str(BASE / "src" / "build_scrolly.py")], check=True)
    html = (SCROLLY / "standalone.html").read_text()
    html = re.sub(r'<script src="https://cdn\.jsdelivr\.net/npm/d3@7[^"]*"></script>',
                  lambda m: "<script>\n" + fetch(CDN["d3"]) + "\n</script>", html)
    html = re.sub(r'<script src="https://cdn\.jsdelivr\.net/npm/topojson-client@3[^"]*"></script>',
                  lambda m: "<script>\n" + fetch(CDN["topojson"]) + "\n</script>", html)
    states = json.loads(fetch(CDN["states"]))
    tag = "<script>window.__STATES_TOPO__ = " + json.dumps(states) + ";</script>"
    html = html.replace('<script id="main">', tag + '\n<script id="main">', 1)
    out = SCROLLY / "standalone-full.html"
    out.write_text(html)
    print(f"standalone-full: {out} ({len(html) // 1024} KB, autossuficiente)")


if __name__ == "__main__":
    main()
