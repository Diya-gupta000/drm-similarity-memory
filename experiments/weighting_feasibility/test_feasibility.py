"""Leakage and constraint tests for the isolated feasibility harness."""

import unittest

import numpy as np

from experiments.weighting_feasibility.run_feasibility import (
    fixed_weight_loo_predictions,
    optimize_weights,
    standardize,
)


class FeasibilityTests(unittest.TestCase):
    def test_standardization_ignores_held_out_value(self) -> None:
        train = np.array([[1.0], [2.0], [3.0]])
        _, first = standardize(train, np.array([[4.0]]))
        _, extreme = standardize(train, np.array([[4000.0]]))
        self.assertAlmostEqual(first[0, 0], (4.0 - 2.0) / np.std(train[:, 0]))
        self.assertAlmostEqual(extreme[0, 0], (4000.0 - 2.0) / np.std(train[:, 0]))

    def test_loo_prediction_does_not_use_held_out_outcome(self) -> None:
        x = np.arange(8.0).reshape(-1, 1)
        y = np.arange(8.0)
        original = fixed_weight_loo_predictions(x, y, np.ones(1))[0]
        changed = y.copy()
        changed[0] = 1_000_000.0
        modified = fixed_weight_loo_predictions(x, changed, np.ones(1))[0]
        self.assertAlmostEqual(original, modified)

    def test_optimizer_returns_simplex_weights(self) -> None:
        rng = np.random.default_rng(3)
        x = rng.normal(size=(12, 3))
        y = x[:, 0] + rng.normal(scale=0.1, size=12)
        weights, success, _ = optimize_weights(x, y)
        self.assertTrue(success)
        self.assertTrue(np.all(weights >= 0))
        self.assertAlmostEqual(weights.sum(), 1.0)


if __name__ == "__main__":
    unittest.main()
