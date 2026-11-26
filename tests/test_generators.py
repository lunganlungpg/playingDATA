"""Tests for null and twin-lab dataset generators."""

from __future__ import annotations

import numpy as np
from pandas.testing import assert_frame_equal
from scipy import stats

from src.torture_chamber import (
    GUMMY_OUTCOME_NAMES,
    SURVEY_VAR_NAMES,
    make_jazz_and_exams,
    make_lifestyle_survey,
    make_miracle_gummies_trial,
    make_single_study,
    make_twin_labs,
)


def test_shapes_columns_and_truth_attrs() -> None:
    df0 = make_single_study(n_per_group=30, seed=1)
    assert df0.shape == (60, 3)
    assert list(df0.columns) == ["participant_id", "group", "score"]
    assert "truth" in df0.attrs

    df1 = make_miracle_gummies_trial(n_per_group=40, n_outcomes=20, seed=1)
    assert df1.shape == (80, 22)
    assert list(df1.columns) == ["participant_id", "group", *GUMMY_OUTCOME_NAMES]
    assert "truth" in df1.attrs

    df1_sub = make_miracle_gummies_trial(
        n_per_group=25, n_outcomes=10, slice_by="subgroups", seed=1
    )
    assert df1_sub.shape == (10 * 50, 4)
    assert list(df1_sub.columns) == ["participant_id", "group", "subgroup", "sleep_quality"]
    assert df1_sub["subgroup"].nunique() == 10

    df2 = make_lifestyle_survey(n=200, n_vars=30, seed=1)
    assert df2.shape == (200, 30)
    assert list(df2.columns) == list(SURVEY_VAR_NAMES)
    assert "truth" in df2.attrs

    df3 = make_jazz_and_exams(n=40, seed=1)
    assert df3.shape == (40, 3)
    assert list(df3.columns) == ["participant_id", "jazz_hours_per_week", "exam_score"]
    assert "truth" in df3.attrs

    df4 = make_twin_labs(true_d=0.4, n_per_group=50, seed_a=1, seed_b=2)
    assert df4.shape == (200, 4)
    assert list(df4.columns) == ["lab", "participant_id", "group", "outcome"]
    assert set(df4["lab"].unique()) == {"Lab A", "Lab B"}
    assert "truth" in df4.attrs


def test_determinism_and_seed_sensitivity() -> None:
    assert_frame_equal(make_single_study(seed=7), make_single_study(seed=7))
    assert not make_single_study(seed=7)["score"].equals(make_single_study(seed=8)["score"])

    assert_frame_equal(make_miracle_gummies_trial(seed=5), make_miracle_gummies_trial(seed=5))
    assert not make_miracle_gummies_trial(seed=5)["sleep_quality"].equals(
        make_miracle_gummies_trial(seed=6)["sleep_quality"]
    )

    assert_frame_equal(make_lifestyle_survey(seed=3), make_lifestyle_survey(seed=3))
    assert_frame_equal(make_jazz_and_exams(seed=9), make_jazz_and_exams(seed=9))
    assert_frame_equal(make_twin_labs(seed_a=11, seed_b=22), make_twin_labs(seed_a=11, seed_b=22))


def test_no_planted_effect_in_null_generators() -> None:
    df0 = make_single_study(n_per_group=20_000, seed=42)
    diff0 = (
        df0.loc[df0["group"] == "treatment", "score"].mean()
        - df0.loc[df0["group"] == "control", "score"].mean()
    )
    assert abs(diff0) < 0.04

    df1 = make_miracle_gummies_trial(n_per_group=10_000, n_outcomes=20, seed=42)
    gummies = df1[df1["group"] == "gummies"]
    placebo = df1[df1["group"] == "placebo"]
    diffs = [abs(gummies[c].mean() - placebo[c].mean()) for c in GUMMY_OUTCOME_NAMES]
    assert max(diffs) < 0.06

    df2 = make_lifestyle_survey(n=10_000, n_vars=15, seed=42)
    corr = df2.corr().to_numpy().copy()
    np.fill_diagonal(corr, 0.0)
    assert np.max(np.abs(corr)) < 0.05

    df3 = make_jazz_and_exams(n=20_000, seed=42)
    slope = stats.linregress(df3["jazz_hours_per_week"], df3["exam_score"]).slope
    assert abs(slope) < 0.15

    df4 = make_twin_labs(true_d=0.4, n_per_group=20_000, seed_a=1, seed_b=2)
    for lab in ("Lab A", "Lab B"):
        sub = df4[df4["lab"] == lab]
        d_hat = (
            sub.loc[sub["group"] == "treatment", "outcome"].mean()
            - sub.loc[sub["group"] == "control", "outcome"].mean()
        )
        assert abs(d_hat - 0.4) < 0.05
