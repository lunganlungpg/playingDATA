"""Reproducible null/twin data generators and transparent seed-shopping tools."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ALPHA: float = 0.05
REPO_ROOT: Path = Path(__file__).resolve().parents[1]
SPLIT_SEED: int = 2026

# Recorded after running the Phase 1 seed-shop command:
#   python -c "from src.torture_chamber import shop_all_confessions; print(shop_all_confessions())"
SEEDS_SHOPPED_WITH: dict[str, str] = {"numpy": "2.5.5"}
CONFESSION_SEEDS: dict[str, int] = {
    "00_single_study": 90,
    "01_buffet": 2,
    "02_hark": 0,
    "03_jazz": 1,
    "04_lab_a": 162,
    "04_lab_b": 50_244,
}
CONFESSION_TRIES: dict[str, int] = {
    "00_single_study": 91,
    "01_buffet": 3,
    "02_hark": 1,
    "03_jazz": 2,
    "04_lab_a": 163,
    "04_lab_b": 245,
}

GUMMY_OUTCOME_NAMES: tuple[str, ...] = (
    "sleep_quality",
    "mood",
    "memory_recall",
    "reaction_time",
    "focus_minutes",
    "sock_matching_accuracy",
    "houseplant_survival",
    "inbox_zero_days",
    "parallel_parking_score",
    "joke_delivery",
    "dream_vividness",
    "sudoku_speed",
    "spreadsheet_confidence",
    "hiccup_frequency",
    "playlist_curation",
    "umbrella_remembering",
    "small_talk_stamina",
    "typing_speed",
    "pun_tolerance",
    "browser_tabs_closed",
)

SUBGROUP_NAMES: tuple[str, ...] = (
    "left_handed",
    "drinks_oat_milk",
    "born_in_autumn",
    "uses_dark_mode",
    "prefers_tea",
    "owns_succulent",
    "folds_socks",
    "emails_at_midnight",
    "hums_in_elevators",
    "labels_cables",
    "reads_footnotes",
    "walks_briskly",
    "likes_cilantro",
    "snoozes_twice",
    "hoards_tabs",
    "sketches_margins",
    "bakes_sourdough",
    "collects_mugs",
    "types_loudly",
    "loses_umbrellas",
)

SURVEY_VAR_NAMES: tuple[str, ...] = (
    "cups_of_coffee_z",
    "houseplants_owned_z",
    "browser_tabs_open_z",
    "alarm_snoozes_z",
    "hot_sauce_tolerance_z",
    "reply_all_incidents_z",
    "unread_emails_z",
    "passwords_forgotten_z",
    "socks_missing_z",
    "podcasts_queued_z",
    "sticky_notes_used_z",
    "midnight_snacks_z",
    "zoom_muting_mishaps_z",
    "desktop_screenshots_z",
    "reusable_bags_owned_z",
    "umbrella_losses_z",
    "font_opinions_z",
    "charging_cables_z",
    "typos_in_subject_z",
    "calendar_invites_declined_z",
    "books_unfinished_z",
    "water_bottle_stickers_z",
    "spreadsheet_tabs_z",
    "tea_bags_reused_z",
    "commute_podcasts_z",
    "keyboard_volume_z",
    "night_owl_score_z",
    "pantry_spices_z",
    "readme_skims_z",
    "monday_regret_z",
)


@dataclass(frozen=True)
class SeedReport:
    """Summary of an explicit seed-shopping search.

    Attributes
    ----------
    seed : int
        First seed satisfying the predicate.
    tries : int
        Total number of seeds evaluated before succeeding.
    """

    seed: int
    tries: int


def seed_shop(
    confesses: Callable[[int], bool],
    start: int = 0,
    max_tries: int = 20_000,
) -> SeedReport:
    """Search sequentially for the first integer seed satisfying a predicate.

    Parameters
    ----------
    confesses : Callable[[int], bool]
        Predicate returning ``True`` when the seed triggers the confession story.
    start : int, default=0
        First candidate integer seed.
    max_tries : int, default=20_000
        Maximum number of seeds to inspect before failing.

    Returns
    -------
    SeedReport
        The winning seed and the number of candidates evaluated.

    Raises
    ------
    RuntimeError
        If no qualifying seed is found within ``max_tries`` attempts.
    """
    for offset in range(max_tries):
        candidate = start + offset
        if confesses(candidate):
            return SeedReport(seed=candidate, tries=offset + 1)
    raise RuntimeError(
        f"No qualifying seed found in [{start}, {start + max_tries}) after {max_tries} tries."
    )


def sin_success_rate(
    sin_works: Callable[[int], bool],
    n_seeds: int = 1000,
    start: int = 100_000,
) -> float:
    """Estimate how often a bare statistical sin produces p < 0.05 on fresh seeds.

    Parameters
    ----------
    sin_works : Callable[[int], bool]
        Predicate returning ``True`` when the bare sin hits p < 0.05 on ``seed``.
    n_seeds : int, default=1000
        Number of consecutive seeds to evaluate.
    start : int, default=100_000
        Starting seed, chosen disjoint from shopped story seeds.

    Returns
    -------
    float
        Proportion of evaluated seeds where ``sin_works(seed)`` is ``True``.
    """
    hits = sum(1 for s in range(start, start + n_seeds) if sin_works(s))
    return hits / n_seeds


def _names_with_prefix(base: tuple[str, ...], count: int, fallback_prefix: str) -> list[str]:
    """Return ``count`` unique descriptive names extending ``base`` if needed."""
    if count <= len(base):
        return list(base[:count])
    extra = [f"{fallback_prefix}_{i}" for i in range(len(base) + 1, count + 1)]
    return list(base) + extra


def make_single_study(n_per_group: int = 30, seed: int = 0) -> pd.DataFrame:
    """Generate a two-group null study with zero true mean difference.

    Parameters
    ----------
    n_per_group : int, default=30
        Sample size per group.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    pd.DataFrame
        Tidy DataFrame with columns ``participant_id``, ``group``, and ``score``.
    """
    rng = np.random.default_rng(seed)
    control = rng.normal(0.0, 1.0, size=n_per_group)
    treatment = rng.normal(0.0, 1.0, size=n_per_group)
    df = pd.DataFrame(
        {
            "participant_id": np.arange(1, 2 * n_per_group + 1),
            "group": ["control"] * n_per_group + ["treatment"] * n_per_group,
            "score": np.concatenate([control, treatment]),
        }
    )
    df.attrs["truth"] = (
        "Null study: control and treatment drawn from identical N(0, 1) distributions "
        "(true effect = 0)."
    )
    return df


def make_miracle_gummies_trial(
    n_per_group: int = 40,
    n_outcomes: int = 20,
    slice_by: str = "outcomes",
    seed: int = 0,
) -> pd.DataFrame:
    """Generate a null randomized trial with multiple outcomes or subgroup slices.

    Parameters
    ----------
    n_per_group : int, default=40
        Participants per treatment arm (or per arm within each subgroup).
    n_outcomes : int, default=20
        Number of independent outcomes (or subgroups when ``slice_by="subgroups"``).
    slice_by : {"outcomes", "subgroups"}, default="outcomes"
        Whether multiple tests come from measuring many outcomes or slicing subgroups.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    pd.DataFrame
        Tidy trial DataFrame with ``df.attrs["truth"]`` describing the null DGP.
    """
    rng = np.random.default_rng(seed)
    if slice_by == "outcomes":
        outcome_names = _names_with_prefix(GUMMY_OUTCOME_NAMES, n_outcomes, "outcome")
        total = 2 * n_per_group
        data: dict[str, object] = {
            "participant_id": np.arange(1, total + 1),
            "group": ["placebo"] * n_per_group + ["gummies"] * n_per_group,
        }
        values = rng.normal(0.0, 1.0, size=(total, n_outcomes))
        for j, col in enumerate(outcome_names):
            data[col] = values[:, j]
        df = pd.DataFrame(data)
        df.attrs["truth"] = (
            f"Null RCT: {n_outcomes} independent N(0, 1) outcomes with zero true treatment "
            "effect."
        )
        return df

    if slice_by == "subgroups":
        subgroup_names = _names_with_prefix(SUBGROUP_NAMES, n_outcomes, "subgroup")
        rows_per_sub = 2 * n_per_group
        total = n_outcomes * rows_per_sub
        groups = (["placebo"] * n_per_group + ["gummies"] * n_per_group) * n_outcomes
        subgroups = np.repeat(subgroup_names, rows_per_sub)
        df = pd.DataFrame(
            {
                "participant_id": np.arange(1, total + 1),
                "group": groups,
                "subgroup": subgroups,
                "sleep_quality": rng.normal(0.0, 1.0, size=total),
            }
        )
        df.attrs["truth"] = (
            f"Null RCT sliced into {n_outcomes} independent subgroups with zero true effect."
        )
        return df

    raise ValueError(f"Unsupported slice_by={slice_by!r}; choose 'outcomes' or 'subgroups'.")


def make_lifestyle_survey(
    n: int = 200,
    n_vars: int = 30,
    seed: int = 0,
) -> pd.DataFrame:
    """Generate a survey of mutually independent standardized lifestyle variables.

    Parameters
    ----------
    n : int, default=200
        Number of respondents.
    n_vars : int, default=30
        Number of independent N(0, 1) variables.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    pd.DataFrame
        DataFrame with ``n`` rows and ``n_vars`` independent columns.
    """
    rng = np.random.default_rng(seed)
    col_names = _names_with_prefix(SURVEY_VAR_NAMES, n_vars, "survey_var")
    if len(col_names) > len(SURVEY_VAR_NAMES):
        col_names = [
            f"{name}_z" if not name.endswith("_z") else name for name in col_names
        ]
    matrix = rng.normal(0.0, 1.0, size=(n, n_vars))
    df = pd.DataFrame(matrix, columns=col_names)
    df.attrs["truth"] = (
        f"Null lifestyle survey: {n_vars} mutually independent N(0, 1) variables "
        "(true correlation = 0 for every pair)."
    )
    return df


def make_jazz_and_exams(n: int = 40, seed: int = 0) -> pd.DataFrame:
    """Generate independent jazz-listening hours and exam scores (true slope = 0).

    Parameters
    ----------
    n : int, default=40
        Number of students.
    seed : int, default=0
        Explicit seed for ``np.random.default_rng``.

    Returns
    -------
    pd.DataFrame
        DataFrame with columns ``participant_id``, ``jazz_hours_per_week``, and ``exam_score``.
    """
    rng = np.random.default_rng(seed)
    jazz_hours = np.maximum(0.2, rng.normal(6.5, 2.0, size=n))
    exam_score = 75.0 + rng.normal(0.0, 10.0, size=n)
    df = pd.DataFrame(
        {
            "participant_id": np.arange(1, n + 1),
            "jazz_hours_per_week": jazz_hours,
            "exam_score": exam_score,
        }
    )
    df.attrs["truth"] = (
        "Null bivariate relationship: jazz_hours_per_week and exam_score are independent "
        "(true slope = 0)."
    )
    return df


def make_twin_labs(
    true_d: float = 0.4,
    n_per_group: int = 50,
    seed_a: int = 0,
    seed_b: int = 50_000,
) -> pd.DataFrame:
    """Generate two independent twin-lab studies sharing the identical true effect.

    Parameters
    ----------
    true_d : float, default=0.4
        Identical standardized mean shift in both labs.
    n_per_group : int, default=50
        Participants per arm in each lab.
    seed_a : int, default=0
        Seed for Lab A's generator.
    seed_b : int, default=50_000
        Seed for Lab B's generator.

    Returns
    -------
    pd.DataFrame
        Tidy DataFrame with columns ``lab``, ``participant_id``, ``group``, and ``outcome``.
    """
    frames: list[pd.DataFrame] = []
    for lab_name, lab_seed in (("Lab A", seed_a), ("Lab B", seed_b)):
        rng = np.random.default_rng(lab_seed)
        control = rng.normal(0.0, 1.0, size=n_per_group)
        treatment = rng.normal(true_d, 1.0, size=n_per_group)
        frames.append(
            pd.DataFrame(
                {
                    "lab": [lab_name] * (2 * n_per_group),
                    "participant_id": np.arange(1, 2 * n_per_group + 1),
                    "group": ["control"] * n_per_group + ["treatment"] * n_per_group,
                    "outcome": np.concatenate([control, treatment]),
                }
            )
        )
    df = pd.concat(frames, ignore_index=True)
    df.attrs["truth"] = (
        f"Twin labs running the identical protocol with true standardized effect d = {true_d}."
    )
    return df


def story_spec(name: str) -> tuple[int, Callable[[int], bool]]:
    """Return ``(search_start, predicate)`` for one of the named confession stories.

    Parameters
    ----------
    name : str
        Story key in ``CONFESSION_SEEDS``.

    Returns
    -------
    tuple[int, Callable[[int], bool]]
        Starting seed for shopping and boolean predicate on ``seed``.
    """
    from src.redemption import (
        holdout_check,
        max_stat_permutation_test,
        multiple_testing_table,
        robust_fits,
        run_multiverse,
    )
    from src.sins import buffet, delete_until_significant, hark

    if name == "00_single_study":

        def pred_00(s: int) -> bool:
            df = make_single_study(n_per_group=30, seed=s)
            a = df.loc[df["group"] == "control", "score"].to_numpy()
            b = df.loc[df["group"] == "treatment", "score"].to_numpy()
            p = float(stats.ttest_ind(b, a, equal_var=True).pvalue)
            return 0.025 <= p < 0.035

        return 0, pred_00

    if name == "01_buffet":

        def pred_01(s: int) -> bool:
            df = make_miracle_gummies_trial(n_per_group=40, n_outcomes=20, seed=s)
            res = buffet(df)
            if res.n_significant != 1 or not (0.01 <= res.best_p < 0.05):
                return False
            mt = multiple_testing_table(res.p_values)
            return bool(mt["reject_bh"].sum() == 0 and mt["reject_bonferroni"].sum() == 0)

        return 0, pred_01

    if name == "02_hark":

        def pred_02(s: int) -> bool:
            df = make_lifestyle_survey(n=200, n_vars=30, seed=s)
            res = hark(df)
            if res.best_p >= 0.01:
                return False
            hold = holdout_check(df, split_seed=SPLIT_SEED, frac=0.5)
            if not (hold.explore_p < 0.01 and hold.confirm_p > 0.20):
                return False
            perm = max_stat_permutation_test(df, n_perm=500, seed=s)
            return perm.p_value > 0.20

        return 0, pred_02

    if name == "03_jazz":

        def pred_03(s: int) -> bool:
            df = make_jazz_and_exams(n=40, seed=s)
            x = df["jazz_hours_per_week"].to_numpy()
            y = df["exam_score"].to_numpy()
            lin = stats.linregress(x, y)
            if not (lin.slope > 0 and 0.10 < lin.pvalue < 0.40):
                return False
            path = delete_until_significant(
                x,
                y,
                direction=+1,
                max_deletions=6,
                seed=s,
                participant_ids=df["participant_id"].to_numpy(),
            )
            if not path.succeeded:
                return False
            fits = robust_fits(x, y)
            huber_p = float(fits.loc[fits["estimator"] == "Huber RLM", "p_value"].iloc[0])
            if huber_p <= 0.05:
                return False
            mv = run_multiverse(x, y)
            return float(mv["significant"].mean()) <= 0.10

        return 0, pred_03

    if name == "04_lab_a":

        def pred_04a(s: int) -> bool:
            df = make_twin_labs(true_d=0.4, n_per_group=50, seed_a=s, seed_b=50_000)
            lab = df[df["lab"] == "Lab A"]
            ctrl = lab.loc[lab["group"] == "control", "outcome"].to_numpy()
            trt = lab.loc[lab["group"] == "treatment", "outcome"].to_numpy()
            res = stats.ttest_ind(trt, ctrl, equal_var=True)
            return bool(res.statistic > 0 and 0.0485 <= res.pvalue < 0.0495)

        return 0, pred_04a

    if name == "04_lab_b":

        def pred_04b(s: int) -> bool:
            df = make_twin_labs(true_d=0.4, n_per_group=50, seed_a=0, seed_b=s)
            lab = df[df["lab"] == "Lab B"]
            ctrl = lab.loc[lab["group"] == "control", "outcome"].to_numpy()
            trt = lab.loc[lab["group"] == "treatment", "outcome"].to_numpy()
            res = stats.ttest_ind(trt, ctrl, equal_var=True)
            return bool(res.statistic > 0 and 0.0505 <= res.pvalue < 0.0515)

        return 50_000, pred_04b

    raise KeyError(f"Unknown confession story key: {name!r}")


def get_confession_seed_report(
    name: str,
    predicate: Callable[[int], bool] | None = None,
) -> SeedReport:
    """Return a validated ``SeedReport`` for ``name``, re-shopping if NumPy drifted.

    Parameters
    ----------
    name : str
        Story key in ``CONFESSION_SEEDS``.
    predicate : Callable[[int], bool] | None, optional
        Custom validation predicate; defaults to the built-in story predicate.

    Returns
    -------
    SeedReport
        Validated seed and number of seeds searched.
    """
    start, default_pred = story_spec(name)
    check = predicate if predicate is not None else default_pred
    stored = CONFESSION_SEEDS[name]
    if check(stored):
        return SeedReport(seed=stored, tries=CONFESSION_TRIES.get(name, 1))

    report = seed_shop(check, start=start, max_tries=20_000)
    print(
        f"[Seed Disclosure] Stored seed {stored} for '{name}' no longer satisfied the "
        f"predicate under NumPy {np.__version__} (shopped with {SEEDS_SHOPPED_WITH['numpy']}); "
        f"re-shopped seed {report.seed} in {report.tries} tries."
    )
    return report


def get_confession_seed(
    name: str,
    predicate: Callable[[int], bool] | None = None,
) -> int:
    """Return the validated confession seed for ``name`` (re-shopping if needed).

    Parameters
    ----------
    name : str
        Story key in ``CONFESSION_SEEDS``.
    predicate : Callable[[int], bool] | None, optional
        Optional override predicate; defaults to the built-in story predicate.

    Returns
    -------
    int
        Seed guaranteed to satisfy the confession predicate on the active NumPy stack.
    """
    return get_confession_seed_report(name, predicate=predicate).seed


def shop_all_confessions() -> dict[str, SeedReport]:
    """Run ``seed_shop`` for every story key and return all ``SeedReport``s.

    Returns
    -------
    dict[str, SeedReport]
        Mapping from story name to ``SeedReport``.
    """
    reports: dict[str, SeedReport] = {}
    for name in CONFESSION_SEEDS:
        start, pred = story_spec(name)
        reports[name] = seed_shop(pred, start=start, max_tries=20_000)
    return reports
