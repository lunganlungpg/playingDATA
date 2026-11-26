"""Statistically sound corrections, calibrations, and uncertainty reporting."""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm
from numpy.typing import ArrayLike
from scipy import optimize, stats
from statsmodels.stats.multitest import multipletests
from statsmodels.stats.outliers_influence import OLSInfluence
from statsmodels.stats.power import TTestIndPower

from src.torture_chamber import ALPHA, SPLIT_SEED


@dataclass(frozen=True)
class PermutationResult:
    """Result from a permutation-based null comparison.

    Attributes
    ----------
    observed_stat : float
        Observed test statistic on the unpermuted data.
    p_value : float
        Two-sided/upper-tail permutation p-value ``(1 + count(null >= obs)) / (1 + n_perm)``.
    null_distribution : np.ndarray
        Simulated permutation statistics of length ``n_perm``.
    n_perm : int
        Number of permutations executed.
    label : str
        Explicit descriptor (distinguishing valid max-T from cautionary wrong permutation).
    """

    observed_stat: float
    p_value: float
    null_distribution: np.ndarray
    n_perm: int
    label: str


@dataclass(frozen=True)
class HoldoutResult:
    """Result of splitting data before looking to prevent HARKing.

    Attributes
    ----------
    best_pair : tuple[str, str]
        Pair selected solely from exploration half A.
    explore_r : float
        Correlation of ``best_pair`` in half A.
    explore_p : float
        Uncorrected p-value of ``best_pair`` in half A.
    confirm_r : float
        Correlation of ``best_pair`` in held-out confirmation half B.
    confirm_p : float
        Confirmation p-value of ``best_pair`` in half B.
    pair_comparison : pd.DataFrame
        All pairs with ``var_a``, ``var_b``, ``r_explore``, ``p_explore``, ``r_confirm``,
        and ``p_confirm``.
    """

    best_pair: tuple[str, str]
    explore_r: float
    explore_p: float
    confirm_r: float
    confirm_p: float
    pair_comparison: pd.DataFrame


@dataclass(frozen=True)
class EffectSizeReport:
    """Effect-size and exact confidence-interval report for two independent groups.

    Attributes
    ----------
    mean_diff : float
        Sample mean difference (``mean(a) - mean(b)``).
    diff_ci : tuple[float, float]
        Exact Student t-based confidence interval for ``mean_diff``.
    hedges_g : float
        Bias-corrected standardized mean difference (Hedges' g).
    g_ci : tuple[float, float]
        Exact noncentral-t confidence interval for Hedges' g.
    se_g : float
        Large-sample standard error of Hedges' g for meta-analysis / study comparisons.
    t_stat : float
        Equal-variance Student t-statistic.
    df : int
        Degrees of freedom (``n1 + n2 - 2``).
    p_value : float
        Two-sided Student t-test p-value.
    """

    mean_diff: float
    diff_ci: tuple[float, float]
    hedges_g: float
    g_ci: tuple[float, float]
    se_g: float
    t_stat: float
    df: int
    p_value: float


def multiple_testing_table(
    pvals: Sequence[float] | pd.Series,
    alpha: float = ALPHA,
) -> pd.DataFrame:
    """Apply Benjamini-Hochberg FDR, Bonferroni, and Holm corrections.

    Parameters
    ----------
    pvals : Sequence[float] | pd.Series
        Raw p-values for a family of tests.
    alpha : float, default=0.05
        Target family-wise error rate or false discovery rate.

    Returns
    -------
    pd.DataFrame
        Table with raw p-values, adjusted p/q values, and rejection decisions.
    """
    if isinstance(pvals, pd.Series):
        labels = [str(idx) for idx in pvals.index]
        raw = pvals.to_numpy(dtype=float)
    else:
        raw = np.asarray(pvals, dtype=float)
        labels = [f"test_{i + 1}" for i in range(len(raw))]

    rej_bh, q_bh, _, _ = multipletests(raw, alpha=alpha, method="fdr_bh")
    rej_bonf, p_bonf, _, _ = multipletests(raw, alpha=alpha, method="bonferroni")
    rej_holm, p_holm, _, _ = multipletests(raw, alpha=alpha, method="holm")

    return pd.DataFrame(
        {
            "test": labels,
            "raw_p": raw,
            "bh_q": q_bh,
            "reject_bh": rej_bh.astype(bool),
            "bonferroni_p": p_bonf,
            "reject_bonferroni": rej_bonf.astype(bool),
            "holm_p": p_holm,
            "reject_holm": rej_holm.astype(bool),
        }
    )


