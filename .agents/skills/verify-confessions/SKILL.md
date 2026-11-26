---
name: verify-confessions
description: >-
  Run the full How to Torture Data Until It Confesses verification suite (ruff,
  pytest, fresh-kernel notebook execution, README and site sync, forbidden-string
  checks, size budgets, SVG XML validation, and relative-link checks) via
  scripts/qa.py.
---

# Verify Confessions

Use this skill whenever the user invokes `/verify-confessions` or asks to verify the repository after editing code, notebooks, figures, `README.md`, or `docs/*.html`.

## Steps

1. From the repository root, run the master QA gate inside the project's virtual environment:
   - Windows: `.venv\Scripts\python.exe scripts\qa.py`
   - macOS / Linux: `.venv/bin/python scripts/qa.py`
   - Fallback if already activated: `python scripts/qa.py`
2. Inspect the `QA SUMMARY` table and confirm all 9 checks report `PASS`:
   - `1. ruff check`
   - `2. pytest -q`
   - `3. run notebooks` (confirm all notebooks finish under 60 seconds with zero stderr warnings)
   - `4. readme sync`
   - `5. site sync`
   - `6. forbidden strings`
   - `7. size budgets`
   - `8. svg xml`
   - `9. relative links`
3. If check 4 (`readme sync`) or check 5 (`site sync`) fails because `results/*.json` changed, run:
   - `python scripts/update_readme_table.py`
   - `python scripts/build_site.py`
   and re-run `python scripts/qa.py`.
4. Report the exact summary table and per-notebook execution runtimes to the user.
