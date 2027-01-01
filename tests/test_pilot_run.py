"""Offline checks for questionnaire sampling, bounded calls, and signed answers."""
from base64 import b64encode
from collections import Counter
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import random
import sys
import unittest
from zipfile import ZipFile

from docx import Document
from openpyxl import Workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import pilot
import pilot_sample


def no_send(*args, **kwargs):
    raise AssertionError("Unexpected model invocation.")


def call(action, data, model=no_send, zh=False):
    return pilot.handle(action, data, model, zh=zh)


def fixture():
    return dict(
        run="offline-test", budget=8192, format="docx", id="P001", approved=True,
        instructions="Consider this week.",
        connection=dict(provider="local", model="mock", key="DO_NOT_EXPORT"),
        sample=dict(method="manual", ids=["P001", "P200"]),
        questions=[
            dict(id="Q1", type="single", text="Continue?", options=["Yes", "No"]),
            dict(id="Q2", type="multi", text="Choices?", options=["A", "B", "C"]),
            dict(id="Q3", type="text", text="Comments?", options=[]),
            dict(id="Q4", type="scale", text="Ease?", options=list("12345"), reverse=True)
        ])


def simulate(connection, system, *, pilot):
    """Deterministic offline mock. Send no requests or user data."""
    assert pilot and connection["approved"] and system
    packet = json.loads(connection["message"])
    profile = packet["fictional_profile"]
    n = int(profile["id"][1:])
    answers = {}
    for item in packet["current_items"]:
        if item["type"] == "text":
            val = "Synthetic text" if n % 2 == 1 else None
        elif item["type"] == "multi":
            val = [1, len(item["options"])]
        else:
            val = (n-1) % len(item["options"]) + 1
        answers[item["id"]] = val
    return dict(answer=json.dumps(dict(answers=answers)), model="mock-1")


def import_blank(ext, zh):
    rows = [["Item ID", "Question", "Type", "Options"],
            [1, "Continue?", "single", "Yes | No"],
            [2, "Select all that apply", "multi", "A | B | C"],
            [3, "Any comments?", "text", ""],
            [4, "Ease?", "scale", "1–5"]]
    if ext == "docx":
        document = Document()
        table = document.add_table(rows=0, cols=4)
        for row in rows:
            for cell, text in zip(table.add_row().cells, row):
                cell.text = str(text)
    else:
        document = Workbook()
        for row in rows:
            document.active.append(row)
    buf = BytesIO()
    document.save(buf)
    return call("parse", dict(name="blank."+ext, file=b64encode(buf.getvalue()).decode("ascii")), zh=zh)


