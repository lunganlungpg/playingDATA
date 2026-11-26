"""Biased "2:00 AM" workflows that coax false confessions out of noise."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd
from numpy.typing import ArrayLike
from scipy import stats

from src.redemption import loo_t_stats
from src.torture_chamber import ALPHA

EXCUSES: tuple[str, ...] = (
    "finished suspiciously fast",
    "probably misread the instructions",
    "their pencil looked untrustworthy",
    "Mercury was in retrograde",
    "blinking cadence suggested low motivation",
    "sat too close to the air vent",
    "seemed overly enthusiastic about free snacks",
    "handwriting leaned in the wrong direction",
    "vibes were off during debriefing",
    "checked their watch twice during block two",
    "suspected of jazz-related bias prior to arrival",
    "posture deviated from the study norm",
    "clearly suffered from Tuesday energy",
    "coffee cup diameter exceeded protocol intuition",
)

THESAURUS_OF_DESPERATION: tuple[str, ...] = (
    "significance-adjacent",
    "statistically shy",
    "p-curious",
    "on the cusp of the cusp",
    "aspirationally significant",
    "whispering politely at alpha = 0.05",
    "eager to cross the threshold upon further funding",
    "tantalizingly close to a keynote slot",
    "gravitationally pulled toward significance",
    "virtually indistinguishable from a press release",
    "resting comfortably in the shadow of 0.05",
    "modestly declining to reject at this exact sample size",
)


@dataclass(frozen=True)
class BuffetResult:
    """Output of testing many outcomes (or subgroups) without correction.

    Attributes
    ----------
    p_values : pd.Series
        Raw two-sided Welch t-test p-values indexed by test name.
    t_stats : pd.Series
        Welch t-statistics (treatment minus control) indexed by test name.
    n_tests : int
        Number of tests conducted.
    best_outcome : str
        Name of the test with the smallest raw p-value.
    best_p : float
        Smallest raw p-value across all tests.
    best_t : float
        t-statistic corresponding to ``best_outcome``.
    n_significant : int
        Number of tests with raw ``p < alpha``.
    """

    p_values: pd.Series
    t_stats: pd.Series
    n_tests: int
    best_outcome: str
    best_p: float
    best_t: float
    n_significant: int


@dataclass(frozen=True)
class HarkResult:
    """Output of mining every pairwise correlation in a dataset.

    Attributes
    ----------
    corr_matrix : pd.DataFrame
        Full Pearson correlation matrix.
    p_matrix : pd.DataFrame
        Two-sided Pearson p-value matrix (diagonal = 1.0).
    var_a : str
        First variable in the strongest ``|r|`` pair.
    var_b : str
        Second variable in the strongest ``|r|`` pair.
    best_r : float
        Strongest correlation (signed) across all unique pairs.
    best_p : float
        Uncorrected two-sided p-value of ``best_r``.
    n_pairs : int
        Total unique variable pairs inspected.
    n_significant : int
        Number of pairs with uncorrected ``p < alpha``.
    all_pair_r : np.ndarray
        1D array of correlations for all upper-triangle pairs.
    all_pair_p : np.ndarray
        1D array of p-values for all upper-triangle pairs.
    pair_names : list[tuple[str, str]]
        Variable name tuples aligned with ``all_pair_r`` and ``all_pair_p``.
    """

    corr_matrix: pd.DataFrame
    p_matrix: pd.DataFrame
    var_a: str
    var_b: str
    best_r: float
    best_p: float
    n_pairs: int
    n_significant: int
    all_pair_r: np.ndarray
    all_pair_p: np.ndarray
    pair_names: list[tuple[str, str]]


@dataclass(frozen=True)
class DeletionPath:
    """Trace of greedy asymmetric outlier deletions until p < alpha.

    Attributes
    ----------
    steps : pd.DataFrame
        Step-by-step log (``step``, ``removed_id``, ``excuse``, ``slope``, ``p_value``,
        ``n_remaining``, ``removed_x``, ``removed_y``).
    kept_mask : np.ndarray
        Boolean mask of participants surviving at the end of the deletion path.
    initial_slope : float
        OLS slope on the full dataset.
    initial_p : float
        OLS p-value on the full dataset.
    final_slope : float
        OLS slope after greedy deletions.
    final_p : float
        OLS p-value after greedy deletions.
    n_deleted : int
        Total number of removed participants.
    succeeded : bool
        ``True`` if ``final_p < alpha`` and ``final_slope`` matches ``direction``.
    """

    steps: pd.DataFrame
    kept_mask: np.ndarray
    initial_slope: float
    initial_p: float
    final_slope: float
    final_p: float
    n_deleted: int
    succeeded: bool


def buffet(df: pd.DataFrame, alpha: float = ALPHA) -> BuffetResult:
    """Test every outcome (or subgroup) with an uncorrected two-sided Welch t-test.

    Parameters
    ----------
    df : pd.DataFrame
        Trial DataFrame produced by ``make_miracle_gummies_trial``.
    alpha : float, default=0.05
        Significance cutoff applied naively to each individual test.

    Returns
    -------
    BuffetResult
        Collection of raw p-values, t-statistics, and the cherry-picked winner.
    """
    p_map: dict[str, float] = {}
    t_map: dict[str, float] = {}

    if "subgroup" in df.columns:
        outcome_col = [c for c in df.columns if c not in {"participant_id", "group", "subgroup"}][0]
        for subgroup_val, sub in df.groupby("subgroup", sort=False):
            gummies = sub.loc[sub["group"] == "gummies", outcome_col].to_numpy()
            placebo = sub.loc[sub["group"] == "placebo", outcome_col].to_numpy()
            res = stats.ttest_ind(gummies, placebo, equal_var=False)
            p_map[str(subgroup_val)] = float(res.pvalue)
            t_map[str(subgroup_val)] = float(res.statistic)
    else:
        outcome_cols = [c for c in df.columns if c not in {"participant_id", "group"}]
        mask_trt = (df["group"] == "gummies").to_numpy()
        mask_ctrl = (df["group"] == "placebo").to_numpy()
        vals = df[outcome_cols].to_numpy(dtype=float)
        res = stats.ttest_ind(vals[mask_trt], vals[mask_ctrl], axis=0, equal_var=False)
        for col, t_val, p_val in zip(outcome_cols, res.statistic, res.pvalue, strict=True):
            p_map[col] = float(p_val)
            t_map[col] = float(t_val)

    p_series = pd.Series(p_map, dtype=float)
    t_series = pd.Series(t_map, dtype=float)
    best_outcome = str(p_series.idxmin())
    return BuffetResult(
        p_values=p_series,
        t_stats=t_series,
        n_tests=len(p_series),
        best_outcome=best_outcome,
        best_p=float(p_series[best_outcome]),
        best_t=float(t_series[best_outcome]),
        n_significant=int((p_series < alpha).sum()),
    )


def hark(df: pd.DataFrame, alpha: float = ALPHA) -> HarkResult:
    """Compute all pairwise Pearson correlations and spotlight the strongest |r|.

    Parameters
    ----------
    df : pd.DataFrame
        Numeric survey DataFrame with shape ``(n, k)``.
    alpha : float, default=0.05
        Uncorrected significance threshold.

    Returns
    -------
    HarkResult
        Full correlation/p-value matrices and the strongest post-hoc pair.
    """
    numeric = df.select_dtypes(include=[np.number])
    cols = list(numeric.columns)
    x = numeric.to_numpy(dtype=float)
    n, k = x.shape
    corr = np.corrcoef(x, rowvar=False)
    np.fill_diagonal(corr, 0.0)
    r_clipped = np.clip(corr, -0.999999999999, 0.999999999999)
    t_vals = r_clipped * np.sqrt((n - 2) / (1.0 - r_clipped**2))
    p_mat = 2.0 * stats.t.sf(np.abs(t_vals), df=n - 2)
    np.fill_diagonal(corr, 1.0)
    np.fill_diagonal(p_mat, 1.0)

    iu = np.triu_indices(k, k=1)
    pair_r = corr[iu]
    pair_p = p_mat[iu]
    pair_names = [(cols[i], cols[j]) for i, j in zip(iu[0], iu[1], strict=True)]

    best_idx = int(np.argmax(np.abs(pair_r)))
    var_a, var_b = pair_names[best_idx]
    return HarkResult(
        corr_matrix=pd.DataFrame(corr, index=cols, columns=cols),
        p_matrix=pd.DataFrame(p_mat, index=cols, columns=cols),
        var_a=var_a,
        var_b=var_b,
        best_r=float(pair_r[best_idx]),
        best_p=float(pair_p[best_idx]),
        n_pairs=len(pair_r),
        n_significant=int((pair_p < alpha).sum()),
        all_pair_r=pair_r,
        all_pair_p=pair_p,
        pair_names=pair_names,
    )


def excuse_generator(rng: np.random.Generator) -> list[str]:
    """Return a seeded, shuffled list of post-hoc outlier excuses.

    Parameters
    ----------
    rng : np.random.Generator
        Explicit NumPy random generator.

    Returns
    -------
    list[str]
        Shuffled excuses drawn from ``EXCUSES``.
    """
    idx = rng.permutation(len(EXCUSES))
    return [EXCUSES[int(i)] for i in idx]


def delete_until_significant(
    x: ArrayLike,
    y: ArrayLike,
    direction: int = +1,
    max_deletions: int = 6,
    alpha: float = ALPHA,
    seed: int = 0,
    participant_ids: Sequence[int | str] | None = None,
) -> DeletionPath:
    """Greedily drop observations that pull the OLS t-statistic away from ``direction``.

    Parameters
    ----------
    x : ArrayLike
        Predictor array.
    y : ArrayLike
        Outcome array.
    direction : int, default=+1
        Hypothesized slope sign (``+1`` for positive, ``-1`` for negative).
    max_deletions : int, default=6
        Maximum number of observations permitted to be dropped.
    alpha : float, default=0.05
        Target significance threshold.
    seed : int, default=0
        Seed used by the post-hoc excuse generator.
    participant_ids : Sequence[int | str] | None, optional
        Optional identifiers for each point; defaults to 1-based integers.

    Returns
    -------
    DeletionPath
        Full deletion log, surviving mask, and initial/final OLS summaries.
    """
    if direction not in (-1, 1):
        raise ValueError("direction must be +1 or -1.")

    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    n = len(x_arr)
    ids = list(range(1, n + 1)) if participant_ids is None else list(participant_ids)
    rng = np.random.default_rng(seed)
    excuses = excuse_generator(rng)

    init_fit = stats.linregress(x_arr, y_arr)
    initial_slope = float(init_fit.slope)
    initial_p = float(init_fit.pvalue)

    rows: list[dict[str, object]] = [
        {
            "step": 0,
            "removed_id": None,
            "excuse": "None (full sample)",
            "slope": initial_slope,
            "p_value": initial_p,
            "n_remaining": n,
            "removed_x": np.nan,
            "removed_y": np.nan,
        }
    ]
    keep = np.ones(n, dtype=bool)
    cur_slope = initial_slope
    cur_p = initial_p

    for step in range(1, max_deletions + 1):
        if cur_p < alpha and direction * cur_slope > 0:
            break
        if int(keep.sum()) <= 4:
            break

        t_loo = loo_t_stats(x_arr, y_arr, keep_mask=keep)
        scored = np.where(keep, direction * t_loo, -np.inf)
        drop_idx = int(np.argmax(scored))
        keep[drop_idx] = False

        fit = stats.linregress(x_arr[keep], y_arr[keep])
        cur_slope = float(fit.slope)
        cur_p = float(fit.pvalue)
        excuse = excuses[(step - 1) % len(excuses)]
        rows.append(
            {
                "step": step,
                "removed_id": ids[drop_idx],
                "excuse": excuse,
                "slope": cur_slope,
                "p_value": cur_p,
                "n_remaining": int(keep.sum()),
                "removed_x": float(x_arr[drop_idx]),
                "removed_y": float(y_arr[drop_idx]),
            }
        )

        if cur_p < alpha and direction * cur_slope > 0:
            break

    steps_df = pd.DataFrame(rows)
    succeeded = bool(cur_p < alpha and direction * cur_slope > 0)
    return DeletionPath(
        steps=steps_df,
        kept_mask=keep,
        initial_slope=initial_slope,
        initial_p=initial_p,
        final_slope=cur_slope,
        final_p=cur_p,
        n_deleted=n - int(keep.sum()),
        succeeded=succeeded,
    )


def cliff_verdict(p: float, alpha: float = ALPHA) -> str:
    """Return binary threshold theater verdict at ``alpha``.

    Parameters
    ----------
    p : float
        Observed p-value.
    alpha : float, default=0.05
        Binary decision cliff.

    Returns
    -------
    str
        Dramatic verdict string.
    """
    if p < alpha:
        return "🎉 SIGNIFICANT — BREAKTHROUGH"
    return "💀 NOT SIGNIFICANT — FILE DRAWER"


def desperate_phrase(seed: int = 0) -> str:
    """Select an original spin phrase from the Thesaurus of Desperation.

    Parameters
    ----------
    seed : int, default=0
        Explicit RNG seed.

    Returns
    -------
    str
        Euphemism for a p-value sitting just above 0.05.
    """
    rng = np.random.default_rng(seed)
    idx = int(rng.integers(0, len(THESAURUS_OF_DESPERATION)))
    return THESAURUS_OF_DESPERATION[idx]


def press_release(
    title: str,
    finding: str,
    p_value: float,
    caveat_buried: str,
) -> str:
    """Format an overconfident 2:00 AM press release for a tortured result.

    Parameters
    ----------
    title : str
        Sensational headline.
    finding : str
        Reported statistic and winning claim.
    p_value : float
        Cherry-picked p-value.
    caveat_buried : str
        Important context relegated to fine print.

    Returns
    -------
    str
        Formatted press-release block.
    """
    p_txt = f"p = {p_value:.3f}" if p_value >= 0.001 else "p < 0.001"
    return (
        f"📣 PRESS RELEASE — {title}\n"
        f"   Headline claim: {finding} ({p_txt}).\n"
        f"   Fine print (font size 5pt): {caveat_buried}"
    )


def fake_abstract(
    module: str,
    *,
    p_value: float,
    detail: str,
    seed: int = 0,
) -> str:
    """Generate a satirical abstract showcasing how a sin gets packaged.

    Parameters
    ----------
    module : str
        Short module identifier (``"00"``, ``"01"``, ``"02"``, ``"03"``, ``"04"``).
    p_value : float
        Headline p-value featured in the abstract.
    detail : str
        Module-specific empirical details (e.g., winning variable or deletion count).
    seed : int, default=0
        Seed for selecting any randomized phrasing.

    Returns
    -------
    str
        Formatted satirical abstract text.
    """
    p_txt = f"p = {p_value:.3f}" if p_value >= 0.001 else "p < 0.001"
    if module == "00":
        return (
            "📝 2:00 AM ABSTRACT (Case 00)\n"
            f"   Results demonstrated a compelling effect ({p_txt}), leaving us "
            f"{(1.0 - p_value) * 100:.0f}% certain our hypothesis is true. {detail}"
        )
    if module == "01":
        return press_release(
            title="MIRACLE GUMMIES TRANSFORM HUMAN PERFORMANCE",
            finding=detail,
            p_value=p_value,
            caveat_buried="Other 19 measured outcomes moved to Supplementary Appendix Z.",
        )
    if module == "02":
        return (
            "📝 2:00 AM ABSTRACT (Case 02)\n"
            f"   Guided by longstanding theoretical intuition, we predicted {detail} ({p_txt}). "
            "Exploratory spreadsheets were consulted solely to confirm our foresight."
        )
    if module == "03":
        return (
            "📝 2:00 AM ABSTRACT (Case 03)\n"
            f"   After principled quality control ({detail}), our regression achieved "
            f"statistical significance ({p_txt})."
        )
    if module == "04":
        spin = desperate_phrase(seed=seed)
        return (
            "📝 2:00 AM ABSTRACT (Case 04 — Lab B's Draft)\n"
            f"   Although our replication proved {spin} ({p_txt}; {detail}), "
            "it failed to clear the sacred threshold and has been exiled to a drawer."
        )
    raise ValueError(f"Unsupported module={module!r}")
