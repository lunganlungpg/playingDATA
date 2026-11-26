"""Static figure builders for Acts III and IV across Modules 00-04."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.figure import Figure
from matplotlib.patches import Circle, Polygon
from scipy import stats

from src.redemption import (
    EffectSizeReport,
    HoldoutResult,
    PermutationResult,
    dance_of_p_values,
    power_report,
)
from src.sins import BuffetResult, DeletionPath, HarkResult
from src.style import PALETTE, format_ci, format_p, morning_after_style, stamp, two_am_style
from src.torture_chamber import ALPHA


def plot_null_p_histogram(n_studies: int = 10_000, seed: int = 0) -> Figure:
    """Case 00 Act III: histogram of 10,000 p-values under the exact null."""
    rng = np.random.default_rng(seed)
    pvals = rng.uniform(0.0, 1.0, size=n_studies)
    bins = np.linspace(0.0, 1.0, 21)
    counts, edges = np.histogram(pvals, bins=bins)
    centers = 0.5 * (edges[:-1] + edges[1:])

    with two_am_style():
        fig, ax = plt.subplots(figsize=(8.0, 4.6))
        colors = [PALETTE["sin"]] + [PALETTE["null"]] * 19
        bars = ax.bar(centers, counts, width=0.044, color=colors, edgecolor=PALETTE["noir"])
        bars[0].set_hatch("//")
        ax.axhline(n_studies / 20.0, color=PALETTE["noir"], ls="--", lw=1.6)
        ax.axvline(ALPHA, color=PALETTE["sin"], ls="--", lw=2.0)
        ax.annotate(
            f"5% false positives\n({counts[0]} studies) by pure luck",
            xy=(0.025, counts[0]),
            xytext=(0.14, counts[0] * 1.24),
            arrowprops={"arrowstyle": "->", "color": PALETTE["sin"], "lw": 1.8},
            fontsize=10.5,
            fontweight="bold",
            color=PALETTE["sin"],
        )
        ax.text(
            0.47,
            n_studies / 20.0 * 1.12,
            f"Uniform expectation = {n_studies // 20} per bin",
            ha="center",
            fontsize=9.8,
            bbox={"boxstyle": "round,pad=0.25", "facecolor": "#FFFFFF", "edgecolor": "#CBD5E1"},
        )
        ax.set_ylim(0, max(counts) * 1.44)
        ax.set_xlim(0, 1)
        ax.set_xlabel("p-value across 10,000 null studies")
        ax.set_ylabel("Number of studies")
        ax.set_title("Under the null, p-values are flat: 1 in 20 lands below 0.05")
        stamp(ax, "PURE NOISE", kind="busted", xy=(0.81, 0.86))
        fig.tight_layout()
    return fig


def plot_false_positive_risk_icon_array(
    prior_true: float = 0.10,
    power: float = 0.50,
    alpha: float = ALPHA,
) -> Figure:
    """Case 00 Act IV: 1,000-study icon array illustrating Colquhoun's false positive risk."""
    total = 1000
    n_true = round(total * prior_true)
    n_null = total - n_true
    tp = round(n_true * power)
    fn = n_true - tp
    fp = round(n_null * alpha)
    tn = n_null - fp
    fpr = fp / (tp + fp)

    # Order categories into a clean 40x25 grid (25 rows x 40 cols)
    labels = ["TP"] * tp + ["FP"] * fp + ["FN"] * fn + ["TN"] * tn
    cols, rows = 40, 25
    xs = np.array([i % cols for i in range(total)])
    ys = np.array([rows - 1 - (i // cols) for i in range(total)])

    styles = {
        "TP": (PALETTE["redemption"], "s", f"True positives ({tp})"),
        "FP": (PALETTE["sin"], "^", f"False positives ({fp})"),
        "FN": (PALETTE["sky"], "o", f"Missed true effects ({fn})"),
        "TN": ("#D4DCE6", ".", f"True negatives ({tn})"),
    }
    arr = np.array(labels)

    with morning_after_style():
        fig, ax = plt.subplots(figsize=(8.4, 4.8))
        for key in ("TP", "FP", "FN", "TN"):
            mask = arr == key
            color, marker, lbl = styles[key]
            ms = 32 if key != "TN" else 22
            ax.scatter(xs[mask], ys[mask], c=color, marker=marker, s=ms, label=lbl)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.grid(False)
        ax.set_xlim(-1, cols + 18.5)
        ax.set_ylim(-1.5, rows + 0.5)
        ax.legend(
            loc="upper right",
            bbox_to_anchor=(1.0, 1.0),
            frameon=True,
            facecolor="#FFFFFF",
            framealpha=0.98,
        )
        ax.text(
            cols + 1.5,
            rows * 0.34,
            (
                f"Of {tp + fp} 'discoveries'\n(p < 0.05):\n\n"
                f"{fp} are false!\n({fpr:.1%} false positive risk)"
            ),
            fontsize=10.5,
            fontweight="bold",
            color=PALETTE["sin"],
            bbox={
                "boxstyle": "round,pad=0.45",
                "facecolor": "#FFF7ED",
                "edgecolor": PALETTE["sin"],
            },
        )
        ax.set_title(
            f"1,000 tests at {prior_true:.0%} prior & {power:.0%} power: "
            f"{fpr:.1%} of 'significant' hits are false"
        )
        fig.tight_layout()
    return fig


def plot_buffet_lollipop(res: BuffetResult) -> Figure:
    """Case 01 Act III: 20 outcome p-values as lollipops with dual sin/busted stamps."""
    pvals = res.p_values.to_numpy()
    names = list(res.p_values.index)
    x = np.arange(len(pvals))

    with two_am_style():
        fig, ax = plt.subplots(figsize=(8.6, 5.0))
        ax.axhline(ALPHA, color=PALETTE["sin"], ls="--", lw=1.8)
        ax.text(
            len(pvals) - 0.3,
            ALPHA + 0.04,
            "alpha = 0.05",
            ha="right",
            color=PALETTE["sin"],
            fontsize=9.5,
            bbox={
                "boxstyle": "round,pad=0.18",
                "facecolor": "#FFFFFF",
                "edgecolor": "none",
                "alpha": 0.9,
            },
        )

        for i, (name, val) in enumerate(zip(names, pvals, strict=True)):
            is_sig = val < ALPHA
            col = PALETTE["sin"] if is_sig else PALETTE["null"]
            marker = "*" if is_sig else "o"
            ms = 13 if is_sig else 7
            ax.plot([i, i], [0, val], color=col, lw=2.2)
            ax.plot(i, val, marker=marker, ms=ms, color=col)
            if is_sig:
                ax.annotate(
                    f"{name}\n({format_p(val)})",
                    xy=(i, val),
                    xytext=(max(1.5, i - 4.0), 0.40),
                    arrowprops={"arrowstyle": "->", "color": PALETTE["sin"], "lw": 1.8},
                    fontsize=10.0,
                    fontweight="bold",
                    color=PALETTE["sin"],
                    bbox={
                        "boxstyle": "round,pad=0.22",
                        "facecolor": "#FFFFFF",
                        "edgecolor": PALETTE["sin"],
                        "alpha": 0.92,
                    },
                )

        ax.set_xticks(x)
        ax.set_xticklabels(
            [n.replace("_", " ") for n in names],
            rotation=48,
            ha="right",
            fontsize=8.5,
        )
        ax.set_ylim(0, 1.18)
        ax.set_ylabel("Raw Welch t-test p-value")
        ax.set_title("20 tests on pure noise: one 'discovery,' zero truth")
        stamp(ax, "SIGNIFICANT!!", kind="sin", xy=(0.24, 0.85), rotation=-10)
        stamp(ax, "PURE NOISE", kind="busted", xy=(0.76, 0.85), rotation=10)
        fig.tight_layout()
    return fig


def plot_family_error_curve(curve: pd.DataFrame) -> Figure:
    """Case 01 Act III supporting: FWER climbs as 1 - 0.95**k while BH stays flat."""
    k = curve["k"].to_numpy()
    samp = curve.iloc[::4]
    row_20 = curve.loc[curve["k"] == 20].iloc[0]

    with two_am_style():
        fig, ax = plt.subplots(figsize=(8.0, 4.6))
        ax.plot(k, curve["theory_fwer"], color=PALETTE["noir"], lw=2.2, label="Theory: 1 - 0.95^k")
        ax.scatter(
            samp["k"],
            samp["simulated_fwer"],
            color=PALETTE["sin"],
            marker="^",
            s=48,
            label="Simulated naive labs",
            zorder=5,
        )
        ax.plot(
            k,
            curve["simulated_bh_fwer"],
            color=PALETTE["redemption"],
            ls="--",
            lw=2.2,
            label="Benjamini-Hochberg (null)",
        )
        ax.scatter([20], [row_20["simulated_fwer"]], color=PALETTE["highlight"], s=110, zorder=8)
        ax.annotate(
            f"k = 20 tests:\n{row_20['simulated_fwer']:.1%} get >=1 false hit",
            xy=(20, row_20["simulated_fwer"]),
            xytext=(34, 0.48),
            arrowprops={"arrowstyle": "->", "color": PALETTE["sin"], "lw": 1.8},
            fontsize=10.5,
            fontweight="bold",
            color=PALETTE["sin"],
        )
        ax.set_xlim(1, k.max())
        ax.set_ylim(0, 1.05)
        ax.set_xlabel("Number of outcomes tested (k)")
        ax.set_ylabel("P(at least 1 false positive)")
        ax.set_title("More buffet trips guarantee at least one fake discovery")
        ax.legend(loc="lower right", frameon=True)
        fig.tight_layout()
    return fig


def plot_bh_staircase(mt: pd.DataFrame) -> Figure:
    """Case 01 Act IV: Benjamini-Hochberg step-up staircase rejecting zero hypotheses."""
    ordered = mt.sort_values("raw_p").reset_index(drop=True)
    m = len(ordered)
    ranks = np.arange(1, m + 1)
    bh_line = ALPHA * ranks / m

    with morning_after_style():
        fig, ax = plt.subplots(figsize=(8.0, 4.6))
        ax.plot(
            ranks,
            bh_line,
            color=PALETTE["redemption"],
            ls="--",
            lw=2.2,
            label="BH threshold (i/m)*0.05",
        )
        ax.axhline(
            ALPHA / m,
            color=PALETTE["highlight"],
            ls=":",
            lw=1.8,
            label=f"Bonferroni ({ALPHA / m:.4f})",
        )
        ax.scatter(
            ranks,
            ordered["raw_p"],
            color=PALETTE["null"],
            s=55,
            zorder=6,
            label="Sorted observed p-values",
        )
        ax.annotate(
            (
                f"Smallest p = {ordered.loc[0, 'raw_p']:.3f}\n"
                f"BH q = {ordered.loc[0, 'bh_q']:.3f} (above line)"
            ),
            xy=(1, ordered.loc[0, "raw_p"]),
            xytext=(2.2, 0.56),
            arrowprops={"arrowstyle": "->", "color": PALETTE["redemption"], "lw": 1.8},
            fontsize=10.5,
            fontweight="bold",
            color=PALETTE["redemption"],
            bbox={
                "boxstyle": "round,pad=0.25",
                "facecolor": "#FFFFFF",
                "edgecolor": PALETTE["redemption"],
            },
        )
        ax.set_xlim(0.3, m + 0.7)
        ax.set_ylim(-0.02, 1.05)
        ax.set_xticks(ranks)
        ax.set_xlabel("Rank i (smallest to largest p-value)")
        ax.set_ylabel("p-value")
        ax.set_title("Benjamini-Hochberg staircase: zero points survive correction")
        ax.legend(loc="upper left", frameon=True)
        stamp(ax, "CORRECTED", kind="redemption", xy=(0.82, 0.22))
        fig.tight_layout()
    return fig


def plot_correlation_heatmap(res: HarkResult) -> Figure:
    """Case 02 Act III: upper-triangle heatmap with spotlight ring on the HARKed winner."""
    corr = res.corr_matrix
    cols = list(corr.columns)
    mask = np.tril(np.ones_like(corr, dtype=bool))
    i_idx = cols.index(res.var_a)
    j_idx = cols.index(res.var_b)
    if i_idx > j_idx:
        i_idx, j_idx = j_idx, i_idx

    with two_am_style():
        fig, ax = plt.subplots(figsize=(8.2, 6.4))
        sns.heatmap(
            corr,
            mask=mask,
            cmap="RdBu_r",
            center=0.0,
            vmin=-0.35,
            vmax=0.35,
            square=True,
            cbar_kws={"shrink": 0.75, "label": "Pearson r"},
            ax=ax,
        )
        ring = Circle(
            (j_idx + 0.5, i_idx + 0.5),
            radius=1.15,
            facecolor="none",
            edgecolor=PALETTE["spotlight"],
            lw=3.0,
            zorder=10,
        )
        ax.add_patch(ring)
        ax.annotate(
            f"Winner: {res.var_a} x {res.var_b}\nr = {res.best_r:.3f}, {format_p(res.best_p)}",
            xy=(j_idx + 0.5, i_idx + 0.5),
            xytext=(1.8, len(cols) * 0.62),
            arrowprops={"arrowstyle": "->", "color": PALETTE["sin"], "lw": 2.2},
            fontsize=9.8,
            fontweight="bold",
            color=PALETTE["sin"],
            bbox={
                "boxstyle": "round,pad=0.35",
                "facecolor": "#FFFFFF",
                "edgecolor": PALETTE["sin"],
            },
        )
        ax.set_xticks(np.arange(0, len(cols), 3) + 0.5)
        ax.set_xticklabels([f"V{k + 1}" for k in range(0, len(cols), 3)], rotation=0, fontsize=8.5)
        ax.set_yticks(np.arange(0, len(cols), 3) + 0.5)
        ax.set_yticklabels([f"V{k + 1}" for k in range(0, len(cols), 3)], rotation=0, fontsize=8.5)
        ax.set_title(f"435 pairwise tests on pure noise: {res.n_significant} look 'significant'")
        stamp(ax, "PURE NOISE", kind="busted", xy=(0.22, 0.16))
        fig.tight_layout()
    return fig


def plot_hark_p_histogram(res: HarkResult) -> Figure:
    """Case 02 Act III supporting: flat distribution of all 435 correlation p-values."""
    bins = np.linspace(0.0, 1.0, 21)
    counts, edges = np.histogram(res.all_pair_p, bins=bins)
    centers = 0.5 * (edges[:-1] + edges[1:])

    with two_am_style():
        fig, ax = plt.subplots(figsize=(8.0, 4.2))
        cols = [PALETTE["sin"]] + [PALETTE["null"]] * 19
        bars = ax.bar(centers, counts, width=0.044, color=cols, edgecolor=PALETTE["noir"])
        bars[0].set_hatch("//")
        ax.axhline(res.n_pairs / 20.0, color=PALETTE["noir"], ls="--", lw=1.5)
        ax.axvline(ALPHA, color=PALETTE["sin"], ls="--", lw=1.8)
        ax.set_xlabel("Uncorrected p-value across 435 lifestyle pairs")
        ax.set_ylabel("Number of pairs")
        ax.set_title(
            f"All 435 pairs follow Uniform(0, 1): {res.n_significant} hits below 0.05 by chance"
        )
        fig.tight_layout()
    return fig


def plot_wrong_vs_right_permutation(
    wrong: PermutationResult,
    right: PermutationResult,
) -> Figure:
    """Case 02 Act IV: side-by-side comparison of pair-only vs Westfall-Young max-T null."""
    x_max = max(0.36, right.observed_stat + 0.08, float(np.max(right.null_distribution)) + 0.03)
    bins = np.linspace(0.0, x_max, 28)

    with morning_after_style():
        fig, (ax_w, ax_r) = plt.subplots(2, 1, figsize=(8.2, 5.4), sharex=True)
        ax_w.hist(
            wrong.null_distribution,
            bins=bins,
            color=PALETTE["sky"],
            edgecolor=PALETTE["noir"],
            alpha=0.85,
        )
        ax_w.axvline(wrong.observed_stat, color=PALETTE["sin"], lw=2.4, ls="--")
        ax_w.text(
            wrong.observed_stat + 0.008,
            ax_w.get_ylim()[1] * 0.72,
            f"Observed |r| = {wrong.observed_stat:.3f}\nWrong perm {format_p(wrong.p_value)}",
            color=PALETTE["sin"],
            fontweight="bold",
        )
        ax_w.set_ylabel("Count")
        ax_w.set_title("Wrong permutation (pair only, ignores search): still fooled!")

        ax_r.hist(
            right.null_distribution,
            bins=bins,
            color=PALETTE["redemption"],
            edgecolor=PALETTE["noir"],
            alpha=0.85,
        )
        ax_r.axvline(right.observed_stat, color=PALETTE["sin"], lw=2.4, ls="--")
        ax_r.text(
            right.observed_stat + 0.008,
            ax_r.get_ylim()[1] * 0.72,
            f"Observed |r| = {right.observed_stat:.3f}\nMax-T {format_p(right.p_value)}",
            color=PALETTE["noir"],
            fontweight="bold",
        )
        ax_r.set_xlabel("|r| statistic")
        ax_r.set_ylabel("Count")
        ax_r.set_title("Right permutation (Westfall-Young max-|r|): repeats all 435 searches")
        fig.suptitle(
            "The torture happened before the test, so the test must repeat the torture",
            fontsize=12.5,
            fontweight="bold",
            y=0.99,
        )
        fig.tight_layout()
    return fig


def plot_winners_curse(hold: HoldoutResult) -> Figure:
    """Case 02 Act IV: exploration vs confirmation correlation across all 435 pairs."""
    comp = hold.pair_comparison
    va, vb = hold.best_pair
    is_win = (comp["var_a"] == va) & (comp["var_b"] == vb)

    with morning_after_style():
        fig, ax = plt.subplots(figsize=(7.6, 5.2))
        ax.axhline(0, color=PALETTE["context"], lw=1.2, ls="--")
        ax.axvline(0, color=PALETTE["context"], lw=1.2, ls="--")
        ax.plot([-0.4, 0.4], [-0.4, 0.4], color=PALETTE["noir"], lw=1.0, ls=":", label="y = x")
        ax.scatter(
            comp.loc[~is_win, "r_explore"],
            comp.loc[~is_win, "r_confirm"],
            color=PALETTE["null"],
            alpha=0.45,
            s=28,
            label="All other 434 pairs",
        )
        ax.scatter(
            [hold.explore_r],
            [hold.confirm_r],
            color=PALETTE["sin"],
            marker="*",
            s=240,
            edgecolor=PALETTE["noir"],
            zorder=10,
            label="Half A winner",
        )
        ax.annotate(
            f"{va} x {vb}\nExplore r={hold.explore_r:.2f} -> Confirm r={hold.confirm_r:.2f}",
            xy=(hold.explore_r, hold.confirm_r),
            xytext=(-0.37, 0.29),
            arrowprops={"arrowstyle": "->", "color": PALETTE["sin"], "lw": 1.8},
            fontsize=9.5,
            fontweight="bold",
            color=PALETTE["sin"],
            bbox={
                "boxstyle": "round,pad=0.28",
                "facecolor": "#FFFFFF",
                "edgecolor": PALETTE["sin"],
            },
        )
        ax.set_xlim(-0.4, 0.4)
        ax.set_ylim(-0.4, 0.4)
        ax.set_xlabel("Exploration half correlation (r_A)")
        ax.set_ylabel("Confirmation half correlation (r_B)")
        ax.set_title("Winner's curse: extreme noise collapses in the held-out half")
        ax.legend(loc="lower right", frameon=True)
        fig.tight_layout()
    return fig


def plot_ghost_points(df: pd.DataFrame, path: DeletionPath) -> Figure:
    """Case 03 Act III: scatter showing deleted points as hollow dashed ghosts."""
    x = df["jazz_hours_per_week"].to_numpy()
    y = df["exam_score"].to_numpy()
    keep = path.kept_mask
    x_grid = np.linspace(x.min() - 0.3, x.max() + 0.3, 80)

    init_fit = stats.linregress(x, y)
    hack_fit = stats.linregress(x[keep], y[keep])

    with two_am_style():
        fig, ax = plt.subplots(figsize=(8.2, 5.0))
        ax.scatter(x[keep], y[keep], color=PALETTE["null"], s=52, alpha=0.9, label="Kept students")
        ax.scatter(
            x[~keep],
            y[~keep],
            facecolors="none",
            edgecolors=PALETTE["sin"],
            linestyles="dashed",
            linewidth=2.0,
            s=120,
            label="Deleted ('ghost') points",
        )
        del_rows = path.steps[path.steps["step"] > 0].reset_index(drop=True)
        offsets = [(0.28, -2.5), (-2.3, 1.5), (-2.4, -2.8)]
        for k_del, (_, row) in enumerate(del_rows.iterrows()):
            dx, dy = offsets[k_del % len(offsets)]
            ax.annotate(
                f"REDACTED #{int(row['removed_id'])}",
                xy=(float(row["removed_x"]), float(row["removed_y"])),
                xytext=(float(row["removed_x"]) + dx, float(row["removed_y"]) + dy),
                color=PALETTE["sin"],
                fontsize=8.5,
                fontweight="bold",
                bbox={
                    "boxstyle": "round,pad=0.15",
                    "facecolor": "#FFFFFF",
                    "edgecolor": "none",
                    "alpha": 0.85,
                },
            )
        ax.plot(
            x_grid,
            init_fit.intercept + init_fit.slope * x_grid,
            color=PALETTE["null"],
            ls="--",
            lw=2.0,
            label=f"All n={len(x)}: {format_p(path.initial_p)}",
        )
        ax.plot(
            x_grid,
            hack_fit.intercept + hack_fit.slope * x_grid,
            color=PALETTE["sin"],
            lw=2.6,
            label=f"After {path.n_deleted} deletions: {format_p(path.final_p)}",
        )
        ax.set_xlabel("Jazz listening (hours / week)")
        ax.set_ylabel("Exam score")
        ax.set_title("Asymmetric outlier deletions buy significance by burying dissent")
        ax.legend(loc="upper left", frameon=True)
        stamp(ax, "INADMISSIBLE", kind="busted", xy=(0.74, 0.88))
        fig.tight_layout()
    return fig


def plot_deletion_dose_response(dose: pd.DataFrame) -> Figure:
    """Case 03 Act III supporting: share of null datasets confessing vs deletion cap."""
    row_6 = dose.loc[dose["max_deletions"] == 6].iloc[0]

    with two_am_style():
        fig, ax = plt.subplots(figsize=(8.0, 4.4))
        ax.plot(
            dose["max_deletions"],
            dose["success_rate"],
            color=PALETTE["null"],
            marker="o",
            lw=2.4,
        )
        ax.scatter([6], [row_6["success_rate"]], color=PALETTE["sin"], s=140, zorder=8)
        ax.annotate(
            f"6 deletions (15% of n):\n{row_6['success_rate']:.1%} of null studies confess!",
            xy=(6, row_6["success_rate"]),
            xytext=(1.5, 0.68),
            arrowprops={"arrowstyle": "->", "color": PALETTE["sin"], "lw": 1.8},
            fontsize=10.5,
            fontweight="bold",
            color=PALETTE["sin"],
        )
        ax.set_xlim(-0.3, dose["max_deletions"].max() + 0.5)
        ax.set_ylim(0, 1.0)
        ax.set_xlabel("Maximum asymmetric deletions allowed (out of n = 40)")
        ax.set_ylabel("Share of null datasets hitting p < 0.05")
        ax.set_title("Give yourself six excuses and half of all pure noise turns 'significant'")
        fig.tight_layout()
    return fig


def plot_specification_curve(
    mv: pd.DataFrame,
    hacked_slope: float,
    hacked_ci: tuple[float, float],
    hacked_p: float,
) -> Figure:
    """Case 03 Act IV: 44-specification multiverse curve with hacked star off to the side."""
    rules = list(dict.fromkeys(mv["rule"].tolist()))
    estimators = ["OLS", "OLS (HC3)", "Huber RLM", "Theil-Sen"]
    hack_x = len(mv) + 3.0

    with morning_after_style():
        fig, (ax_top, ax_bot) = plt.subplots(
            2,
            1,
            figsize=(10.2, 6.6),
            sharex=True,
            gridspec_kw={"height_ratios": [1.3, 1.35]},
        )
        ax_top.axhline(0.0, color=PALETTE["noir"], ls="--", lw=1.2)
        for i, row in mv.iterrows():
            col = PALETTE["sin"] if row["significant"] else PALETTE["null"]
            marker = "D" if row["significant"] else "o"
            ax_top.plot([i, i], [row["ci_low"], row["ci_high"]], color=col, lw=1.1, alpha=0.55)
            ax_top.scatter([i], [row["estimate"]], color=col, marker=marker, s=26, zorder=5)

        ax_top.axvline(len(mv) + 1.0, color=PALETTE["context"], ls=":", lw=1.6)
        ax_top.plot([hack_x, hack_x], [hacked_ci[0], hacked_ci[1]], color=PALETTE["sin"], lw=2.2)
        ax_top.scatter(
            [hack_x],
            [hacked_slope],
            color=PALETTE["sin"],
            marker="*",
            s=230,
            edgecolor=PALETTE["noir"],
            zorder=10,
        )
        ax_top.annotate(
            f"Not in the multiverse:\nno symmetric rule produces this\n({format_p(hacked_p)})",
            xy=(hack_x, hacked_slope),
            xytext=(len(mv) - 21.0, 2.75),
            arrowprops={"arrowstyle": "->", "color": PALETTE["sin"], "lw": 1.8},
            fontsize=9.5,
            fontweight="bold",
            color=PALETTE["sin"],
            bbox={"boxstyle": "round,pad=0.3", "facecolor": "#FFF7ED", "edgecolor": PALETTE["sin"]},
        )
        ax_top.set_ylim(-2.8, 3.85)
        n_sig = int(mv["significant"].sum())
        ax_top.set_ylabel("Estimated slope (pts / hr)")
        ax_top.set_title(
            f"Specification curve ({len(mv)} symmetric recipes): {n_sig}/{len(mv)} significant"
        )

        # Bottom choice indicator matrix
        choice_labels = estimators + rules
        for y_idx, est in enumerate(estimators):
            xs = [i for i, r in mv.iterrows() if r["estimator"] == est]
            ax_bot.scatter(xs, [y_idx] * len(xs), color=PALETTE["noir"], marker="|", s=70, lw=2.0)
        for offset, rule in enumerate(rules):
            y_idx = len(estimators) + offset
            xs = [i for i, r in mv.iterrows() if r["rule"] == rule]
            ax_bot.scatter(xs, [y_idx] * len(xs), color=PALETTE["null"], marker="|", s=70, lw=2.0)

        ax_bot.axhline(len(estimators) - 0.5, color=PALETTE["context"], lw=1.0)
        ax_bot.axvline(len(mv) + 1.0, color=PALETTE["context"], ls=":", lw=1.6)
        ax_bot.scatter([hack_x], [len(choice_labels) - 0.5], color=PALETTE["sin"], marker="x", s=70)
        ax_bot.set_yticks(range(len(choice_labels)))
        ax_bot.set_yticklabels(choice_labels, fontsize=8.5)
        ax_bot.invert_yaxis()
        ax_bot.set_xlim(-1, hack_x + 3)
        ax_bot.set_xlabel("Specification rank (sorted by estimated slope)")
        ax_bot.set_xticks([0, 10, 20, 30, 40, hack_x])
        ax_bot.set_xticklabels(["1", "11", "21", "31", "41", "Hacked"])
        fig.tight_layout()
    return fig


def plot_forking_paths_tree(path: DeletionPath) -> Figure:
    """Case 03 Act IV: matplotlib diagram of symmetric multiverse vs the single hacked fork."""
    with morning_after_style():
        fig, ax = plt.subplots(figsize=(8.8, 4.8))
        ax.axis("off")
        ax.grid(False)

        def _box(x: float, y: float, text: str, edge: str, fill: str) -> None:
            ax.text(
                x,
                y,
                text,
                ha="center",
                va="center",
                fontsize=9.5,
                fontweight="bold",
                color=PALETTE["ink"],
                bbox={
                    "boxstyle": "round,pad=0.35",
                    "facecolor": fill,
                    "edgecolor": edge,
                    "lw": 1.8,
                },
                zorder=5,
            )

        _box(
            0.12,
            0.50,
            f"Full data (n=40)\n{format_p(path.initial_p)}",
            PALETTE["noir"],
            "#F1F5F9",
        )
        branches = [
            (0.84, "Symmetric rule:\nNo exclusions", "OLS / Huber / Theil-Sen\np > 0.05 (null)"),
            (0.62, "Symmetric rule:\n|z| or IQR or MAD", "All 4 estimators\np > 0.05 (null)"),
            (0.40, "Symmetric rule:\nCook's D or Winsor", "All 4 estimators\np > 0.05 (null)"),
        ]
        for y, mid_txt, end_txt in branches:
            ax.plot([0.21, 0.43], [0.50, y], color=PALETTE["null"], lw=1.8)
            ax.plot([0.55, 0.77], [y, y], color=PALETTE["redemption"], lw=1.8)
            _box(0.47, y, mid_txt, PALETTE["null"], "#EFF6FF")
            _box(0.84, y, end_txt, PALETTE["redemption"], "#ECFDF5")

        # Glowing vermillion hacked path
        ax.plot([0.21, 0.43], [0.50, 0.14], color=PALETTE["sin"], lw=3.0)
        ax.plot([0.55, 0.77], [0.14, 0.14], color=PALETTE["sin"], lw=3.0)
        _box(
            0.47,
            0.14,
            f"Asymmetric:\nDrop {path.n_deleted} low-side pts",
            PALETTE["sin"],
            "#FFF7ED",
        )
        _box(
            0.84,
            0.14,
            f"Hacked OLS (n={40 - path.n_deleted})\n{format_p(path.final_p)} ('SIGNIFICANT')",
            PALETTE["sin"],
            "#FEE2E2",
        )
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(0.0, 1.0)
        ax.set_title(
            "Garden of forking paths: 44 symmetric forks stay calm, 1 asymmetric fork breaks"
        )
        fig.tight_layout()
    return fig


def plot_the_cliff(p_a: float, p_b: float) -> Figure:
    """Case 04 Act III: visual cliff illustration at p = 0.05."""
    with two_am_style():
        fig, ax = plt.subplots(figsize=(8.4, 4.8))
        cliff = Polygon(
            [(0.0, 0.0), (0.05, 0.0), (0.05, 0.65), (0.0, 0.65)],
            closed=True,
            facecolor="#E2E8F0",
            edgecolor=PALETTE["noir"],
            lw=2.0,
        )
        drawer = Polygon(
            [(0.05, 0.0), (0.08, 0.0), (0.08, 0.14), (0.05, 0.14)],
            closed=True,
            facecolor="#CBD5E1",
            edgecolor=PALETTE["noir"],
            lw=1.6,
        )
        ax.add_patch(cliff)
        ax.add_patch(drawer)
        ax.axvline(0.05, color=PALETTE["sin"], ls="--", lw=2.0)

        # Lab A standing comfortably near the edge
        ax.scatter(
            [p_a],
            [0.70],
            color=PALETTE["redemption"],
            s=180,
            edgecolor=PALETTE["noir"],
            zorder=10,
        )
        ax.text(
            p_a - 0.008,
            0.78,
            f"Lab A: p = {p_a:.3f}\n'BREAKTHROUGH!'",
            ha="center",
            fontweight="bold",
            color=PALETTE["redemption"],
        )

        # Lab B dangling just past the edge
        ax.scatter(
            [p_b],
            [0.56],
            color=PALETTE["sin"],
            marker="v",
            s=180,
            edgecolor=PALETTE["noir"],
            zorder=10,
        )
        ax.text(
            p_b + 0.014,
            0.55,
            f"Lab B: p = {p_b:.3f}\n'FAILED TO REPLICATE!'",
            ha="left",
            fontweight="bold",
            color=PALETTE["sin"],
        )

        ax.annotate(
            "",
            xy=(p_b, 0.47),
            xytext=(p_a, 0.47),
            arrowprops={"arrowstyle": "<->", "color": PALETTE["noir"], "lw": 2.0},
        )
        ax.text(
            0.05,
            0.34,
            f"Delta p = {abs(p_b - p_a):.3f}",
            ha="center",
            fontweight="bold",
            bbox={
                "boxstyle": "round,pad=0.25",
                "facecolor": PALETTE["spotlight"],
                "edgecolor": PALETTE["noir"],
            },
        )
        ax.text(0.065, 0.07, "FILE DRAWER", ha="center", va="center", fontweight="bold")
        ax.set_xlim(0.025, 0.078)
        ax.set_ylim(0.0, 0.95)
        ax.set_yticks([])
        ax.set_xlabel("Observed p-value")
        ax.set_title("The 0.05 cliff turns a microscopic wiggle into opposite headlines")
        stamp(ax, "ARBITRARY LINE", kind="busted", xy=(0.24, 0.24))
        fig.tight_layout()
    return fig


def plot_twin_labs_mini_forest(rep_a: EffectSizeReport, rep_b: EffectSizeReport) -> Figure:
    """Case 04 Act III supporting: near-identical CIs of Lab A and Lab B side by side."""
    with two_am_style():
        fig, ax = plt.subplots(figsize=(7.8, 3.2))
        ax.axvline(0.0, color=PALETTE["noir"], ls="--", lw=1.4)
        rows = [
            ("Lab B (p = 0.051)", rep_b, PALETTE["sin"], "v"),
            ("Lab A (p = 0.049)", rep_a, PALETTE["redemption"], "o"),
        ]
        for y, (_lbl, rep, col, mk) in enumerate(rows):
            ax.plot([rep.g_ci[0], rep.g_ci[1]], [y, y], color=col, lw=3.0)
            ax.scatter([rep.hedges_g], [y], color=col, marker=mk, s=110, zorder=8)
            ax.text(
                0.85,
                y,
                f"g = {rep.hedges_g:.3f} {format_ci(*rep.g_ci)}",
                va="center",
                fontsize=10,
            )
        ax.set_yticks([0, 1])
        ax.set_yticklabels([r[0] for r in rows])
        ax.set_xlim(-0.15, 1.38)
        ax.set_ylim(-0.6, 1.6)
        ax.set_xlabel("Hedges' g (95% noncentral-t CI)")
        ax.set_title("Different sides of 0.05, virtually identical effect estimates")
        fig.tight_layout()
    return fig


def plot_forest_summary(
    rep_a: EffectSizeReport,
    rep_b: EffectSizeReport,
    diff: dict[str, float],
    meta: dict[str, float | str],
) -> Figure:
    """Case 04 Act IV: four-row forest plot showing A, B, A - B, and pooled meta."""
    rows = [
        (
            "Pooled (fixed-effect)",
            float(meta["estimate"]),
            float(meta["ci_low"]),
            float(meta["ci_high"]),
            float(meta["p_value"]),
            PALETTE["redemption"],
            "D",
        ),
        (
            "Difference (A - B)",
            float(diff["difference"]),
            float(diff["ci_low"]),
            float(diff["ci_high"]),
            float(diff["p_value"]),
            PALETTE["null"],
            "s",
        ),
        (
            "Lab B",
            rep_b.hedges_g,
            rep_b.g_ci[0],
            rep_b.g_ci[1],
            rep_b.p_value,
            PALETTE["sin"],
            "o",
        ),
        (
            "Lab A",
            rep_a.hedges_g,
            rep_a.g_ci[0],
            rep_a.g_ci[1],
            rep_a.p_value,
            PALETTE["highlight"],
            "o",
        ),
    ]

    with morning_after_style():
        fig, ax = plt.subplots(figsize=(8.6, 4.2))
        ax.axvline(0.0, color=PALETTE["noir"], ls="--", lw=1.4)
        ax.axhline(0.5, color=PALETTE["context"], ls=":", lw=1.2)
        for y, (_label, est, lo, hi, p_val, col, mk) in enumerate(rows):
            ax.plot([lo, hi], [y, y], color=col, lw=2.8)
            ax.scatter([est], [y], color=col, marker=mk, s=115, zorder=8)
            ax.text(
                0.88,
                y,
                f"{est:.3f} {format_ci(lo, hi)} ({format_p(p_val)})",
                va="center",
                fontsize=9.8,
            )
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([r[0] for r in rows], fontweight="bold")
        ax.set_xlim(-0.65, 1.72)
        ax.set_ylim(-0.6, 3.6)
        ax.set_xlabel("Standardized effect (Hedges' g / difference in g) & 95% CI")
        ax.set_title("Pooling the 'failed' replication cuts uncertainty and tightens the effect")
        stamp(ax, "REDEEMED", kind="redemption", xy=(0.17, 0.20))
        fig.tight_layout()
    return fig


def plot_power_curve(true_d: float = 0.4, n_obs: int = 50) -> Figure:
    """Case 04 Act IV: design power vs sample size per group."""
    ns = np.arange(10, 161, 5)
    powers = [float(power_report(true_d, int(n))["power"]) for n in ns]
    obs_pwr = power_report(true_d, n_obs)
    n_80 = int(obs_pwr["n_for_80_power"])

    with morning_after_style():
        fig, ax = plt.subplots(figsize=(8.0, 4.4))
        ax.plot(ns, powers, color=PALETTE["null"], lw=2.5)
        ax.axhline(0.80, color=PALETTE["redemption"], ls="--", lw=1.6, label="80% target power")
        ax.scatter([n_obs], [obs_pwr["power"]], color=PALETTE["sin"], s=120, zorder=8)
        ax.scatter([n_80], [0.80], color=PALETTE["redemption"], marker="D", s=100, zorder=8)
        ax.annotate(
            f"Twin labs (n={n_obs}/arm):\n{obs_pwr['power']:.1%} power = coin flip!",
            xy=(n_obs, obs_pwr["power"]),
            xytext=(n_obs + 14, obs_pwr["power"] - 0.17),
            arrowprops={"arrowstyle": "->", "color": PALETTE["sin"], "lw": 1.8},
            fontweight="bold",
            color=PALETTE["sin"],
        )
        ax.annotate(
            f"80% power needs n = {n_80}/arm",
            xy=(n_80, 0.80),
            xytext=(n_80 - 38, 0.88),
            arrowprops={"arrowstyle": "->", "color": PALETTE["redemption"], "lw": 1.8},
            fontweight="bold",
            color=PALETTE["redemption"],
        )
        ax.set_ylim(0, 1.02)
        ax.set_xlabel("Participants per group")
        ax.set_ylabel("Design power (true d = 0.4)")
        ax.set_title("Underpowered twin labs fail to reject half the time by design")
        fig.tight_layout()
    return fig


def plot_type_m_exaggeration(true_d: float = 0.4, n_per_group: int = 50, seed: int = 162) -> Figure:
    """Case 04 Act IV: 1,000 replications showing significant hits exaggerate true effect."""
    sim = dance_of_p_values(d=true_d, n_per_group=n_per_group, n_reps=1000, seed=seed)
    reps: pd.DataFrame = sim["replications"]
    sig_g = reps.loc[reps["significant"], "hedges_g"].to_numpy()
    nsig_g = reps.loc[~reps["significant"], "hedges_g"].to_numpy()
    bins = np.linspace(-0.35, 1.25, 32)

    with morning_after_style():
        fig, ax = plt.subplots(figsize=(8.0, 4.4))
        ax.hist(
            nsig_g,
            bins=bins,
            color=PALETTE["null"],
            alpha=0.65,
            edgecolor=PALETTE["noir"],
            label=f"p >= 0.05 ({len(nsig_g)}/1000)",
        )
        ax.hist(
            sig_g,
            bins=bins,
            color=PALETTE["sin"],
            alpha=0.78,
            edgecolor=PALETTE["noir"],
            label=f"p < 0.05 ({len(sig_g)}/1000)",
        )
        ax.axvline(
            true_d,
            color=PALETTE["redemption"],
            ls="--",
            lw=2.2,
            label=f"True d = {true_d:.2f}",
        )
        ax.axvline(
            float(np.mean(np.abs(sig_g))),
            color=PALETTE["sin"],
            ls=":",
            lw=2.2,
            label=(
                f"Mean significant |g| = {np.mean(np.abs(sig_g)):.2f} "
                f"({sim['type_m_ratio']:.2f}x)"
            ),
        )
        ax.set_xlabel("Observed Hedges' g across 1,000 twin-lab replications")
        ax.set_ylabel("Replication count")
        ax.set_title(
            f"Winner's filter: significant hits at {sim['sig_rate']:.1%} power exaggerate d by "
            f"{sim['type_m_ratio']:.2f}x (Type M)"
        )
        ax.legend(loc="upper right", frameon=True, fontsize=9.5)
        fig.tight_layout()
    return fig
