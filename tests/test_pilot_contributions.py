"""Contribution checks preserve the original shared-item comparisons."""
from copy import deepcopy
import json
import unittest

from pilot_metrics import summarize


def form(rows, lang="en"):
    questions = [dict(id=f"Q{i+1}", type="single", options=["A", "B", "Skip"])
                 for i in range(len(rows[0]))]
    answers = [dict(id=f"P{j+1:03d}", answers={q["id"]: v for q, v in zip(questions, row)})
               for j, row in enumerate(rows)]
    return dict(lang=lang, questions=questions, responses=answers)


def shared(data):
    return summarize(data)["similarity"]["shared"]


class ContributionTests(unittest.TestCase):
    def test_keeps_original_pairs_and_subtracts_only_jointly_answered_items(self):
        # Q1 is shared and concentrated. Q2 is concentrated but the first
        # profile skipped it. Q3–Q7 each split 3:3 or 4:2.
        data = form([["A", "Skip", "A", "A", "A", "A", "A"],
                     ["A", "B", "A", "A", "A", "A", "B"],
                     *[["A", "B", "B", "B", "B", "B", "A"]] * 3,
                     ["B", "B", "A", "A", "A", "A", "B"]])
        original = deepcopy(data)
        result = shared(data)
        self.assertEqual(original, data)
        self.assertEqual(result["concentrated_items"], ["Q1", "Q2"])
        p = next(p for p in result["pairs"] if (p["a"], p["b"]) == ("P001", "P002"))
        self.assertEqual(p, dict(a="P001", b="P002", compared=6, matched=5, fraction=5/6,
                                 concentrated_compared=1, concentrated_matched=1,
                                 other_compared=5, other_matched=4, other_fraction=.8))
        self.assertTrue(all(x["fraction"] >= .8 for x in result["pairs"]))
        self.assertEqual(result, shared(dict(data, lang="zh-CN")))
        self.assertEqual(result, shared(dict(data, responses=data["responses"][::-1])))

    def test_no_percentage_with_fewer_than_five_remaining_items(self):
        data = form(["AAAAA", "AAAAA", "ABBBB", "ABBBB", "ABBBB"])
        for lang, title, insufficient in [("en", "High agreement and item concentration", "Insufficient"),
                                           ("zh", "高相似角色对与题目集中度", "不足")]:
            result = summarize(dict(data, lang=lang))
            pair = result["similarity"]["shared"]["pairs"][0]
            self.assertIsNone(pair["other_fraction"])
            self.assertEqual(pair["other_compared"], 4)
            table = next(s for s in result["sections"] if s["title"] == title)
            self.assertEqual(table["rows"][0][-2:], ["4 / 4", insufficient])
            self.assertEqual(len(table["columns"]), len(table["rows"][0]))

    def test_complete_sets_not_popular_options_and_no_open_text(self):
        data = form(["AAAAAA"] * 5)
        q = data["questions"][0]
        q.update(type="multi", options=["A", "B", "C"])
        data["questions"][-1].update(type="text", options=[])
        for row, chosen in zip(data["responses"], [["A", "B"], ["B", "A"], ["A"], ["A", "C"], ["A", "C"]]):
            row["answers"]["Q1"] = chosen
        result = summarize(data)
        d = result["similarity"]["shared"]
        self.assertEqual(d["concentrated_items"], ["Q2", "Q3", "Q4", "Q5"])
        self.assertTrue(result["items"][0]["concentration"]["frequent_options"])
        self.assertTrue(result["items"][-1]["concentration"]["high"])
        self.assertEqual(d["ge80"], 10)
        self.assertEqual(d["pairs"][0]["matched"], 5)
        self.assertEqual(d["pairs"][-1]["fraction"], .8)
        self.assertEqual(d["pairs"][-1]["other_matched"], 0)

    def test_stable_cap_and_zero_comparisons(self):
        data = form(["AAAAA"] * 200)
        result = shared(data)
        self.assertEqual(result["ge80"], 19900)
        self.assertEqual(len(result["pairs"]), 200)
        self.assertEqual(result["pairs"][0]["other_compared"], 0)
        self.assertIsNone(result["pairs"][0]["other_fraction"])
        self.assertEqual(result, shared(dict(data, responses=data["responses"][::-1])))
        self.assertEqual(shared(dict(data, responses=[]))["pairs"], [])
        self.assertEqual(shared(form(["AAAA", "AAAA"]))["pairs"], [])
        self.assertEqual(shared(form(["AAAAA", "BBBBB"]))["pairs"], [])
        json.dumps(result, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
