import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ads_analysis import z_test  # noqa: E402
from bayesian_tests import posterior  # noqa: E402


def test_z_test_identical_groups_not_significant():
    _, _, z, p = z_test(30, 1000, 30, 1000)
    assert z == 0 and p == 1


def test_z_test_detects_large_difference():
    _, _, _, p = z_test(80, 1000, 30, 1000)
    assert p < 0.001


def test_posterior_mean_close_to_observed_rate_with_lots_of_data():
    d = posterior(500, 10_000, np.random.default_rng(0))
    assert abs(d.mean() - 0.05) < 0.002