def family_error_curve(
    k_max: int = 100,
    n_labs: int = 2000,
    alpha: float = ALPHA,
    seed: int = 0,
) -> pd.DataFrame:
    """Simulate family-wise error rate P(>=1 false positive) across 1..k_max null tests.

    Under the global null, valid continuous test p-values are Uniform(0, 1), so simulated
    families draw directly from Uniform(0, 1) without repeating full t-tests.

    Parameters
    ----------
    k_max : int, default=100
        Maximum number of tests per lab.
    n_labs : int, default=2000
        Number of independent simulated labs.
    alpha : float, default=0.05
        Per-test significance level.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    pd.DataFrame
        Columns ``k``, ``simulated_fwer``, ``theory_fwer``, and ``simulated_bh_fwer``.
    """
    rng = np.random.default_rng(seed)
    u = rng.uniform(0.0, 1.0, size=(n_labs, k_max))
    running_min = np.minimum.accumulate(u, axis=1)
    sim_fwer = (running_min < alpha).mean(axis=0)
    k_grid = np.arange(1, k_max + 1)
    theory_fwer = 1.0 - (1.0 - alpha) ** k_grid

    # Under the global null, BH rejects at least one hypothesis iff min_i (p_(i) * m / i) < alpha.
    bh_any = np.empty(k_max, dtype=float)
    for idx, m in enumerate(k_grid):
        sub_sorted = np.sort(u[:, :m], axis=1)
        thresholds = alpha * np.arange(1, m + 1) / m
        bh_any[idx] = float((sub_sorted <= thresholds).any(axis=1).mean())

    return pd.DataFrame(
        {
            "k": k_grid,
            "simulated_fwer": sim_fwer,
            "theory_fwer": theory_fwer,
            "simulated_bh_fwer": bh_any,
        }
    )


def max_stat_permutation_test(
    X: np.ndarray | pd.DataFrame,
    n_perm: int = 2000,
    seed: int = 0,
) -> PermutationResult:
    """Westfall-Young max-|r| permutation test over all variable pairs.

    In each permutation, every column is shuffled independently and the maximum ``|r|``
    across all ``k*(k-1)/2`` pairs is recorded, repeating the full search inside the null.

    Parameters
    ----------
    X : np.ndarray | pd.DataFrame
        Data matrix with ``n`` rows and ``k`` numeric variables.
    n_perm : int, default=2000
        Number of column-wise permutations.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    PermutationResult
        Observed max ``|r|``, corrected permutation p-value, and max-``|r|`` null distribution.
    """
    arr = (
        X.select_dtypes(include=[np.number]).to_numpy(dtype=float)
        if isinstance(X, pd.DataFrame)
        else np.asarray(X, dtype=float)
    )
    n, k = arr.shape
    z = (arr - arr.mean(axis=0, keepdims=True)) / arr.std(axis=0, ddof=0, keepdims=True)
    iu = np.triu_indices(k, k=1)

    obs_corr = (z.T @ z) / n
    obs_max = float(np.max(np.abs(obs_corr[iu])))

    rng = np.random.default_rng(seed)
    null_max = np.empty(n_perm, dtype=float)
    for b in range(n_perm):
        z_perm = rng.permuted(z, axis=0)
        c_perm = (z_perm.T @ z_perm) / n
        null_max[b] = float(np.max(np.abs(c_perm[iu])))

    p_val = float((1 + np.sum(null_max >= obs_max - 1e-15)) / (1 + n_perm))
    return PermutationResult(
        observed_stat=obs_max,
        p_value=p_val,
        null_distribution=null_max,
        n_perm=n_perm,
        label="Westfall-Young max-|r| permutation (repeats entire search)",
    )


