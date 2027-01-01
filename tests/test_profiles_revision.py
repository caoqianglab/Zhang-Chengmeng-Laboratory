"""The bilingual revisions add setting detail while preserving the original panel."""
import hashlib
import json
import unittest

from pilot_profiles import REVISION, profiles, model_profile


class ProfileRevisionTests(unittest.TestCase):
    def test_panel_revision_preserves_assignments(self):
        # v1.8.1, CN-200-v1. Lock the joint assignments, not just the margins.
        keys = ("id", "age", "identity", "group", "region", "setting", "support", "experience")
        digests = {
            "en": "849d9d77b911abb190967f36893df21f2b7b3e80311b99b0a656554994a6a569",
            "zh": "fb86f5502efbb3bf7c5fcfdabc524d803d14d40f90cf866acfce45f8056db772",
        }
        self.assertEqual(REVISION, "CN-200-v4")
        for lang, expected in digests.items():
            rows = [[card[k] for k in keys] for card in profiles(lang)]
            raw = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), expected, lang)

    def test_scenarios_do_not_prescribe_item_ids_or_scale_answers(self):
        for lang in ("en", "zh"):
            for card in profiles(lang):
                with self.subTest(lang=lang, id=card["id"]):
                    self.assertNotRegex(card["context"] + " " + card["voice"],
                                        r"(?i)\bQ[1-9]\d*\b|第\d+题|非常(?:不)?同意|strongly (?:dis)?agree")
                    self.assertNotRegex(card["voice"], r"(?i)\bquestionnaire\b|问卷")
                    # Allow room for the reminder and history on each turn.
                    for compact, limit in ((True, 700), (False, 1500)):
                        profile = model_profile(card, lang, compact)
                        raw = json.dumps(profile, ensure_ascii=False, separators=(",", ":")).encode()
                        self.assertLessEqual(len(raw), limit)
                        for key in ("family","finances","education","relationship","choice"):
                            self.assertEqual(profile[key], card[key])

    def test_device_access_is_specific_to_setting(self):
        for lang, phone, terminal, alone, call in (
            ("en", "phone", "shared computer", "alone", "on call"),
            ("zh", "手机", "公用电脑", "独自", "来电"),
        ):
            rows = {p["id"]: p["background"] + p["context"] + p["voice"] for p in profiles(lang)}
            self.assertIn(phone, rows["P134"])
            self.assertIn(terminal, rows["P134"])
            self.assertIn(alone, rows["P188"])
            self.assertIn(call, rows["P188"])
            for pid, en, zh in (("P106", ("payroll", "regulars"), ("财务", "常客")),
                                ("P125", ("tablet", "bedtime"), ("平板", "睡后")),
                                ("P169", ("shuttle", "clinic"), ("校车", "就诊")),
                                ("P172", ("office", "home"), ("工位", "回家"))):
                for clue in (en if lang == "en" else zh):
                    self.assertIn(clue, rows[pid].lower())


if __name__ == "__main__":
    unittest.main()
