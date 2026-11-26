<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
    <img src="docs/assets/banner-light.svg" alt="Noir interrogation room with a swinging lamp spotlighting a nervous spreadsheet suspect next to a flickering p = 0.049 / p = 0.051 clipboard" width="100%">
  </picture>
</p>

<h1 align="center">How to Torture Data Until It Confesses</h1>
<p align="center"><em>A field guide to p-hacking, HARKing, and statistical self-deception—and how to actually fix them</em></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-009E73.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-0072B2.svg" alt="Python 3.10+">
  <a href="https://github.com/lunganlungpg/playingDATA/actions/workflows/ci.yml"><img src="https://github.com/lunganlungpg/playingDATA/actions/workflows/ci.yml/badge.svg" alt="CI Status"></a>
  <a href="https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/00_the_misunderstood_p/00_the_misunderstood_p.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open Case 00 in Colab"></a>
  <img src="https://img.shields.io/badge/p--values%20harmed-0-009E73.svg" alt="p-values harmed: 0">
  <img src="https://img.shields.io/badge/Reviewer%202-unimpressed-D55E00.svg" alt="Reviewer 2: unimpressed">
</p>

> *"If you torture the data long enough, it will confess to anything."*
> — attributed to **Ronald Coase**¹

Every module in this repository commits a classic 2:00 AM statistical sin **on pure noise** (or identical twin studies), watches the spreadsheet confess to a shiny `p < 0.05`, and then applies the statistical redemption that renders the false confession inadmissible. Every reported result is generated directly by code and audited by assertions—no numbers are typed by hand.

### What you'll learn
- Explain why null p-values follow a flat uniform distribution rather than clustering near 1.0.
- Spot multiple testing, HARKing, asymmetric outlier deletion, and threshold theater in your own workflow.
- Apply Benjamini–Hochberg FDR, Westfall–Young max-T permutations, holdout splits, Huber RLM, multiverse curves, and noncentral-t confidence intervals in Python.
- Report effect sizes with uncertainty and design power instead of binary verdicts.

---

## Sin vs Redemption

<!-- SIN_TABLE:START -->
| # | Case | The Sin | Tortured result | The Redemption | Honest result | Sin works on pure noise | Open |
|---|---|---|---|---|---|---|---|
| 00 | [The Misunderstood p](00_the_misunderstood_p/00_the_misunderstood_p.ipynb) | Single null study (misread 1 - p) | p = 0.025 (claimed 97% sure) | Conditional p + FPR (10% prior, 50% power) | FPR 47.4%; g = -0.59 [-1.09, -0.07] | 5.4% | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/00_the_misunderstood_p/00_the_misunderstood_p.ipynb) |
| 01 | [The p-Hacking Buffet](01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb) | Best of 20 outcomes | sudoku_speed: p = 0.030 | Benjamini-Hochberg FDR | q = 0.603 (0 discoveries) | 65.3% | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb) |
| 02 | [HARKing the Noise](02_harking_the_noise/02_harking_the_noise.ipynb) | Best of 435 pairs (HARKed) | r = 0.231, p = 0.001 | Max-T perm & 50/50 holdout | max-T p = 0.360; holdout p = 0.831 | 100.0% | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/02_harking_the_noise/02_harking_the_noise.ipynb) |
| 03 | [The Inconvenient Outlier](03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb) | Drop 3 points (one-sided) | 3 deletions: p = 0.032 | Huber RLM + 44-spec multiverse | Huber p = 0.267; 0/44 sig | 49.1% | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb) |
| 04 | [The 0.05 Cliff](04_the_005_cliff/04_the_005_cliff.ipynb) | Binary cliff (0.049 vs 0.051) | Lab A p = 0.049 vs Lab B p = 0.051 | Hedges' g, A-B test, fixed meta | Diff p = 0.990; pooled g = 0.395 (p = 0.006) | 50.8% (power) | [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/04_the_005_cliff/04_the_005_cliff.ipynb) |
<!-- SIN_TABLE:END -->

---

## How Every Case Unfolds

```mermaid
flowchart LR
    A["🕯️ Act I<br/>The Confession"] --> B["🔥 Act II<br/>The Torture"]
    B --> C["🔦 Act III<br/>The Reality Check"]
    C --> D["😇 Act IV<br/>The Redemption"]
```

---

## The Case Files