def wrong_permutation_test(
    x: ArrayLike,
    y: ArrayLike,
    n_perm: int = 2000,
    seed: int = 0,
) -> PermutationResult:
    """CAUTIONARY EXAMPLE ONLY: permute a single post-hoc pair without redoing the search.

    Parameters
    ----------
    x : ArrayLike
        First pre-selected variable.
    y : ArrayLike
        Second pre-selected variable.
    n_perm : int, default=2000
        Number of permutations.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    PermutationResult
        Naive permutation result that remains fooled by selection bias.
    """
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    n = len(x_arr)
    xz = (x_arr - x_arr.mean()) / x_arr.std(ddof=0)
    yz = (y_arr - y_arr.mean()) / y_arr.std(ddof=0)
    obs = float(abs((xz @ yz) / n))

    rng = np.random.default_rng(seed)
    y_mat = np.broadcast_to(yz, (n_perm, n)).copy()
    y_perm = rng.permuted(y_mat, axis=1)
    null_vals = np.abs((y_perm @ xz) / n)
    p_val = float((1 + np.sum(null_vals >= obs - 1e-15)) / (1 + n_perm))
    return PermutationResult(
        observed_stat=obs,
        p_value=p_val,
        null_distribution=null_vals,
        n_perm=n_perm,
        label="CAUTIONARY ONLY: Wrong permutation (ignores search)",
    )


def _pairwise_corr_table(df: pd.DataFrame) -> pd.DataFrame:
    """Vectorized upper-triangle pairwise correlations and two-sided p-values."""
    numeric = df.select_dtypes(include=[np.number])
    cols = list(numeric.columns)
    x = numeric.to_numpy(dtype=float)
    n, k = x.shape
    corr = np.corrcoef(x, rowvar=False)
    iu = np.triu_indices(k, k=1)
    r = corr[iu]
    r_clip = np.clip(r, -0.999999999999, 0.999999999999)
    t_vals = r_clip * np.sqrt((n - 2) / (1.0 - r_clip**2))
    p = 2.0 * stats.t.sf(np.abs(t_vals), df=n - 2)
    return pd.DataFrame(
        {
            "var_a": [cols[i] for i in iu[0]],
            "var_b": [cols[j] for j in iu[1]],
            "r": r,
            "p": p,
        }
    )


def holdout_check(
    df: pd.DataFrame,
    split_seed: int = SPLIT_SEED,
    frac: float = 0.5,
) -> HoldoutResult:
    """Split before peeking: mine on half A, confirm the winner on held-out half B.

    Parameters
    ----------
    df : pd.DataFrame
        Survey DataFrame with numeric columns.
    split_seed : int, default=2026
        Fixed design seed for splitting participants.
    frac : float, default=0.5
        Fraction of rows assigned to exploration half A.

    Returns
    -------
    HoldoutResult
        Exploration winner, its confirmation performance, and all pairs across halves.
    """
    rng = np.random.default_rng(split_seed)
    perm_idx = rng.permutation(len(df))
    cut = int(round(len(df) * frac))
    df_a = df.iloc[perm_idx[:cut]].reset_index(drop=True)
    df_b = df.iloc[perm_idx[cut:]].reset_index(drop=True)

    tab_a = _pairwise_corr_table(df_a).rename(columns={"r": "r_explore", "p": "p_explore"})
    tab_b = _pairwise_corr_table(df_b).rename(columns={"r": "r_confirm", "p": "p_confirm"})
    merged = tab_a.copy()
    merged["r_confirm"] = tab_b["r_confirm"]
    merged["p_confirm"] = tab_b["p_confirm"]

    best_idx = int(np.argmax(np.abs(merged["r_explore"].to_numpy())))
    row = merged.iloc[best_idx]
    return HoldoutResult(
        best_pair=(str(row["var_a"]), str(row["var_b"])),
        explore_r=float(row["r_explore"]),
        explore_p=float(row["p_explore"]),
        confirm_r=float(row["r_confirm"]),
        confirm_p=float(row["p_confirm"]),
        pair_comparison=merged,
    )


