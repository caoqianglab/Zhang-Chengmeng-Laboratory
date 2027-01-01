"""Independent reference calculations for the original toolbox's new controls."""
import copy
import math
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"app"))
import methods
from toolkit_legacy import OPTIONS

GROUPS = "12,70,26,75\n21,55,11,65"
INPUTS = dict(
    precision=dict(proportion=.25, margin=.05, design_effect=1.3, loss=.2),
    agreement={"text":"1,3\n2,2\n3,4\n4,8\n6,5"},
    equivalence=dict(estimate=.07, margin=.2, se=.05, df=19),
    weights={"text":"1,1\n4,8\n6,9\n3,15\n2,4"},
    adjust={"text":".004\n.03\n.08\n.001"},
    mcnemar={"text":"20,16,8,27"},
    fisher={"text":"2,18\n6,10"},
    prediction_interval={"text":"0.25,0.15,0.1,10"},
    binary=dict(events_a=0,total_a=20,events_b=2,total_b=15),
    welch={"text":"45,7,32\n53,12,45"},
    selection={"text":"15,40,52\n21,41,48"},
    composition_gap={"text":GROUPS},
    mh={"text":GROUPS},
    rank_sum={"text":"A,1\nB,7\nA,3\nB,6\nA,4\nB,2\nA,2\nB,9\nA,8\nB,8"},
    standardize={"text":"12,70,26,75,0.4\n21,55,11,65,0.6"},
    paired_rates={"text":"25,7,15,27"},
    auc={"text":"1,1\n0,7\n1,3\n0,6\n1,4\n0,2\n1,2\n0,9\n1,8\n0,8"},
    trend={"text":"12,33\n20,40\n40,60"}
)

