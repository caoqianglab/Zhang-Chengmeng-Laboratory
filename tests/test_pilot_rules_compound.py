"""Compound conditional instructions on partially and fully answered forms."""
from copy import deepcopy
import itertools
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from pilot_rules import audit, compile_routes, route_status


def q(i, text, kind="single", choices=("A", "B", "C")):
    return dict(id=f"Q{i}", text=text, type=kind, options=list(choices))


def result(questions, *answers, zh=False):
    return audit(questions, [dict(id=f"P{i+1:03}", answers=a) for i, a in enumerate(answers)], zh)


class CompoundRouting(unittest.TestCase):
    def test_all_and_any_in_chinese(self):
        qs = [q(1, "能参加吗？", choices=["能", "不能"]), q(7, "支持？", "multi", ["独处空间", "时间"]),
              q(11, "愿意吗？", choices=["愿意", "不愿意"]),
              q(25, "仅当 Q1 选择“能”且 Q11 选择“愿意”时回答。其他问题。否则跳过。"),
              q(33, "仅当 Q1 选择“能”或 Q7 选择“独处空间”时回答。否则跳过。")]
        compiled = compile_routes(qs)
        before = deepcopy((qs, compiled))
        for first, second, third in itertools.product([True, False], repeat=3):
            ans = dict(Q1="能" if first else "不能", Q7=["时间", "独处空间"] if second else ["时间"],
                       Q11="愿意" if third else "不愿意")
            expected = {"Q25": first and third, "Q33": first or second}
            self.assertEqual(route_status(qs, ans, compiled=compiled), expected)
            self.assertEqual(route_status(qs, ans), expected)
        self.assertEqual((qs, compiled), before)

    def test_english_chinese_three_conditions_and_choice_limits(self):
        qs = [q(1, "First"), q(2, "Second", "multi"), q(3, "Third", "scale"),
              q(4, "Only if Q1 is “A” and Q2 includes “B” and Q3 equals “C”. Select 1 to 2 items.", "multi"),
              q(5, "仅当 Q1 选择“A”且 Q2 包含“B”并且 Q3 为“C”时回答。选1至2项。", "multi")]
        rows = [dict(Q1="A", Q2=["A", "B"], Q3="C", Q4=["A"], Q5=["A"]),
                dict(Q1="B", Q2=["B"], Q3="C", Q4=[], Q5=None),
                dict(Q1="B", Q2=["B"], Q3="C", Q4=["A"], Q5=["A"]),
                dict(Q1="A", Q2=["B"], Q3="C", Q4=list("ABC"), Q5=list("ABC"))]
        en, zh = result(qs, *rows), result(qs, *rows, zh=True)
        self.assertEqual(en["rules"], zh["rules"])
        self.assertEqual(en["flags"], zh["flags"])
        self.assertEqual(json.loads(json.dumps(zh)), zh)
        self.assertIn("Q1 且 Q2 且 Q3", str(zh["sections"]))
        self.assertIn("Q1 AND Q2 AND Q3", str(en["sections"]))
        self.assertEqual(len(en["rules"]), 2)
        for rule in en["rules"]:
            self.assertEqual((rule["operator"], len(rule["clauses"])), ("and", 3))
            self.assertEqual(rule["kind"], "conditional_count")
            self.assertEqual((rule["eligible"], rule["ineligible"], rule["unknown"]), (2, 2, 0))
            self.assertEqual((rule["unexpected"], rule["too_many"]), (1, 1))

    def test_unknown_depends_on_deciding_clause(self):
        qs = [q(1, "First"), q(2, "Second"), q(3, "Only if Q1 is “A” and Q2 is “B”."),
              q(4, "Only if Q1 is “A” or Q2 is “B”.")]
        cases = [({}, None, None), ({"Q1":"A"}, None, True), ({"Q2":"A"}, False, None),
                 ({"Q2":"B"}, None, True), ({"Q1":"?"}, None, None),
                 ({"Q1":"", "Q2":None}, False, False)]
        for row, and_result, or_result in cases:
            self.assertEqual(route_status(qs, row), {"Q3": and_result, "Q4": or_result})

    def test_chained_skip_closes_descendants_even_after_inapplicable_answer(self):
        qs = [q(1, "First"), q(2, "Only if Q1 is “A”."), q(3, "Only if Q2 is “A”."),
              q(4, "Only if Q3 is “B” or Q1 is “C”.")]
        rows = [dict(Q1="B", Q2=None, Q3=None, Q4=None), dict(Q1="B", Q2="A", Q3="B", Q4="C"),
                dict(Q1="C", Q2=None, Q3=None, Q4="B")]
        self.assertEqual(route_status(qs, rows[1]), {"Q2":False, "Q3":False, "Q4":False})
        self.assertEqual(route_status(qs, dict(Q1="B")), {"Q2":False, "Q3":False, "Q4":False})
        out = result(qs, *rows)
        self.assertEqual(out["flags"], [dict(id="P002", item=f"Q{i}", reason="unexpected") for i in (2,3,4)])
        self.assertEqual([r["unknown"] for r in out["rules"]], [0,0,0])
        self.assertEqual([r["eligible"] for r in out["rules"]], [0,0,1])

    def test_repeated_reference_set_membership_and_or_alternatives(self):
        qs = [q(1, "One"), q(2, "Many", "multi"),
              q(3, "Only if Q1 is “A” or Q1 is “B”."),
              q(4, "仅当 Q2 选择“A”且 Q2 选择“B”时回答。")]
        self.assertEqual(route_status(qs, dict(Q1="A", Q2=["B","A"])), {"Q3":True,"Q4":True})
        self.assertEqual(route_status(qs, dict(Q1="C", Q2=["B"])), {"Q3":False,"Q4":False})

    def test_refusal_choice_is_recorded_without_filling_blanks(self):
        qs = [q(1, "First", choices=["Yes", "No", "Prefer not to answer"]),
              q(2, "Only if Q1 is “Yes” or Q1 is “No”.")]
        rows = [dict(Q1="Prefer not to answer", Q2=""), dict(Q1="Yes", Q2=""), dict(Q1="", Q2="")]
        original = deepcopy(rows)
        out = result(qs, *rows)
        self.assertEqual(rows, original)
        self.assertEqual([f["reason"] for f in out["flags"]], ["blank","source_blank"])

    def test_operators_in_quoted_labels_are_literal(self):
        qs = [q(1, "First", choices=["Art and craft", "A or B"]), q(2, "Second", choices=["且", "或"]),
              q(3, "Only if Q1 is “Art and craft” or Q2 is “或”."),
              q(4, "仅当 Q1 选择“A or B”且 Q2 选择“且”时回答。")]
        self.assertEqual(route_status(qs, dict(Q1="A or B", Q2="且")), {"Q3":False, "Q4":True})

    def test_unresolved_routes_never_guess_or_activate_descendants(self):
        cases = ["Only if Q1 is “A” and Q2 is “B” or Q3 is “C”.",
                 "仅当 Q1 选择“A”或 Q2 选择“B”且 Q3 选择“C”时回答。",
                 "Only if (Q1 is “A” or Q2 is “B”) and Q3 is “C”.",
                 "Only if Q1 is “A” and Q1 is “B”.", "Only if Q1 is “A” or “B”.",
                 "Only if Q1 is “A” unless Q2 is “C”.", "Only if Q1 is “A” or Q2 is “D”.",
                 "Only if Q1 is “A” and Q7 is “B”.", "Only if Q1 is “A” and Q4 is “C”.",
                 "Only if Q1 is “A” or Q2 is “B”, skip this question.",
                 "Only if Q1 is “A” or __import__('os')."]
        for text in cases:
            with self.subTest(stem=text):
                qs = [q(1, "One"),q(2, "Two"),q(3, "Three"),q(4, text),q(5, "Only if Q4 is “A”.")]
                row = dict(Q1="A",Q2="B",Q3="C",Q4="A",Q5="B")
                self.assertEqual(route_status(qs, row), {"Q4":None, "Q5":None})
                out = result(qs, row)
                self.assertEqual([r["id"] for r in out["rules"]], ["Q5"])
                self.assertEqual(out["flags"], [dict(id="P001",item="Q5",reason="source_unclear")])
                self.assertIn("Unresolved", str(out["sections"]))

    def test_long_chained_form_and_full_panel(self):
        qs = [q(1,"First")] + [q(i, f"Only if Q{i-1} is “A”.") for i in range(2,201)]
        compiled = compile_routes(qs)
        self.assertEqual(len(compiled), 199)
        self.assertEqual(set(route_status(qs, {"Q1":"B"}, compiled).values()), {False})
        out = result(qs, *[dict(Q1="B") for i in range(200)])
        self.assertEqual(len(out["rules"]),199)
        self.assertFalse(out["flags"])
        self.assertTrue(all(r["ineligible"] == 200 for r in out["rules"]))


if __name__ == "__main__":
    unittest.main()
