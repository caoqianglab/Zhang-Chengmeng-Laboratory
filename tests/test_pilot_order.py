"""Balanced position rotation for unordered survey responses."""
from collections import Counter
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import pilot


class OptionOrder(unittest.TestCase):
    def test_balance_and_replay(self):
        opts = ["A", "B", "C", "D"]
        form = [dict(id="Q1", type="multi", rotate=True, options=opts),
                dict(id="Q2", type="single", rotate=False, options=opts)]
        ids = [f"P{i:03d}" for i in range(1, 201)]
        config = dict(ids=ids, config=dict(seed=123))
        order = pilot._rotation(form, config)
        self.assertEqual(order, pilot._rotation(form, config))
        self.assertEqual(Counter(order["Q1"].values()), {j:50 for j in range(4)})
        for pid in reversed(ids):
            changed, fixed = pilot._display(pid, form, order)
            self.assertEqual(fixed["options"], opts)
            selected = [changed["options"].index(label)+1 for label in ("D", "A")]
            self.assertEqual(pilot._answer(changed, selected), ["D", "A"])
        self.assertEqual(form[0]["options"], ["A", "B", "C", "D"])

    def test_ordered_scales_do_not_allow_rotation(self):
        q = dict(id="Q1", text="Agree?", type="scale", options=["Low","High"], rotate=True)
        with self.assertRaises(ValueError):
            pilot.validate(dict(format="xlsx", questions=[q]), lambda en,zh: en)
