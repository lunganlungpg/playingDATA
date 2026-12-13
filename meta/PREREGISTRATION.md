# 🔦 BUILD PROMPT — *How to Torture Data Until It Confesses*

*A field guide to p-hacking, HARKing, and statistical self-deception—and how to actually fix them*

> **Agent: read this entire file before you touch anything.** `AGENTS.md` holds the always-on house rules (tone, statistics, honesty, platform gotchas). This file is the full spec. In Phase 0 you will move it to `meta/PREREGISTRATION.md`: the repo pre-registers itself, then logs its own deviations, the way a good Registered Report would.

---

## 0. The ten commandments (TL;DR)

1. **Correctness first.** When trade-offs appear, the order is statistics → runs everywhere → beginner clarity → visuals → jokes.
2. **Pure noise only.** Every sin runs on data whose true effect is zero. (Module 04 is the one exception: the same true effect in both labs.)
3. **Guaranteed confessions.** Every sin prints a shiny `p < 0.05`. Every redemption exposes the null or the uncertainty. Tests and an in-notebook audit cell enforce both.
4. **Openly shopped seeds.** Seeds come from a logged search, and every notebook discloses how often the sin "works" on pure noise. That number is the lesson.
5. **The exact 4-act arc** in every module notebook: a 5-minute read that runs in under 60 seconds.
6. **Learn as you laugh.** Every joke carries a concept. Punch at practices, never at people.
7. **No hand-typed results.** Numbers flow from code → `results/*.json` → README and HTML.
8. **Original art only:** SVG plus matplotlib. No copyrighted characters, comics, memes, stills or logos.
9. **No TODOs, stubs, placeholder functions, fake numbers or fake citations.**
10. **Plan → build in phases → verify by running → show evidence.** If something here is impossible, stop and ask.

---

## 1. Product brief

**Pitch:** Commit five classic statistical sins on pure noise, watch the data "confess," then learn the fix that makes the confession inadmissible.

**Audience:** researchers, grad students and analysts who have ever stared at `p = 0.054` and felt a sudden urge to "check for outliers." Assume they've run a t-test. Don't assume they can define a p-value.

**Tone:** a friendly peer reviewer roasting your worst habits (sharp, self-aware, funny), paired with rigorous, practical statistical corrections.

**Learning promise:** after about 30 minutes, a reader can
1. explain why p-values are uniform when nothing is going on,
2. recognize the sins in their own workflow,
3. apply the matching fixes in Python,
4. report effect sizes with confidence intervals instead of verdicts.

**Success test:** someone opens the README, smiles within 10 seconds, opens a notebook in Colab in one click, and leaves with a rule of thumb they'll remember at 2:00 AM.

---

## 2. Non-negotiables carried over from the original brief

- **Stack:** Python with `numpy`, `pandas`, `scipy`, `statsmodels`, `matplotlib` and `seaborn`, in modular Jupyter notebooks that run with one click in Google Colab, plus a clean `src/` package. Allowed helpers: `Pillow` (GIF writer), `Jinja2` (pandas Styler) and optional `ipywidgets`. Nothing else at runtime.
- **The four required modules**, with exactly these folder names: `01_the_p_hacking_buffet/`, `02_harking_the_noise/`, `03_the_inconvenient_outlier/`, `04_the_005_cliff/`.
- **`src/torture_chamber.py`:** reproducible null and noisy dataset generators with fixed random seeds.
- **Every module notebook follows this exact arc**, with these headings in this order:
  1. `## 🕯️ Act I — The Confession (The Sin)`: a relatable story of the "harmless tweak" made at 2:00 AM before a deadline. **Exactly 3 sentences**, in the first person.
  2. `## 🔥 Act II — The Torture (Naive Analysis)`: the biased workflow on data where the true effect is zero, printing a shiny, publishable `p < 0.05`.
  3. `## 🔦 Act III — The Reality Check (Visual Punchline)`: one crisp hero plot exposing the illusion, plus at most one supporting plot.
  4. `## 😇 Act IV — The Redemption (Proper Correction)`: the right safeguard, a before-vs-after summary table, and a closing rule of thumb of **exactly 2 sentences**.
- **README:** opens with the Coase quote (see the fact-check footnote in §8) and a **Sin vs Redemption** table comparing each fake p-value with its corrected result. It also has "Open in Colab" badges for every notebook, a 3-step Quick Start (`git clone`, `pip install -r requirements.txt`, `jupyter lab`) and an MIT License note.
- **Reproducible and bug-free:** fixed seeds, so every tortured analysis reliably gives `p < 0.05` and every corrected one exposes the null or the uncertainty. No `TODO`s, placeholder functions or stubs. The only allowed placeholder is the GitHub slug, which a script replaces (§11).

---

## 3. Upgrades beyond the original brief

