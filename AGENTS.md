# AGENTS.md — House Rules for *How to Torture Data Until It Confesses*

These rules are always on, in every session. The full build spec is `meta/PREREGISTRATION.md`. It starts life as `BUILD_PROMPT.md` in the repo root, and Phase 0 moves it. If a chat instruction conflicts with these rules, ask before acting.

## 1. Mission

Teach researchers to recognize and fix p-hacking, HARKing, outlier fishing and 0.05-worship. Commit each sin on purpose, on pure noise, in public, then redeem it with correct statistics. **Learn as you laugh:** every joke carries a lesson, and no joke may blur a fact.

## 2. Priorities (when trade-offs appear)

1. Statistical correctness
2. Runs everywhere: Google Colab, local Jupyter, CI
3. Clarity for beginners
4. Visual delight
5. Jokes

## 3. Voice

- A friendly peer reviewer roasting bad habits: sharp, self-aware, warm. The attitude is "we've all been there," never "look at these idiots."
- Punch at practices, never at people, groups, fields, or named real researchers, papers or institutions.
- Use at most one joke per ~3 sentences of teaching prose. The teaching sentence comes first; the joke decorates it.
- Recurring cast:
  - **You, at 2:00 AM**: the first-person narrator of every confession.
  - **Reviewer 2**: gruff, fair, always right. Appears in `> 🧐 **Reviewer 2:** …` callouts that state the key fact plainly.
  - **Lil' p**: the nervous mascot p-value who sweats whenever it gets near 0.05.
- Keep the torture metaphor cartoonish and bloodless: interrogation-room noir (a lamp, a chair, a nervous spreadsheet), never violence.
- Emoji are signposts, not confetti: at most one per heading or callout.

## 4. Statistical non-negotiables

1. Sins run on data where the true effect is exactly zero (Module 04: an identical true effect in both labs). Never plant a real effect in a "null" generator.
2. All randomness goes through `np.random.default_rng(seed)`, passed explicitly. No `np.random.seed`, no global RNG state, and no unseeded randomness anywhere (permutations, splits, jitter and animations included).
3. Seeds that make a sin "work" are found by an explicit, logged search (`seed_shop`) and stored in `CONFESSION_SEEDS`. Every notebook discloses its seed together with the share of seeds on which the bare sin works. Seed shopping is p-hacking; we do it openly because it *is* the lesson.
4. NumPy allows `Generator` streams to change between versions. At runtime, `get_confession_seed()` re-checks the stored seed's predicate. If the check fails, it re-shops and prints a disclosure instead of crashing or lying.
5. Use two-sided tests and α = 0.05, unless a module is explicitly about a different choice.
6. Multiple testing: use `statsmodels.stats.multitest.multipletests(method="fdr_bh")`. Bonferroni and Holm appear only as comparisons.
7. A permutation test after a search must redo the entire search inside every permutation (max-statistic, Westfall–Young). Permuting only the pre-selected pair is the "wrong permutation"; it may appear only as a clearly labeled cautionary example.
8. Confidence intervals must agree with their p-values. Mean differences: `scipy.stats.ttest_ind(...).confidence_interval()`. Cohen's d / Hedges' g: invert the noncentral t (`scipy.stats.nct` + `scipy.optimize.brentq`). Never use a normal-approximation CI for a result sitting near p = 0.05.
9. Power comes from the design (the true effect, or a smallest effect of interest), never from the observed effect. "Observed power" is a sin of its own.
10. Simulations over many seeds use vectorized NumPy (closed-form OLS and correlations). statsmodels and SciPy are for the showcased single analyses.
11. Wording: under the null, p-values are uniform, and a p-value is not the probability that the null is true. Never write "proves." Never conclude "no effect" from p > 0.05. Use "marginally significant" only mockingly, inside a sin.

## 5. Honesty rules (no data torture inside the repo itself)

