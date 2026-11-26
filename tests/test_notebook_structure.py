"""Structural, prose-budget, and honesty-rule tests for module notebooks."""

from __future__ import annotations

import re

import nbformat
import pytest

from src.torture_chamber import REPO_ROOT

MODULE_NOTEBOOKS: tuple[tuple[str, str, set[str]], ...] = (
    ("00", "00_the_misunderstood_p/00_the_misunderstood_p.ipynb", {"0.03"}),
    ("01", "01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb", set()),
    ("02", "02_harking_the_noise/02_harking_the_noise.ipynb", set()),
    ("03", "03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb", set()),
    ("04", "04_the_005_cliff/04_the_005_cliff.ipynb", {"0.049", "0.051"}),
)

ACT_HEADINGS: tuple[str, ...] = (
    "## 🕯️ Act I — The Confession (The Sin)",
    "## 🔥 Act II — The Torture (Naive Analysis)",
    "## 🔦 Act III — The Reality Check (Visual Punchline)",
    "## 😇 Act IV — The Redemption (Proper Correction)",
)


def count_sentences(text: str) -> int:
    """Count sentences split by '.', '!' or '?' followed by optional quotes/brackets + space/end.

    Decimals such as ``0.05`` do not trigger a split because a digit follows the dot.
    """
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return 0
    boundaries = re.findall(r'(?<!\d)[.!?]+(?:["\'\)\]]*)(?=\s|$)', cleaned)
    return len(boundaries)


def _strip_heading_lines(source: str) -> str:
    """Return paragraph prose excluding markdown heading lines and callout prefixes."""
    lines = [
        line.strip()
        for line in source.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    return " ".join(lines)


@pytest.mark.parametrize(("mod_id", "rel_path", "allowed_p"), MODULE_NOTEBOOKS)
def test_notebook_arc_and_honesty(mod_id: str, rel_path: str, allowed_p: set[str]) -> None:
    nb_path = REPO_ROOT / rel_path
    if not nb_path.exists():
        pytest.skip(f"{rel_path} not authored yet (built in Phase 2).")

    nb = nbformat.read(nb_path, as_version=4)
    cells = nb.cells
    assert cells, f"{rel_path} has no cells."

    first_src = cells[0].source
    assert "colab.research.google.com" in first_src
    assert "colab-badge.svg" in first_src

    md_sources = [c.source for c in cells if c.cell_type == "markdown"]
    all_md = "\n\n".join(md_sources)
    code_sources = [c.source for c in cells if c.cell_type == "code"]
    assert len(code_sources) <= 16

    # Check exact act headings in order
    positions: list[int] = []
    for heading in ACT_HEADINGS:
        idx = all_md.find(heading)
        assert idx != -1, f"Missing heading {heading!r} in {rel_path}"
        positions.append(idx)
    assert positions == sorted(positions), f"Act headings out of order in {rel_path}"
    assert "## 🧾 Case Closed" in all_md

    # Act I sentence count == 3
    act1_cells = [s for s in md_sources if ACT_HEADINGS[0] in s]
    assert len(act1_cells) == 1
    act1_body = _strip_heading_lines(act1_cells[0].split(ACT_HEADINGS[0], 1)[1])
    assert count_sentences(act1_body) == 3, f"Act I in {rel_path} must have 3 sentences."

    # Rule of thumb sentence count == 2
    rule_cells = [s for s in md_sources if "### 📏 Rule of thumb" in s]
    assert len(rule_cells) == 1
    rule_body = _strip_heading_lines(rule_cells[0].split("### 📏 Rule of thumb", 1)[1])
    assert count_sentences(rule_body) == 2, f"Rule of thumb in {rel_path} must have 2 sentences."

    # Audit and evidence locker cells
    all_code = "\n".join(code_sources)
    assert "Reviewer 2 Audit" in all_md or "Reviewer 2 Audit" in all_code
    assert "assert " in all_code
    assert f"{mod_id}.json" in all_code

    # Honesty check: no seed-dependent p = 0.xxx values in Markdown prose
    for cell_src in md_sources:
        for match in re.finditer(r"\bp\s*=\s*(0\.\d+)", cell_src):
            val = match.group(1)
            assert val in allowed_p, (
                f"Disallowed p = {val} found in Markdown cell of {rel_path}; "
                f"allowed predicate-guaranteed values: {sorted(allowed_p)}"
            )
