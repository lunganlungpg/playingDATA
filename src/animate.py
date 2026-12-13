"""Deterministic FuncAnimation builders and GIF/notebook exporters."""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.animation import FuncAnimation, PillowWriter

from src.redemption import dance_of_p_values, holdout_check, multiple_testing_table, robust_fits
from src.sins import BuffetResult, DeletionPath, HarkResult
from src.style import PALETTE, apply_house_style, format_p, stamp
from src.torture_chamber import ALPHA, SPLIT_SEED


def save_gif(anim: FuncAnimation, path: str | Path, fps: int = 10) -> Path:
    """Export a ``FuncAnimation`` deterministically using ``PillowWriter``.

    Parameters
    ----------
    anim : FuncAnimation
        Animation object to export.
    path : str | Path
        Destination GIF path.
    fps : int, default=10
        Frames per second (capped at 10 per visual budget).

    Returns
    -------
    Path
        Path to the written GIF file.
    """
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    writer = PillowWriter(fps=min(int(fps), 10))
    anim.save(str(out_path), writer=writer, dpi=100)
    plt.close(anim._fig)
    if out_path.stat().st_size > 2_500_000:
        raise ValueError(
            f"GIF {out_path.name} exceeds 2.5 MB budget ({out_path.stat().st_size} bytes)."
        )
    return out_path


def show_in_notebook(anim: FuncAnimation) -> object:
    """Render an animation cleanly in Jupyter/Colab without leaving a stray frame.

    Parameters
    ----------
    anim : FuncAnimation
        Animation to convert to interactive JS-HTML.

    Returns
    -------
    object
        ``IPython.display.HTML`` wrapper around ``anim.to_jshtml()``.
    """
    from IPython.display import HTML

    mpl.rcParams["animation.embed_limit"] = 50.0
    # Inline previews render at 56 dpi so each cell output stays under the 1 MB budget
    # (Matplotlib 3.11 PNG frames run ~15% larger than 3.8's); save_gif() still
    # exports full 800x450 assets.
    anim._fig.set_dpi(56)
    html_str = anim.to_jshtml()
    plt.close(anim._fig)
    return HTML(html_str)


def animate_p_value_rain(
    n_studies: int = 200,
    seed: int = 0,
    n_frames: int = 28,
) -> FuncAnimation:
    """Build Case 00 animation: null p-values raining uniformly into 20 bins.

    Parameters
    ----------
    n_studies : int, default=200
        Total null studies accumulated across the animation.
    seed : int, default=0
        Explicit seed for generating null p-values.
    n_frames : int, default=40
        Total animation frames.

    Returns
    -------
    FuncAnimation
        Deterministic animation sized 800x450 px.
    """
    apply_house_style()
    rng = np.random.default_rng(seed)
    pvals = rng.uniform(0.0, 1.0, size=n_studies)
    bins = np.linspace(0.0, 1.0, 21)
    centers = 0.5 * (bins[:-1] + bins[1:])

    fig, ax = plt.subplots(figsize=(8.0, 4.5), dpi=100)
    colors = [PALETTE["sin"]] + [PALETTE["null"]] * 19
    bars = ax.bar(centers, np.zeros(20), width=0.044, color=colors, edgecolor=PALETTE["noir"])
    ax.axvline(ALPHA, color=PALETTE["sin"], linestyle="--", linewidth=1.8)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, max(16, int(n_studies / 20 * 2.2)))
    ax.set_xlabel("p-value from pure-null studies")
    ax.set_ylabel("Studies per 0.05 bin")
    title = ax.set_title("Null p-values fall uniformly; 1 in 20 lands below 0.05")
    counter = ax.text(
        0.97,
        0.88,
        "",
        transform=ax.transAxes,
        ha="right",
        fontsize=10.5,
        bbox={"boxstyle": "round,pad=0.3", "facecolor": "#F8FAFC", "edgecolor": "#CBD5E1"},
    )
    fig.tight_layout()

    def _update(frame: int) -> tuple[object, ...]:
        k = max(1, int(round((frame + 1) / n_frames * n_studies)))
        counts, _ = np.histogram(pvals[:k], bins=bins)
        for bar, h in zip(bars, counts, strict=True):
            bar.set_height(float(h))
        sig_count = int(counts[0])
        counter.set_text(
            f"Studies: {k}/{n_studies}\np < 0.05: {sig_count} ({sig_count / k:.1%})"
        )
        title.set_text("Null p-values fall uniformly; 1 in 20 lands below 0.05")
        return (*bars, counter, title)

    return FuncAnimation(fig, _update, frames=n_frames, interval=220, blit=False)


