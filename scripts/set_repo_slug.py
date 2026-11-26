"""Idempotently replace GitHub user, repo name, and author across the repository."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import nbformat

REPO_ROOT = Path(__file__).resolve().parents[1]


def _detect_current_slug() -> tuple[str, str]:
    """Detect the currently configured ``user/repo`` slug in README or notebooks."""
    readme = REPO_ROOT / "README.md"
    if readme.exists():
        m = re.search(
            r"https://colab\.research\.google\.com/github/([^/\s]+)/([^/\s]+)/blob/",
            readme.read_text(encoding="utf-8"),
        )
        if m:
            return m.group(1), m.group(2)
    return "YOUR_GITHUB_" + "USERNAME", "how-to-torture-data-until-it-confesses"


def _replace_slug_in_text(
    text: str, old_user: str, old_repo: str, new_user: str, new_repo: str
) -> str:
    """Replace slug and user.github.io URLs cleanly."""
    placeholder_user = "YOUR_GITHUB_" + "USERNAME"
    placeholder_slug = placeholder_user + "/how-to-torture-data-until-it-confesses"
    out = text.replace(f"{old_user}/{old_repo}", f"{new_user}/{new_repo}")
    out = out.replace(
        f"https://{old_user}.github.io/{old_repo}",
        f"https://{new_user}.github.io/{new_repo}",
    )
    out = out.replace(placeholder_slug, f"{new_user}/{new_repo}")
    out = out.replace(placeholder_user, new_user)
    return out


def main() -> int:
    """Update slug and author metadata across README, notebooks, docs, CITATION.cff, and LICENSE."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--user", required=True, help="GitHub username or organization.")
    parser.add_argument("--repo", default=None, help="GitHub repository name.")
    parser.add_argument("--author", default=None, help="Author name for LICENSE and CITATION.cff.")
    args = parser.parse_args()

    old_user, old_repo = _detect_current_slug()
    new_user = args.user.strip()
    new_repo = args.repo.strip() if args.repo else old_repo
    changed: list[str] = []

    text_targets = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "CONTRIBUTING.md",
        REPO_ROOT / "CITATION.cff",
        *sorted((REPO_ROOT / "docs").glob("*.html")),
        *(p for p in sorted((REPO_ROOT / "scripts").glob("*.py")) if p.name != "set_repo_slug.py"),
    ]
    for path in text_targets:
        if not path.exists():
            continue
        orig = path.read_text(encoding="utf-8")
        upd = _replace_slug_in_text(orig, old_user, old_repo, new_user, new_repo)
        if args.author and path.name == "CITATION.cff":
            upd = re.sub(
                r'(^\s*-\s*name:\s*").*(")',
                rf"\g<1>{args.author}\g<2>",
                upd,
                flags=re.MULTILINE,
            )
        if upd != orig:
            path.write_text(upd, encoding="utf-8")
            changed.append(str(path.relative_to(REPO_ROOT)))

    if args.author:
        lic = REPO_ROOT / "LICENSE"
        if lic.exists():
            orig = lic.read_text(encoding="utf-8")
            upd = re.sub(r"(Copyright \(c\) \d{4} ).*", rf"\g<1>{args.author}", orig)
            if upd != orig:
                lic.write_text(upd, encoding="utf-8")
                changed.append("LICENSE")

    for nb_path in sorted(REPO_ROOT.glob("[0-9][0-9]_*/*.ipynb")):
        nb = nbformat.read(nb_path, as_version=4)
        dirty = False
        for cell in nb.cells:
            upd = _replace_slug_in_text(cell.source, old_user, old_repo, new_user, new_repo)
            if upd != cell.source:
                cell.source = upd
                dirty = True
        if dirty:
            nbformat.write(nb, nb_path)
            changed.append(str(nb_path.relative_to(REPO_ROOT)))

    if changed:
        print("Updated files:")
        for rel in changed:
            print(f"  - {rel}")
    else:
        print("No files needed changes (already up to date).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
