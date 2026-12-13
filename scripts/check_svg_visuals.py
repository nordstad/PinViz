"""Check SVG geometry in Chromium and save full, aspect-correct PNG previews.

Usage:
    uv run --group visual playwright install chromium
    uv run --group visual python scripts/check_svg_visuals.py out/diagram.svg
"""

import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from pinviz.visual_check import inspect_svg


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("out/visual-check"))
    args = parser.parse_args()
    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        for path in args.svg:
            results.append(inspect_svg(page, path, args.output_dir / f"{path.stem}.png"))
        browser.close()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "report.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))
    return int(any(result["errors"] for result in results))


if __name__ == "__main__":
    raise SystemExit(main())
