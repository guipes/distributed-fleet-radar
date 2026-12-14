"""
Rebuilds the scrollytelling: regenerates the CSVs of scrolly/data/ from
the governed base and produces scrolly/standalone.html (the same page with
the CSVs embedded, to open by public link or local file).

Usage: python src/build_scrolly.py
"""

import json
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SCROLLY = BASE / "scrolly"


def main() -> None:
    subprocess.run([sys.executable, str(BASE / "src" / "make_scrolly_data.py")], check=True)
    inline = {name: (SCROLLY / "data" / f"{name}.csv").read_text()
              for name in ("units", "plants_top30", "signals")}
    inline = {"units": inline["units"], "plants": inline["plants_top30"],
              "signals": inline["signals"]}
    html = (SCROLLY / "index.html").read_text()
    tag = "<script>window.__INLINE_CSV__ = " + json.dumps(inline) + ";</script>"
    out = html.replace('<script id="main">', tag + '\n<script id="main">', 1)
    (SCROLLY / "standalone.html").write_text(out)
    print(f"standalone: {SCROLLY / 'standalone.html'} ({len(out) // 1024} KB)")


if __name__ == "__main__":
    main()