def animate_slot_machine(res: BuffetResult) -> FuncAnimation:
    """Build Case 01 animation: 20 outcomes blink past, then BH revokes the jackpot.

    Parameters
    ----------
    res : BuffetResult
        Result from running ``buffet(df)`` on Module 01's data.

    Returns
    -------
    FuncAnimation
        Deterministic animation sized 800x450 px.
    """
    apply_house_style()
    pvals = res.p_values.to_numpy()
    names = list(res.p_values.index)
    m = len(pvals)
    mt = multiple_testing_table(res.p_values)
    q_best = float(mt["bh_q"].min())

    fig, ax = plt.subplots(figsize=(8.0, 4.5), dpi=100)
    x = np.arange(m)
    ax.axhline(ALPHA, color=PALETTE["sin"], linestyle="--", linewidth=1.6, label="alpha = 0.05")
    ax.set_xlim(-0.8, m - 0.2)
    ax.set_ylim(0.0, 1.05)
    ax.set_xticks(x)
    ax.set_xticklabels([f"#{i + 1}" for i in x], fontsize=8.5)
    ax.set_ylabel("p-value")
    ax.set_xlabel("Tested outcomes in Miracle Gummies trial")
    title = ax.set_title("Pulling the 20-outcome slot machine...")
    fig.tight_layout()

    total_frames = m + 12

    def _update(frame: int) -> list[object]:
        for artist in list(ax.lines[1:]) + list(ax.collections) + list(ax.texts) + list(ax.patches):
            artist.remove()
        shown = min(m, frame + 1)
        for i in range(shown):
            val = float(pvals[i])
            is_sig = val < ALPHA
            col = PALETTE["sin"] if is_sig else PALETTE["null"]
            marker = "*" if is_sig else "o"
            ms = 11 if is_sig else 7
            ax.plot([i, i], [0, val], color=col, linewidth=2.0)
            ax.plot(i, val, marker=marker, markersize=ms, color=col)

        if m <= frame < m + 6:
            best_i = int(np.argmin(pvals))
            pulse = 12 + 3 * ((frame - m) % 2)
            ax.plot(best_i, float(pvals[best_i]), marker="*", ms=pulse, color=PALETTE["highlight"])
            title.set_text(f"Jackpot! {names[best_i]} hit {format_p(res.best_p)}!")
            stamp(ax, "SIGNIFICANT!!", kind="sin", xy=(0.74, 0.80))
        elif frame >= m + 6:
            prog = min(1.0, (frame - (m + 6) + 1) / 6.0)
            k_line = max(2, int(round(prog * m)))
            ax.plot(
                x[:k_line],
                np.sort(pvals)[:k_line],
                linestyle=":",
                color=PALETTE["redemption"],
                linewidth=2.2,
            )
            title.set_text(
                f"Benjamini-Hochberg steps in: {format_p(res.best_p)} -> q = {q_best:.2f}"
            )
            stamp(ax, "REVOKED", kind="busted", xy=(0.74, 0.80))
        else:
            title.set_text(f"Testing outcome {shown}/{m}...")
        return []

    return FuncAnimation(fig, _update, frames=total_frames, interval=200, blit=False)


