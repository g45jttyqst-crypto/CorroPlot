import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from corroplot import plot_curves, read_curve


class CurveTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.source = Path(folder.name) / "scan.txt"
        self.source.write_text("-2 1\n-1 2\n0 3\n1 4\n2 5\n")

    def test_branches_use_signed_density(self):
        x, y = read_curve(self.source, "cathodic")
        np.testing.assert_equal(x, [2, 1, np.nan, np.nan, np.nan])
        np.testing.assert_equal(y, [1, 2, 3, 4, 5])
        x, _ = read_curve(self.source, "anodic")
        np.testing.assert_equal(x, [np.nan, np.nan, np.nan, 1, 2])

    def test_transient_axes(self):
        self.source.write_text("0 -1\n1 2\n")
        for mode, label in [("potentiostatic", "Current density"), ("galvanostatic", "Ag/AgCl")]:
            axes = plot_curves([self.source], mode, "Ag/AgCl").axes[0]
            self.assertIn(label, axes.get_ylabel())
            np.testing.assert_equal(axes.lines[0].get_ydata(), [-1, 2])

    def test_reject_invalid_data(self):
        for data in ("1 2\n", "1 nan\n2 3\n", "1 2 3\n2 3 4\n", "-1 1\n-2 2\n"):
            self.source.write_text(data)
            with self.assertRaises(ValueError):
                read_curve(self.source, "anodic")
