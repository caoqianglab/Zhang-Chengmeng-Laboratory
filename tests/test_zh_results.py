"""Language changes must preserve measurements, source labels and analysis codes."""
from copy import deepcopy
import json
from pathlib import Path
import re
import unittest

import pairing
import quant
import zh_results


class ChineseResultsTests(unittest.TestCase):
    def test_method_reference_tables(self):
        fixture = Path(__file__).parent / "linux" / "windows_reference.json"
        methods = json.loads(fixture.read_text(encoding="utf-8"))["results"]
        self.assertGreaterEqual(len(methods), 40)
        for name, original in methods.items():
            with self.subTest(method=name):
                saved = deepcopy(original)
                result = zh_results.localize("methods/" + name, original)
                self.assertEqual(original, saved)
                for field in ("title", "method", "note"):
                    self.assertRegex(result[field], r"[\u4e00-\u9fff]")
                self.assertEqual(result.get("metrics"), original.get("metrics"))
                for old, new in zip(original["table"], result["table"], strict=True):
                    for value, localized in zip(old, new, strict=True):
                        if not isinstance(value, str) or re.fullmatch(r"[-+\d.,eE<>%]+", value):
                            self.assertEqual(localized, value)
                        elif " to " in value and re.match(r"^-?\d", value):
                            self.assertEqual(localized, value.replace(" to ", " 至 "))
                        elif re.search("[a-z]{2,} [a-z]{2,}", value):
                            self.assertRegex(localized, r"[\u4e00-\u9fff]")

    def _analysis(self, action, text, **spec):
        original = quant.handle(action, {"text": text, "spec": spec})
        saved = deepcopy(original)
        result = zh_results.localize("quant/" + action, original)
        self.assertEqual(original, saved)
        for name in ("spec", "axis", "digest", "sheet", "delimiter"):
            self.assertEqual(original[name], result[name])
        for name in ("title", "methods", "summary"):
            self.assertRegex(result[name], r"[\u4e00-\u9fff]")
        for name in ("summary", "methods"):
            values = r"(?<![A-Za-z])[-+]?\d+(?:,\d{3})*(?:\.\d+)?(?:[eE][-+]?\d+)?"
            self.assertEqual(re.findall(values, original[name]), re.findall(values, result[name]))
        for name in ("table", "contrast", "points", "sensitivity"):
            for old, new in zip(original.get(name, []), result.get(name, []), strict=True):
                for x, y in zip(old, new, strict=True):
                    if not isinstance(x, str):
                        self.assertEqual(x, y)
        return result

    def test_group_names_and_collisions(self):
        rows = ["均值,Mean"] + ["All rows,1"] * 6 + ["Intercept,2"] * 6
        result = self._analysis("analyze", "\n".join(rows), kind="mean", outcome="Mean",
                                group="均值", reference="Intercept")
        self.assertTrue(result["title"].endswith(" · Mean"))
        header = result["table"][0]
        self.assertEqual(header[0], "均值")
        self.assertEqual(len(set(header)), len(header))
        self.assertEqual([p[0] for p in result["points"]], ["All rows", "Intercept"])
        self.assertEqual(result["contrast"][1][:2], ["All rows", "Intercept"])

    def test_model_and_study_names(self):
        rows = ["Ratio · Difference,截距,Mean"] + [
            f"{i*i},{i},{i % 3}" for i in range(20)]
        model = self._analysis("analyze", "\n".join(rows), kind="ols",
                               outcome="Ratio · Difference", predictors=["截距", "Mean"])
        self.assertIn("Ratio · Difference", model["methods"])
        labels = [row[0] for row in model["points"]]
        self.assertEqual(labels[1:], ["截距", "Mean"])
        self.assertNotIn(labels[0], labels[1:])
        pooled = self._analysis("pool", "study,y,se\nIntercept,0.4,0.2\nMean,0.3,0.1\n合并结果,0.6,0.1",
                                study="study", estimate="y", se="se", label="Ratio",
                                scale="ratio", model="random")
        self.assertTrue(pooled["title"].endswith(" · Ratio"))
        labels = [row[0] for row in pooled["points"]]
        self.assertEqual(labels[:-1], ["Intercept", "Mean", "合并结果"])
        self.assertNotIn(labels[-1], labels[:-1])
        self.assertEqual([row[0] for row in pooled["sensitivity"][1:]], labels[:-1])

    def test_survey_fields_are_not_translated(self):
        request = dict(paired=True, cleared=True, distinct=True, mode="percent", precision="exact",
                       population="Sample", period="Baseline", source="Study", weighting="Unweighted counts",
                       barrier="Group", contact="Total", groups=[dict(label="Mean", u="30", r="40", h="10")])
        original = pairing.handle(request)
        translated = zh_results.localize("paired", original)
        self.assertEqual(original["context"], translated["context"])
        self.assertEqual(original["groups"], translated["groups"])
        self.assertEqual(original["metrics"].keys(), translated["metrics"].keys())
        for metric in translated["metrics"].values():
            self.assertRegex(metric, r"[\u4e00-\u9fff]")

    def test_validation_details(self):
        convert = zh_results.error
        message = "Expected a number in Study at data row 17. Check decimal points and missing codes."
        self.assertIn("Study", convert(message))
        self.assertIn("17", convert(message))
        self.assertIn("事件数", convert("Events a must be an integer between 0 and 100000000.0."))
        self.assertIn("服务", convert("Enter a service label in a single line of up to 90 characters."))
        label = "Mean — Study"
        message = label + " — Each percentage must be between 0 and 100."
        self.assertTrue(convert(message).startswith(label + " — "))
        self.assertNotIn("percentage", convert(message))
        self.assertIn("Unknown condition", convert("Unknown condition"))
        self.assertRegex(convert(""), r"[\u4e00-\u9fff]")
        record = {"fields": [{"name": "Mean"}], "issue": "No visible worksheet was found."}
        result = zh_results.localize("quant/profile", record)
        self.assertIn("工作表", result["issue"])
        self.assertEqual(result["fields"], record["fields"])