def animate_fishing_expedition(df: pd.DataFrame, res: HarkResult) -> FuncAnimation:
    """Build Case 02 animation: spotlight scans correlation matrix, then shrinks in holdout.

    Parameters
    ----------
    df : pd.DataFrame
        Lifestyle survey DataFrame.
    res : HarkResult
        Result from ``hark(df)``.

    Returns
    -------
    FuncAnimation
        Deterministic animation sized 800x450 px.
    """
    apply_house_style()
    hold = holdout_check(df, split_seed=SPLIT_SEED, frac=0.5)
    corr = res.corr_matrix.to_numpy()
    cols = list(res.corr_matrix.columns)
    k = len(cols)
    i_win = cols.index(res.var_a)
    j_win = cols.index(res.var_b)
    if i_win > j_win:
        i_win, j_win = j_win, i_win

    rng = np.random.default_rng(17)
    all_upper = [(r, c) for r in range(k) for c in range(r + 1, k)]
    pick_idx = rng.choice(len(all_upper), size=14, replace=False)
    scan_pairs = [all_upper[int(idx)] for idx in pick_idx]

    fig, (ax_hm, ax_bar) = plt.subplots(
        1, 2, figsize=(8.0, 4.5), dpi=100, gridspec_kw={"width_ratios": [1.3, 1.0]}
    )
    upper = np.triu(corr, k=1)
    upper[np.tril_indices(k)] = np.nan
    ax_hm.imshow(upper, cmap="coolwarm", vmin=-0.35, vmax=0.35, aspect="auto")
    ax_hm.set_title("Fishing 435 correlations")
    ax_hm.set_xlabel("Survey variable index")
    ax_hm.set_ylabel("Survey variable index")

    ax_bar.set_ylim(-0.45, 0.45)
    ax_bar.axhline(0, color=PALETTE["context"], linewidth=1.2)
    ax_bar.set_ylabel("Correlation r")
    ax_bar.set_title("Holdout reality check")
    fig.tight_layout()

    total_frames = len(scan_pairs) + 14

    def _update(frame: int) -> list[object]:
        for artist in list(ax_hm.collections[1:]) + list(ax_hm.texts):
            artist.remove()
        ax_bar.clear()
        ax_bar.set_ylim(-0.45, 0.45)
        ax_bar.axhline(0, color=PALETTE["context"], linewidth=1.2)
        ax_bar.set_ylabel("Correlation r")

        if frame < len(scan_pairs):
            ri, cj = scan_pairs[frame]
            ax_hm.scatter(
                [cj],
                [ri],
                s=140,
                facecolors="none",
                edgecolors=PALETTE["spotlight"],
                lw=2.5,
            )
            ax_bar.bar(
                ["Scanned\npair"],
                [float(corr[ri, cj])],
                color=PALETTE["null"],
                width=0.42,
            )
            ax_bar.set_title(f"Scanning pair {frame + 1}/{len(scan_pairs)}: r={corr[ri, cj]:.2f}")
        elif frame < len(scan_pairs) + 7:
            prog = (frame - len(scan_pairs) + 1) / 7.0
            ax_hm.scatter(
                [j_win],
                [i_win],
                s=180,
                facecolors="none",
                edgecolors=PALETTE["sin"],
                lw=3.0,
            )
            ax_bar.bar(
                ["Explore\n(half A)"],
                [hold.explore_r * prog],
                color=PALETTE["sin"],
                width=0.45,
            )
            ax_bar.set_title(f"Winner in A: r = {hold.explore_r:.2f}")
            stamp(ax_bar, "HARKED!", kind="sin", xy=(0.68, 0.80))
        else:
            prog = (frame - len(scan_pairs) - 6) / 7.0
            ax_hm.scatter(
                [j_win],
                [i_win],
                s=180,
                facecolors="none",
                edgecolors=PALETTE["sin"],
                lw=3.0,
            )
            ax_bar.bar(
                ["Explore\n(half A)", "Confirm\n(half B)"],
                [hold.explore_r, hold.confirm_r * prog],
                color=[PALETTE["sin"], PALETTE["redemption"]],
                width=0.45,
            )
            ax_bar.set_title(f"Holdout B: {format_p(hold.confirm_p)}")
            stamp(ax_bar, "PURE NOISE", kind="busted", xy=(0.68, 0.80))
        return []

    return FuncAnimation(fig, _update, frames=total_frames, interval=240, blit=False)