1. **Module 00, "The Misunderstood p"** (new, core): a 3-minute primer that uses the same 4-act arc, so beginners know what a p-value is before they watch one get tortured.
2. **Seed-shopping disclosure:** we openly p-hack our own seeds, and each notebook reports the share of seeds on which its sin works. Expected rates: ≈5% (00), ≈64% (01), ≈100% (02), ≈49% (03, at six deletions), ≈51% (04, which is just the study's power).
3. **Reviewer 2 Audit cells:** assertions at the end of every notebook that fail if the narrative and the numbers disagree.
4. **A visual identity:** sketchy "2 AM" plots for the sins and clean "morning after" plots for the redemptions, plus rubber-stamp overlays, an animated SVG banner, case-file cards, a mascot, five GIFs and Mermaid diagrams.
5. **A GitHub Pages site** with three interactive mini-labs and a playable p-hacking Bingo card.
6. **A self-checking repo:** pytest calibration tests against theory, notebook-structure tests, a README sync check, one-command QA, and CI.
7. **Self-pre-registration:** this file becomes `meta/PREREGISTRATION.md`, with a deviations log.
8. **Stretch goals:** a bonus Module 05 on optional stopping, a printable cheat sheet and a "Certificate of Statistical Rehabilitation."

---

## 4. Repository blueprint

```text
how-to-torture-data-until-it-confesses/
├── README.md
├── AGENTS.md                         # house rules (already present; keep it)
├── LICENSE                           # MIT, 2026, author from Phase 0
├── CITATION.cff
├── CONTRIBUTING.md                   # "Confess a new sin": module template + checklist
├── requirements.txt
├── requirements-dev.txt
├── constraints.txt                   # exact versions from the dev env, used only by CI's main job
├── ruff.toml                         # lint config (per-file ignore E402 for notebooks)
├── .gitignore
├── .github/workflows/ci.yml
├── meta/
│   └── PREREGISTRATION.md            # this file, moved in Phase 0, plus the deviations log
├── src/
│   ├── __init__.py
│   ├── torture_chamber.py            # generators, seed registry, seed shopping, REPO_ROOT
│   ├── sins.py                       # the naive workflows (and their fake abstracts)
│   ├── redemption.py                 # the fixes
│   ├── style.py                      # palette, 2-AM vs morning-after styles, stamps, tables
│   └── animate.py                    # deterministic GIF / jshtml builders
├── 00_the_misunderstood_p/00_the_misunderstood_p.ipynb
├── 01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb
├── 02_harking_the_noise/02_harking_the_noise.ipynb
├── 03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb
├── 04_the_005_cliff/04_the_005_cliff.ipynb
├── results/                          # machine-written evidence (committed): 00.json … 04.json, site_03.json, site_04.json
├── docs/                             # GitHub Pages root (Settings → Pages → main, /docs)
│   ├── index.html                    # landing page + 3 interactive mini-labs
│   ├── bingo.html                    # Researcher-Degrees-of-Freedom Bingo
│   └── assets/
│       ├── banner-dark.svg  banner-light.svg  lil-p.svg
│       ├── cards/case-00.svg … case-04.svg
│       ├── gifs/                     # 5 animations
│       └── figures/                  # static PNGs used by the README and the site
├── scripts/
│   ├── qa.py                         # one command: lint + tests + notebooks + sync + sizes + links
│   ├── run_notebooks.py              # execute all notebooks in place (nbclient)
│   ├── build_assets.py               # regenerate every figure and GIF
│   ├── build_site.py                 # inline results JSON into docs/*.html (+ --check)
│   ├── update_readme_table.py        # regenerate the Sin vs Redemption table (+ --check)
│   └── set_repo_slug.py              # replace YOUR_GITHUB_USERNAME / author everywhere
└── tests/
    ├── test_generators.py
    ├── test_confessions.py
    ├── test_calibration.py
    ├── test_seed_shop.py
    └── test_notebook_structure.py
```

Stretch only: `05_bonus_the_peeking_problem/`, `docs/cheatsheet.html`, `docs/certificate.html`.

---

## 5. The engine (`src/`)

Write pure functions with explicit `seed`/`rng` arguments, frozen dataclasses for results, type hints and NumPy-style docstrings. Module-level constants: `ALPHA = 0.05`, `REPO_ROOT = Path(__file__).resolve().parents[1]`, and `SPLIT_SEED = 2026` (a fixed design constant for Module 02's holdout split; it is never shopped).

### 5.1 `src/torture_chamber.py`: generators and seed shopping

- **`CONFESSION_SEEDS: dict[str, int]`** has one entry per story: `"00_single_study"`, `"01_buffet"`, `"02_hark"`, `"03_jazz"`, `"04_lab_a"`, `"04_lab_b"`. Hard-code the values after running the search once, with a comment showing the exact command that found them.
- **`seed_shop(confesses, start=0, max_tries=20_000) -> SeedReport`** returns the first seed whose `confesses(seed)` predicate is true, plus how many seeds were tried. If none is found, it raises a clear error.
- **`sin_success_rate(sin_works, n_seeds=1000, start=100_000) -> float`** returns the share of fresh seeds on which the **bare sin** works: just `p < 0.05`, not the full storytelling predicate. Use a seed range disjoint from the shopped seeds.
- **`get_confession_seed(name) -> int`** returns the stored seed after re-checking its predicate. If the check fails (for example, because a different NumPy produced a different stream), it re-shops and prints a friendly disclosure.
- **Generators** return tidy `pandas.DataFrame`s with descriptive column names, and set `df.attrs["truth"]` to describe the true effect.
  - **`make_miracle_gummies_trial(n_per_group=40, n_outcomes=20, seed=…)`**: a fictional supplement RCT with twenty independent N(0, 1) outcomes, none related to `group`. Use silly but clear names, for example: `sleep_quality, mood, memory_recall, reaction_time, focus_minutes, sock_matching_accuracy, houseplant_survival, inbox_zero_days, parallel_parking_score, joke_delivery, dream_vividness, sudoku_speed, spreadsheet_confidence, hiccup_frequency, playlist_curation, umbrella_remembering, small_talk_stamina, typing_speed, pun_tolerance, browser_tabs_closed`. An optional `slice_by="subgroups"` mode tests one outcome across 20 subgroups instead, for the "Try it yourself" cell.
  - **`make_lifestyle_survey(n=200, n_vars=30, seed=…)`**: 30 mutually independent standardized variables, such as `cups_of_coffee_z`, `houseplants_owned_z`, `browser_tabs_open_z`, `alarm_snoozes_z`, `hot_sauce_tolerance_z`, `reply_all_incidents_z`, ….
  - **`make_jazz_and_exams(n=40, seed=…)`**: `jazz_hours_per_week` and `exam_score`, drawn independently (true slope = 0). The story's hypothesis is a positive slope.
  - **`make_twin_labs(true_d=0.4, n_per_group=50, seed_a=…, seed_b=…)`**: two independent labs running the identical protocol with the identical true effect.
  - **`make_single_study(n_per_group=30, seed=…)`**: one null two-group study, for Module 00.

### 5.2 `src/sins.py`: the naive workflows

- **`buffet(df) -> BuffetResult`**: a Welch t-test per outcome. Returns all p-values and the "best bite."
- **`hark(df) -> HarkResult`**: all pairwise Pearson correlations (vectorized). Returns the winner by |r|, its p-value, the number of pairs and the number of "significant" pairs.
- **`delete_until_significant(x, y, direction=+1, max_deletions=6) -> DeletionPath`**: the asymmetric, greedy sin. At each step, remove the single point whose removal most increases t in the hypothesized direction, and stop at the first p < 0.05 with the right sign. Return a step table: step, removed participant, excuse, slope, p, n.
- **`excuse_generator(rng)`**: seeded post-hoc excuses, one attached to each deletion. Write at least 12 originals in this spirit: "finished suspiciously fast," "probably misread the instructions," "their pencil looked untrustworthy," "Mercury was in retrograde."
- **`cliff_verdict(p)`**: binary verdict theater, either `"🎉 SIGNIFICANT — BREAKTHROUGH"` or `"💀 NOT SIGNIFICANT — FILE DRAWER"`.
- **`fake_abstract(...)` / `press_release(...)`**: print the sin's result in hype-speak; this is where seed-specific facts live. Include an original **"Thesaurus of Desperation"** for near-misses ("significance-adjacent," "statistically shy," "p-curious," "on the cusp of the cusp"). Write originals; don't copy published lists.
- Stretch: **`peek_until_significant(...)`**.

### 5.3 `src/redemption.py`: the fixes

- **`multiple_testing_table(pvals)`**: raw p, the BH q (`multipletests(..., method="fdr_bh")`), Bonferroni, Holm and the reject flags.
- **`family_error_curve(k_max=100, n_labs=2000, seed=…)`**: the simulated P(≥1 false positive) against the number of tests, alongside the theory curve `1 − 0.95**k`. Vectorize it: under the null, p-values can be drawn directly as Uniform(0, 1), and the docstring should say so.
- **`max_stat_permutation_test(X, n_perm=2000, seed=…)`**: the Westfall–Young max-|r| test. `rng.permuted(X, axis=0)` shuffles every column independently. For each permutation, recompute the **maximum** |r| over all pairs; then p = (1 + #{null ≥ observed}) / (1 + n_perm).
- **`wrong_permutation_test(x, y, n_perm=2000, seed=…)`**: permutes only the pre-selected pair. It exists solely to show that this version still gets fooled, so label it that way everywhere.
- **`holdout_check(df, split_seed=SPLIT_SEED, frac=0.5)`**: "what you should have done." Split before looking, explore on half A, and confirm A's winner on half B. Also return every pair's (r_A, r_B) for the winner's-curse plot.
- **`loo_t_stats(x, y, keep_mask)`**: **closed-form** leave-one-out OLS t-statistics for every candidate deletion, computed from running sums (Sx, Sy, Sxx, Sxy and Syy, each minus point i). Used for fast simulations and the dose-response curve. Test it against statsmodels to 1e-8.
- **`deletion_dose_response(n=40, max_k=12, n_seeds=1000)`**: the share of null datasets that reach p < 0.05 after at most k asymmetric deletions.
- **`run_multiverse(x, y) -> DataFrame`**: at least **11 symmetric, pre-specifiable outlier rules** × **4 estimators**, for at least 44 specifications. Columns: estimate, 95% CI, p, n_used, rule and estimator.
  - Rules: none; |z_y| > 3; |z_y| > 2.5; |z_y| > 2; |z_x| or |z_y| > 2.5; IQR × 1.5 on y; robust MAD-z > 3 on y; Cook's D > 4/n; |studentized residual| > 2.5; |studentized residual| > 3; 5% winsorizing of both x and y.
  - Estimators: OLS; OLS with HC3 errors; Huber RLM (`sm.RLM` with `sm.robust.norms.HuberT()`); Theil–Sen (`scipy.stats.theilslopes`, with its CI and the Kendall τ p-value).
- **`robust_fits(x, y)`**: Huber RLM, Theil–Sen and OLS with HC3 on the full data.
- **`effect_size_report(a, b)`**: use the Student t-test (equal variances) so the CIs match exactly. Returns:
  - the mean difference with its t-based CI (`ttest_ind(...).confidence_interval()`);
  - Hedges' g with a **noncentral-t** CI. Find λ_lo and λ_hi where `nct.cdf(t_obs, df, λ)` equals 0.975 and 0.025, using `brentq` with the bracket `[t_obs − 10, t_obs + 10]`. Then d = λ·√(1/n₁ + 1/n₂) and g = J·d, with J = 1 − 3/(4·df − 1);
  - p.

  The CI excludes 0 exactly when p < 0.05. Test that.
- **`difference_between_studies(gA, seA, gB, seB)`**: a z-test of A − B (Gelman & Stern), with SE_g = √((n₁+n₂)/(n₁n₂) + g²/(2(n₁+n₂))).
- **`fixed_effect_meta(estimates, ses)`**: the inverse-variance pooled estimate with its CI and p. Label it as a normal approximation; it's fine here because it sits far from the boundary.
- **`power_report(d, n_per_group)`**: power from `statsmodels.stats.power.TTestIndPower`, plus the n per group needed for 80% power. Design-based only, never observed power.
- **`dance_of_p_values(d, n, n_reps=1000, seed=…)`**: replications for the dance animation, plus the Type M exaggeration ratio among the significant results.
- **`false_positive_risk(prior_true, power, alpha=0.05)`**: the share of "discoveries" that are false, by formula, checked by simulation.
- Stretch: **`calibrate_peeking_threshold(looks, n_sims=20000, seed=…)`**.

### 5.4 `src/style.py`: the art department's toolkit

- **`PALETTE`** (the Okabe–Ito roles from `AGENTS.md`) and **`apply_house_style()`**.
- **`two_am_style()`**: a context manager wrapping `plt.xkcd(scale=1, length=100, randomness=2)`. It silences `matplotlib.font_manager` warnings and falls back gracefully when no comic font is installed; never download fonts.
- **`morning_after_style()`**: a clean context manager with a white background, a light grid and larger type.
- **`stamp(ax, text, kind="sin" | "busted" | "redemption", xy=(0.72, 0.82), rotation=-12)`**: a rubber-stamp overlay, drawn as a rounded double-border box with heavy uppercase text at alpha ≈ 0.85, colored by kind. Vocabulary:
  - sin: `SIGNIFICANT!!`, `PUBLISHABLE`, `PRESS RELEASE READY`
  - busted: `PURE NOISE`, `INADMISSIBLE`, `BUSTED`
  - redemption: `CORRECTED`, `PRE-REGISTERED`, `HONEST`
- **`format_p(p)`** returns `"p = 0.030"` or `"p < 0.001"`; **`format_ci(lo, hi)`** formats intervals the same way.
- **`styled_summary(df)`**: a pandas Styler with sin rows tinted vermillion, redemption rows tinted green, formatted numbers and a caption. Falls back to a plain DataFrame when Jinja2 is missing.
- **`show_case_card(module_id)`**: displays `docs/assets/cards/case-0X.svg` from code, which works offline, in Colab after the clone, and on GitHub.
- **`save_figure(fig, name)`**: writes `docs/assets/figures/{name}.png` at 150 dpi with a tight bounding box, at most 600 KB.

### 5.5 `src/animate.py`: deterministic animations

Write one builder per module that returns a `FuncAnimation`. Add `save_gif(anim, path, fps=10)` (PillowWriter) and `show_in_notebook(anim)`, which raises `animation.embed_limit`, returns `HTML(anim.to_jshtml())`, and closes the figure so no stray static frame appears. Seed all randomness.

### 5.6 Results files

Each notebook writes `results/0X.json` with these keys: `module, case_title, sin_label, sin_display, sin_p, redemption_label, honest_display, honest_verdict, seed, seeds_tried, sin_success_rate, sin_success_display`. Leave out timestamps, so reruns are byte-identical. Modules 03 and 04 also write `results/site_03.json` (the multiverse table and the hacked point) and `results/site_04.json` (the 1,000 replications) for the HTML mini-labs. Commit every results file.

---

## 6. Notebook template (every module)

1. **Case File cell** (Markdown). The Colab badge comes first, then `# 🗂️ Case File #0X — <Title>` and a two-column table:
   - *Charge*: the sin
   - *Alias*: the euphemism people use for it
   - *Time of offense*: 2:00 AM
   - *Caffeine level*: from ☕ to ☕☕☕☕☕
   - *Sentence*: the fix
   - *Reading time*

   End the cell with "You'll learn to:" and three bullets.
2. **🧰 Setup cell** (code). Use the snippet in §6.1, then the imports, then `show_case_card("0X")`.
3. **Act I — The Confession.** Exactly 3 sentences, with no seed-dependent facts.
4. **Act II — The Torture.** Run the sin and print the fake abstract or press release. Then the code prints a **🔍 Seed-shopping disclosure**: the seed used, how many seeds were tried for the full storytelling predicate, and `sin_success_rate` for the bare sin, with one line on why that number is the real lesson.
5. **Act III — The Reality Check.** The hero figure in `two_am_style()` with a `busted` stamp, plus at most one supporting figure. Optionally show the animation via `show_in_notebook(...)`, with a fallback link to the committed GIF.
6. **Act IV — The Redemption.** The fix, in `morning_after_style()`. Include a `> 🧐 **Reviewer 2:**` callout, a **Myth vs Fact** callout, the **before-vs-after summary table** via `styled_summary`, and a `### 📏 Rule of thumb` of exactly 2 sentences.
7. **`## 🧾 Case Closed`**, after the four acts, containing:
   - **🧪 Try it yourself**: one parameter to change and what to expect. An optional `ipywidgets` slider goes inside `try/except`.
   - **🧠 Concept Check**: 3 multiple-choice questions, with the answers hidden in `<details>`.
   - **🧐 Reviewer 2 Audit**: the asserts.
   - **📦 Evidence locker**: writes `results/0X.json`.
   - **📚 Go deeper**: 2–3 references from §12.

Budget per notebook: at most 700 words of prose (not counting hidden answers), at most 16 code cells of at most 15 lines each, and under 60 seconds of runtime. Keep abbreviations such as "e.g." out of Act I and the Rule of thumb so the structure test can count sentences.

### 6.1 Setup cell (use as-is)

```python
# 🧰 Setup — finds (or fetches) the repo, then imports the toolkit
import subprocess, sys
from pathlib import Path

REPO_SLUG = "YOUR_GITHUB_USERNAME/how-to-torture-data-until-it-confesses"  # set by scripts/set_repo_slug.py

def _find_repo_root(start: Path):
    for p in (start, *start.parents):
        if (p / "src" / "torture_chamber.py").exists():
            return p
    return None

ROOT = _find_repo_root(Path.cwd())
if ROOT is None:  # e.g. opened on its own in Google Colab
    ROOT = Path.cwd() / REPO_SLUG.split("/")[1]
    if not ROOT.exists():
        subprocess.run(["git", "clone", "--depth", "1",
                        f"https://github.com/{REPO_SLUG}.git", str(ROOT)], check=True)
sys.path.insert(0, str(ROOT))
```

### 6.2 Learn-as-you-laugh playbook: every device must teach

| Comedic device | Where it lives | What it teaches |
|---|---|---|
| Fake abstract / press release | Act II output | How a hacked result gets packaged, and why it persuades |
| Seed-shopping disclosure | Act II | The sin's real false-positive rate on pure noise |
| Excuse Generator | Module 03 | Post-hoc rationalization |
| Thesaurus of Desperation | Module 04 | How arbitrary the 0.05 line is |
| Rubber stamps | Figures | The verdict vs the evidence |
| Reviewer 2 callouts | Act IV | The key fact, stated plainly |
| Lil' p | Banner, site, GIFs | Uniform p-values under the null; anxiety at 0.05 |
| Caffeine-o-meter | Case File cell | The 2 AM conditions in which sins happen |
| Bingo card | `docs/bingo.html` | The full menu of researcher degrees of freedom |
| Pre-registration Pledge | README | The fixes, restated as commitments |

---

## 7. Module specs

The calibration targets below come from a feasibility prototype run with exactly these parameters, and your values should land in the same ranges. **Never copy these numbers into prose; compute them.**

### 00 — The Misunderstood p (new primer, ~3 minutes)
- **Sin:** reading p = 0.03 as "97% sure I'm right."
- **Data:** `make_single_study(n_per_group=30)`, null. Predicate: 0.025 ≤ p < 0.035, so it rounds to 0.03 (the audit asserts this). Bare-sin success rate ≈ 5%.
- **Example confession** (improve freely): "At 2:00 AM my single experiment came back p = 0.03, which my tired brain translated into 'a 97% chance I'm right.' I wrote 'strong evidence' in the abstract and 'basically proven' in a text to my mom. Neither of us asked what a p-value actually is."
- **Reality check:** `00_null_p_histogram.png`. Across 10,000 null studies the histogram is flat, with the lowest 5% sliver in vermillion ("significant by pure luck"). Animation: `00_p_value_rain.gif`.
- **Redemption:**
  - The correct definition, in one plain sentence.
  - `00_false_positive_risk_icon_array.png`: an icon array of 1,000 tested hypotheses (100 true and 900 null, with 50% power), showing that ≈47% of "discoveries" are false (Colquhoun's false positive risk).
  - A table of scenario × prior × power → share of false discoveries, by formula and by simulation. Include the cases 10% prior with 50% power (≈47%) and 50% prior with 80% power (≈6%).
- **Rule-of-thumb draft:** "A p-value tells you how surprising your data would be if nothing were going on—not the probability that your hypothesis is true. Under the null, one study in twenty is 'significant' by design, so a single p below 0.05 is a lead, not a verdict."

### 01 — The p-Hacking Buffet
- **Sin:** test 20 outcomes and report only the winner.
- **Data:** `make_miracle_gummies_trial(n_per_group=40, n_outcomes=20)`, analyzed with Welch t-tests.
- **Predicate:** exactly one raw p < 0.05, with that p between 0.01 and 0.05, and zero BH discoveries (and zero Bonferroni discoveries). In the prototype, the first qualifying seed was the third one tried: raw p ≈ 0.030 became BH q ≈ 0.60.
- **Bare-sin success rate:** ≈64%, against the theory value `1 − 0.95**20` = 64.2%. Under the global null, BH rejects anything in only ≈5% of seeds.
- **Example confession:** "The gummies did nothing for sleep, but I had measured twenty outcomes, so I kept scrolling. Somewhere around 2:00 AM one of them finally blinked under 0.05, and I felt the warm glow of a press release. I moved the other nineteen to the supplement 'for focus.'"
- **Reality check:**
  - Hero, `01_buffet_lollipop.png`: the 20 p-values as lollipops with a 0.05 line. The winner gets a `SIGNIFICANT!!` stamp, then a `PURE NOISE` stamp.
  - Supporting, `01_family_error_curve.png`: P(≥1 false positive) against the number of tests (1–100), drawn as a theory line plus simulated dots, annotated at k = 20.
  - Animation, `01_slot_machine.gif`: the reels reveal p-values one by one and the jackpot stamp slams in. Then the BH staircase sweeps across and the stamp flips to `REVOKED`.
- **Redemption:**
  - BH via `multipletests`, with Bonferroni and Holm for comparison.
  - `01_bh_staircase.png`: sorted p-values against rank, with the (i/m)·q line and nothing underneath it.
  - The family error rate with BH across the simulated labs (≈5%).
- **Summary table** rows: Naive (best of 20), Bonferroni, Holm, BH-FDR. Columns: smallest (adjusted) p, number of discoveries, verdict.
- **Try it:** change `N_OUTCOMES`, or switch to `slice_by="subgroups"`.
- **Rule-of-thumb draft:** "Test twenty things on pure noise and you should expect about one 'discovery.' Name your primary outcome before you look, and correct for everything you test."

### 02 — HARKing the Noise
- **Sin:** mine 435 correlations, then pretend the strongest was the hypothesis all along.
- **Data:** `make_lifestyle_survey(n=200, n_vars=30)`, which gives 435 pairs. Expect ≈22 "significant" pairs by chance.
- **Predicate:**
  - The full-data winner has p < 0.01, but its max-T permutation p > 0.20.
  - In the holdout (split with `SPLIT_SEED`), half A's winner has p < 0.01 in A and p > 0.20 in B.

  In the prototype's first seed, the winner had r ≈ 0.23 (p ≈ 0.001) and max-T p ≈ 0.36. The exploration winner had r ≈ −0.36, and in the confirmation half it fell to r ≈ 0.06 (p ≈ 0.55).
- **Bare-sin success rate:** ≈100%. Max-T exposes it in ≈97% of seeds. **The wrong permutation is still fooled in ≈100% of seeds**, and that is the module's key insight.
- **Example confession:** "I opened the survey without a hypothesis, which felt unprofessional, so I computed every correlation 'just to get a feel.' The strongest one was gorgeous, so at 2:00 AM I rewrote the introduction to say I'd predicted it all along. The theory section practically wrote itself, which should have been my first clue."
- **Reality check:**
  - Hero, `02_correlation_heatmap.png`: a seaborn heatmap of the upper triangle, with a spotlight circle on the winner.
  - Supporting: a histogram of all 435 p-values (flat), with the chance hits in vermillion.
  - Animation, `02_fishing_expedition.gif`: a spotlight scans the heatmap and locks onto the winner. Then the vault opens and the winner shrinks to nothing in the confirmation half.
- **Redemption:**
  - `02_wrong_vs_right_permutation.png`: the two null distributions side by side on the same x-axis. Against the pair-only null the winner looks extreme; against the max-|r| null it looks ordinary. Caption: "The torture happened before the test, so the test must repeat the torture."
  - Holdout, `02_winners_curse.png`: r_explore against r_confirm for all 435 pairs, a shapeless cloud, with the winner highlighted.
- **Summary table** rows: HARKed parametric p, Wrong permutation, Max-T permutation, Holdout confirmation.
- **Try it:** change `N_VARS` and watch the pairs grow as k(k−1)/2.
- **Rule-of-thumb draft:** "Exploring is science; pretending your exploration was a prediction is fiction. Confirm the winner on data it has never seen, or make your permutation test redo the whole search."

### 03 — The Inconvenient Outlier
- **Sin:** delete only the "suspicious" points that hurt your slope, one at a time, until p < 0.05.
- **Data:** `make_jazz_and_exams(n=40)`. The hypothesis is a positive slope, and `max_deletions=6` (15% of the data).
- **Predicate:**
  - The initial slope is positive with 0.10 < p < 0.40 ("so close").
  - The greedy sin reaches p < 0.05 within the cap.
  - Huber RLM on the full data has p > 0.05.
  - At most 10% of multiverse specifications are significant.

  In the prototype's first seed, p went 0.279 → 0.143 → 0.072 → 0.032 over 3 deletions. Huber p ≈ 0.27, and 0 of 44 specifications were significant (median p ≈ 0.36).
- **Bare-sin success rate** (the dose-response, n = 40):

  | Deletions allowed | 1 | 2 | 3 | 4 | 5 | **6** | 8 | 10 | 12 |
  |---|---|---|---|---|---|---|---|---|---|
  | Share of null datasets reaching p < 0.05 | ≈6% | 12% | 25% | 34% | 42% | **49%** | 70% | 83% | 90% |

  Across null seeds, ≈5% of multiverse specifications come out significant on average.
- **Example confession:** "My jazz-and-exam-scores slope was positive but stubbornly non-significant, and a few students were clearly having an off day. At 2:00 AM I removed only the ones dragging my line down, each with a perfectly reasonable excuse. By the last excuse, p had dropped under 0.05 and so had my standards."
- **Torture output:** a printed "crime scene log" table with columns step, participant, excuse, slope and p.
- **Reality check:**
  - Hero, `03_ghost_points.png`: a scatter where the deleted points remain as hollow, dashed vermillion "ghosts" tagged `REDACTED`, with the original line and the hacked line.
  - Supporting: `03_deletion_dose_response.png`.
  - Animation, `03_disappearing_act.gif`: points vanish one by one with excuse captions while the p-value counter ticks down and the line tilts. Then every point fades back in, and the robust line lies flat.
- **Redemption:**
  1. `03_specification_curve.png`. The top panel shows the sorted estimates with 95% CIs, colored and marked by significance. The bottom panel is a dot-matrix of the choices (rule × estimator). The hacked estimate sits off to the side as a red star labeled "Not in the multiverse: no symmetric rule produces this."
  2. Robust fits on the full data (Huber, Theil–Sen).
  3. `03_forking_paths_tree.png`: a tree of analytic choices drawn in matplotlib, with nodes and edges as shapes and the single hacked path glowing vermillion.
- **Summary table** rows: Original OLS (all n), Hacked OLS (after the deletions), Huber RLM (all n), Theil–Sen (all n), Multiverse (median slope and share significant).
- **Try it:** change `MAX_DELETIONS`.
- **Rule-of-thumb draft:** "Choose your outlier rule before you see the results, and apply it to everyone—not just the points that annoy your hypothesis. If a finding survives only one cleaning recipe, report the multiverse, not the recipe."

### 04 — The 0.05 Cliff
- **Sin:** celebrate p = 0.049 and trash p = 0.051, for the same underlying effect.
- **Data:** `make_twin_labs(true_d=0.4, n_per_group=50)`: an **identical** true effect, n = 50 per group, analyzed with the Student t-test.
- **Predicates:** shop each lab independently, in disjoint seed ranges (Lab A from 0, Lab B from 50,000):
  - Lab A: 0.0485 ≤ p < 0.0495
  - Lab B: 0.0505 ≤ p < 0.0515

  Each condition hits about 1 seed in 250. In the prototype, Lab A had p ≈ 0.049, g ≈ 0.40 and an nct CI of ≈ [0.002, 0.79]; Lab B had p ≈ 0.051, g ≈ 0.39 and a CI of ≈ [−0.003, 0.79].
- **Trap to avoid:** in the prototype, the normal-approximation CI for Lab A crossed 0 even though its p < 0.05. Use the nct and t-based CIs (see `AGENTS.md`).
- **Bare-sin success rate:** here it is simply the power, ≈51%: a coin flip decides "breakthrough" or "failure." Reaching 80% power takes ≈100 per group.
- **Example confession:** "Lab A got p = 0.049 and booked a keynote; our lab ran the identical study and got p = 0.051. At 2:00 AM I typed 'failed to replicate' into our abstract and slid the data into the file drawer. Nobody asked how different 0.049 and 0.051 really are, least of all me."
- **Torture output:** the two binary verdicts, plus Lab B's desperate abstract, rewritten with a random entry from the Thesaurus of Desperation.
- **Reality check:**
  - Hero, `04_the_cliff.png`: an illustration drawn with matplotlib shapes. A cliff silhouette stands at p = 0.05 on a p-value axis. Lab A's little figure stands on the edge while Lab B's dangles just past it, and a callout reads "Δp ≈ 0.002".
  - Supporting: a forest plot of both labs with near-identical CIs.
- **Redemption:**
  - `04_forest_plot.png`, with four rows: Lab A, Lab B, the difference A − B (p ≈ 0.99), and the fixed-effect pooled estimate (g ≈ 0.39, p ≈ 0.006). The "failed replication" actually *strengthened* the evidence.
  - `04_power_curve.png`: power against n per group, with 80% marked and both labs sitting at ≈51%.
  - `04_type_m_exaggeration.png`: across 1,000 replications, ≈51–53% come out significant, and the significant ones overestimate the effect by ≈1.4× (a Type M error).
  - Animation, `04_dance_of_the_p_values.gif`: replications pop in as CIs colored by significance, with a running tally, while Lil' p hops back and forth across the line.
- **Summary table** rows: Lab A, Lab B, Difference (A − B), Pooled. Columns: g, 95% CI, p, verdict-by-cliff, honest interpretation.
- **Try it:** change `N_PER_GROUP`.
- **Rule-of-thumb draft:** "p = 0.049 and p = 0.051 are the same evidence wearing different hats. Report the effect size with its confidence interval, plan for power, and let replications pool instead of duel."

### 05 — BONUS: The Peeking Problem (stretch only)
- **Sin:** "just ten more participants." Peek after every 10 per group, up to 100, and stop at the first p < 0.05.
- **Calibration:** 5 looks give ≈14% false positives, and 10 looks give ≈19%. A simulation-calibrated per-look threshold lands at ≈0.0158 for 5 looks and ≈0.0108 for 10 looks, matching Pocock's classic values.
- **Visuals:** p-value random walks across n, with the hacked study stopping at its first dip (`05_peeking.gif`).
- **Redemption:** a fixed N from a power analysis, or a pre-registered sequential design with a calibrated threshold.

---

## 8. README blueprint (in this order)

1. A `<picture>` banner: `docs/assets/banner-dark.svg` for `(prefers-color-scheme: dark)` and `banner-light.svg` otherwise, with meaningful alt text.
2. The title and subtitle, centered. Badges: MIT, Python 3.10+, CI, Open in Colab (Module 00), and two joke shields from img.shields.io such as `p-values harmed: 0` and `Reviewer 2: unimpressed` (escape `-` as `--` and spaces as `%20`).
3. **The quote, immediately after the title** (snippet A below), with its fact-check footnote at the bottom of the README.
4. A one-paragraph pitch and **What you'll learn** (4 bullets).
5. **The Sin vs Redemption table**, generated between `<!-- SIN_TABLE:START -->` and `<!-- SIN_TABLE:END -->` by `scripts/update_readme_table.py`. Columns: `#`, `Case`, `The Sin`, `Tortured result`, `The Redemption`, `Honest result`, `Sin works on pure noise`, `Open`. Every value comes from `results/0X.json`, and the last column holds the Colab badge.
6. **How every case unfolds:** a Mermaid diagram (snippet C).
7. **The Case Files:** an HTML `<table>` gallery, two or three per row, of the SVG case cards. Each card links to its notebook and has its GIF beneath it.
8. **Quick Start:** exactly 3 steps (`git clone … && cd …`, `pip install -r requirements.txt`, `jupyter lab`), followed by "…or click any Open in Colab badge."
9. **Which sin are you committing?** A Mermaid decision tree (quoted labels, no `<` or `>`) that ends in links to the modules.
10. **Play with it:** links to the GitHub Pages mini-labs and the Bingo card, with a screenshot.
11. **Glossary of crimes:** a table covering p-value, FWER, FDR, HARKing, researcher degrees of freedom, garden of forking paths, specification curve, winner's curse, power and Type M error.
12. **FAQ**, in `<details>` blocks:
    - Isn't shopping for seeds cheating?
    - So is p < 0.05 meaningless?
    - FDR or Bonferroni?
    - Can I ever remove outliers?
    - What do I report instead of "significant"?
    - Can I use this in my class?
13. **Further reading** (the §12 list).
14. **The Pre-registration Pledge:** an original, funny oath in a blockquote.
15. Contributing, How to cite (`CITATION.cff`), and **License:** MIT (one line plus a link to `LICENSE`).

**Snippet A — quote and footnote (keep the footnote this accurate):**

```markdown
> *"If you torture the data long enough, it will confess to anything."*
> — attributed to **Ronald Coase**¹

¹ Even this quote has been tortured. The earliest known printed version — a 1971 lecture by I. J. Good, published in *The American Statistician* in 1972 — credits Coase with "…it will confess." Coase later said his line was "If you torture the data long enough, nature will confess," and the "to anything" ending doesn't appear in the early sources traced by [Quote Investigator](https://quoteinvestigator.com/2021/01/18/confess/).
```

**Snippet B — a Colab badge (one per notebook; the default branch is `main`):**

```markdown
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/YOUR_GITHUB_USERNAME/how-to-torture-data-until-it-confesses/blob/main/01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb)
```

**Snippet C — the 4-act Mermaid diagram:**

~~~markdown
```mermaid
flowchart LR
    A["🕯️ Act I<br/>The Confession"] --> B["🔥 Act II<br/>The Torture"]
    B --> C["🔦 Act III<br/>The Reality Check"]
    C --> D["😇 Act IV<br/>The Redemption"]
```
~~~

---

## 9. HTML experiences (`docs/`)

**Shared rules for every page:**
- One self-contained file per page, with inline CSS and JS.
- **No external requests:** no CDNs, web fonts or analytics.
- Vanilla JS, with a seeded PRNG (for example mulberry32).
- `scripts/build_site.py` inlines the data between `<!-- DATA:START -->` and `<!-- DATA:END -->` as `<script type="application/json" id="site-data">`, so pages work from `file://` and on GitHub Pages.
- A dark noir theme by default, with a light theme via `prefers-color-scheme`. Honor `prefers-reduced-motion`.
- Semantic HTML, keyboard-operable controls and `aria-live` for results. Color is never the only signal, and contrast is at least 4.5:1.
- Responsive down to 360 px, and at most 200 KB per page excluding inlined data.

### `docs/index.html` — The Torture Chamber
1. **Hero:** inline the banner art (the swinging lamp, the spotlight cone, the nervous spreadsheet in the chair), the title and subtitle, and two buttons: "Start with Case 00" (on GitHub) and "Open in Colab."
2. **Case Files:** five manila-folder cards drawn with CSS shapes (a tab, a paper edge, a rotated `CONFIDENTIAL` stamp). Hover or focus "opens" a folder to reveal the sin, the fix, and the notebook and Colab links.
3. **Mini-lab 1 — The Buffet Simulator:**
   - A slider for the number of outcomes (1–100, default 20), plus "Run 1 study" and "Run 100 studies" buttons.
   - An SVG lollipop chart of the latest p-values.
   - Live counters: studies run, studies with at least one "discovery," and the observed rate against the theory value `1 − 0.95^k`.
   - An "Apply Benjamini–Hochberg" toggle.
   - A tooltip explaining that under the null p-values are Uniform(0, 1), so the page draws them directly.
4. **Mini-lab 2 — The Forking Paths Explorer:** pick an outlier rule and an estimator to see the slope, CI and p from the precomputed multiverse, plus a mini specification curve with your choice highlighted. A "🔥 Hack it" button reveals the asymmetric-deletion star with an `INADMISSIBLE` stamp.
5. **Mini-lab 3 — The Coin-Flip Cliff:** a "Replicate the study" button steps through the notebook's own 1,000 precomputed replications. Each step shows a mini forest plot, the p-value, and a little marker landing on either side of an SVG cliff, while a running significant/not-significant tally converges to ≈51%.
6. **The Sin vs Redemption table** (from the same results), then a footer with the MIT license, the citation and the Bingo link.

### `docs/bingo.html` — Researcher-Degrees-of-Freedom Bingo
- **The card:** 5×5, with a free center square ("Had coffee at 2:00 AM") and 24 squares of real questionable practices, written fresh. Examples: "Added a covariate 'for precision,'" "Switched to a one-tailed test," "Reported the subgroup that worked," "Stopped collecting data when p dipped," "Called p = 0.06 'a trend,'" "Log-transformed until it worked," "Dropped a condition," "Excluded 'inattentive' participants after peeking."
- **Tooltips:** each square names its fix and links to the relevant module.
- **Play:** clicking marks a square with a red stamp. A completed line triggers a short confetti burst (canvas, off under reduced motion) and the message "BINGO! Your paper is now a candidate for… a Registered Report."
- **Sharing:** "New card" reshuffles using a seed in the URL hash, so cards are shareable.
- **Print CSS,** so instructors can hand cards out at lab meetings.

---

## 10. Art direction

### 10.1 Original SVG art
Hand-written, valid XML, at most 60 KB each, generic font families only.
- **`banner-dark.svg` / `banner-light.svg`** (viewBox 1280×400): a noir interrogation room.
  - A hanging lamp on a cord swings ±4° on a 6-second loop, and its yellow spotlight cone (a gradient polygon) sways with it.
  - Under the light sits **the suspect**: a small spreadsheet-grid character with two worried eyes and a falling sweat drop (3-second loop).
  - A clipboard sign flickers between `p = 0.051` and `p = 0.049`.
  - The title is set in a monospace "typewriter" font stack.
  - Add `@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }` inside the SVG's `<style>`.
- **`lil-p.svg`:** the mascot, a lowercase "p" glyph with eyes, eyebrows and a sweat drop. Stretch goal: three moods (nervous, smug, relieved).
- **`cards/case-00.svg` … `case-04.svg`** (400×260): manila folders, each with a tab, a case number, a rotated `CONFIDENTIAL` stamp, the charge and the sentence, and an icon built from simple shapes:
  - 00: a p-value under a magnifying glass
  - 01: a buffet plate of 20 dots
  - 02: a fishing hook through a heatmap cell
  - 03: an eraser rubbing out a dot
  - 04: a cliff edge

### 10.2 Static figures (matplotlib + seaborn)
Save the figures named in §7 with `save_figure`. Acts II–III use `two_am_style()` plus a stamp, and Act IV uses `morning_after_style()`. Give every figure an **action title**, for example "20 tests on pure noise: one 'discovery,' zero truth." After generating them, **open every PNG and look at it.** Fix clipped labels, overlapping text, unreadable ticks and legends that cover data.

### 10.3 Animations
The five GIFs named in §7, plus `05_peeking.gif` in stretch: 800×450 px, 6–10 seconds, at most 10 fps, looping forever, at most 2.5 MB each. Build them with `scripts/build_assets.py` from `src/animate.py`, and display them live in notebooks with `show_in_notebook()`.

### 10.4 Tables
Notebook summary tables use `styled_summary()`. README tables are Markdown generated from JSON. HTML tables are semantic `<table>` elements with captions.

---

## 11. Engineering and QA

**`requirements.txt`**
```text
numpy>=1.26
pandas>=2.1
scipy>=1.11
statsmodels>=0.14
matplotlib>=3.8
seaborn>=0.13
pillow>=10.0
jinja2>=3.1
jupyterlab>=4.0
ipykernel>=6.0
ipywidgets>=8.0
```
**`requirements-dev.txt`:** `pytest>=8`, `nbclient>=0.10`, `nbformat>=5.9`, `ruff>=0.5`. Use lower bounds only. Never pin exact versions that would fight Colab's preinstalled stack.

**Tests** (the whole `pytest -q` run takes under 60 seconds):
- **`test_generators.py`:** shapes and column names; the same seed gives identical data and different seeds give different data; with a very large n, the estimated effects are ≈0 (no planted effect).
- **`test_confessions.py`:** for every stored seed, the sin gives p < 0.05 and the redemption gives its promised verdict (each module's full predicate).
- **`test_calibration.py`:**
  - Module 01's family error rate is within ±0.03 of `1 − 0.95**20` over 2,000 simulated labs.
  - BH's rejection rate under the global null is at most 0.07.
  - `loo_t_stats` matches statsmodels to 1e-8.
  - On 500 random datasets, the nct CI excludes 0 exactly when p < 0.05 (skip cases with |p − 0.05| < 1e-6).
  - Simulated power is within ±0.03 of `TTestIndPower`.
  - Max-T p-values are roughly uniform across null seeds (a KS test on about 100 seeds × 300 permutations).
- **`test_seed_shop.py`:** `seed_shop` returns the first qualifying seed. Record `SEEDS_SHOPPED_WITH = {"numpy": "<version>"}` next to `CONFESSION_SEEDS`. When the installed NumPy matches it, each stored seed must equal a fresh re-shop. Otherwise, assert that `get_confession_seed` still finds a qualifying seed, and emit a clear warning in the test output.
- **`test_notebook_structure.py`:** for each module notebook:
  - The Colab badge is in the first cell.
  - The four act headings appear in order.
  - Act I has exactly 3 sentences, and the Rule of thumb exactly 2. Count a sentence boundary wherever `.`, `!` or `?` is followed by optional closing quotes or brackets and then whitespace or the end of the text. Decimals such as 0.05 must not split.
  - An audit cell and an evidence-locker cell exist.
  - No Markdown cell contains a `p = 0.` pattern, apart from the predicate-guaranteed values (0.03 in Module 00; 0.049 and 0.051 in Module 04).

**`scripts/qa.py`** is one command that runs these checks in order and prints a pass/fail table:
1. ruff
2. pytest
3. Execute all notebooks in place (nbclient, fresh kernel, 300-second timeout each). Fail on any error output or any `stderr` stream output (Python warnings land there; jokes that use the word "warning" don't), and report each notebook's runtime.
4. README table `--check`
5. Site data `--check`
6. Forbidden strings (`TODO`, `FIXME`, `NotImplementedError`, `lorem ipsum`) in `src/`, `scripts/` (except `qa.py`, which defines the list), the notebooks, `docs/` and `README.md`. The rule files `AGENTS.md`, `meta/`, `CONTRIBUTING.md` and `tests/` legitimately mention these words, so skip them.
7. File-size budgets: GIF ≤ 2.5 MB, PNG ≤ 600 KB, SVG ≤ 60 KB, notebook ≤ 3 MB, whole repo ≤ 25 MB
8. SVG XML well-formedness
9. A relative-link check across every `.md` and `.html` file

**CI (`.github/workflows/ci.yml`):** runs on push and pull_request, on ubuntu-latest, with a pip cache, in two jobs:
- **`reproducible`** (the job that must pass): Python 3.11 and 3.12, installing with `pip install -r requirements.txt -r requirements-dev.txt -c constraints.txt`, then running `python scripts/qa.py --ci`. With exact versions, the displayed (rounded) results match the committed ones. Sync checks compare formatted values, not raw floats, because the underlying math libraries (BLAS) differ slightly across operating systems.
- **`bleeding-edge`** (informational, `continue-on-error: true`): the latest versions with no constraints, which gives early warning if a new NumPy changes the random streams.

Generate `constraints.txt` from the dev environment, listing only the direct dependencies. Put the CI badge in the README.

**`scripts/set_repo_slug.py --user <github-user> [--repo …] [--author "…"]`:** replaces `YOUR_GITHUB_USERNAME`, the repo name and the author across the README, notebooks (a JSON-safe edit via nbformat), docs, CITATION.cff and LICENSE. It is idempotent and prints every file it changed.

**Git:** run `git init` in Phase 0 and commit after each phase, with clear, lightly funny messages (for example `feat(01): serve the buffet; BH crashes the party`). Never push.

---

## 12. Verified further reading

Use only these, or sources you have verified in the browser. Never invent DOIs or page numbers.

- Benjamini & Hochberg (1995). Controlling the false discovery rate. *JRSS Series B.*
- Simmons, Nelson & Simonsohn (2011). False-positive psychology. *Psychological Science.*
- Kerr (1998). HARKing: Hypothesizing after the results are known. *Personality and Social Psychology Review.*
- Gelman & Loken (2014). The statistical crisis in science. *American Scientist.*
- Westfall & Young (1993). *Resampling-Based Multiple Testing.* Wiley.
- Steegen, Tuerlinckx, Gelman & Vanpaemel (2016). Increasing transparency through a multiverse analysis. *Perspectives on Psychological Science.*
- Simonsohn, Simmons & Nelson (2020). Specification curve analysis. *Nature Human Behaviour.*
- Gelman & Stern (2006). The difference between "significant" and "not significant" is not itself statistically significant. *The American Statistician.*
- Cumming (2014). The new statistics: Why and how. *Psychological Science.*
- Button et al. (2013). Power failure. *Nature Reviews Neuroscience.*
- Gelman & Carlin (2014). Beyond power calculations: Assessing Type S (sign) and Type M (magnitude) errors. *Perspectives on Psychological Science.*
- Hoenig & Heisey (2001). The abuse of power. *The American Statistician.*
- Wasserstein & Lazar (2016). The ASA statement on p-values. *The American Statistician.*
- Ioannidis (2005). Why most published research findings are false. *PLoS Medicine.*
- Colquhoun (2014). An investigation of the false discovery rate and the misinterpretation of p-values. *Royal Society Open Science.*
- Nosek, Ebersole, DeHaven & Mellor (2018). The preregistration revolution. *PNAS.*
- Wicherts et al. (2016). Degrees of freedom in planning, running, analyzing, and reporting psychological studies. *Frontiers in Psychology.*
- Head et al. (2015). The extent and consequences of p-hacking in science. *PLoS Biology.*
- For the stretch module: Armitage, McPherson & Rowe (1969), Repeated significance tests on accumulating data, *JRSS Series A*; and Pocock (1977), Group sequential methods in the design and analysis of clinical trials, *Biometrika*.

---

## 13. How to work (Antigravity operating instructions)

**Phase 0 — Plan and scaffold. STOP for my approval at the end.**
- Read `AGENTS.md` and this file.
- Ask me for my GitHub username, the repo name (default `how-to-torture-data-until-it-confesses`) and the author name for LICENSE and CITATION. If I don't answer, use `YOUR_GITHUB_USERNAME` and "The Authors".
- Run `git init` and create `.venv`. Install the requirements.
- Move this file to `meta/PREREGISTRATION.md`, unchanged, and append an empty "## Deviations from pre-registration" section.
- Create folders only; no empty stub files.
- Produce an **Implementation Plan** artifact (file tree, module-by-module plan, risks and mitigations, test plan) and a **Task List** artifact. **Wait for my approval.**

**Phase 1 — The engine:** build `src/` and `tests/`. Run the seed shopping, hard-code `CONFESSION_SEEDS`, and print a calibration report with every rate from §7 next to its target. Exit when `pytest -q` is green in under 60 seconds.

**Phase 2 — The notebooks:** build 00–04, executed with outputs, each writing its results JSON. Exit when all of them execute on a fresh kernel in under 60 seconds each, every audit passes, and the structure test passes.

**Phase 3 — The art department:** polish `style.py`, then build every figure, the five GIFs, the banner, the mascot and the case cards. Exit when every image has been opened and visually reviewed, the size budgets are met, and the SVGs parse.

**Phase 4 — The storefront:** the README, `docs/index.html`, `docs/bingo.html`, CONTRIBUTING, CITATION, LICENSE, CI and scripts. Exit when the README and site sync checks pass. Open both pages in the browser via `python -m http.server` (and via `file://` if your browser tool allows it) with zero console errors, check keyboard-only navigation, and capture screenshots.

**Phase 5 — QA and hand-off:**
- Create a fresh virtual environment from scratch, run `pip install -r requirements.txt -r requirements-dev.txt`, and get `python scripts/qa.py` all green.
- Create a workspace workflow named **`verify-confessions`**, in this Antigravity version's workspace-workflow location, that runs `python scripts/qa.py`, so I can type `/verify-confessions` any time.
- Deliver a **Walkthrough** artifact containing:
  - the final file tree;
  - the QA table, with per-notebook runtimes;
  - the rendered Sin vs Redemption table;
  - screenshots of the README's top, the landing page and each mini-lab, the Bingo card, and the four hero figures;
  - the deviations log;
  - my publishing steps: create the GitHub repo → `python scripts/set_repo_slug.py --user …` → commit and push → Settings → Pages → main, `/docs` → click a Colab badge to test.

**Phase 6 — Stretch (only if Phases 0–5 are green):**
- Module 05.
- `docs/cheatsheet.html`: a printable one-page field guide to the sins, the fixes and the rules of thumb.
- `docs/certificate.html`: type your name, get a printable "Certificate of Statistical Rehabilitation."
- Lil' p's moods.

After each phase, update the Task List, commit, and post a three-line status: what's done, how it was verified, what's next. After Phase 0, proceed autonomously unless a check can't be satisfied; in that case stop and ask.

---

## 14. Definition of Done

- [ ] `python scripts/qa.py` passes from a fresh virtual environment, and CI passes on Python 3.11 and 3.12.
- [ ] Every notebook (00–04) runs top to bottom on a fresh kernel in under 60 seconds, with no errors or warnings, and opens in Colab from its badge once the slug is set.
- [ ] Every sin prints p < 0.05 on null data, every redemption exposes the null or the uncertainty, and every audit cell passes.
- [ ] Every seed-shopping disclosure prints, and the calibration rates match §7 within tolerance.
- [ ] In every module, Act I has exactly 3 sentences and the Rule of thumb exactly 2, and there is a before-vs-after table.
- [ ] The README has the banner, the Coase quote with its accurate footnote, the auto-generated Sin vs Redemption table, Colab badges for every notebook, the Mermaid diagrams, the gallery, the 3-step Quick Start and the MIT note. Every number traces back to `results/*.json`.
- [ ] `docs/index.html` (with its 3 mini-labs) and `docs/bingo.html` work offline, show zero console errors, are keyboard accessible and honor reduced motion.
- [ ] All art is original, every size budget is met, and there are no copyrighted assets.
- [ ] No TODOs, stubs, fake numbers or unverified citations.
- [ ] `meta/PREREGISTRATION.md` lists every deviation, with its reason.

## Deviations from pre-registration

1. **Repository slug and metadata (`lunganlungpg/playingDATA`):** Configured `README.md`, notebooks, `docs/*.html`, `CITATION.cff`, and `LICENSE` directly for `https://github.com/lunganlungpg/playingDATA` (author `Lunganlung P. G.`) per user instruction, keeping `scripts/set_repo_slug.py` idempotent for forks. Kept the local folder name as `how-to-torture-data-until-it-confesses` so `.venv` paths remained valid.
2. **Modular `src/figures.py`:** Separated the 18 static matplotlib figure functions from `src/style.py` into `src/figures.py` so notebooks stay thin (`<= 15` lines per analysis code cell) and `scripts/build_assets.py` shares the exact same figure builders.
3. **`ruff.toml` notebook per-file ignores:** Added `E401` and `I001` alongside `E402` for `*.ipynb` so the verbatim §6.1 Colab setup snippet (`import subprocess, sys` followed by toolkit imports after `sys.path.insert`) passes `ruff check .` without altering the required setup block.
4. **Windows `MAX_PATH` venv & isolated Jupyter runner:** Because the workspace path exceeded Windows' 260-character `MAX_PATH` limit on `jedi` type stubs (`LongPathsEnabled=0`), the project `.venv` used `--system-site-packages` locally, and clean-room fresh-venv QA was run in a shorter path (`scratch/fresh_venv`). `scripts/run_notebooks.py` binds `python3` to `sys.executable` inside an isolated temporary `JUPYTER_PATH` so `nbclient` never writes to restricted AppData directories and always uses the active interpreter.
5. **Inline animation DPI (`src/animate.py`):** `show_in_notebook()` renders `to_jshtml()` previews at `56 dpi` (was `64 dpi`; lowered once the pinned Matplotlib 3.11 made frames ~15% larger) so every notebook cell output stays under the `1 MB` cap while `save_gif()` still exports full `800x450` GIFs at `4-5 fps` (`6.0-8.0s`).
6. **Noncentral-t numerical guard (`src/redemption.py`):** Added `_safe_nct_cdf` and outward `±2.0` bracketing around `t_obs` to handle a rare `NaN` emitted by Boost/SciPy `1.18.1` `nct.cdf` on extreme negative noncentrality probes.
7. **Workspace skill location for `/verify-confessions`:** Created `.agents/skills/verify-confessions/SKILL.md` because Antigravity workspace skills replaced legacy `.agents/workflows/*.md`.
8. **Browser verification & Phase 6 stretch status:** Chrome DevTools connection (`chrome_devtools` / `DevToolsActivePort`) was unavailable on the host because Chrome remote debugging was not enabled; HTTP serving, HTML structure, and inlined JSON payloads were verified via Python, and Phase 6 stretch items were deferred until live browser verification passes.

9. **CI Python matrix (3.12 and 3.13, not 3.11 and 3.12):** `constraints.txt` pins NumPy 2.5.5 and SciPy 1.18.1, which require Python >= 3.12, so the 3.11 job could never install. The `reproducible` job now runs on 3.12 and 3.13 with `fail-fast: false`.
