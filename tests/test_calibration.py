"""Calibration tests checking simulation frequencies against statistical theory."""

from __future__ import annotations

import numpy as np
import statsmodels.api as sm
from scipy import stats

from src.redemption import (
    dance_of_p_values,
    deletion_dose_response,
    effect_size_report,
    false_positive_risk,
    family_error_curve,
    loo_t_stats,
    max_stat_permutation_test,
    power_report,
    simulate_false_positive_risk,
)
from src.torture_chamber import make_jazz_and_exams, make_lifestyle_survey


def test_family_error_rate_and_bh_null_calibration() -> None:
    curve = family_error_curve(k_max=20, n_labs=2000, seed=123)
    row_20 = curve.loc[curve["k"] == 20].iloc[0]
    theory = 1.0 - 0.95**20
    assert abs(float(row_20["simulated_fwer"]) - theory) <= 0.03
    assert float(row_20["simulated_bh_fwer"]) <= 0.07


def test_loo_t_stats_matches_statsmodels() -> None:
    df = make_jazz_and_exams(n=40, seed=77)
    x = df["jazz_hours_per_week"].to_numpy()
    y = df["exam_score"].to_numpy()

    keep = np.ones(len(x), dtype=bool)
    keep[[3, 14, 29]] = False
    fast_t = loo_t_stats(x, y, keep_mask=keep)

    for idx in np.where(keep)[0]:
        sub_mask = keep.copy()
        sub_mask[idx] = False
        fit = sm.OLS(y[sub_mask], sm.add_constant(x[sub_mask])).fit()
        assert abs(fast_t[idx] - float(fit.tvalues[1])) < 1e-8

    assert np.isnan(fast_t[~keep]).all()


def test_nct_ci_agrees_exactly_with_p_value() -> None:
    rng = np.random.default_rng(2026)
    checked = 0
    for _ in range(520):
        a = rng.normal(0.35, 1.0, size=35)
        b = rng.normal(0.0, 1.0, size=35)
        rep = effect_size_report(a, b)
        if abs(rep.p_value - 0.05) < 1e-6:
            continue
        excludes_zero_g = (rep.g_ci[0] > 0.0) or (rep.g_ci[1] < 0.0)
        excludes_zero_diff = (rep.diff_ci[0] > 0.0) or (rep.diff_ci[1] < 0.0)
        assert excludes_zero_g == (rep.p_value < 0.05)
        assert excludes_zero_diff == (rep.p_value < 0.05)
        checked += 1
    assert checked >= 500


def test_simulated_power_matches_theory() -> None:
    pwr = power_report(d=0.4, n_per_group=50)
    sim = dance_of_p_values(d=0.4, n_per_group=50, n_reps=2000, seed=404)
    assert abs(float(sim["sig_rate"]) - float(pwr["power"])) <= 0.03
    assert 1.2 <= float(sim["type_m_ratio"]) <= 1.7


def test_max_t_null_pvalues_are_uniform() -> None:
    pvals = []
    for seed in range(100):
        df = make_lifestyle_survey(n=80, n_vars=12, seed=20_000 + seed)
        res = max_stat_permutation_test(df, n_perm=300, seed=30_000 + seed)
        pvals.append(res.p_value)
    ks = stats.kstest(pvals, "uniform")
    assert ks.pvalue > 0.01


def test_deletion_dose_response_and_fpr_calibration() -> None:
    dose = deletion_dose_response(n=40, max_k=6, n_seeds=400, seed=555)
    rate_6 = float(dose.loc[dose["max_deletions"] == 6, "success_rate"].iloc[0])
    assert 0.42 <= rate_6 <= 0.56

    theory_fpr = false_positive_risk(prior_true=0.10, power=0.50)
    sim_fpr = simulate_false_positive_risk(prior_true=0.10, power=0.50, n_studies=30_000, seed=9)
    assert abs(theory_fpr - sim_fpr) <= 0.02
