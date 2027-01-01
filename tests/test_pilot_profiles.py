"""Check the authored panel independently of any model or participant data."""

import json
import re
import unittest
from collections import Counter
from itertools import combinations
from unicodedata import normalize

from pilot_profiles import profiles


def scale_to_200(counts):
    """Largest-remainder allocation from counts, using exact integer remainders."""
    total = sum(counts)
    floors = [200 * count // total for count in counts]
    order = sorted(range(len(counts)), key=lambda i: -(200 * counts[i] % total))
    for index in order[:200 - sum(floors)]:
        floors[index] += 1
    return floors


def clean(text):
    return re.sub(r'[\W_]+', '', normalize('NFKC', text).casefold())


class ProfileTests(unittest.TestCase):
    def test_panel_language_and_independence(self):
        en, zh = profiles(), profiles("zh")
        self.assertEqual([f'P{i:03d}' for i in range(1, 201)], [p["id"] for p in en])
        self.assertEqual(zh, profiles("zh-CN"))
        self.assertEqual(200, len(zh))
        for panel in en, zh:
            self.assertEqual(panel, json.loads(json.dumps(panel, ensure_ascii=False)))
        for first, second in zip(en, zh):
            self.assertEqual(set(first), set(second))
            for field in ("id", "age", "group", "region", "setting", "support", "experience"):
                self.assertEqual(first[field], second[field])
            self.assertIs(type(first["age"]), int)
            self.assertGreaterEqual(first["age"], 18)
            for field in ("label", "identity", "context", "voice"):
                self.assertRegex(second[field], r'[\u4e00-\u9fff]')
                self.assertNotRegex(first[field], r'[\u4e00-\u9fff]')
                self.assertRegex(first[field], r'[A-Za-z]')
        en[0]["voice"] = ""
        zh.pop()
        self.assertTrue(profiles()[0]["voice"])
        self.assertEqual(200, len(profiles("zh")))

    def test_unique_text_excluding_display_prefix(self):
        for lang in "en", "zh":
            for field in "label", "context", "voice":
                normal = {}
                for person in profiles(lang):
                    text = person[field]
                    if field == "context":
                        text = text.split("。", 1)[1] if lang == "zh" else text.split(". ", 2)[2]
                    key = clean(text)
                    self.assertTrue(key)
                    self.assertNotIn(key, normal, (lang, field, person["id"], normal.get(key)))
                    normal[key] = person["id"]
                # A changed adjective or punctuation should not disguise a repeated passage.
                if field in ("context", "voice"):
                    chunks = {p: {s[i:i+4] for i in range(len(s)-3)} for s, p in normal.items()}
                    for (i, a), (j, b) in combinations(chunks.items(), 2):
                        self.assertLess(len(a & b) / len(a | b), .70, (lang, field, i, j))

    def test_reference_margins(self):
        # Wang et al., Nature Mental Health (2023), Table 1. See docs/Pilot-profiles.md.
        panel = profiles()
        selected = [136 + 2688, 34 + 1419, 28 + 2050]
        self.assertEqual(6355, sum(selected))
        groups = Counter(x['group'] for x in panel)
        self.assertEqual(scale_to_200(selected),
                         [groups[k] for k in ('feminine', 'masculine', 'nonbinary')])
        ages = [130 + 4511, 49 + 1565]
        self.assertEqual(6255, sum(ages))
        self.assertEqual(scale_to_200(ages)[0], sum(p["age"] <= 24 for p in panel))
        history = Counter(x['experience'] for x in panel)
        self.assertEqual(scale_to_200([130 + 49, 4511 + 1565])[0],
                         history["institution"] + history["conversion"])
        self.assertEqual(history, {"institution": 2, "conversion": 4, "pressure": 42, "none": 152})

    def test_sampling_dimensions_and_experience_flags(self):
        panel = profiles()
        self.assertEqual(Counter(x['setting'] for x in panel), {"urban": 131, "town": 42, "rural": 27})
        self.assertEqual(Counter(x['support'] for x in panel), {"low": 51, "mixed": 85, "high": 64})
        self.assertEqual({x['region'] for x in panel},
                         {"Northeast", "North", "East", "Central", "South", "Southwest", "Northwest"})
        for group in ("feminine", "masculine", "nonbinary"):
            subset = [p for p in panel if p["group"] == group]
            for field in ("region", "setting", "support"):
                self.assertEqual({p[field] for p in panel}, {p[field] for p in subset})
        for p in profiles("zh"):
            self.assertEqual(p["experience"] == "institution", "矫正" in p["context"])
            self.assertEqual(p["experience"] == "conversion",
                             bool(re.search("扭转|改变性别认同", p["context"])))


if __name__ == "__main__":
    unittest.main()
