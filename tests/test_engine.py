import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from engine import analyze


class WeightTests(unittest.TestCase):
    def setUp(self):
        self.request = json.loads((ROOT / "examples/housing-choice.json").read_text())

    def test_reversal(self):
        pairs = analyze(self.request)["comparisons"]
        self.assertEqual([p["minimum_margin"] for p in pairs], [-24000000, -24000000])

    def test_fixed_tie(self):
        self.request["weight_bounds"] = {"commute": [5000, 5000], "space": [5000, 5000]}
        self.assertEqual(analyze(self.request)["alternatives"]["central"]["status"], "guaranteed_co_winner")

    def test_infeasible_and_reversed(self):
        for bad in ([[6000, 9000], [5000, 9000]], [[0, 2000], [0, 2000]], [[5000, 4000], [0, 6000]]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                self.request["weight_bounds"] = dict(zip(("commute", "space"), bad))
                analyze(self.request)

    def test_missing_criterion(self):
        del self.request["scores"]["central"]["commute"]
        with self.assertRaises(ValueError):
            analyze(self.request)

    def test_boolean_score(self):
        self.request["scores"]["central"]["space"] = True
        with self.assertRaises(ValueError):
            analyze(self.request)

    def test_identifier_as_data(self):
        self.request["scores"]["$(echo hi)"] = self.request["scores"].pop("central")
        with self.assertRaises(ValueError):
            analyze(self.request)
