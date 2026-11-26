# Contributing — Confess a New Sin

Want to add a fresh statistical self-deception to *How to Torture Data Until It Confesses*? Every new module follows the exact structure and honesty contract below so the repository never tortures data itself.

## Module Template & Checklist

1. **Folder & Naming**
   - Create `0X_<snake_case_title>/0X_<snake_case_title>.ipynb`.
   - Keep heavy statistical logic in `src/` with type hints and NumPy-style docstrings.

2. **Exact 4-Act Narrative Arc**
   - **Case File cell**: Colab badge first, `# 🗂️ Case File #0X — <Title>`, metadata table (including caffeine level), and three `You'll learn to:` bullets.
   - **🧰 Setup cell**: Use the standard `_find_repo_root` + Colab clone cell followed by `show_case_card("0X")`.
   - **Act I (`## 🕯️ Act I — The Confession (The Sin)`)**: **Exactly 3 sentences**, first-person 2:00 AM voice, zero seed-dependent numbers, no abbreviations such as `e.g.`.
   - **Act II (`## 🔥 Act II — The Torture (Naive Analysis)`)**: Run the sin on pure null data (or twin studies), print the fake abstract/press release, and print the **🔍 Seed-shopping disclosure** (`seed`, `tries`, and bare-sin success rate).
   - **Act III (`## 🔦 Act III — The Reality Check (Visual Punchline)`)**: Sketchy `two_am_style()` hero figure with a `busted` stamp, optional supporting figure, and deterministic animation.
   - **Act IV (`## 😇 Act IV — The Redemption (Proper Correction)`)**: Clean `morning_after_style()` fix, `> 🧐 **Reviewer 2:**` callout, **Myth vs Fact** callout, `styled_summary(...)` comparison table, and `### 📏 Rule of thumb` of **exactly 2 sentences**.
   - **Case Closed (`## 🧾 Case Closed`)**: `🧪 Try it yourself`, `🧠 Concept Check` (3 MCQs with `<details>` answers), `🧐 Reviewer 2 Audit` assertions, `📦 Evidence locker` writing `results/0X.json`, and verified `📚 Go deeper` citations.

3. **Statistical Non-Negotiables**
   - All randomness passes through explicit `np.random.default_rng(seed)` (never global `np.random.seed`).
   - Shopped seeds live in `CONFESSION_SEEDS` inside `src/torture_chamber.py` and re-check dynamically via `get_confession_seed()`.
   - Exact CIs (Student-t / noncentral-t via `scipy.stats.nct` + `brentq`) must agree with two-sided p-values.
   - Never type computed numbers into Markdown, `README.md`, or `docs/*.html`.

4. **Verification Before Opening a PR**
   ```bash
   python scripts/build_assets.py
   python scripts/update_readme_table.py
   python scripts/build_site.py
   python scripts/qa.py
   ```
   All 9 checks in `scripts/qa.py` must pass green with zero stderr warnings or tracebacks.