class LegacySettings(unittest.TestCase):
    def rows(self, key, **opts):
        return methods.handle(key, dict(INPUTS[key], options=opts))["table"][1:]

    def close(self, x, y):
        self.assertTrue(math.isclose(float(x), y, rel_tol=5.1e-5, abs_tol=1e-12), (x, y))

    def test_unmodified_defaults_and_all_options_both_languages(self):
        self.assertEqual(INPUTS.keys(), OPTIONS.keys())
        before = copy.deepcopy(INPUTS)
        for key, spec in OPTIONS.items():
            with self.subTest(key=key):
                data = INPUTS[key]
                self.assertFalse(set(data).intersection(k for k, *_ in spec))
                defaults = {name: default for name, _, _, default, _ in spec}
                self.assertEqual(methods.handle(key, data),
                                 methods.handle(key, dict(data, options=defaults)))
                for name, _, _, default, domain in spec:
                    values = [v[0] for v in domain] if isinstance(domain, list) else domain
                    for value in values:
                        if value == default:
                            continue
                        request = dict(data, options={name: value})
                        for zh in [True, False]:
                            r = methods.handle(key, request, zh)
                            self.assertTrue(r["note"] and r["method"] and r["title"])
                            self.assertTrue(all(len(row) == len(r["table"][0]) for row in r["table"]))
                            self.assertEqual(zh, bool(r.get("_localized")))
                            if zh:
                                self.assertRegex(r["title"], "[一-龥]")
                with self.assertRaises(ValueError):
                    methods.handle(key, dict(data, options={"typo": "test"}))
        self.assertEqual(INPUTS, before)

    def test_precision(self):
        n, invited, conservative = self.rows("precision", confidence=90)[0]
        z = stats.norm.ppf(.95)
        self.assertEqual(n, math.ceil(1.3*z*z*.25*.75/.05**2))
        self.assertEqual(invited, math.ceil(n*1.25))
        self.assertEqual(conservative, math.ceil(1.3*z*z*.25/.05**2))

    def test_capped_weights(self):
        label, mean, eff, error, lo, hi = self.rows("weights", cap=75, floor=25, confidence=90)[2]
        self.assertEqual(label, "Capped")
        w = np.array([4, 8, 9, 9, 4])
        y = np.array([1, 4, 6, 3, 2])
        mu = np.average(y, weights=w)
        se = np.std(w*(y-mu), ddof=1)/np.mean(w)/math.sqrt(5)
        self.close(mean, mu)
        self.close(eff, w.sum()**2/(w@w))
        self.close(error, se)
        self.close(hi, mu+stats.norm.ppf(.95)*se)

    def test_agreement_and_equivalence(self):
        mean, low, high, lower, upper = self.rows("agreement", coverage=90, confidence=99, difference="ab")[0]
        y = np.array([-2, 0, -1, -4, 1])
        self.close(mean, y.mean())
        self.close(low, stats.t.ppf(.005, 4, loc=y.mean(), scale=stats.sem(y)))
        self.close(upper, stats.norm.ppf(.95, loc=y.mean(), scale=y.std(ddof=1)))
        low, high, left, right, p = self.rows("equivalence", tost_alpha=.01)[0]
        self.close(high, stats.t.ppf(.99, 19, loc=.07, scale=.05))
        self.close(p, stats.t.cdf((.07-.2)/.05, 19))

    def test_adjustments(self):
        rows = self.rows("adjust", family="extended")
        by = stats.false_discovery_control([.004, .03, .08, .001], method="by")
        for row, expected, hoch in zip(rows, by, [.012, .06, .08, .004]):
            self.close(row[2], expected)
            self.close(row[3], hoch)

    def test_conditional_exact_tests(self):
        p = self.rows("fisher", alternative="less")[0][-1]
        self.close(p, stats.hypergeom.cdf(2, 28, 8, 18))
        p = self.rows("mcnemar", test="increase")[-1][-1]
        self.close(p, stats.binom.sf(15, 24, .5))
        p = self.rows("mcnemar", test="corrected")[-1][-1]
        self.close(p, stats.chi2.sf(49/24, 1))
        exact = methods.handle("mcnemar", dict(text="5,0,0,7", options={"test": "increase"}))
        self.assertEqual(exact["table"][-1][-1], "1")
        with self.assertRaises(ValueError):
            methods.handle("mcnemar", dict(text="5,1,0,7", options={"test": "chi"}))

    def test_prediction(self):
        for dist, q in [("z", stats.norm.ppf(.95)), ("t", stats.t.ppf(.95, 8))]:
            value = self.rows("prediction_interval", confidence=90, quantile=dist)[0][-1]
            self.close(value, math.exp(.25+q*math.sqrt(.0325)))

    def test_binary(self):
        rows = self.rows("binary", order="ba", correction=1.)
        self.close(rows[0][1], 2/15)
        self.close(rows[1][1], (3/17)/(1/22))
        self.close(rows[2][1], 3*21/14)

    def test_pooled_and_unequal_variance(self):
        for var in ["pooled", "unequal"]:
            row = self.rows("welch", variance=var, confidence=98)[0]
            ref = stats.ttest_ind_from_stats(45, 7, 32, 53, 12, 45, equal_var=(var == "pooled"))
            self.close(row[4], ref.statistic)
            self.close(row[6], ref.pvalue)

    def test_unchanged_group_labels_and_reversed_estimands(self):
        for key, r, c in [("composition_gap", 0, 7), ("selection", 0, 5),
                          ("standardize", 1, 3), ("rank_sum", 3, 1)]:
            self.close(self.rows(key, order="ba")[r][c], -float(self.rows(key)[r][c]))
        mh = self.rows("mh", order="ba")
        self.assertIn("B / A", mh[0][0])
        self.close(mh[0][1], 1/float(self.rows("mh")[0][1]))
        self.assertIn("B above A", self.rows("rank_sum", order="ba")[2][0])
        self.close(self.rows("standardize", target="a")[1][1], 100*33/125)
        self.close(self.rows("standardize", target="b", order="ba")[1][1], 100*37/140)
        self.assertEqual(self.rows("paired_rates", direction="reverse")[0][0], "Follow-up")
        self.close(self.rows("paired_rates", direction="reverse")[2][1], 8/74)
        self.close(self.rows("auc", score="low")[0][1], 1-float(self.rows("auc")[0][1]))

    def test_one_sided_trend(self):
        two_sided = float(self.rows("trend")[0][-1])
        self.close(self.rows("trend", alternative="greater")[0][-1], two_sided/2)
        self.close(self.rows("trend", alternative="less")[0][-1], 1-two_sided/2)

    def test_original_suppression_and_numeric_bounds(self):
        with self.assertRaises(ValueError):
            methods.handle("standardize", dict(text="1,50,12,30,2\n23,31,22,33,4", options={"target":"a"}))
        with self.assertRaises(ValueError):
            self.rows("precision", confidence="99.9000000000000000001")
        with self.assertRaises(ValueError):
            self.rows("auc", score="inferred")


if __name__ == "__main__":
    unittest.main()