def loo_t_stats(
    x: ArrayLike,
    y: ArrayLike,
    keep_mask: ArrayLike | None = None,
) -> np.ndarray:
    """Compute exact closed-form leave-one-out OLS slope t-statistics.

    Parameters
    ----------
    x : ArrayLike
        Predictor vector of length ``n``.
    y : ArrayLike
        Response vector of length ``n``.
    keep_mask : ArrayLike | None, optional
        Boolean mask of currently retained points. Defaults to all ``True``.

    Returns
    -------
    np.ndarray
        Array of length ``n`` with the leave-one-out t-statistic for each kept point
        and ``np.nan`` for excluded points.
    """
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    n = len(x_arr)
    mask = np.ones(n, dtype=bool) if keep_mask is None else np.asarray(keep_mask, dtype=bool)

    m = int(mask.sum())
    if m <= 3:
        raise ValueError("Need at least 4 active points to compute leave-one-out t-statistics.")

    # Center by full-sample means for numerical stability without altering slopes or t-stats.
    xc = x_arr - x_arr[mask].mean()
    yc = y_arr - y_arr[mask].mean()
    x_act = xc[mask]
    y_act = yc[mask]

    sx = float(x_act.sum())
    sy = float(y_act.sum())
    sxx = float(np.dot(x_act, x_act))
    sxy = float(np.dot(x_act, y_act))
    syy = float(np.dot(y_act, y_act))

    m_rem = m - 1
    sx_rem = sx - x_act
    sy_rem = sy - y_act
    sxx_rem = sxx - x_act**2
    sxy_rem = sxy - x_act * y_act
    syy_rem = syy - y_act**2

    dxx = sxx_rem - (sx_rem**2) / m_rem
    dxy = sxy_rem - (sx_rem * sy_rem) / m_rem
    dyy = syy_rem - (sy_rem**2) / m_rem

    denom = np.maximum(dxx * dyy - dxy**2, 1e-30)
    t_act = dxy * np.sqrt((m_rem - 2) / denom)

    out = np.full(n, np.nan, dtype=float)
    out[mask] = t_act
    return out


def deletion_dose_response(
    n: int = 40,
    max_k: int = 12,
    n_seeds: int = 1000,
    direction: int = +1,
    alpha: float = ALPHA,
    seed: int = 0,
) -> pd.DataFrame:
    """Measure how often greedy asymmetric deletion finds p < alpha on null data.

    Parameters
    ----------
    n : int, default=40
        Sample size per dataset.
    max_k : int, default=12
        Maximum number of allowed deletions.
    n_seeds : int, default=1000
        Number of independent null bivariate datasets to simulate.
    direction : int, default=+1
        Hypothesized slope direction (``+1`` or ``-1``).
    alpha : float, default=0.05
        Target two-sided significance threshold.
    seed : int, default=0
        Explicit seed for generating all ``n_seeds`` datasets.

    Returns
    -------
    pd.DataFrame
        Columns ``max_deletions``, ``success_rate``, and ``n_seeds`` for ``k = 0..max_k``.
    """
    rng = np.random.default_rng(seed)
    xs = rng.normal(6.5, 2.0, size=(n_seeds, n))
    ys = 75.0 + rng.normal(0.0, 10.0, size=(n_seeds, n))
    hit_at_or_before = np.zeros((n_seeds, max_k + 1), dtype=bool)

    for i in range(n_seeds):
        x = xs[i]
        y = ys[i]
        keep = np.ones(n, dtype=bool)
        lin = stats.linregress(x, y)
        if lin.pvalue < alpha and direction * lin.slope > 0:
            hit_at_or_before[i, :] = True
            continue

        for k in range(1, max_k + 1):
            t_loo = loo_t_stats(x, y, keep_mask=keep)
            scored = np.where(keep, direction * t_loo, -np.inf)
            drop_idx = int(np.argmax(scored))
            best_t = float(t_loo[drop_idx])
            keep[drop_idx] = False
            df_rem = int(keep.sum()) - 2
            p_rem = float(2.0 * stats.t.sf(abs(best_t), df=df_rem))
            if p_rem < alpha and direction * best_t > 0:
                hit_at_or_before[i, k:] = True
                break

    return pd.DataFrame(
        {
            "max_deletions": np.arange(0, max_k + 1),
            "success_rate": hit_at_or_before.mean(axis=0),
            "n_seeds": n_seeds,
        }
    )