def animate_disappearing_act(df: pd.DataFrame, path: DeletionPath) -> FuncAnimation:
    """Build Case 03 animation: points vanish with excuses, then return under Huber RLM.

    Parameters
    ----------
    df : pd.DataFrame
        Jazz-and-exams DataFrame.
    path : DeletionPath
        Greedy deletion path from ``delete_until_significant``.

    Returns
    -------
    FuncAnimation
        Deterministic animation sized 800x450 px.
    """
    apply_house_style()
    x = df["jazz_hours_per_week"].to_numpy()
    y = df["exam_score"].to_numpy()
    ids = df["participant_id"].to_numpy()
    fits = robust_fits(x, y)
    huber_p = float(fits.loc[fits["estimator"] == "Huber RLM", "p_value"].iloc[0])

    import statsmodels.api as sm

    rlm = sm.RLM(y, sm.add_constant(x), M=sm.robust.norms.HuberT()).fit()
    huber_intercept = float(rlm.params[0])
    huber_slope = float(rlm.params[1])

    x_grid = np.linspace(x.min() - 0.3, x.max() + 0.3, 60)
    steps = path.steps
    n_steps = len(steps)
    frames_per_step = 5
    total_frames = n_steps * frames_per_step + 8

    fig, ax = plt.subplots(figsize=(8.0, 4.5), dpi=100)
    fig.tight_layout()

    def _update(frame: int) -> list[object]:
        ax.clear()
        ax.set_xlim(x.min() - 0.5, x.max() + 0.5)
        ax.set_ylim(y.min() - 5.0, y.max() + 5.0)
        ax.set_xlabel("Jazz listening (hours / week)")
        ax.set_ylabel("Exam score")

        if frame < n_steps * frames_per_step:
            step_idx = min(n_steps - 1, frame // frames_per_step)
            sub_frac = (frame % frames_per_step + 1) / frames_per_step
            dropped_ids = set(steps.loc[1:step_idx, "removed_id"].dropna().tolist())
            keep_now = np.array([pid not in dropped_ids for pid in ids], dtype=bool)
            ax.scatter(
                x[keep_now],
                y[keep_now],
                color=PALETTE["null"],
                s=45,
                alpha=0.85,
                label="Kept points",
            )
            if (~keep_now).any():
                ax.scatter(
                    x[~keep_now],
                    y[~keep_now],
                    facecolors="none",
                    edgecolors=PALETTE["sin"],
                    linestyles="dashed",
                    s=70 + 35 * sub_frac,
                    linewidth=1.8,
                    label="Deleted",
                )
            slope_now = float(steps.loc[step_idx, "slope"])
            prev_slope = float(steps.loc[max(0, step_idx - 1), "slope"])
            blend_slope = prev_slope + (slope_now - prev_slope) * sub_frac
            p_now = float(steps.loc[step_idx, "p_value"])
            intercept_now = float(y[keep_now].mean() - blend_slope * x[keep_now].mean())
            col_line = PALETTE["sin"] if p_now < ALPHA else PALETTE["null"]
            ax.plot(x_grid, intercept_now + blend_slope * x_grid, color=col_line, lw=2.4)
            excuse = str(steps.loc[step_idx, "excuse"])
            ax.set_title(f"Step {step_idx}: {format_p(p_now)} | Excuse: {excuse}")
            if p_now < ALPHA:
                stamp(ax, "CONFESSED!", kind="sin", xy=(0.76, 0.82))
        else:
            frac_end = (frame - n_steps * frames_per_step + 1) / 8.0
            ax.scatter(x, y, color=PALETTE["null"], s=45, alpha=0.35 + 0.55 * frac_end)
            ax.plot(
                x_grid,
                huber_intercept + huber_slope * x_grid,
                color=PALETTE["redemption"],
                lw=2.6,
            )
            ax.set_title(f"All points restored: Huber RLM ({format_p(huber_p)})")
            stamp(ax, "INADMISSIBLE", kind="busted", xy=(0.76, 0.82))
        return []

    return FuncAnimation(fig, _update, frames=total_frames, interval=240, blit=False)


def animate_dance_of_the_p_values(
    d: float = 0.4,
    n_per_group: int = 50,
    n_show: int = 30,
    seed: int = 0,
) -> FuncAnimation:
    """Build Case 04 animation: CIs dance around d=0.4 while p jumps across 0.05.

    Parameters
    ----------
    d : float, default=0.4
        True standardized effect size.
    n_per_group : int, default=50
        Sample size per group.
    n_show : int, default=45
        Number of consecutive replications animated.
    seed : int, default=0
        Explicit seed passed to ``dance_of_p_values``.

    Returns
    -------
    FuncAnimation
        Deterministic animation sized 800x450 px.
    """
    apply_house_style()
    dance = dance_of_p_values(d=d, n_per_group=n_per_group, n_reps=max(n_show, 200), seed=seed)
    reps: pd.DataFrame = dance["replications"].iloc[:n_show].reset_index(drop=True)

    fig, (ax_ci, ax_p) = plt.subplots(
        1, 2, figsize=(8.0, 4.5), dpi=100, gridspec_kw={"width_ratios": [1.5, 1.0]}
    )
    fig.tight_layout()

    def _update(frame: int) -> list[object]:
        k = frame + 1
        sub = reps.iloc[:k]
        ax_ci.clear()
        ax_ci.axvline(0.0, color=PALETTE["noir"], lw=1.2)
        ax_ci.axvline(d, color=PALETTE["redemption"], ls="--", lw=1.6, label=f"True d = {d}")
        window_start = max(0, k - 20)
        vis = sub.iloc[window_start:]
        for idx, (_, row) in enumerate(vis.iterrows()):
            col = PALETTE["sin"] if row["significant"] else PALETTE["null"]
            marker = "D" if row["significant"] else "o"
            ax_ci.plot([row["ci_low"], row["ci_high"]], [idx, idx], color=col, lw=1.8)
            ax_ci.plot(row["hedges_g"], idx, marker=marker, color=col, ms=5)
        ax_ci.set_xlim(-0.5, 1.35)
        ax_ci.set_ylim(-1, 20)
        ax_ci.set_yticks([])
        ax_ci.set_xlabel("Hedges' g (95% CI)")
        ax_ci.set_title(f"Replication #{k}: ~51% power = coin flip")

        ax_p.clear()
        ax_p.axvline(ALPHA, color=PALETTE["sin"], ls="--", lw=1.8)
        p_cur = float(sub.iloc[-1]["p_value"])
        sig_n = int(sub["significant"].sum())
        ax_p.scatter(
            sub["p_value"],
            np.arange(1, k + 1),
            c=[PALETTE["sin"] if s else PALETTE["null"] for s in sub["significant"]],
            s=30,
        )
        ax_p.scatter(
            [p_cur],
            [k],
            color=PALETTE["highlight"],
            edgecolor=PALETTE["noir"],
            s=110,
            zorder=10,
        )
        ax_p.set_xlim(-0.02, 0.55)
        ax_p.set_ylim(0, n_show + 2)
        ax_p.set_xlabel("p-value (cliff at 0.05)")
        ax_p.set_ylabel("Replication #")
        ax_p.set_title(f"p < 0.05: {sig_n}/{k} ({sig_n / k:.0%})")
        return []

    return FuncAnimation(fig, _update, frames=n_show, interval=220, blit=False)
