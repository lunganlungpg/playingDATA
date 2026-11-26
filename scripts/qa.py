"""One-command QA gate checking lint, tests, notebooks, sync, budgets, SVGs, and links."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import nbformat

REPO_ROOT = Path(__file__).resolve().parents[1]

FORBIDDEN_STRINGS: tuple[str, ...] = ("TODO", "FIXME", "NotImplementedError", "lorem ipsum")

GIF_LIMIT = 2_500_000
PNG_LIMIT = 600 * 1024
SVG_LIMIT = 60 * 1024
NOTEBOOK_LIMIT = 3_000_000
CELL_OUTPUT_LIMIT = 1_000_000
HTML_LIMIT = 200 * 1024
REPO_LIMIT = 25_000_000


def _run_step(cmd: list[str]) -> tuple[bool, str]:
    """Run a subprocess in REPO_ROOT and return ``(ok, summary_output)``."""
    proc = subprocess.run(cmd, cwd=REPO_ROOT, capture_output=True, text=True, check=False)
    output = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode == 0, output


def check_forbidden_strings() -> tuple[bool, str]:
    """Scan code, notebooks, docs, and README for unfinished placeholders."""
    targets: list[Path] = []
    targets.extend(sorted((REPO_ROOT / "src").rglob("*.py")))
    targets.extend(p for p in sorted((REPO_ROOT / "scripts").rglob("*.py")) if p.name != "qa.py")
    targets.extend(sorted((REPO_ROOT / "docs").rglob("*.html")))
    readme = REPO_ROOT / "README.md"
    if readme.exists():
        targets.append(readme)

    hits: list[str] = []
    for path in targets:
        text = path.read_text(encoding="utf-8", errors="replace")
        for token in FORBIDDEN_STRINGS:
            pattern = re.escape(token)
            flags = re.IGNORECASE if token == "lorem ipsum" else 0
            if re.search(pattern, text, flags=flags):
                hits.append(f"{path.relative_to(REPO_ROOT)}: {token}")

    for nb_path in sorted(REPO_ROOT.glob("[0-9][0-9]_*/*.ipynb")):
        nb = nbformat.read(nb_path, as_version=4)
        for idx, cell in enumerate(nb.cells):
            for token in FORBIDDEN_STRINGS:
                flags = re.IGNORECASE if token == "lorem ipsum" else 0
                if re.search(re.escape(token), cell.source, flags=flags):
                    hits.append(f"{nb_path.relative_to(REPO_ROOT)} cell {idx}: {token}")

    if hits:
        return False, "Found forbidden markers:\n  " + "\n  ".join(hits)
    return True, "No forbidden placeholder strings found."


def check_size_budgets() -> tuple[bool, str]:
    """Enforce asset, HTML, notebook, cell output, and total repository size budgets."""
    failures: list[str] = []

    for gif in (REPO_ROOT / "docs" / "assets" / "gifs").glob("*.gif"):
        if gif.stat().st_size > GIF_LIMIT:
            failures.append(f"{gif.name}: {gif.stat().st_size} > {GIF_LIMIT}")
    for png in (REPO_ROOT / "docs" / "assets" / "figures").glob("*.png"):
        if png.stat().st_size > PNG_LIMIT:
            failures.append(f"{png.name}: {png.stat().st_size} > {PNG_LIMIT}")
    for svg in (REPO_ROOT / "docs").rglob("*.svg"):
        if svg.stat().st_size > SVG_LIMIT:
            failures.append(f"{svg.name}: {svg.stat().st_size} > {SVG_LIMIT}")

    for html_path in (REPO_ROOT / "docs").glob("*.html"):
        raw = html_path.read_text(encoding="utf-8")
        stripped = re.sub(
            r"<!-- DATA:START -->.*?<!-- DATA:END -->", "", raw, flags=re.DOTALL
        )
        size = len(stripped.encode("utf-8"))
        if size > HTML_LIMIT:
            failures.append(f"{html_path.name} (excl. data): {size} > {HTML_LIMIT}")

    for nb_path in sorted(REPO_ROOT.glob("[0-9][0-9]_*/*.ipynb")):
        if nb_path.stat().st_size > NOTEBOOK_LIMIT:
            failures.append(f"{nb_path.name}: {nb_path.stat().st_size} > {NOTEBOOK_LIMIT}")
        nb = nbformat.read(nb_path, as_version=4)
        for idx, cell in enumerate(nb.cells):
            for out in cell.get("outputs", []):
                out_bytes = len(str(out).encode("utf-8"))
                if out_bytes > CELL_OUTPUT_LIMIT:
                    failures.append(
                        f"{nb_path.name} cell {idx} output: {out_bytes} > {CELL_OUTPUT_LIMIT}"
                    )

    total = 0
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in {".git", ".venv", "__pycache__", ".pytest_cache"}]
        for fname in files:
            total += (Path(root) / fname).stat().st_size
    if total > REPO_LIMIT:
        failures.append(f"Total repo size {total} > {REPO_LIMIT}")

    if failures:
        return False, "Budget exceeded:\n  " + "\n  ".join(failures)
    return True, f"All budgets passed (tracked repo size: {total / 1024 / 1024:.2f} MB)."


def check_svg_xml() -> tuple[bool, str]:
    """Parse every SVG under docs/ to verify well-formed XML."""
    svgs = sorted((REPO_ROOT / "docs").rglob("*.svg"))
    if not svgs:
        return False, "No SVG assets found under docs/."
    errors: list[str] = []
    for svg in svgs:
        try:
            ET.parse(svg)
        except ET.ParseError as exc:
            errors.append(f"{svg.relative_to(REPO_ROOT)}: {exc}")
    if errors:
        return False, "Invalid SVG XML:\n  " + "\n  ".join(errors)
    return True, f"All {len(svgs)} SVGs parsed as valid XML."


def check_relative_links() -> tuple[bool, str]:
    """Validate relative links in all Markdown and HTML files."""
    files = [*sorted(REPO_ROOT.glob("*.md")), *sorted((REPO_ROOT / "docs").glob("*.html"))]
    broken: list[str] = []

    def _is_external(target: str) -> bool:
        return (
            not target
            or target.startswith("#")
            or target.startswith("http://")
            or target.startswith("https://")
            or target.startswith("mailto:")
            or target.startswith("data:")
            or target.startswith("javascript:")
        )

    for path in files:
        text = path.read_text(encoding="utf-8")
        scan_text = text
        if path.suffix == ".html":
            scan_text = re.sub(r"<script\b[^>]*>.*?</script>", "", text, flags=re.DOTALL | re.I)
            scan_text = re.sub(r"<style\b[^>]*>.*?</style>", "", scan_text, flags=re.DOTALL | re.I)
        # HTML src / href attributes
        for match in re.finditer(r'(?:href|src)="([^"]+)"', scan_text):
            target = match.group(1).split("#", 1)[0].split("?", 1)[0].strip()
            if _is_external(target) or "${" in target:
                continue
            if not (path.parent / target).exists():
                broken.append(f"{path.relative_to(REPO_ROOT)} -> {target}")
        # Markdown links [label](target)
        if path.suffix == ".md":
            for match in re.finditer(r"\[[^\]]+\]\(([^)\s]+)", scan_text):
                target = match.group(1).split("#", 1)[0].split("?", 1)[0].strip()
                if _is_external(target):
                    continue
                if not (path.parent / target).exists():
                    broken.append(f"{path.relative_to(REPO_ROOT)} -> {target}")

    if broken:
        return False, "Broken relative links:\n  " + "\n  ".join(broken)
    return True, f"Checked relative links in {len(files)} Markdown/HTML files (0 broken)."


def main() -> int:
    """Run all 9 QA gates and print a formatted pass/fail summary table."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ci", action="store_true", help="CI mode flag.")
    args = parser.parse_args()
    _ = args.ci

    py = sys.executable
    results: list[tuple[str, bool, str]] = []

    checks: list[tuple[str, object]] = [
        ("1. ruff check", [py, "-m", "ruff", "check", "."]),
        ("2. pytest -q", [py, "-m", "pytest", "-q"]),
        ("3. run notebooks", [py, str(REPO_ROOT / "scripts" / "run_notebooks.py")]),
        ("4. readme sync", [py, str(REPO_ROOT / "scripts" / "update_readme_table.py"), "--check"]),
        ("5. site sync", [py, str(REPO_ROOT / "scripts" / "build_site.py"), "--check"]),
        ("6. forbidden strings", check_forbidden_strings),
        ("7. size budgets", check_size_budgets),
        ("8. svg xml", check_svg_xml),
        ("9. relative links", check_relative_links),
    ]

    for name, action in checks:
        print(f"Running {name}...")
        if isinstance(action, list):
            ok, detail = _run_step(action)
        else:
            ok, detail = action()
        results.append((name, ok, detail))
        if detail:
            print(detail)

    print("\n=== QA SUMMARY ===")
    print(f"{'Check':<22} {'Status':<8}")
    print("-" * 32)
    all_ok = True
    for name, ok, _detail in results:
        status = "PASS" if ok else "FAIL"
        print(f"{name:<22} {status:<8}")
        if not ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
