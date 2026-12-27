"""Boundary and invariance checks for aggregate inference and measurement."""
import math
from decimal import Decimal
import unittest

from methods import fmt, handle


def analyse(action, text):
    return handle(action, {"text": text})


class AnalysisPrecision(unittest.TestCase):
    def test_large_fixed_offset_preserves_icc_consistency(self):
        step = Decimal("0.000001")
        base = Decimal("1e11")
        raw = "\n".join(f"{step*j},{base+step*j}" for j in range(10))
        rows = analyse("reliability_icc", raw)["table"]
        for row in (rows[2], rows[4]):
            self.assertEqual(row[1:], ["1", "1", "1", 2000])
        # Interaction is zero. R = 2 Var(target), C/n = offset²/2.
        target = 2 * (55/6) * float(step)**2
        expected = target / (target+float(base)**2)
        self.assertTrue(math.isclose(float(rows[1][1]), expected, rel_tol=3e-5))

    def test_bootstrap_discards_identical_target_resamples(self):
        rows = analyse("reliability_icc", "0,2\n"*9+"1,3")["table"]
        self.assertEqual(len({row[4] for row in rows[1:]}), 1)
        for row in rows[1:]:
            self.assertLess(row[4], 1800)
            self.assertEqual(row[2:4], ["—", "—"])

    def test_icc_undefined_average_matches_documented_symbol(self):
        raw = "\n".join(f"{j},{9-j}" for j in range(10))
        row = analyse("reliability_icc", raw)["table"][4]
        self.assertEqual(row[1:4], ["—", "—", "—"])

    def test_newcombe_equivalence_invariant_to_event_coding(self):
        # Complementing both outcomes reflects the interval about zero.
        def limits(a,b):
            raw = f"{a},1000000000,{b},1000000000,8.4431104e-9"
            return analyse("agreement_limits", raw)["table"][1]
        rare, common = limits(5,7), limits(999999995,999999993)
        self.assertEqual(Decimal(rare[1]), -Decimal(common[2]))
        self.assertEqual(Decimal(rare[2]), -Decimal(common[1]))
        self.assertEqual(rare[-1], "Not established")
        self.assertEqual(common[-1], rare[-1])

    def test_valid_decimal_margin_below_one(self):
        raw = "45,100,43,100,0.99999999999999999999"
        self.assertEqual(analyse("agreement_limits", raw)["table"][1][-1], "Yes")

    def test_close_paired_equivalence_limits(self):
        for margin, passes in (("0.680585", False), ("0.680586", True)):
            result = analyse("paired_tost", "30,10,2,10.2,2,.7,"+margin)
            row = result["table"][1]
            self.assertIn("±"+margin, result["method"])
            self.assertEqual(Decimal(row[4]) < Decimal(margin), passes)
            self.assertEqual(float(row[-1]) < .05, passes)
            self.assertEqual("Equivalence supported" in result["method"], passes)

    def test_rare_complement_retains_nonzero_uncertainty(self):
        row = analyse("paired_rates", "1000000000,5,5,1000000000")["table"][4]
        phi, lo, hi = map(float,row[1:])
        self.assertTrue(lo < phi < hi < 1)
        self.assertAlmostEqual(phi, (1e9-5)/(1e9+5), places=11)
        raw = "999999994,1000000000\n999999995,1000000000\n999999995,1000000000"
        rows = analyse("equity_index", raw)["table"]
        self.assertTrue(float(rows[1][1]) < float(rows[2][1]) < 1)
        self.assertGreater(float(rows[4][1]), 1)

    def test_roundoff_and_true_near_boundary_values(self):
        self.assertEqual(fmt(1+math.ulp(1.0)), "1")
        for x in (-1+1e-9, 1-1e-9, 1+1e-9, 1-1e-14):
            self.assertEqual(float(fmt(x)), x)


if __name__ == "__main__":
    unittest.main()
