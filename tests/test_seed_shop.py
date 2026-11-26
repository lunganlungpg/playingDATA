"""Tests for transparent seed shopping and NumPy stream drift resilience."""

from __future__ import annotations

import warnings

import numpy as np
import pytest

from src.torture_chamber import (
    CONFESSION_SEEDS,
    SEEDS_SHOPPED_WITH,
    get_confession_seed,
    seed_shop,
    story_spec,
)


def test_seed_shop_returns_first_matching_seed_and_raises_when_missing() -> None:
    report = seed_shop(lambda s: s >= 17, start=10, max_tries=20)
    assert report.seed == 17
    assert report.tries == 8

    with pytest.raises(RuntimeError, match="No qualifying seed found"):
        seed_shop(lambda _s: False, start=0, max_tries=5)


def test_stored_seeds_match_or_reshop_with_warning() -> None:
    if np.__version__ == SEEDS_SHOPPED_WITH["numpy"]:
        for name, expected_seed in CONFESSION_SEEDS.items():
            start, pred = story_spec(name)
            fresh = seed_shop(pred, start=start, max_tries=20_000)
            assert fresh.seed == expected_seed
    else:
        warnings.warn(
            f"Installed NumPy ({np.__version__}) differs from SEEDS_SHOPPED_WITH "
            f"({SEEDS_SHOPPED_WITH['numpy']}); checking runtime re-shopping fallback.",
            UserWarning,
            stacklevel=1,
        )
        for name in CONFESSION_SEEDS:
            _start, pred = story_spec(name)
            resolved = get_confession_seed(name)
            assert pred(resolved)