def _symmetric_rule_masks(x: np.ndarray, y: np.ndarray) -> list[tuple[str, np.ndarray, np.ndarray]]:
    """Build 11 symmetric, pre-specifiable outlier rules returning ``(name, x_use, y_use)``."""
    n = len(x)
    zx = (x - x.mean()) / x.std(ddof=1)
    zy = (y - y.mean()) / y.std(ddof=1)

    q1, q3 = np.percentile(y, [25.0, 75.0])
    iqr = q3 - q1
    med_y = float(np.median(y))
    mad_y = float(np.median(np.abs(y - med_y)))
    mad_z = np.zeros_like(y) if mad_y == 0 else 0.6745 * (y - med_y) / mad_y

    fit_full = sm.OLS(y, sm.add_constant(x)).fit()
    infl = OLSInfluence(fit_full)
    cooks_d = np.asarray(infl.cooks_distance[0], dtype=float)
    stud_ext = np.asarray(infl.resid_studentized_external, dtype=float)

    lo_x, hi_x = np.percentile(x, [5.0, 95.0])
    lo_y, hi_y = np.percentile(y, [5.0, 95.0])
    x_win = np.clip(x, lo_x, hi_x)
    y_win = np.clip(y, lo_y, hi_y)

    masks: list[tuple[str, np.ndarray]] = [
        ("No exclusions (all n)", np.ones(n, dtype=bool)),
        ("|z_y| <= 3.0", np.abs(zy) <= 3.0),
        ("|z_y| <= 2.5", np.abs(zy) <= 2.5),
        ("|z_y| <= 2.0", np.abs(zy) <= 2.0),
        ("|z_x| & |z_y| <= 2.5", (np.abs(zx) <= 2.5) & (np.abs(zy) <= 2.5)),
        ("IQR 1.5x on y", (y >= q1 - 1.5 * iqr) & (y <= q3 + 1.5 * iqr)),
        ("MAD-z_y <= 3.0", np.abs(mad_z) <= 3.0),
        ("Cook's D <= 4/n", cooks_d <= 4.0 / n),
        ("|studentized resid| <= 2.5", np.abs(stud_ext) <= 2.5),
        ("|studentized resid| <= 3.0", np.abs(stud_ext) <= 3.0),
    ]
    specs: list[tuple[str, np.ndarray, np.ndarray]] = [
        (label, x[m], y[m]) for label, m in masks
    ]
    specs.append(("5% winsorized (x & y)", x_win, y_win))
    return specs


def _fit_four_estimators(
    rule_label: str,
    x_sub: np.ndarray,
    y_sub: np.ndarray,
    alpha: float = ALPHA,
) -> list[dict[str, object]]:
    """Run OLS, OLS (HC3), Huber RLM, and Theil-Sen on one cleaned dataset."""
    n_used = len(x_sub)
    design = sm.add_constant(x_sub)
    rows: list[dict[str, object]] = []

    ols = sm.OLS(y_sub, design).fit()
    ols_ci = ols.conf_int(alpha=alpha)[1]
    rows.append(
        {
            "rule": rule_label,
            "estimator": "OLS",
            "estimate": float(ols.params[1]),
            "ci_low": float(ols_ci[0]),
            "ci_high": float(ols_ci[1]),
            "p_value": float(ols.pvalues[1]),
            "significant": bool(ols.pvalues[1] < alpha),
            "n_used": n_used,
        }
    )

    hc3 = sm.OLS(y_sub, design).fit(cov_type="HC3")
    hc3_ci = hc3.conf_int(alpha=alpha)[1]
    rows.append(
        {
            "rule": rule_label,
            "estimator": "OLS (HC3)",
            "estimate": float(hc3.params[1]),
            "ci_low": float(hc3_ci[0]),
            "ci_high": float(hc3_ci[1]),
            "p_value": float(hc3.pvalues[1]),
            "significant": bool(hc3.pvalues[1] < alpha),
            "n_used": n_used,
        }
    )

    rlm = sm.RLM(y_sub, design, M=sm.robust.norms.HuberT()).fit()
    rlm_ci = rlm.conf_int(alpha=alpha)[1]
    rows.append(
        {
            "rule": rule_label,
            "estimator": "Huber RLM",
            "estimate": float(rlm.params[1]),
            "ci_low": float(rlm_ci[0]),
            "ci_high": float(rlm_ci[1]),
            "p_value": float(rlm.pvalues[1]),
            "significant": bool(rlm.pvalues[1] < alpha),
            "n_used": n_used,
        }
    )

    ts = stats.theilslopes(y_sub, x_sub, alpha=1.0 - alpha)
    kt = stats.kendalltau(x_sub, y_sub)
    rows.append(
        {
            "rule": rule_label,
            "estimator": "Theil-Sen",
            "estimate": float(ts.slope),
            "ci_low": float(ts.low_slope),
            "ci_high": float(ts.high_slope),
            "p_value": float(kt.pvalue),
            "significant": bool(kt.pvalue < alpha),
            "n_used": n_used,
        }
    )
    return rows


