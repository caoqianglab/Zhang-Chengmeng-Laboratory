"""Aggregate, entirely synthetic counterexamples and reference calculations."""
import json
import math
import sys
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from scipy.stats import binomtest, chi2_contingency

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import advanced_access


def run(key, text):
    out = advanced_access.handle(key, {"text": text})
    json.dumps(out, allow_nan=False)
    widths = {len(row) for row in out["table"]}
    if len(widths) != 1 or not 1 <= widths.pop() <= 8:
        raise AssertionError("Irregular table")
    return out["table"][1:]


def fixed(n, m, t):
    """Unnormalized counts of allocations of t events over groups of sizes n and m."""
    return {k: math.comb(n, k)*math.comb(m, t-k)
            for k in range(max(0, t-m), min(n, t)+1)}


class AdvancedAccess(unittest.TestCase):
    def close(self, actual, expected):
        self.assertTrue(math.isclose(float(actual), float(expected), rel_tol=5e-5, abs_tol=1e-12),
                        (actual, expected))

    def test_fisher_by_enumeration(self):
        r = run("fisher", "1,10\n11,14")
        count = fixed(10, 14, 12)
        p = F(sum(v for v in count.values() if v <= count[1]), sum(count.values()))
        self.close(r[4][4], p)
        self.close(r[2][1], 100*(F(1, 10)-F(11, 14)))
        chi, p, *_ = chi2_contingency([[1, 9], [11, 3]], correction=False)
        self.close(r[5][1], chi)
        self.close(r[5][4], p)
        # Solve the inverse problem by checking three exact finite polynomials.
        for j, f, target in [(1, lambda k: k, 1), (2, lambda k: k >= 1, .025),
                             (3, lambda k: k <= 1, .025)]:
            odds = float(r[3][j])
            w = {k: v*odds**k for k, v in count.items()}
            self.close(sum(v*f(k) for k, v in w.items())/sum(w.values()), target)

    def test_fisher_separation_and_ties(self):
        r = run("fisher", "0,5\n5,5")
        swap = run("fisher", "5,5\n0,5")
        self.assertEqual(r[3][1:3], ["0", "0"])
        self.assertEqual(swap[3][1:4:2], ["∞", "∞"])
        self.close(float(r[3][3])*float(swap[3][2]), 1)
        self.close(r[4][4], 2/math.comb(10, 5))
        self.assertEqual(swap[4], r[4])
        r = run("fisher", "3,6\n3,6")
        self.assertEqual((r[2][1], r[3][1], r[4][4]), ("0", "1", "1"))
        self.assertEqual(run("fisher", "0,1000\n1000,1000")[4][4], "<1e-300")

    def test_lower_support_above_zero(self):
        r = run("fisher", "9,10\n8,10")
        flip = run("fisher", "1,10\n2,10")
        self.assertEqual(r[4], flip[4])
        self.close(r[3][2], 1/float(flip[3][3]))
        self.close(r[3][3], 1/float(flip[3][2]))

    def test_mh_score_by_all_allocations(self):
        r = run("mh", "12,40,6,35\n8,30,7,45")
        self.close(r[0][1], F(12*29 + 8*38, 28*6 + 22*7))
        x = fixed(40, 35, 18)
        y = fixed(30, 45, 15)
        w = [(a+b, u*v) for a, u in x.items() for b, v in y.items()]
        n = sum(v for _, v in w)
        mu = F(sum(k*v for k, v in w), n)
        var = sum((k-mu)**2*v for k, v in w)/n
        self.close(r[3][1], 20-mu)
        self.close(r[4][1], var)
        self.close(r[2][1], (20-mu)**2/var)
        self.close(r[2][4], math.erfc((20-mu)/math.sqrt(2*var)))
        # Evaluate variance with integer cross-products over equal total sizes.
        R, S = 12*29+8*38, 28*6+22*7
        numerator = 0
        for a, b, c, d in [(12, 28, 6, 29), (8, 22, 7, 38)]:
            numerator += (a*d*S+b*c*R)*((a+d)*S+(b+c)*R)
        self.close(r[1][1], math.sqrt(numerator/(2*R**2*S**2)))

    def test_mh_identical_strata_and_boundaries(self):
        # Repeated identical tables reduce to a pooled log-Wald variance.
        r = run("mh", "5,13,4,10\n"*3)
        sd = math.sqrt((1/5+1/8+1/4+1/6)/3)
        self.close(r[1][1], sd)
        self.close(r[0][2], (30/32)*math.exp(-1.95996398454*sd))
        self.close(r[0][3], (30/32)*math.exp(1.95996398454*sd))
        self.assertEqual(r, run("mh", "5,13,4,10\n"*3+"0,10,0,10\n10,10,10,10"))
        self.assertEqual(run("mh", "5,5,0,5\n"*2)[0][1:4], ["∞", "Undefined", "Undefined"])
        self.assertEqual(run("mh", "0,5,5,5\n"*2)[0][1], "0")

    def test_kitagawa_two_counterfactual_paths(self):
        r = run("composition_gap", "15,20,18,30\n8,40,6,20")
        aa, bb = F(23, 60), F(24, 50)
        ab = (F(15, 20)*30 + F(8, 40)*20)/50
        ba = (F(18, 30)*20 + F(6, 20)*40)/60
        self.close(r[0][5], 50*((aa-ba)+(ab-bb)))
        self.close(r[0][6], 50*((aa-ab)+(ba-bb)))
        self.close(r[0][7], 100*(aa-bb))
        swapped = run("composition_gap", "18,30,15,20\n6,20,8,40")
        for left, right in zip(r, swapped):
            for u, v in zip(left[5:], right[5:]):
                self.close(u, -float(v))
        self.assertEqual(run("composition_gap", "1,2,1,2\n2,4,3,6")[0][5:], ["0"]*3)

    def test_cascade_score_intervals_and_denominators(self):
        r = run("cascade", "100\n75\n55\n40")
        self.assertEqual([v[2] for v in r[1:]], [25, 20, 15])
        self.close(r[3][4], 4000/55)
        self.close(r[3][6], 40)
        for col, denominator in [(5, 55), (7, 100)]:
            ci = binomtest(40, denominator).proportion_ci(method="wilson")
            for val, reference in zip(r[3][col].split(" to "), ci):
                self.close(val, reference*100)
        r = run("cascade", "10\n10\n5\n0\n0")
        self.assertEqual(r[1][4], "100")
        self.assertEqual(r[-1][4], "Undefined")
        self.assertEqual(r[-1][6], "0")

    def test_cascade_complementary_protection(self):
        for text in ("100\n99", "100\n4", "12\n7\n4", "4\n4"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError, "withheld"):
                run("cascade", text)

    def test_selection_brute_force_and_strict_ties(self):
        for a, n, N, b, m, M in [(30, 60, 80, 20, 50, 75), (0, 0, 7, 0, 0, 5),
                                    (2, 5, 5, 1, 4, 5), (2, 3, 5, 2, 5, 5), (3, 5, 5, 2, 5, 5)]:
            r = run("selection", f"{a},{n},{N}\n{b},{m},{M}")
            gaps = {(x, y): 100*(F(a+x, N)-F(b+y, M))
                    for x, y in product(range(N-n+1), range(M-m+1))}
            self.close(r[1][5], min(gaps.values()))
            self.close(r[2][5], max(gaps.values()))
            for row in r:
                if row[0] == "First A > B":
                    k = min((x for (x, y), v in gaps.items() if y == row[2] and v > 0), default=None)
                    self.assertEqual(k, None if row[-1] == "Unattainable" else row[1])
                if row[0] == "First B > A":
                    k = min((y for (x, y), v in gaps.items() if x == row[1] and v < 0), default=None)
                    self.assertEqual(k, None if row[-1] == "Unattainable" else row[2])
        self.assertEqual(run("selection", "0,0,10\n1,2,4")[0][-1], "Undefined")

    def test_input_rejections(self):
        cases = {"fisher": ["1,10", "0,0\n2,10", "0,5\n0,7", "1,1\n1,1", "1,5\n2,4\n1,7",
                            "1.000000000000000001,2\n1,3", "2,1\n3,5", "1,1000000001\n2,4",
                            "200000,400000\n200000,500000"],
                 "mh": ["1,2,3,4", "0,5,0,6\n5,5,7,7", "1,0,3,4\n1,2,4,5"],
                 "composition_gap": ["1,2,3,4\n1,2,0,0", "2,-1,3,7\n4,5,6,7"],
                 "cascade": ["13", "0\n0", "5\n10", "10\n7.5"],
                 "selection": ["2,1,5\n1,3,4", "0,2,1\n1,3,4", "0,0,0\n1,3,5", "1,2,3\n,,"]}
        for action, values in cases.items():
            for text in values:
                with self.subTest(key=action, text=text), self.assertRaises(ValueError):
                    run(action, text)
        self.assertEqual(run("fisher", "1,10\n11,14"), run("fisher", "\ufeff1\t10\r11\t14"))
        with self.assertRaises(ValueError):
            advanced_access.handle("mh", None)
        with self.assertRaises(ValueError):
            advanced_access.handle("unrecognized", {})


if __name__ == "__main__":
    unittest.main()