- Markdown cells never contain seed-dependent results, such as which outcome won, a p-value, or how many points were deleted. Those appear only in code output, for example in the fake abstracts the sins print. The exception is a value a seed predicate guarantees (such as p = 0.049 and p = 0.051 in Module 04); the audit cell must assert it.
- README and HTML numbers are injected by scripts from `results/*.json`. Never type a computed number by hand.
- Every notebook ends with a **Reviewer 2 Audit** cell of `assert`s that fails loudly if the story and the numbers disagree.
- Cite only real, verified sources. Never invent a reference, DOI, URL, statistic or quote. If unsure, leave it out.
- All art is original: hand-written SVG and matplotlib. No copyrighted characters, comics, logos, memes, or film and TV stills. Link to third-party work; don't embed it.

## 6. Code quality

- Target Python 3.10–3.13, compatible with NumPy 1.26–2.x, pandas 2.1–3.x, SciPy ≥ 1.11 and statsmodels ≥ 0.14.
- Every public function has type hints and a NumPy-style docstring. `ruff check` passes clean.
- No `TODO`, `FIXME`, `pass` placeholders, `NotImplementedError`, `...` bodies, or "left as an exercise" stubs. Don't create a file until it has real content.
- Notebooks stay thin; the heavy lifting lives in `src/`. Each notebook runs top to bottom on a fresh kernel in under 60 seconds on a Colab CPU. Its outputs contain no warnings or tracebacks; silence known matplotlib font warnings in `src/style.py`.
- Commit notebooks with their executed outputs so GitHub renders the plots. Strip widget state, and keep every cell output under 1 MB.
- All file paths derive from `REPO_ROOT` in `src/torture_chamber.py`. Never depend on the current working directory.

## 7. Visual rules

- Use the Okabe–Ito palette (colorblind-safe), by role:
  - sin / false discovery: vermillion `#D55E00`
  - redemption: bluish green `#009E73`
  - null or neutral data: blue `#0072B2` and sky `#56B4E9`
  - highlight: orange `#E69F00`
  - context: gray `#999999`
  - noir background: `#1B1B22`
  - spotlight: yellow `#F0E442`
- Acts II–III ("2:00 AM") use the sketchy `plt.xkcd()` style. Act IV ("the morning after") uses the clean house style. Both are context managers in `src/style.py`.
- Every figure has an action title that states the takeaway. Label directly instead of using legends where possible. No overlapping text. Legible at 50% zoom. Alt text wherever the figure appears in Markdown or HTML.
- Never rely on color alone: pair it with a marker, a label or a rubber stamp.
- GIFs: `matplotlib.animation.PillowWriter`, at most 10 fps and 2.5 MB, deterministic. HTML and SVG animations respect `prefers-reduced-motion`.

## 8. Platform gotchas

- GitHub READMEs strip `<style>`, `<script>` and most inline styles. Use Markdown plus `<picture>`, `<img>`, `<table>`, `<details>` and `align=`. CSS animations inside an SVG do play in a README, but external fonts inside an SVG do not load, so use generic font families.
- Mermaid: quote every label, and keep `<`, `>`, `|` and `"` out of labels (write "p below 0.05").
- Colab opens a notebook on its own. The setup cell clones the repo when `src/` is missing, then adds the repo root to `sys.path`. Notebook Markdown never uses relative image paths; display images from code, or use absolute raw.githubusercontent.com URLs.
- GitHub Pages serves `docs/`, so every public asset lives under `docs/assets/`. The README points there too; don't keep duplicate copies.

## 9. Workflow

- Plan first and keep the Task List current. Run `python scripts/qa.py` (or its fastest relevant subset) after every phase. Fix failures; never fudge them.
- Don't push, create remote repositories, or install anything globally without asking. Use the project's `.venv`.
- If a requirement turns out to be impossible or ambiguous, stop and ask. Log every intentional change under "Deviations from pre-registration" at the end of `meta/PREREGISTRATION.md`.