class Sampling(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = call("profiles", {})["rows"]
        cls.cn_rows = call("profiles", {}, zh=True)["rows"]

    def test_all_seventeen_methods_replay_from_returned_settings(self):
        ids = [r["id"] for r in self.rows]
        self.assertEqual(ids, [f"P{i:03}" for i in range(1, 201)])
        self.assertEqual([r["id"] for r in self.cn_rows], ids)
        self.assertEqual(len(set(r["context"] for r in self.rows)), 200)
        self.assertEqual(len(set(r["context"] for r in self.cn_rows)), 200)
        self.assertTrue(all(r["age"] >= 18 for r in self.rows))
        groups = sorted({r["group"] for r in self.rows})
        values = {name: i+1 for i, name in enumerate(groups)}
        options = {
            "random": {}, "manual": dict(ids=[ids[-1], ids[3]]), "census": {},
            "systematic": dict(order="age"), "proportional": {}, "equal": {},
            "quota": dict(params=values), "neyman": dict(params=values), "pps": dict(params=values),
            "replacement": {}, "weightedWR": dict(params=values), "cluster": dict(clusters=2),
            "twoStage": dict(clusters=2, per=3), "variation": {}, "bernoulli": dict(probability=.3),
            "snowball": dict(ids=[ids[0]], params={x: [y] for x, y in zip(ids, ids[1:])}),
            "convenience": {}}
        self.assertEqual(set(call("profiles", {})["methods"]), set(options))
        for method, config in options.items():
            with self.subTest(method=method):
                spec = dict(method=method, n=13, seed=73, **config)
                saved = deepcopy(spec)
                result = call("sample", spec)
                self.assertEqual(spec, saved)
                self.assertEqual(result, call("sample", result["config"], zh=True))
                self.assertEqual(result["eligible"], 200)
                self.assertEqual(sum(result["available"].values()), 200)
                self.assertEqual(sum(result["counts"].values()), len(result["ids"]))
                self.assertEqual(result["ids"], list(dict.fromkeys(result["draws"])))
                self.assertEqual(result["multiplicity"], Counter(result["draws"]))
                if method not in {"replacement", "weightedWR"}:
                    self.assertEqual(result["draws"], result["ids"])
                if method == "bernoulli":
                    rng = random.Random(73)
                    self.assertEqual(result["ids"], [k for k in ids if rng.random() < .3])
                elif method == "cluster":
                    self.assertEqual(len(result["counts"]), 2)
                    for k, v in result["counts"].items():
                        self.assertEqual(result["available"][k], v)
                else:
                    expected = {"census": 200, "manual": 2, "quota": sum(values.values()), "twoStage": 6}
                    self.assertEqual(len(result["draws"]), expected.get(method, 13))

    def test_stratum_capacities_and_allocations(self):
        rows = [dict(id=f"P{i+1:03}", group=g) for i, g in enumerate("AAABBBBBCC")]

        def draw(method, n, **kw):
            return pilot_sample.sample(rows, dict(method=method, n=n, **kw))

        self.assertEqual(draw("proportional", 7)["counts"], dict(A=2, B=4, C=1))
        self.assertEqual(draw("equal", 8)["counts"], dict(A=3, B=3, C=2))
        self.assertEqual(draw("equal", 10)["counts"], dict(A=3, B=5, C=2))
        self.assertEqual(draw("quota", 3, params=dict(A=2, B=0, C=1))["counts"], dict(A=2, C=1))
        self.assertEqual(draw("neyman", 5, params=dict(A=10, B=1, C=0))["counts"], dict(A=3, B=2))
        self.assertEqual(draw("twoStage", 3, per=4, clusters=3)["counts"], dict(A=3, B=4, C=2))
        self.assertEqual(draw("census", 5, filters=dict(group=["B"]))["counts"], dict(B=5))
        self.assertEqual(draw("bernoulli", 1, probability=1)["eligible"], 10)
        self.assertEqual(draw("bernoulli", 1, probability=1e-12)["ids"], [])

    def test_weighted_sampling_and_multiple_hits(self):
        weights = {r["id"]: int(r["id"] == "P120") for r in self.rows}
        hit = call("sample", dict(method="weightedWR", n=200, params=weights))
        self.assertEqual(hit["multiplicity"], {"P120": 200})
        self.assertEqual(hit["ids"], ["P120"])
        self.assertEqual(call("sample", dict(method="pps", n=1, params=weights))["ids"], ["P120"])
        with self.assertRaises(ValueError):
            call("sample", dict(method="pps", n=2, params=weights))
        weights = dict(weights, P028=3)
        self.assertEqual(set(call("sample", dict(method="pps", n=2, params=weights))["ids"]),
                         {"P028", "P120"})
        run = dict(fixture(), sample=hit["config"], id="P120")
        self.assertEqual(call("plan", run)["ids"], ["P120"])
        form = call("respond", run, simulate)
        record = call("analyze", dict(run, responses=[form]))
        self.assertEqual(record["n"], 1)
        self.assertEqual(record["audit"]["sampling"]["multiplicity"]["P120"], 200)

    def test_filters_systematic_spacing_and_referral_cycles(self):
        filtered = call("sample", dict(method="census", filters={"ageBand": ["18-24"], "setting": ["urban"]}))
        self.assertEqual(filtered["ids"], [r["id"] for r in self.rows if r["age"] <= 24 and r["setting"] == "urban"])
        for order in ("id", "age"):
            out = call("sample", dict(method="systematic", order=order, seed=75, n=19))
            frame = sorted(self.rows, key=lambda r: (r[order], r["id"]))
            pos = [r["id"] for r in frame]
            indices = [pos.index(k) for k in out["ids"]]
            self.assertTrue(all(y-x in (10, 11) for x, y in zip(indices, indices[1:])))
        graph = dict(P001=["P002", "P003"], P002=["P001", "P003"], P003=["P003"])
        result = call("sample", dict(method="snowball", n=7, ids=["P001"], params=graph))
        self.assertEqual(set(result["draws"]), set(graph))

    def test_invalid_settings(self):
        for cfg in [dict(method="invalid"), dict(n=False), dict(n=201), dict(n=0),
                    dict(seed=-1), dict(seed=2**32), dict(filters=dict(group=["unknown"])),
                    dict(filters=dict(group=[[]])),
                    dict(method="manual", ids=["P001", "P001"]), dict(method="manual", ids=["P201"]),
                    dict(method="quota", params={}), dict(method="pps", params={"P002": 1}),
                    dict(method="neyman", params={r["group"]: -1 for r in self.rows}),
                    dict(method="cluster", clusters=201), dict(method="twoStage", per=0),
                    dict(method="bernoulli", probability=0), dict(method="bernoulli", probability=True),
                    dict(method="snowball", ids=["P001"], params={"P001": ["P201"]}),
                    dict(method="random", n=200, filters=dict(ageBand=["35+"]))]:
            with self.subTest(settings=cfg), self.assertRaises(ValueError):
                call("sample", cfg)


class PilotRun(unittest.TestCase):
    def test_bilingual_roundtrip_from_blank_through_all_200_profiles(self):
        for ext, zh in (("docx", False), ("xlsx", True)):
            with self.subTest(ext=ext):
                imported = import_blank(ext, zh)
                self.assertEqual([q["type"] for q in imported["questions"]],
                                 ["single", "multi", "text", "scale"])
                data = dict(fixture(), sample=dict(method="census", n=200), **imported)
                plan = call("plan", data, zh=zh)
                self.assertEqual(len(plan["ids"]), 200)
                self.assertNotIn(data["connection"]["key"], str(plan))
                responses = []
                for pid in plan["ids"]:
                    response = call("respond", dict(data, id=pid), simulate, zh=zh)
                    self.assertEqual(response["id"], pid)
                    self.assertEqual(response["returnedModels"], ["mock-1"])
                    self.assertNotIn(data["connection"]["key"], str(response))
                    responses.append(response)
                self.assertEqual(responses[-1]["answers"]["Q3"], "")
                self.assertEqual(responses[-1]["answers"]["Q4"], "5")
                batch = dict(data, responses=responses[::-1])
                batch.pop("connection")
                result = call("analyze", batch, zh=zh)
                self.assertTrue(result["synthetic"])
                self.assertEqual(result["n"], 200)
                self.assertEqual(result["items"][0]["options"][0]["count"], 100)
                self.assertEqual(result["items"][2]["missing"], 100)
                self.assertEqual(result["items"][3]["scored"], 200)
                self.assertEqual(result["audit"]["incompleteIDs"], [])
                self.assertEqual([x["id"] for x in result["audit"]["calls"]], plan["ids"])
                with ZipFile(BytesIO(call("export", batch, zh=zh))) as package:
                    self.assertEqual(len(package.namelist()), 202)
                    self.assertEqual(sum(f.endswith("."+ext) and "-P" in f for f in package.namelist()), 200)
                    self.assertIsNone(package.testzip())
                    info = json.loads(package.read("SYNTHETIC-summary.json"))
                    self.assertTrue(info["synthetic"])
                    self.assertEqual(info["items"], result["items"])
                    self.assertEqual(info["audit"], result["audit"])
                    self.assertNotIn(data["connection"]["key"], str(info))
                    self.assertNotIn(responses[0]["proof"], str(info))
                    for name, checksum in info["sha256"].items():
                        self.assertEqual(sha256(package.read(name)).hexdigest(), checksum)

    def test_split_recovery_reissues_profile_and_preserves_recent_history(self):
        data = fixture()
        packets = []
        plan = call("plan", data)

        def truncate_first(cx, system, *, pilot):
            packets.append(json.loads(cx["message"]))
            self.assertEqual(system, plan["system"])
            out = simulate(cx, system, pilot=pilot)
            if len(packets) == 1:
                out.update(incomplete=True, answer='{"answers":{"Q1":')
            return out

        self.assertEqual(plan["blocks"], 1)
        result = call("respond", data, truncate_first)
        self.assertEqual(result["calls"], 3)
        self.assertEqual(result["answers"], dict(Q1="Yes", Q2=["A", "C"], Q3="Synthetic text", Q4="1"))
        self.assertEqual(packets[0], json.loads(plan["preview"]))
        for p in packets:
            self.assertEqual(p["fictional_profile"]["id"], "P001")
            self.assertEqual(p["form_directions"], data["instructions"])
            self.assertTrue(p["reminder"])
        self.assertEqual(packets[1]["recent_items"], [])
        self.assertEqual([entry[0] for entry in packets[2]["recent_items"]], ["Q1", "Q2"])
        self.assertEqual([q["id"] for p in packets[1:] for q in p["current_items"]],
                         list(result["answers"]))

    def test_two_hundred_questions_bound_context_and_reset_between_profiles(self):
        data = fixture()
        data["budget"] = 4096
        data["questions"] = [dict(id=f"Q{i+1}", type="scale", options=["1", "2", "3"],
                                   text="请根据本周情况选择。"*5) for i in range(200)]
        for pid in ("P001", "P200"):
            packets = []

            def track(cx, system, *, pilot):
                p = json.loads(cx["message"])
                self.assertEqual(p["fictional_profile"]["id"], pid)
                self.assertLessEqual(len(cx["message"].encode()) + len(system.encode()), data["budget"])
                self.assertLessEqual(len(p["current_items"]), 12)
                packets.append(p)
                return simulate(cx, system, pilot=pilot)

            result = call("respond", dict(data, id=pid), track, zh=True)
            self.assertEqual(len(result["answers"]), 200)
            self.assertEqual(result["calls"], len(packets))
            self.assertEqual(packets[0]["recent_items"], [])
            self.assertEqual(packets[0]["previous_items_omitted"], 0)
            self.assertGreater(packets[-1]["previous_items_omitted"], 0)
            self.assertTrue(all(p["reminder"] for p in packets))
            self.assertEqual(sum(len(p["current_items"]) for p in packets), 200)

    def test_invalid_answers_rejected_and_retry_ceiling(self):
        q = fixture()["questions"]
        for idx, wrong in [(0, 0), (0, True), (0, 3), (0, 1.0), (1, 2), (1, [2, 2]),
                           (1, [1, 4]), (2, "a"*2001), (2, "nobody@example.org"), (3, "1")]:
            val = json.dumps(dict(answers={q[idx]["id"]: wrong}))
            with self.subTest(value=wrong), self.assertRaises(ValueError):
                pilot.decode(dict(answer=val), [q[idx]])
        for raw in ['{"answers":{}}', '{"answers":{"Q1":1},"extra":true}',
                    '{"answers":{"Q1":1,"Q1":2}}', '{"answers":{"Q1":1,"Q2":2}}']:
            with self.assertRaises(ValueError):
                pilot.decode(dict(answer=raw), q[:1])
        fenced = chr(96)*3+'json\n{"answers":{"Q1":1}}\n'+chr(96)*3
        self.assertEqual(pilot.decode(dict(answer=fenced), q[:1]), {"Q1": "Yes"})
        data = fixture()
        data["questions"] = [dict(q[0], id=f"Q{i+1}") for i in range(12)]
        attempts = []

        def truncate_multi(cx, system, *, pilot):
            p = json.loads(cx["message"])
            attempts.append(p["current_items"])
            if len(attempts[-1]) > 1:
                return dict(answer='{"answers":', incomplete=True)
            return simulate(cx, system, pilot=pilot)

        with self.assertRaises(ValueError):
            call("respond", data, truncate_multi)
        self.assertLessEqual(len(attempts), call("plan", data)["blocks"] + 8)
        self.assertNotIn(data["run"], pilot._ACTIVE)

    def test_no_result_on_interrupted_or_stopped_call(self):
        data = fixture()

        def cancelled(cx, system, *, pilot):
            self.assertTrue(call("stop", {"run": data["run"]})["stopped"])
            return simulate(cx, system, pilot=pilot)

        def interrupted(*args, **kwargs):
            raise ValueError("Transport unavailable.")

        for func in (interrupted, cancelled):
            with self.subTest(model=func.__name__), self.assertRaises(ValueError):
                call("respond", data, func)
            self.assertNotIn(data["run"], pilot._ACTIVE)
        self.assertEqual(call("respond", data, simulate)["id"], "P001")

    def test_invalid_or_unapproved_requests_never_reach_model(self):
        base = fixture()
        with self.assertRaises(ValueError):
            call("stop", dict(run=[]))
        for update in [
                dict(approved=False), dict(approved=1), dict(run="short"), dict(id="P002"),
                dict(connection=None), dict(connection=dict(provider="custom", model="test", wire="json",
                                                            template='{"prompt":"{message}"}')),
                dict(format="pdf"), dict(questions=[]), dict(budget=100),
                dict(instructions="nobody@example.org"), dict(instructions="x"*1001),
                dict(instructions="中文示例sk-"+"x"*16), dict(instructions="before\x07after"),
                dict(questions=[dict(base["questions"][0], text="hidden\x01character")]),
                dict(questions=[dict(base["questions"][0], options=["A", "A"])]),
                dict(questions=[dict(base["questions"][0], id="Q3")]),
                dict(questions=[dict(base["questions"][0], text="A"*1201)]),
                dict(questions=[dict(base["questions"][0], text="大"*1100)], budget=4096)]:
            with self.subTest(fields=list(update)), self.assertRaises(ValueError):
                call("respond", dict(base, **update))
        with self.assertRaises(ValueError):
            call("plan", dict(base, sample=dict(method="bernoulli", probability=1e-12)))

    def test_signed_results_cannot_be_relabelled_rescored_or_reassigned(self):
        data = fixture()
        answer = call("respond", data, simulate)
        original = deepcopy(answer)
        for action in ("analyze", "export"):
            for bad in [dict(answer, answers=dict(answer["answers"], Q1="No")),
                        dict(answer, id="P200"), dict(answer, model="other"),
                        dict(answer, proof=""), dict(answer, calls=999), dict(answer, extra="extra"),
                        dict(answer, proof="模拟"), dict(answer, id=[])]:
                with self.subTest(action=action), self.assertRaises(ValueError):
                    call(action, dict(data, responses=[bad]))
            with self.assertRaises(ValueError):
                call(action, dict(data, responses=[answer, answer]))
            with self.assertRaises(ValueError):
                call(action, dict(data, responses=[answer]), zh=True)
            batch = dict(data, responses=[answer])
            changed = deepcopy(data["questions"])
            changed[-1]["reverse"] = False
            for change in [dict(questions=changed), dict(format="xlsx"), dict(instructions="Different"),
                           dict(sample=dict(method="manual", ids=["P001"])), dict(budget=16384)]:
                with self.subTest(action=action, fields=list(change)), self.assertRaises(ValueError):
                    call(action, dict(batch, **change))
        self.assertEqual(answer, original)
        # Retries of the same form and selection can complete the other profiles.
        partial = call("analyze", dict(data, responses=[answer]))
        self.assertEqual(partial["audit"]["incompleteIDs"], ["P200"])
        other = call("respond", dict(data, id="P200", run="retry-0001"), simulate)
        complete = call("analyze", dict(data, responses=[other, answer]))
        self.assertEqual(complete["audit"]["incompleteIDs"], [])
        self.assertEqual(complete["n"], 2)


if __name__ == "__main__":
    unittest.main()