<table>
  <tr>
    <td align="center" width="33%">
      <a href="00_the_misunderstood_p/00_the_misunderstood_p.ipynb">
        <img src="docs/assets/cards/case-00.svg" alt="Case 00 card: The Misunderstood p" width="100%">
      </a>
      <br>
      <img src="docs/assets/gifs/00_p_value_rain.gif" alt="Animation showing null p-values raining uniformly across 20 bins" width="100%">
      <br>
      <a href="00_the_misunderstood_p/00_the_misunderstood_p.ipynb"><strong>Notebook 00</strong></a> ·
      <a href="https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/00_the_misunderstood_p/00_the_misunderstood_p.ipynb">Colab</a>
    </td>
    <td align="center" width="33%">
      <a href="01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb">
        <img src="docs/assets/cards/case-01.svg" alt="Case 01 card: The p-Hacking Buffet" width="100%">
      </a>
      <br>
      <img src="docs/assets/gifs/01_slot_machine.gif" alt="Animation of 20 outcomes spinning like a slot machine before Benjamini-Hochberg revokes the jackpot" width="100%">
      <br>
      <a href="01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb"><strong>Notebook 01</strong></a> ·
      <a href="https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb">Colab</a>
    </td>
    <td align="center" width="33%">
      <a href="02_harking_the_noise/02_harking_the_noise.ipynb">
        <img src="docs/assets/cards/case-02.svg" alt="Case 02 card: HARKing the Noise" width="100%">
      </a>
      <br>
      <img src="docs/assets/gifs/02_fishing_expedition.gif" alt="Animation of a spotlight fishing a correlation heatmap and shrinking in the confirmation half" width="100%">
      <br>
      <a href="02_harking_the_noise/02_harking_the_noise.ipynb"><strong>Notebook 02</strong></a> ·
      <a href="https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/02_harking_the_noise/02_harking_the_noise.ipynb">Colab</a>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb">
        <img src="docs/assets/cards/case-03.svg" alt="Case 03 card: The Inconvenient Outlier" width="100%">
      </a>
      <br>
      <img src="docs/assets/gifs/03_disappearing_act.gif" alt="Animation showing data points vanishing one by one with excuses before returning flat under Huber regression" width="100%">
      <br>
      <a href="03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb"><strong>Notebook 03</strong></a> ·
      <a href="https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb">Colab</a>
    </td>
    <td align="center" width="50%">
      <a href="04_the_005_cliff/04_the_005_cliff.ipynb">
        <img src="docs/assets/cards/case-04.svg" alt="Case 04 card: The 0.05 Cliff" width="100%">
      </a>
      <br>
      <img src="docs/assets/gifs/04_dance_of_the_p_values.gif" alt="Animation of confidence intervals dancing around true d = 0.4 while p-values jump across 0.05" width="100%">
      <br>
      <a href="04_the_005_cliff/04_the_005_cliff.ipynb"><strong>Notebook 04</strong></a> ·
      <a href="https://colab.research.google.com/github/lunganlungpg/playingDATA/blob/main/04_the_005_cliff/04_the_005_cliff.ipynb">Colab</a>
    </td>
  </tr>
</table>

---

## Quick Start

1. Clone the repository:
   ```bash
   git clone https://github.com/lunganlungpg/playingDATA.git && cd playingDATA
   ```
2. Install runtime dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch JupyterLab:
   ```bash
   jupyter lab
   ```

…or click any **Open in Colab** badge above to run a module in one click without installing anything locally.

---

## Which Sin Are You Committing?

```mermaid
flowchart TD
    Q["What happened at 2:00 AM?"] --> A["Interpreted p = 0.03 as 97% certainty"]
    Q --> B["Tested many outcomes or subgroups"]
    Q --> C["Mined many pairs then rewrote the intro"]
    Q --> D["Deleted points hurting the slope"]
    Q --> E["Treated p = 0.049 vs p = 0.051 as opposites"]
    A --> M0["Case 00: The Misunderstood p"]
    B --> M1["Case 01: The p-Hacking Buffet"]
    C --> M2["Case 02: HARKing the Noise"]
    D --> M3["Case 03: The Inconvenient Outlier"]
    E --> M4["Case 04: The 0.05 Cliff"]
```

Jump straight in: [Case 00](00_the_misunderstood_p/00_the_misunderstood_p.ipynb) · [Case 01](01_the_p_hacking_buffet/01_the_p_hacking_buffet.ipynb) · [Case 02](02_harking_the_noise/02_harking_the_noise.ipynb) · [Case 03](03_the_inconvenient_outlier/03_the_inconvenient_outlier.ipynb) · [Case 04](04_the_005_cliff/04_the_005_cliff.ipynb)

---

## Play With It

