"""Independent checks of the public methods dispatcher for aggregate analyses."""
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations
import json
import math
import unittest

from scipy.stats import binomtest, chi2_contingency
from methods import handle


def summary(action, text):
    out = handle(action, {"text": text})
    json.dumps(out, allow_nan=False)
    width = len(out["table"][0])
    assert 1 <= width <= 8 and all(len(row) == width for row in out["table"])
    return out


def plausible_bases(events, percentage, cap):
    """Direct enumeration with decimal rounding, independent of interval inversion."""
    target = Decimal(percentage)
    return [n for n in range(max(events, 1), cap + 1)
            if (Decimal(events * 100) / n).quantize(target, rounding=ROUND_HALF_UP) == target]


def closed_bonferroni(pvals):
    """Holm via all intersection hypotheses, independent of a step-down loop."""
    adjusted = [0.0] * len(pvals)
    for size in range(1, len(pvals) + 1):
        for members in combinations(range(len(pvals)), size):
            local = min(1.0, size * min(pvals[i] for i in members))
            for i in members:
                adjusted[i] = max(local, adjusted[i])
    return adjusted


class CareTests(unittest.TestCase):
    def test_intersecting_bases_and_wilson(self):
        out = summary("care", "\ufeff31\t13\t7\t49\r\n")["table"][1:]
        pairs = [(13, 100), (13, 44), (31, 44), (7, 56), (44, 100)]
        self.assertEqual([tuple(row[1:3]) for row in out], pairs)
        for row, (events, total) in zip(out, pairs):
            ci = binomtest(events, total).proportion_ci(method="wilson")
            for shown, expected in zip(row[3:], [events / total, ci.low, ci.high]):
                self.assertAlmostEqual(float(shown), expected, delta=5e-5 * expected)

    def test_minimum_and_maximum_cells(self):
        for count in (5, 10**9):
            row = summary("care", ",".join([str(count)] * 4))["table"][1]
            self.assertEqual(row[1:3], [count, 4 * count])
            self.assertEqual(float(row[3]), .25)

    def test_hidden_cell_in_any_position_blocks_all_linked_margins(self):
        for i in range(4):
            for low in (0, 1, 4):
                cells = ["100"] * 4
                cells[i] = str(low)
                with self.subTest(i=i, low=low), self.assertRaises(ValueError):
                    summary("care", ",".join(cells))

    def test_malformed_or_inexact_counts(self):
        for text in ("", "5,5,5", "5,5,5,5,5", "5,5,5,5\n5,5,5,5",
                     "-1,5,5,5", "5,5,,5", "5,5,5,NaN", "5,5,5,1000000001",
                     "5,5,5,5.000000000000000001", "5,5,5,4.99999999999999999"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                summary("care", text)


class RoundingTests(unittest.TestCase):
    def test_precision_and_trailing_zeroes(self):
        rows = summary("rounding", "1,1%,200\n1,1.0,200\n1,1.00 %,200")["table"][1:]
        self.assertEqual([r[2] for r in rows], ["1", "1.0", "1.00"])
        self.assertEqual([r[4:] for r in rows], [
            [134, 67, 200, "Multiple"], [10, 96, 105, "Multiple"], [1, 100, 100, "Unique"]])

    def test_adjacent_half_steps_at_every_precision(self):
        # 100/8 = 12.5, 100/16 = 6.25, ..., 100/512 = 0.1953125.
        for places in range(7):
            n = 8 * 2**places
            mid = Decimal(100) / n
            step = Decimal(1).scaleb(-places)
            up = mid.quantize(step, rounding=ROUND_HALF_UP)
            lo = up - step
            rows = summary("rounding", f"1,{up},{n}\n1,{lo},{n}")["table"]
            with self.subTest(places=places):
                self.assertEqual(rows[1][6], n)
                self.assertEqual(rows[2][4], 0)
                self.assertEqual(rows[2][7], "Conflict")

    def test_direct_integer_search(self):
        fixtures = [(x, pct, 121) for x in (0, 1, 2, 3, 7, 13, 24, 50, 99, 120, 121)
                    for pct in ("0", "0.0", "0.000001", "1", "2.0", "3.33", "4", "8.333333",
                                "12", "13", "20.0", "25", "33.3", "50", "66.667", "75", "99", "100.0")]
        text = "\n".join(f"{x},{p},{cap}" for x, p, cap in fixtures)
        out = summary("rounding", text)["table"][1:]
        self.assertEqual(len(out), len(fixtures))
        for i, ((x, pct, cap), row) in enumerate(zip(fixtures, out), 1):
            matches = plausible_bases(x, pct, cap)
            with self.subTest(events=x, percentage=pct):
                self.assertEqual(row[:5], [i, x, pct, cap, len(matches)])
                if matches:
                    self.assertEqual(row[5:7], [matches[0], matches[-1]])
                    self.assertEqual(row[7], "Unique" if len(matches) == 1 else "Multiple")
                else:
                    self.assertEqual(row[7], "Conflict")
                    self.assertFalse(any(isinstance(v, (float, int)) for v in row[5:7]))

    def test_extreme_percentages_and_large_caps(self):
        cap = 9_999_999_999
        rows = summary("rounding", f"0,0.000000,{cap}\n1,0.000000,{cap}\n"
                                  "199,100,200\n199,99,200\n1,0,200\n1,0,201")["table"]
        self.assertEqual(rows[1][4:7], [cap, 1, cap])
        self.assertEqual(rows[2][4:7], [cap - 200_000_000, 200_000_001, cap])
        self.assertEqual(rows[3][4:7], [2, 199, 200])
        self.assertEqual(rows[4][4], 0)
        self.assertEqual(rows[5][4], 0)
        self.assertEqual(rows[6][4:7], [1, 201, 201])

    def test_row_limit_and_invalid_fields(self):
        self.assertEqual(len(summary("rounding", "1,50,2\n" * 500)["table"]), 501)
        bad_percentages = ("", " ", "%", "%%", "1%%", "12.0.", "3..2", "-1", "+1",
                           "1e2", "NaN", "Inf", "100.000001", "5.0000000", "5_0")
        bad_rows = ["1,50,2\n" * 501, "0,0,0", "1,100,0", "-1,50,2", "6,100,5",
                    "1.5,50,3", "1,50,2.0", "1,50,10000000000", "1,50", "1,50,2,3"]
        for text in bad_rows + [f"1,{value},100" for value in bad_percentages]:
            with self.subTest(prefix=text[:40]), self.assertRaises(ValueError):
                summary("rounding", text)


class OmnibusTests(unittest.TestCase):
    def test_global_statistic_residuals_and_closed_bonferroni(self):
        for groups in ([(14, 50), (81, 130), (42, 100), (17, 30), (13, 19)],
                       [(30, 100), (70, 100), (50, 100), (70, 100), (30, 100)],
                       [(52, 100), (51, 100), (47, 100)], [(14, 40), (23, 40)]):
            text = "\n".join(f"{events},{n}" for events, n in groups)
            report = summary("omnibus", text)
            metrics, data = report["metrics"], report["table"][1:]
            total = sum(n for _, n in groups)
            successes = sum(x for x, _ in groups)
            expected = chi2_contingency([[x, n-x] for x, n in groups], correction=False)
            with self.subTest(groups=groups):
                self.assertEqual([metrics["n"], metrics["events"], metrics["df"]],
                                 [total, successes, expected.dof])
                self.assertAlmostEqual(metrics["chi2"], expected.statistic, places=11)
                self.assertAlmostEqual(metrics["p"], expected.pvalue, places=12)
                self.assertAlmostEqual(metrics["v"], math.sqrt(expected.statistic / total), places=12)
                # Compare each group with all remaining observations via a pooled two-rate z.
                p = successes / total
                z = [(x/n - (successes-x)/(total-n)) / math.sqrt(p*(1-p)*(1/n+1/(total-n)))
                     for x, n in groups]
                adjusted = closed_bonferroni([math.erfc(abs(v)/math.sqrt(2)) for v in z])
                self.assertEqual(len(data), len(groups))
                for i, (row, (x, n)) in enumerate(zip(data, groups)):
                    self.assertEqual(row[:3], [i+1, x, n])
                    for shown, ref in zip(row[3:], (x/n, expected.expected_freq[i, 0], z[i], adjusted[i])):
                        self.assertAlmostEqual(float(shown), ref, delta=max(1e-14, 5e-5 * abs(ref)))

    def test_exact_expected_count_of_five_for_both_outcome_codes(self):
        # 25*(1-0.8) in floating point falls just below five.
        for text in ("5,25\n10,50", "20,25\n40,50", "5,10\n5,10"):
            with self.subTest(text=text):
                out = summary("omnibus", text)
                self.assertEqual(out["metrics"]["chi2"], 0)
                self.assertTrue(all(float(row[-1]) == 1 for row in out["table"][1:]))

    def test_expected_just_under_five(self):
        # Both observed cells pass the floor but the expected count misses it.
        for text in ("5,25\n9,50", "20,25\n41,50", "5,25\n199999999,1000000000",
                     "20,25\n800000001,1000000000"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                summary("omnibus", text)

    def test_extreme_totals_coding_symmetry_and_small_tail(self):
        a = summary("omnibus", "5,1000000000\n6,1000000000")
        b = summary("omnibus", "999999995,1000000000\n999999994,1000000000")
        self.assertAlmostEqual(a["metrics"]["chi2"], b["metrics"]["chi2"], 12)
        out = summary("omnibus", "5,1000000000\n999999995,1000000000")
        self.assertIn("<1e-300", out["method"])
        self.assertEqual([r[-1] for r in out["table"][1:]], ["<1e-300"] * 2)

    def test_privacy_malformed_and_group_limit(self):
        self.assertEqual(summary("omnibus", "5,10\n" * 100)["metrics"]["df"], 99)
        for text in ("5,10\n" * 101, "5,10", "5,10\n4,10", "5,10\n6,10",
                     "5,10\n-1,10", "5,10\n50,10", "5,10\n5.000000000000001,10",
                     "5,10\n6,11.000000000000000001", "5,10\n5,1000000001", "5,10\n,10"):
            with self.subTest(text=text[:25]), self.assertRaises(ValueError):
                summary("omnibus", text)


if __name__ == "__main__":
    unittest.main()

