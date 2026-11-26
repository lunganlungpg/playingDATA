"""Regenerate or verify the README Sin vs Redemption table from results/*.json."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
README_PATH = REPO_ROOT / "README.md"
RESULTS_DIR = REPO_ROOT / "results"

START_MARKER = "<!-- SIN_TABLE:START -->"
END_MARKER = "<!-- SIN_TABLE:END -->"

NOTEBOOK_PATHS: dict[str, str] = {
    "00": "00_the_misunderstood_p/00_the_misunderstood_p.ipynb",
    "01": "01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb",
    "02": "02_harking_the_noise/02_harking_the_noise.ipynb",
    "03": "03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb",
    "04": "04_the_005_cliff/04_the_005_cliff.ipynb",
}


def _detect_slug(readme_text: str) -> str:
    """Detect the GitHub user/repo slug already present in README.md."""
    pattern = r"https://colab\.research\.google\.com/github/([^/\s]+/[^/\s]+)/blob/"
    match = re.search(pattern, readme_text)
    if match:
        return match.group(1)
    return "lunganlungpg/playingDATA"


def build_table(slug: str) -> str:
    """Build the Markdown Sin vs Redemption table from committed results/*.json."""
    header = (
        "| # | Case | The Sin | Tortured result | The Redemption | Honest result | "
        "Sin works on pure noise | Open |\n"
        "|---|---|---|---|---|---|---|---|"
    )
    rows: list[str] = [header]
    for mod_id in sorted(NOTEBOOK_PATHS):
        json_path = RESULTS_DIR / f"{mod_id}.json"
        if not json_path.exists():
            raise FileNotFoundError(f"Missing results file: {json_path}")
        data = json.loads(json_path.read_text(encoding="utf-8"))
        nb_rel = NOTEBOOK_PATHS[mod_id]
        colab_url = f"https://colab.research.google.com/github/{slug}/blob/main/{nb_rel}"
        badge = f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]({colab_url})"
        case_link = f"[{data['case_title']}]({nb_rel})"
        rows.append(
            f"| {mod_id} | {case_link} | {data['sin_label']} | {data['sin_display']} | "
            f"{data['redemption_label']} | {data['honest_display']} | "
            f"{data['sin_success_display']} | {badge} |"
        )
    return "\n".join(rows)


def main() -> int:
    """Update README.md or verify synchronization with ``--check``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit nonzero if README table is stale.",
    )
    args = parser.parse_args()

    readme_text = README_PATH.read_text(encoding="utf-8")
    if START_MARKER not in readme_text or END_MARKER not in readme_text:
        print(f"ERROR: Markers {START_MARKER} / {END_MARKER} missing in README.md")
        return 1

    slug = _detect_slug(readme_text)
    table_md = build_table(slug)
    pattern = re.compile(
        re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
        flags=re.DOTALL,
    )
    replacement = f"{START_MARKER}\n{table_md}\n{END_MARKER}"
    updated = pattern.sub(replacement, readme_text, count=1)

    if args.check:
        if updated != readme_text:
            print("README.md Sin vs Redemption table is out of sync with results/*.json.")
            return 1
        print("README.md Sin vs Redemption table is in sync.")
        return 0

    README_PATH.write_text(updated, encoding="utf-8")
    print("Updated README.md Sin vs Redemption table.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