def run_multiverse(x: ArrayLike, y: ArrayLike, alpha: float = ALPHA) -> pd.DataFrame:
    """Evaluate 11 symmetric outlier rules across 4 regression estimators (44 specs).

    Parameters
    ----------
    x : ArrayLike
        Predictor vector.
    y : ArrayLike
        Outcome vector.
    alpha : float, default=0.05
        Significance threshold.

    Returns
    -------
    pd.DataFrame
        Specification table sorted by ``estimate`` with CIs, p-values, and sample sizes.
    """
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    records: list[dict[str, object]] = []
    for rule_label, x_sub, y_sub in _symmetric_rule_masks(x_arr, y_arr):
        records.extend(_fit_four_estimators(rule_label, x_sub, y_sub, alpha=alpha))
    out = pd.DataFrame(records).sort_values("estimate", kind="mergesort").reset_index(drop=True)
    return out


def robust_fits(x: ArrayLike, y: ArrayLike, alpha: float = ALPHA) -> pd.DataFrame:
    """Compute OLS, OLS (HC3), Huber RLM, and Theil-Sen on the full sample.

    Parameters
    ----------
    x : ArrayLike
        Predictor vector.
    y : ArrayLike
        Outcome vector.
    alpha : float, default=0.05
        Significance level for confidence intervals.

    Returns
    -------
    pd.DataFrame
        Four-row summary table on all observations.
    """
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    return pd.DataFrame(_fit_four_estimators("No exclusions (all n)", x_arr, y_arr, alpha=alpha))


def _safe_nct_cdf(t_obs: float, df: int, ncp: float) -> float:
    """Evaluate noncentral-t CDF safely across extreme tails in SciPy/Boost."""
    val = float(stats.nct.cdf(t_obs, df, ncp))
    if not math.isnan(val):
        return val
    sf_val = float(stats.nct.sf(t_obs, df, ncp))
    if not math.isnan(sf_val):
        return 1.0 - sf_val
    return float(stats.nct.cdf(t_obs, df, ncp + 1e-5))


def _invert_nct_bound(t_obs: float, df: int, target_cdf: float) -> float:
    """Solve ``nct.cdf(t_obs, df, ncp) == target_cdf`` with safe adaptive bracketing."""

    def objective(ncp: float) -> float:
        return _safe_nct_cdf(t_obs, df, ncp) - target_cdf

    # Start near t_obs and step outward only until the root is bracketed,
    # staying inside the [t_obs - 10, t_obs + 10] baseline when sufficient.
    lo = t_obs - 2.0
    while objective(lo) <= 0.0:
        lo -= 2.0
    hi = t_obs + 2.0
    while objective(hi) >= 0.0:
        hi += 2.0
    return float(optimize.brentq(objective, lo, hi, xtol=1e-10))


def effect_size_report(
    a: ArrayLike,
    b: ArrayLike,
    alpha: float = ALPHA,
) -> EffectSizeReport:
    """Report mean difference and Hedges' g with exact t and noncentral-t CIs.

    Parameters
    ----------
    a : ArrayLike
        First group (e.g., treatment).
    b : ArrayLike
        Second group (e.g., control).
    alpha : float, default=0.05
        Two-sided Type I error level (for 1 - alpha confidence intervals).

    Returns
    -------
    EffectSizeReport
        Mean difference, Hedges' g, exact CIs matching the p-value, and Student t summary.
    """
    a_arr = np.asarray(a, dtype=float)
    b_arr = np.asarray(b, dtype=float)
    n1, n2 = len(a_arr), len(b_arr)
    df = n1 + n2 - 2

    res = stats.ttest_ind(a_arr, b_arr, equal_var=True)
    t_obs = float(res.statistic)
    p_val = float(res.pvalue)
    ci_diff_obj = res.confidence_interval(confidence_level=1.0 - alpha)
    diff_ci = (float(ci_diff_obj.low), float(ci_diff_obj.high))
    mean_diff = float(np.mean(a_arr) - np.mean(b_arr))

    inv_n = math.sqrt(1.0 / n1 + 1.0 / n2)
    j_corr = 1.0 - 3.0 / (4.0 * df - 1.0)
    d_obs = t_obs * inv_n
    hedges_g = j_corr * d_obs

    ncp_lo = _invert_nct_bound(t_obs, df, 1.0 - alpha / 2.0)
    ncp_hi = _invert_nct_bound(t_obs, df, alpha / 2.0)
    g_lo = j_corr * ncp_lo * inv_n
    g_hi = j_corr * ncp_hi * inv_n
    se_g = math.sqrt((n1 + n2) / (n1 * n2) + (hedges_g**2) / (2.0 * (n1 + n2)))

    return EffectSizeReport(
        mean_diff=mean_diff,
        diff_ci=diff_ci,
        hedges_g=hedges_g,
        g_ci=(g_lo, g_hi),
        se_g=se_g,
        t_stat=t_obs,
        df=df,
        p_value=p_val,
    )