Try the interactive, zero-dependency browser experiences on GitHub Pages (all data is self-contained and works offline too):
- **[The Torture Chamber (Interactive Mini-Labs)](https://lunganlungpg.github.io/playingDATA/)** — Buffet Simulator (`1 - 0.95^k`), 44-spec Forking Paths Explorer, and 1,000-rep Coin-Flip Cliff.
- **[Researcher-Degrees-of-Freedom Bingo](https://lunganlungpg.github.io/playingDATA/bingo.html)** — Shareable, printable 5×5 lab-meeting bingo card with fixes linked to every module.

<p align="center">
  <img src="docs/assets/figures/03_specification_curve.png" alt="44-specification multiverse curve showing zero symmetric recipes reach significance while the hacked deletion star sits outside" width="82%">
</p>

---

## Glossary of Crimes

| Term | Plain-English Meaning |
|---|---|
| **p-value** | Probability, assuming the null hypothesis is true, of observing data at least as extreme as yours. |
| **FWER** | Family-wise error rate: probability of making at least one false positive across a family of tests. |
| **FDR** | False discovery rate: expected proportion of rejected hypotheses that are actually null (controlled by Benjamini–Hochberg). |
| **HARKing** | Hypothesizing After the Results are Known—presenting post-hoc exploratory patterns as a priori predictions. |
| **Researcher degrees of freedom** | Flexible analysis choices (outcomes, exclusions, covariates, stopping rules) that inflate false positives when picked after peeking. |
| **Garden of forking paths** | The tree of plausible data-processing branches; taking only one branch contingent on the data invalidates nominal p-values. |
| **Specification curve** | Plotting estimates and CIs across every defensible symmetric analytical specification at once. |
| **Winner's curse** | Conditioning on statistical significance selects lucky upward noise, exaggerating estimated effect sizes. |
| **Power** | Probability a study detects a true effect of specified size `d` at alpha = 0.05; must come from the design, never observed `p`. |
| **Type M error** | Magnitude error: the factor by which significant estimates overestimate the true effect in underpowered studies. |

---

## Frequently Asked Questions

<details>
<summary><strong>Isn't shopping for seeds cheating?</strong></summary>

Yes—seed shopping is literally p-hacking across random number streams, which is why every notebook discloses the exact seed, how many seeds were tried, and the bare sin's success rate on 1,000 fresh seeds. In Case 01, 20 outcomes confess on ~64% of random seeds; in Case 02, 435 pairs confess on ~100%. Showing how easily pure noise confesses *is* the lesson.

</details>

<details>
<summary><strong>So is p &lt; 0.05 meaningless?</strong></summary>

Not at all—when paired with a pre-registered primary test, sufficient design power, transparent effect sizes, and honest multiple-testing control, a p-value is a useful surprise gauge. It simply stops working when treated as a binary truth serum after exploratory fishing.

</details>

<details>
<summary><strong>FDR or Bonferroni?</strong></summary>

Use Bonferroni or Holm when even a single false positive among a small set of confirmatory tests is unacceptable (FWER). Use Benjamini–Hochberg FDR when screening dozens of hypotheses and tolerating a controlled share of false leads—noting that when *every* hypothesis is null, BH reduces automatically to ~5% FWER too.

</details>

<details>
<summary><strong>Can I ever remove outliers?</strong></summary>

Yes, if the exclusion criterion is defined **before** seeing the slope/p-value, reflects genuine data errors or symmetric rules (e.g., `|z| > 3` on both tails or pre-specified attention checks), and you report results both with and without exclusions (or via Huber RLM / multiverse analysis).

</details>

<details>
<summary><strong>What do I report instead of "significant"?</strong></summary>

Report the effect size in meaningful units (plus standardized Hedges' `g` where helpful), its exact confidence interval, the exact p-value without dichotomizing into "failed" vs "proven," and your pre-specified sample-size/power rationale.

</details>

<details>
<summary><strong>Can I use this in my class?</strong></summary>

Yes! Everything is MIT-licensed. Each module runs standalone in Google Colab in under a minute, and you can print the [Bingo card](https://lunganlungpg.github.io/playingDATA/bingo.html) directly for lab meetings and workshops.

</details>

---

## Further Reading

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

---

## The Pre-Registration Pledge

> *I solemnly swear, even when it is 2:00 AM and my coffee has gone cold, that I will declare my primary outcome before peeking, separate exploration from confirmation, apply outlier rules symmetrically, report confidence intervals alongside effect sizes, and never confuse `p = 0.049` with eternal truth or `p = 0.051` with nothingness.*

---

## Contributing, Citation & License

- **Contribute a new sin:** See [CONTRIBUTING.md](CONTRIBUTING.md) for the 4-act template and QA checklist.
- **How to cite:** Use [CITATION.cff](CITATION.cff) or GitHub's *Cite this repository* button.
- **License:** [MIT License](LICENSE) © 2026 Lunganlung P. G.

---

¹ Even this quote has been tortured. The earliest known printed version — a 1971 lecture by I. J. Good, published in *The American Statistician* in 1972 — credits Coase with "…it will confess." Coase later said his line was "If you torture the data long enough, nature will confess," and the "to anything" ending doesn't appear in the early sources traced by [Quote Investigator](https://quoteinvestigator.com/2021/01/18/confess/).
