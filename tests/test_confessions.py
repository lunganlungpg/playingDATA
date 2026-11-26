"""Tests verifying every module's sin confession and honest redemption."""

from __future__ import annotations

from scipy import stats

from src.redemption import (
    difference_between_studies,
    effect_size_report,
    false_positive_risk,
    fixed_effect_meta,
    holdout_check,
    max_stat_permutation_test,
    multiple_testing_table,
    power_report,
    robust_fits,
    run_multiverse,
    wrong_permutation_test,
)
from src.sins import buffet, cliff_verdict, delete_until_significant, hark
from src.torture_chamber import (
    CONFESSION_SEEDS,
    SPLIT_SEED,
    make_jazz_and_exams,
    make_lifestyle_survey,
    make_miracle_gummies_trial,
    make_single_study,
    make_twin_labs,
)


def test_case_00_misunderstood_p() -> None:
    df = make_single_study(n_per_group=30, seed=CONFESSION_SEEDS["00_single_study"])
    trt = df.loc[df["group"] == "treatment", "score"].to_numpy()
    ctrl = df.loc[df["group"] == "control", "score"].to_numpy()
    rep = effect_size_report(trt, ctrl)
    assert 0.025 <= rep.p_value < 0.035
    assert round(rep.p_value, 2) == 0.03
    assert 0.44 <= false_positive_risk(prior_true=0.10, power=0.50) <= 0.50
    assert 0.04 <= false_positive_risk(prior_true=0.50, power=0.80) <= 0.08


def test_case_01_buffet_and_bh() -> None:
    df = make_miracle_gummies_trial(
        n_per_group=40, n_outcomes=20, seed=CONFESSION_SEEDS["01_buffet"]
    )
    res = buffet(df)
    assert res.n_significant == 1
    assert 0.01 <= res.best_p < 0.05

    mt = multiple_testing_table(res.p_values)
    assert mt["reject_bh"].sum() == 0
    assert mt["reject_bonferroni"].sum() == 0
    assert mt["reject_holm"].sum() == 0
    assert mt["bh_q"].min() > 0.20


def test_case_02_hark_and_redemptions() -> None:
    seed = CONFESSION_SEEDS["02_hark"]
    df = make_lifestyle_survey(n=200, n_vars=30, seed=seed)
    res = hark(df)
    assert res.n_pairs == 435
    assert res.best_p < 0.01

    wrong = wrong_permutation_test(df[res.var_a], df[res.var_b], n_perm=1000, seed=seed)
    assert wrong.p_value < 0.05  # cautionary permutation stays fooled

    right = max_stat_permutation_test(df, n_perm=2000, seed=seed)
    assert right.p_value > 0.20

    hold = holdout_check(df, split_seed=SPLIT_SEED, frac=0.5)
    assert hold.explore_p < 0.01
    assert hold.confirm_p > 0.20


def test_case_03_outlier_fishing_and_multiverse() -> None:
    seed = CONFESSION_SEEDS["03_jazz"]
    df = make_jazz_and_exams(n=40, seed=seed)
    x = df["jazz_hours_per_week"].to_numpy()
    y = df["exam_score"].to_numpy()

    path = delete_until_significant(
        x,
        y,
        direction=+1,
        max_deletions=6,
        seed=seed,
        participant_ids=df["participant_id"].to_numpy(),
    )
    assert path.initial_slope > 0
    assert 0.10 < path.initial_p < 0.40
    assert path.succeeded
    assert path.final_p < 0.05
    assert 1 <= path.n_deleted <= 6

    fits = robust_fits(x, y)
    huber_p = float(fits.loc[fits["estimator"] == "Huber RLM", "p_value"].iloc[0])
    ts_p = float(fits.loc[fits["estimator"] == "Theil-Sen", "p_value"].iloc[0])
    assert huber_p > 0.05
    assert ts_p > 0.05

    mv = run_multiverse(x, y)
    assert len(mv) == 44
    assert float(mv["significant"].mean()) <= 0.10
    # Verify OLS without exclusions matches initial fit
    ols_all = mv[(mv["rule"] == "No exclusions (all n)") & (mv["estimator"] == "OLS")].iloc[0]
    lin = stats.linregress(x, y)
    assert abs(float(ols_all["p_value"]) - float(lin.pvalue)) < 1e-10


def test_case_04_cliff_and_pooling() -> None:
    df = make_twin_labs(
        true_d=0.4,
        n_per_group=50,
        seed_a=CONFESSION_SEEDS["04_lab_a"],
        seed_b=CONFESSION_SEEDS["04_lab_b"],
    )
    lab_a = df[df["lab"] == "Lab A"]
    lab_b = df[df["lab"] == "Lab B"]

    rep_a = effect_size_report(
        lab_a.loc[lab_a["group"] == "treatment", "outcome"],
        lab_a.loc[lab_a["group"] == "control", "outcome"],
    )
    rep_b = effect_size_report(
        lab_b.loc[lab_b["group"] == "treatment", "outcome"],
        lab_b.loc[lab_b["group"] == "control", "outcome"],
    )

    assert 0.0485 <= rep_a.p_value < 0.0495
    assert 0.0505 <= rep_b.p_value < 0.0515
    assert "SIGNIFICANT" in cliff_verdict(rep_a.p_value)
    assert "NOT SIGNIFICANT" in cliff_verdict(rep_b.p_value)
    assert rep_a.g_ci[0] > 0.0
    assert rep_b.g_ci[0] < 0.0 < rep_b.g_ci[1]

    diff = difference_between_studies(rep_a.hedges_g, rep_a.se_g, rep_b.hedges_g, rep_b.se_g)
    assert diff["p_value"] > 0.50

    meta = fixed_effect_meta([rep_a.hedges_g, rep_b.hedges_g], [rep_a.se_g, rep_b.se_g])
    assert float(meta["p_value"]) < 0.02
    assert float(meta["ci_low"]) > 0.0

    pwr = power_report(d=0.4, n_per_group=50)
    assert 0.45 <= float(pwr["power"]) <= 0.56
    assert 95 <= int(pwr["n_for_80_power"]) <= 105