def difference_between_studies(
    g_a: float,
    se_a: float,
    g_b: float,
    se_b: float,
    alpha: float = ALPHA,
) -> dict[str, float]:
    """Test whether two independent studies actually differ (Gelman & Stern).

    Parameters
    ----------
    g_a : float
        Effect estimate from study A.
    se_a : float
        Standard error from study A.
    g_b : float
        Effect estimate from study B.
    se_b : float
        Standard error from study B.
    alpha : float, default=0.05
        Significance level for the normal-approximation CI.

    Returns
    -------
    dict[str, float]
        Difference, standard error, CI bounds, z-statistic, and p-value.
    """
    diff = float(g_a - g_b)
    se_diff = math.sqrt(se_a**2 + se_b**2)
    z_val = diff / se_diff
    p_val = float(2.0 * stats.norm.sf(abs(z_val)))
    z_crit = float(stats.norm.ppf(1.0 - alpha / 2.0))
    return {
        "difference": diff,
        "se": se_diff,
        "ci_low": diff - z_crit * se_diff,
        "ci_high": diff + z_crit * se_diff,
        "z": z_val,
        "p_value": p_val,
    }


def fixed_effect_meta(
    estimates: Sequence[float],
    ses: Sequence[float],
    alpha: float = ALPHA,
) -> dict[str, float | str]:
    """Compute an inverse-variance fixed-effect meta-analysis (normal approximation).

    Parameters
    ----------
    estimates : Sequence[float]
        Study effect estimates (e.g., Hedges' g).
    ses : Sequence[float]
        Corresponding standard errors.
    alpha : float, default=0.05
        Significance level for the pooled normal-approximation CI.

    Returns
    -------
    dict[str, float | str]
        Pooled estimate, standard error, CI bounds, z, p-value, and CI note.
    """
    est_arr = np.asarray(estimates, dtype=float)
    se_arr = np.asarray(ses, dtype=float)
    weights = 1.0 / (se_arr**2)
    pooled = float(np.sum(weights * est_arr) / np.sum(weights))
    se_pooled = float(math.sqrt(1.0 / np.sum(weights)))
    z_val = pooled / se_pooled
    p_val = float(2.0 * stats.norm.sf(abs(z_val)))
    z_crit = float(stats.norm.ppf(1.0 - alpha / 2.0))
    return {
        "estimate": pooled,
        "se": se_pooled,
        "ci_low": pooled - z_crit * se_pooled,
        "ci_high": pooled + z_crit * se_pooled,
        "z": z_val,
        "p_value": p_val,
        "ci_method": "normal approximation",
    }


def power_report(
    d: float,
    n_per_group: int,
    alpha: float = ALPHA,
    target_power: float = 0.80,
) -> dict[str, float | int]:
    """Compute design-based statistical power and required sample size per arm.

    Parameters
    ----------
    d : float
        True or smallest effect size of interest (Cohen's d).
    n_per_group : int
        Planned or actual sample size per group.
    alpha : float, default=0.05
        Two-sided significance level.
    target_power : float, default=0.80
        Desired statistical power for sample-size planning.

    Returns
    -------
    dict[str, float | int]
        Design power at ``n_per_group`` and required ``n_for_target_power`` per group.
    """
    solver = TTestIndPower()
    achieved = float(
        solver.power(
            effect_size=d,
            nobs1=n_per_group,
            alpha=alpha,
            ratio=1.0,
            alternative="two-sided",
        )
    )
    needed = float(
        solver.solve_power(
            effect_size=d,
            power=target_power,
            alpha=alpha,
            ratio=1.0,
            alternative="two-sided",
        )
    )
    return {
        "true_d": float(d),
        "n_per_group": int(n_per_group),
        "power": achieved,
        "target_power": float(target_power),
        "n_for_80_power": int(math.ceil(needed)),
    }


