"""Inline results/*.json into docs/*.html for offline and GitHub Pages rendering."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = REPO_ROOT / "results"
DOCS_DIR = REPO_ROOT / "docs"

START_MARKER = "<!-- DATA:START -->"
END_MARKER = "<!-- DATA:END -->"


def build_site_payload() -> str:
    """Assemble deterministic JSON payload from results/*.json."""
    modules = []
    for mod_id in ("00", "01", "02", "03", "04"):
        p = RESULTS_DIR / f"{mod_id}.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing results file: {p}")
        modules.append(json.loads(p.read_text(encoding="utf-8")))

    site_03 = json.loads((RESULTS_DIR / "site_03.json").read_text(encoding="utf-8"))
    site_04 = json.loads((RESULTS_DIR / "site_04.json").read_text(encoding="utf-8"))
    payload = {
        "modules": modules,
        "site_03": site_03,
        "site_04": site_04,
    }
    return json.dumps(payload, separators=(",", ":"), sort_keys=True)


def main() -> int:
    """Inject data JSON into docs/*.html or verify with ``--check``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Exit nonzero if docs HTML is stale.")
    args = parser.parse_args()

    payload_json = build_site_payload()
    block = (
        f"{START_MARKER}\n"
        f'<script type="application/json" id="site-data">{payload_json}</script>\n'
        f"{END_MARKER}"
    )
    pattern = re.compile(re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER), flags=re.DOTALL)

    html_files = sorted(DOCS_DIR.glob("*.html"))
    if not html_files:
        print("ERROR: No HTML files found under docs/.")
        return 1

    stale = False
    touched = 0
    for html_path in html_files:
        text = html_path.read_text(encoding="utf-8")
        if START_MARKER not in text or END_MARKER not in text:
            continue
        touched += 1
        updated = pattern.sub(lambda _m: block, text, count=1)
        if args.check:
            if updated != text:
                print(f"STALE: {html_path.relative_to(REPO_ROOT)}")
                stale = True
        else:
            html_path.write_text(updated, encoding="utf-8")
            print(f"Updated {html_path.relative_to(REPO_ROOT)}")

    if touched == 0:
        print("ERROR: No HTML files contained DATA markers.")
        return 1
    if args.check:
        if stale:
            return 1
        print("All docs/*.html inlined site-data blocks are in sync.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
