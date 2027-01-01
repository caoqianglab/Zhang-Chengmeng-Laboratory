"""Arithmetic, provenance and edge cases for simulated pretests."""
from copy import deepcopy
import json
import unittest

import numpy as np

from pilot_metrics import summarize


def scale_data(scores, k=None):
    k = k if k is not None else len(scores[0])
    questions = [dict(id=f"Q{i+1}", type="scale", text="Item", options=list("12345"))
                 for i in range(k)]
    responses = [dict(id=f"P{i+1:03}", answers={q["id"]: v for q, v in zip(questions, row)})
                 for i, row in enumerate(scores)]
    return dict(lang="en", questions=questions, responses=responses)


def summary(data):
    # Fail at the point of introduction if NumPy objects, NaN or infinity
    # would prevent the client or a strict JSON parser reading the summary.
    return json.loads(json.dumps(summarize(data), allow_nan=False))


class ScaleArithmetic(unittest.TestCase):
    def test_four_scored_items(self):
        x = [[1, 2, 3, 1], [2, 1, 2, 2], [3, 3, 3, 3], [4, 5, 4, 4], [5, 4, 5, 5]]
        data = scale_data(x)
        sc = summary(data)["scales"][0]
        self.assertEqual(sc["n"], 5)
        self.assertAlmostEqual(sc["alpha"], 0.9523809523809526)
        self.assertAlmostEqual(sc["alpha_standardized"], 0.9575427518435822)
        self.assertAlmostEqual(sc["diagnostics"][0]["item_rest"], 0.9399125399855488)
        self.assertAlmostEqual(sc["diagnostics"][0]["alpha_deleted"], 0.9202453987730062)
        self.assertAlmostEqual(sc["split_r"], 0.958706236059213)
        self.assertAlmostEqual(sc["spearman_brown"], 0.9789178371005408)
        self.assertEqual(sc["status"], "small")
        self.assertIsNone(sc["parallel"])

    def test_odd_scale_against_independent_variance_calculation(self):
        x = np.random.default_rng(521).integers(1, 6, size=(64, 7))

        def alpha(matrix):
            k = matrix.shape[1]
            ratio = matrix.var(axis=0).sum() / matrix.sum(axis=1).var()
            return (1 - ratio) * k / (k - 1)

        sc = summary(scale_data(x.tolist()))["scales"][0]
        self.assertAlmostEqual(sc["alpha"], alpha(x))
        self.assertAlmostEqual(sc["alpha_standardized"], alpha(x / x.std(axis=0)))
        for j, item in enumerate(sc["diagnostics"]):
            rest = np.delete(x, j, axis=1)
            self.assertAlmostEqual(item["alpha_deleted"], alpha(rest))
            self.assertAlmostEqual(item["item_rest"], np.corrcoef(x[:, j], rest.sum(axis=1))[0, 1])
        self.assertIsNone(sc["spearman_brown"])
        self.assertAlmostEqual(sc["split_r"], np.corrcoef(x[:, ::2].sum(1), x[:, 1::2].sum(1))[0, 1])

    def test_structural_screen_reproducible_and_order_independent(self):
        x = [[i % 5 + 1, i % 5 + 1 if i % 4 else 5 - i % 5, i % 3 + 1] for i in range(40)]
        sc = summary(scale_data(x))["scales"][0]
        self.assertEqual(sc["status"], "ok")
        self.assertAlmostEqual(sc["kmo"], 0.5008477600350522)
        pa = sc["parallel"]
        self.assertEqual((pa["permutations"], pa["seed"]), (199, 3719))
        np.testing.assert_allclose(pa["observed"], [1.50184675, 0.99815325, 0.5])
        self.assertEqual(len(pa["threshold"]), 3)
        self.assertEqual(sc, summary(scale_data(x[::-1]))["scales"][0])

    def test_zero_total_and_reversal(self):
        data = scale_data([[1, 5], [2, 4], [4, 2], [5, 1]])
        sc = summary(data)["scales"][0]
        self.assertIsNone(sc["alpha"])
        self.assertIsNone(sc["alpha_standardized"])
        self.assertEqual(sc["split_r"], -1.0)
        self.assertIsNone(sc["spearman_brown"])
        self.assertEqual(sc["diagnostics"][0], dict(id="Q1", item_rest=-1.0, alpha_deleted=None))
        data["questions"][1]["reverse"] = True
        sc = summary(data)["scales"][0]
        for key in ("alpha", "alpha_standardized", "spearman_brown", "split_r"):
            self.assertEqual(sc[key], 1.0)
        negative = summary(scale_data([[1, 5], [2, 4], [4, 2], [5, 2]]))
        self.assertLess(negative["scales"][0]["alpha"], 0)
        self.assertTrue(any("Negative" in note for note in negative["notes"]))

    def test_degenerate_structures(self):
        for x, status in [
                ([[1, 1, 1]] * 24, "constant"),
                ([[1, 2, 3], [3, 2, 4]] * 12, "constant"),
                ([[1, 1, 1], [2, 2, 3], [3, 3, 1]] * 8, "singular")]:
            sc = summary(scale_data(x))["scales"][0]
            self.assertEqual(sc["status"], status)
            self.assertIsNone(sc["kmo"])
            self.assertIsNone(sc["parallel"])
            if status == "constant":
                self.assertTrue(sc["constant"])
                self.assertIsNone(sc["alpha_standardized"])
        x = np.random.default_rng(13).integers(1, 6, size=(80, 31))
        sc = summary(scale_data(x.tolist()))["scales"][0]
        self.assertEqual(sc["status"], "wide")
        self.assertIsNone(sc["parallel"])
        self.assertTrue(0 <= sc["kmo"] <= 1)

    def test_explicit_exclusions_and_rank_coding(self):
        choices = ["不适用", "0", "2", "5", "99. Prefer not to answer"]
        data = scale_data([[s] for s in ("0", "0", "5", choices[0], choices[-1], "", "bad")])
        data["questions"][0].update(options=choices, reverse=True)
        it = summary(data)["items"][0]
        self.assertEqual([op["score"] for op in it["options"]], [None, 3, 2, 1, None])
        self.assertEqual([op["count"] for op in it["options"]], [1, 2, 0, 1, 1])
        self.assertEqual(it["options"][1]["fraction"], 0.4)
        self.assertEqual((it["valid"], it["missing"], it["invalid"]), (5, 1, 1))
        self.assertEqual((it["nonresponse"], it["scored"]), (2, 3))
        self.assertEqual((it["floor"], it["ceiling"], it["missing_rate"]), (1/3, 2/3, 1/7))

    def test_missingness_per_construct(self):
        data = scale_data([[1, 2, 3, 4], [2, 3, 4, 5], [3, "", 5, 1], [4, 5, None, 2], [5, 1, None, 3]])
        for q, name in zip(data["questions"], ["A ", "A", "B", "B"]):
            q["construct"] = name
        a, b = summary(data)["scales"]
        self.assertEqual((a["construct"], a["items"], a["n"]), ("A", ["Q1", "Q2"], 4))
        self.assertEqual((b["construct"], b["items"], b["n"]), ("B", ["Q3", "Q4"], 3))
        self.assertAlmostEqual(b["alpha"], -18/7)
        self.assertNotEqual(a["alpha"], b["alpha"])

    def test_zero_or_few_forms_do_not_produce_coefficients(self):
        for rows in ([], [[1, 2]], [[1, 2], [2, 4]], [[None, None]] * 22):
            result = summary(scale_data(rows, 2))
            sc = result["scales"][0]
            self.assertIsNone(sc["alpha"])
            self.assertEqual(sc["status"], "insufficient")
            self.assertEqual(result["similarity"]["exact"], 0)
            if not rows:
                self.assertIsNone(result["items"][0]["missing_rate"])
                self.assertIsNone(result["items"][0]["options"][0]["fraction"])