def dance_of_p_values(
    d: float,
    n_per_group: int,
    n_reps: int = 1000,
    alpha: float = ALPHA,
    seed: int = 0,
) -> dict[str, object]:
    """Simulate independent replications to quantify p-value volatility and Type M error.

    Parameters
    ----------
    d : float
        True standardized mean difference.
    n_per_group : int
        Sample size per group in each replication.
    n_reps : int, default=1000
        Number of replications to simulate.
    alpha : float, default=0.05
        Two-sided significance cutoff.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    dict[str, object]
        Dictionary with ``replications`` DataFrame, ``sig_rate``, ``type_m_ratio``,
        and ``type_s_rate``.
    """
    rng = np.random.default_rng(seed)
    ctrl = rng.normal(0.0, 1.0, size=(n_reps, n_per_group))
    trt = rng.normal(d, 1.0, size=(n_reps, n_per_group))

    df = 2 * n_per_group - 2
    inv_n = math.sqrt(2.0 / n_per_group)
    j_corr = 1.0 - 3.0 / (4.0 * df - 1.0)
    t_crit = float(stats.t.ppf(1.0 - alpha / 2.0, df=df))

    m1 = trt.mean(axis=1)
    m0 = ctrl.mean(axis=1)
    s1 = trt.var(axis=1, ddof=1)
    s0 = ctrl.var(axis=1, ddof=1)
    sp = np.sqrt(0.5 * (s1 + s0))
    se_diff = sp * inv_n
    t_vals = (m1 - m0) / se_diff
    p_vals = 2.0 * stats.t.sf(np.abs(t_vals), df=df)
    g_vals = j_corr * t_vals * inv_n
    # Exact t-interval mapped onto standardized scale for fast replication visualization
    ci_lo = j_corr * (t_vals - t_crit) * inv_n
    ci_hi = j_corr * (t_vals + t_crit) * inv_n
    sig = p_vals < alpha

    reps = pd.DataFrame(
        {
            "rep": np.arange(1, n_reps + 1),
            "hedges_g": g_vals,
            "ci_low": ci_lo,
            "ci_high": ci_hi,
            "p_value": p_vals,
            "significant": sig,
        }
    )

    sig_g = g_vals[sig]
    type_m = float(np.mean(np.abs(sig_g)) / abs(d)) if (len(sig_g) > 0 and d != 0) else np.nan
    type_s = float(np.mean((sig_g * np.sign(d)) < 0)) if (len(sig_g) > 0 and d != 0) else np.nan
    return {
        "replications": reps,
        "sig_rate": float(sig.mean()),
        "type_m_ratio": type_m,
        "type_s_rate": type_s,
    }


def false_positive_risk(
    prior_true: float,
    power: float,
    alpha: float = ALPHA,
) -> float:
    """Compute the Bayesian false-positive risk among p < alpha results.

    Parameters
    ----------
    prior_true : float
        Prior probability that a tested hypothesis is genuinely true.
    power : float
        Design power (probability of rejecting when true).
    alpha : float, default=0.05
        False-positive rate when null.

    Returns
    -------
    float
        Expected share of significant results that come from true nulls.
    """
    false_pos = (1.0 - prior_true) * alpha
    true_pos = prior_true * power
    return float(false_pos / (true_pos + false_pos))


def simulate_false_positive_risk(
    prior_true: float,
    power: float,
    n_studies: int = 20_000,
    alpha: float = ALPHA,
    seed: int = 0,
) -> float:
    """Simulate the share of significant discoveries that come from null studies.

    Parameters
    ----------
    prior_true : float
        Probability each simulated study tests a real effect.
    power : float
        Probability a true-effect study achieves ``p < alpha``.
    n_studies : int, default=20_000
        Total number of simulated studies.
    alpha : float, default=0.05
        False-positive probability under the null.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    float
        Simulated fraction of significant findings that are false positives.
    """
    rng = np.random.default_rng(seed)
    is_true = rng.random(n_studies) < prior_true
    prob_sig = np.where(is_true, power, alpha)
    is_sig = rng.random(n_studies) < prob_sig
    n_sig = int(is_sig.sum())
    if n_sig == 0:
        return 0.0
    n_false_sig = int((is_sig & ~is_true).sum())
    return n_false_sig / n_sig
