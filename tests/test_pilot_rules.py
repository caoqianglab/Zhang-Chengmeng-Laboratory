"""In-memory checks for simulated survey routing and choice limits."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from pilot_rules import audit


def question(i, text, kind="multi", opts=("A", "B", "C")):
    return dict(id=f"Q{i}", text=text, type=kind, options=list(opts))


def forms(*rows):
    return [dict(id=f"P{i+1:03}", answers=values) for i, values in enumerate(rows)]


class Routing(unittest.TestCase):
    def test_chinese_instruction_exact_value_and_separate_denominators(self):
        questions = [question(22, "愿意继续吗？", "single", ["愿意", "不愿意", "不便回答"]),
                     question(23, "只有 Q22 选择“愿意”时回答。你会优先选哪种咨询方式？否则跳过。",
                              "single", ["现场", "线上", "拒答"])]
        answers = forms(
            dict(Q22="愿意", Q23="现场"), dict(Q22="愿意", Q23=""),
            dict(Q22="愿意", Q23="拒答"), dict(Q22="不愿意", Q23="线上"),
            dict(Q22="不愿意", Q23=None), dict(Q22="不便回答"),
            dict(Q22="", Q23="现场"), dict(Q22="未知"), dict(Q22="愿意", Q23="其他"))
        original = deepcopy((questions, answers))
        en = audit(questions, answers)
        zh = audit(questions, answers, zh=True)
        self.assertEqual((questions, answers), original)
        self.assertEqual(en["rules"], zh["rules"])
        self.assertEqual(en["flags"], zh["flags"])
        self.assertEqual(zh, json.loads(json.dumps(zh, allow_nan=False)))
        self.assertIn("条件跳题", str(zh["sections"]))
        self.assertIn("Conditional routing", str(en["sections"]))
        rule, = en["rules"]
        self.assertEqual((rule["source"], rule["option"]), ("Q22", "愿意"))
        self.assertEqual((rule["n"], rule["eligible"], rule["ineligible"], rule["unknown"]), (9, 4, 3, 2))
        self.assertEqual((rule["answered"], rule["blank"], rule["unexpected"], rule["invalid"]), (2, 1, 1, 1))
        self.assertEqual({(f["id"], f["reason"]) for f in zh["flags"]},
                         {("P002", "blank"), ("P004", "unexpected"), ("P007", "source_blank"),
                          ("P008", "source_invalid"), ("P009", "invalid")})
        self.assertTrue(all(f["item"] == "Q23" for f in zh["flags"]))

    def test_english_and_chinese_unambiguous_phrases(self):
        parent = question(1, "Continue?", "single", ["Yes", "No"])
        for text in ["Only if Q1 is “Yes”", 'Only if Q1 is "Yes". Comments?',
                     "Answer only if Q1 is ‘Yes’.", "Only answer if Q1 is Yes: explain.",
                     "Complete this item only if Q1 equals 'Yes'.",
                     "仅当 Q1 选择「Yes」时，请回答本题。", "如果 Q1 为“Yes”，请回答本题，否则跳过。"]:
            with self.subTest(text=text):
                out = audit([parent, question(2, text, "text", [])],
                            forms(dict(Q1="No", Q2="Sensitive text to omit."), dict(Q1="Yes", Q2="  ")))
                self.assertEqual([f["reason"] for f in out["flags"]], ["unexpected", "blank"])
                self.assertNotIn("Sensitive text", str(out))

    def test_no_guessing_from_case_mismatch_future_questions_or_ambiguous_conditions(self):
        parent = question(1, "Continue?", "single", ["Yes", "No"])
        for text in ["Only if Q1 is “yes”", "Only if Q1 is “Y”", "Only if Q1 is “1”",
                     "Only if Q2 is “Yes”", "Only if Q3 is “Yes”", "Only if Q99 is “Yes”",
                     "Only if Q1 is “Yes” or “No”", "Only if Q1 is “Yes”, and Q2 is “No”",
                     "Only if Q1 is “Yes”, skip this question.", "如果 Q1 选择“Yes”时回答本题。"]:
            with self.subTest(text=text):
                qs = [parent, question(2, text), question(3, "Other?", "single", ["Yes", "No"])]
                out = audit(qs, forms(dict(Q1="Yes", Q2=["A"])))
                self.assertEqual(out["rules"], [])
                self.assertEqual(out["flags"], [])
                self.assertIn("Unresolved", str(out["sections"]))

    def test_multi_source_membership_and_no_implicit_equality(self):
        parent = question(1, "Select options")
        qs = [parent, question(2, "Only if Q1 includes “B”. Select one option.", "single"),
              question(3, "Only if Q1 is “B”.")]
        records = forms(dict(Q1=["A", "B"], Q2="C"), dict(Q1=["C"], Q2="A"),
                        dict(Q1="A；B"), dict(Q1=["A", "A"]))
        out = audit(qs, records)
        rule, = out["rules"]
        self.assertEqual(rule["id"], "Q2")
        self.assertEqual((rule["eligible"], rule["ineligible"], rule["unknown"]), (2, 1, 1))
        self.assertEqual([f["reason"] for f in out["flags"]], ["unexpected", "blank", "source_invalid"])

    def test_combined_rule_counts_only_applicable_nonblank_answers(self):
        qs = [question(1, "Continue?", "single", ["Yes", "No"]),
              question(2, "Only if Q1 is “Yes”. Select between 2 and 3 items.", opts=list("ABCD"))]
        records = forms(dict(Q1="No", Q2=["A"]), dict(Q1="Yes", Q2=[]), dict(Q1="Yes", Q2=["A"]),
                        dict(Q1="Yes", Q2=["A", "B"]), dict(Q1="Yes", Q2=list("ABCD")),
                        dict(Q1="Yes", Q2=["A", "A"]), dict(Q1=None, Q2=["C"]))
        out = audit(qs, records)
        r, = out["rules"]
        self.assertEqual(r["kind"], "conditional_count")
        self.assertEqual((r["eligible"], r["blank"], r["answered"], r["invalid"]), (5, 1, 3, 1))
        self.assertEqual((r["too_few"], r["too_many"], r["unexpected"], r["unknown"]), (1, 1, 1, 1))
        self.assertEqual(len(out["flags"]), 6)


class ChoiceCounts(unittest.TestCase):
    def test_numeric_and_word_bounds(self):
        specs = [
            ("选1至2项。", (1, 2)), ("请选择一到两项。", (1, 2)), ("（多选，选 １～２ 项）", (1, 2)),
            ("至多选择两项。", (None, 2)), ("至少选2项。", (2, None)), ("选2个选项。", (2, 2)),
            ("Select 1 to 2 options.", (1, 2)), ("Choose one or more?", None),
            ("Pick at most two responses.", (None, 2)), ("Select up to 2.", (None, 2)),
            ("Mark at least 1 choice.", (1, None)), ("Please choose exactly two.", (2, 2))]
        for text, expected in specs:
            with self.subTest(text=text):
                out = audit([question(1, text)], [])
                if expected is None:
                    self.assertEqual(out["rules"], [])
                else:
                    r, = out["rules"]
                    self.assertEqual((r["minimum"], r["maximum"]), expected)
                    self.assertEqual(r["n"], 0)

    def test_upper_limit_alone_does_not_force_answer(self):
        qs = [question(1, "最多选2项。"), question(2, "选1至2项。")]
        out = audit(qs, forms(dict(Q1=[], Q2=None), dict(Q1="A;B;C", Q2="A；B")))
        self.assertEqual(out["flags"], [dict(id="P002", item="Q1", reason="too_many"),
                                        dict(id="P001", item="Q2", reason="blank")])
        self.assertEqual([r["blank"] for r in out["rules"]], [1, 1])

    def test_unresolved_limits_and_ordinary_text_are_not_applied(self):
        for text in ["选3至1项。", "选1至5项。", "选1项。选2项。", "可选2项。", "Select 1 and 2.",
                     "选2项能反映你的偏好吗？", "Question 1 of 2", "Thinking about Q1, describe your choice."]:
            with self.subTest(text=text):
                out = audit([question(1, text)], forms(dict(Q1=[])))
                self.assertEqual((out["rules"], out["flags"]), ([], []))

    def test_large_batch_has_all_ids_and_rectangular_tables(self):
        qs = [question(i+1, "选1至2项。") for i in range(200)]
        answers = forms(*[{} for _ in range(200)])
        out = audit(qs, answers)
        self.assertEqual((len(out["rules"]), len(out["flags"])), (200, 40000))
        ids = out["sections"][-1]["rows"]
        self.assertEqual(sum(row[2] for row in ids), 40000)
        self.assertIn("P200", ids[-1][-1])
        for table in out["sections"]:
            self.assertTrue(all(len(row) == len(table["columns"]) for row in table["rows"]))


if __name__ == "__main__":
    unittest.main()