class FormDiagnostics(unittest.TestCase):
    def test_multiple_choice_and_open_answers(self):
        private = "The response content remains outside the summary."
        data = scale_data([["A；B", private], [["B", "A"], private + "  "],
                           ["B;B", "other"], [["A", "bad"], ""], [[], "other"]])
        first, second = data["questions"]
        first.update(type="multi", options=["A", "B", "C"])
        second.update(type="text", options=[])
        result = summary(data)
        self.assertEqual(result["scales"], [])
        it = result["items"][0]
        self.assertEqual((it["valid"], it["invalid"], it["missing"]), (3, 1, 1))
        self.assertEqual([op["count"] for op in it["options"]], [2, 3, 0])
        self.assertIsNone(it["floor"])
        self.assertNotIn(private, json.dumps(result))
        self.assertEqual(result["similarity"]["pairs"], [
            dict(a="P001", b="P002", matched=2, compared=2, exact=True)])

    def test_response_similarity_requires_substantive_overlap(self):
        x = [[1]*10, [1]*9 + [2], [1]*9 + [""], [1]*9 + ["N/A"], [1]*9 + ["N/A"]]
        data = scale_data(x)
        data["questions"][-1]["options"].append("N/A")
        sim = summary(data)["similarity"]
        self.assertEqual((sim["exact"], sim["near"], sim["possible"]), (0, 1, 10))
        self.assertEqual(sim["pairs"], [dict(a="P001", b="P002", matched=9, compared=10, exact=False)])
        low = summary(scale_data([[1]*10 + [""]*2] * 2))["similarity"]
        self.assertEqual(low["pairs"], [])

    def test_maximum_size_and_duplicate_reporting_limit(self):
        data = scale_data([[1]*200]*200)
        result = summary(data)
        sim = result["similarity"]
        self.assertEqual((sim["possible"], sim["exact"], sim["near"]), (19900, 19900, 0))
        self.assertEqual(len(sim["pairs"]), 200)
        self.assertEqual(len(result["items"]), 200)

    def test_language_and_display_contract(self):
        data = scale_data([[1, 1], [1, 3], [1, 5]])
        source = deepcopy(data)
        en = summary(data)
        self.assertEqual(data, source)
        cn = summary(dict(data, lang="zh"))
        for key in ("items", "scales", "similarity"):
            self.assertEqual(en[key], cn[key])
        self.assertIn("Synthetic", en["notes"][0])
        self.assertIn("合成", cn["notes"][0])
        self.assertIn("信效度", cn["notes"][0])
        for result in (en, cn):
            self.assertTrue(result["synthetic"])
            self.assertTrue(result["sections"])
            for section in result["sections"]:
                self.assertTrue(section["title"] and section["note"])
                self.assertTrue(section["rows"])
                for row in section["rows"]:
                    self.assertEqual(len(row), len(section["columns"]))
                    self.assertTrue(all(isinstance(v, (str, int, float)) for v in row))

    def test_input_guards(self):
        data = scale_data([[1, 2], [2, 3]])
        for invalid in [None, {}, scale_data([], 201), scale_data([[1]]*201),
                        dict(data, responses=[data["responses"][0]]*2),
                        dict(data, questions=[data["questions"][0]]*2)]:
            with self.assertRaises(ValueError):
                summarize(invalid)
        for fields in [dict(options=["1", " 1"]), dict(reverse="true"), dict(type="unknown"),
                       dict(options=list(range(51)))]:
            bad = deepcopy(data)
            bad["questions"][0].update(fields)
            with self.assertRaises(ValueError):
                summarize(bad)


if __name__ == "__main__":
    unittest.main()
