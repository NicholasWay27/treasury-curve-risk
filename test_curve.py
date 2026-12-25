import json
import unittest
import numpy as np
from run import ROOT, analyze, fit, load, residuals


class CurveChecks(unittest.TestCase):
    def test_units_and_split(self):
        dates, x = load()
        self.assertEqual(len(dates), 997)
        self.assertEqual(str(dates[748]), "2025-01-02")
        # January 3 to 4, 2022. Two-year yield falls from 0.78% to 0.77%.
        np.testing.assert_allclose(x[0], [-2, -1, -2, 0, 2, 3, 5, 6], atol=1e-10)

    def test_reconstruction(self):
        _, x = load()
        c, basis, shares = fit(x[:748])
        np.testing.assert_allclose(basis @ basis.T, np.eye(8), atol=1e-10)
        self.assertAlmostEqual(sum(shares), 1)
        np.testing.assert_allclose(residuals(x[748:], c, basis), 0, atol=1e-10)

    def test_held_out_data_cannot_change_axes(self):
        dates, x = load()
        saved = json.loads((ROOT/"results.json").read_text())
        self.assertEqual(analyze(dates, x)["models"], saved["models"])
        x[748:] *= 2
        self.assertEqual(analyze(dates, x)["loadings"], saved["loadings"])

    def test_parallel_benchmark(self):
        _, x = load()
        centered = x - x[:748].mean(0)
        expected = centered - centered.mean(1, keepdims=True)
        np.testing.assert_allclose(residuals(x, x[:748].mean(0), np.ones((1,8))/np.sqrt(8)),
                                   expected, atol=1e-10)
