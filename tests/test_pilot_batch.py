"""Offline integration tests for the in-memory survey queue and segmented retries.

Every model callback below is pure local Python. No credentials, sockets or files are needed.
"""
from collections import defaultdict
from copy import deepcopy
from itertools import count
import json
from pathlib import Path
import sys
import threading
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import pilot
import pilot_batch


_run_number = count()


def token():
    return f"offline-batch-test-{next(_run_number):06d}"


def form(people=1, items=1, parallel=1):
    ids = [f"P{i:03d}" for i in range(1, people + 1)]
    return dict(
        run=token(), approved=True, ids=ids, parallel=parallel,
        sample=dict(method="manual", ids=list(ids)),
        connection=dict(provider="local", model="offline-v1"),
        budget=8192, format="xlsx", instructions="Think about this week.",
        questions=[dict(id=f"Q{i}", type="single", text=f"Item {i}?", options=["A", "B"])
                   for i in range(1, items + 1)],
    )


def reply(answers, model="engine-test"):
    return dict(answer=json.dumps(dict(answers=answers)), model=model)


def complete(connection, system, *, pilot):
    packet = json.loads(connection["message"])
    return reply({q["id"]: 1 for q in packet["current_items"]})


def forbidden(*args, **kwargs):
    raise AssertionError("The model must not be called.")


def handle(action, data, model=forbidden, zh=False):
    return pilot.handle(action, data, model, zh=zh)


class PilotBatchTest(unittest.TestCase):
    def setUp(self):
        self.runs = set()
        self.gates = []

    def gate(self):
        gate = threading.Event()
        self.gates.append(gate)
        return gate

    def tearDown(self):
        # A failing assertion must not strand a worker or leak a slot into another test.
        for run in self.runs:
            handle("stop", dict(run=run))
        for gate in self.gates:
            gate.set()
        for run in self.runs:
            deadline = time.monotonic() + 8
            while True:
                try:
                    handle("release", dict(run=run))
                    break
                except ValueError:
                    if time.monotonic() >= deadline:
                        self.fail("Test worker did not finish")
                    time.sleep(.005)

    def start(self, data, model=complete, zh=False):
        result = handle("start", data, model, zh)
        self.runs.add(data["run"])
        self.assertTrue(result["started"])
        self.assertEqual(result["limit"], min(data["parallel"], len(data["ids"])))
        return result

    def pages(self, data, timeout=12):
        offset, pages = 0, []
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            page = handle("progress", dict(run=data["run"], offset=offset))
            self.assertEqual(page["offset"], offset + len(page["records"]))
            self.assertLessEqual(len(page["records"]), 16)
            self.assertLessEqual(page["offset"], page["ready"])
            self.assertLessEqual(page["active"], page["peak"])
            self.assertLessEqual(page["peak"], page["limit"])
            if page["records"] or page["done"]:
                pages.append(page)
            offset = page["offset"]
            if page["done"]:
                self.assertEqual(offset, page["ready"])
                self.assertEqual(page["active"], 0)
                return pages
            if not page["records"]:
                time.sleep(.003)
        self.fail("Batch did not finish")

    def finish(self, data):
        pages = self.pages(data)
        self.assertTrue(handle("release", dict(run=data["run"]))["released"])
        self.runs.remove(data["run"])
        return [x for page in pages for x in page["records"]], pages[-1]

    def run_one(self, data, model=complete, zh=False):
        self.start(data, model, zh)
        records, status = self.finish(data)
        self.assertEqual(len(records), 1)
        return records[0], status

    def test_concurrency_page_cursors_and_release(self):
        data = form(people=41, parallel=6)
        ready, release, lock = threading.Event(), self.gate(), threading.Lock()
        entered = set()

        def block(connection, system, *, pilot):
            pid = json.loads(connection["message"])["fictional_profile"]["id"]
            with lock:
                entered.add(pid)
                if len(entered) == 6:
                    ready.set()
            if not release.wait(10):
                raise RuntimeError("Test timeout")
            return complete(connection, system, pilot=pilot)

        self.start(data, block)
        self.assertTrue(ready.wait(8))
        run = dict(run=data["run"])
        current = handle("progress", run)
        self.assertEqual((current["active"], current["peak"], current["calls"]), (6, 6, 6))
        self.assertFalse(current["done"])
        self.assertEqual(current["records"], [])
        with self.assertRaises(ValueError):
            handle("release", run)
        for invalid in (False, -1, 0.0, None, "0", 1):
            with self.assertRaises(ValueError):
                handle("progress", dict(run, offset=invalid))
        release.set()
        pages = self.pages(data)
        self.assertEqual(pages[-1]["calls"], 41)
        records = [r for page in pages for r in page["records"]]
        self.assertCountEqual([r["id"] for r in records], data["ids"])
        self.assertTrue(all(r["answers"] == {"Q1": "A"} for r in records))
        # Query again after completion. done becomes true only on the last page.
        for start, end in ((0, 16), (16, 32), (32, 41), (41, 41)):
            page = handle("progress", dict(run, offset=start))
            self.assertEqual(page["records"], records[start:end])
            self.assertEqual(page["done"], end == 41)
        self.assertTrue(handle("release", run)["released"])
        self.assertTrue(handle("release", run)["released"])
        with self.assertRaises(ValueError):
            handle("progress", run)

    def test_independent_histories_and_old_routing_references(self):
        data = form(people=17, items=26, parallel=5)
        data["questions"][0].update(type="text", options=[])
        for item in data["questions"]:
            item["text"] += " A specific circumstance. " * 4
        data["questions"][-1]["text"] += " Refer back to q1."
        packets = defaultdict(list)
        lock = threading.Lock()

        def respond(connection, system, *, pilot):
            packet = json.loads(connection["message"])
            pid = packet["fictional_profile"]["id"]
            with lock:
                packets[pid].append(packet)
            return reply({q["id"]: "private-" + pid if q["id"] == "Q1" else 1
                          for q in packet["current_items"]})

        self.start(data, respond)
        records, status = self.finish(data)
        self.assertEqual(status["calls"], len(data["ids"]) * 3)
        self.assertEqual(set(packets), set(data["ids"]))
        self.assertEqual(len(records), len(data["ids"]))
        for record in records:
            pid = record["id"]
            self.assertEqual(record["answers"]["Q1"], "private-" + pid)
            self.assertEqual(len(record["answers"]), 26)
            first, second, last = packets[pid]
            self.assertEqual(first["recent_items"], [])
            self.assertGreater(second["previous_items_omitted"], 0)
            self.assertEqual(last["referenced_prior_answers"], {"Q1": "private-" + pid})
            for packet in packets[pid]:
                self.assertEqual(packet["form_directions"], data["instructions"])
                self.assertNotIn("private-P", json.dumps(packet).replace("private-" + pid, ""))

    def test_valid_answers_survive_targeted_format_repair(self):
        data = form(items=6)
        data["questions"][1].update(type="multi", options=["First", "Second", "Third"])
        data["questions"][2].update(type="text", options=[])
        data["questions"][3].update(type="scale", options=["0", "1", "2"])
        seen = []

        def repair(connection, system, *, pilot):
            packet = json.loads(connection["message"])
            seen.append([q["id"] for q in packet["current_items"]])
            if len(seen) == 1:
                # Q2 repeats an option, Q4 has an ambiguous numeric label, Q6 is absent.
                return reply(dict(Q1="B", Q2=[1, 1], Q3="initial", Q4="1", Q5=None), "first")
            return reply(dict(Q2=[3, 1], Q4=1, Q6=2), "second")

        record, status = self.run_one(data, repair)
        self.assertEqual(seen, [[f"Q{i}" for i in range(1, 7)], ["Q2", "Q4", "Q6"]])
        self.assertEqual(record["answers"], dict(Q1="B", Q2=["Third", "First"], Q3="initial",
                                                 Q4="0", Q5="", Q6="B"))
        self.assertEqual(record["returnedModels"], ["first", "second"])
        self.assertEqual((status["calls"], record["calls"]), (2, 2))

    def test_truncated_reply_is_split_without_accepting_partial_json(self):
        data = form(items=4)
        seen = []

        def truncate(connection, system, *, pilot):
            ids = [x["id"] for x in json.loads(connection["message"])["current_items"]]
            seen.append(ids)
            if len(seen) == 1:
                return dict(reply({x: 2 for x in ids}), incomplete=True)
            return reply({x: 1 for x in ids})

        record, _ = self.run_one(data, truncate)
        self.assertEqual(seen, [["Q1", "Q2", "Q3", "Q4"], ["Q1", "Q2"], ["Q3", "Q4"]])
        self.assertEqual(record["answers"], {f"Q{i}": "A" for i in range(1, 5)})

    def test_failure_then_resume_only_remaining_items_and_count_attempts(self):
        data = form(items=13)
        seen = []

        def flaky(connection, system, *, pilot):
            packet = json.loads(connection["message"])
            ids = [q["id"] for q in packet["current_items"]]
            seen.append(ids)
            if len(seen) == 2:
                raise ValueError("Transient failure")
            return reply({qid: 2 if len(seen) == 1 else 1 for qid in ids})

        interrupted, first = self.run_one(data, flaky)
        self.assertIn("reason", interrupted)
        self.assertNotIn("answers", interrupted)
        saved = interrupted["checkpoint"]
        self.assertEqual(saved["completed"], {f"Q{i}": "B" for i in range(1, 13)})
        self.assertEqual(saved["calls"], first["calls"])
        new = dict(data, run=token(), resumes={"P001": json.loads(json.dumps(saved))})
        finished, retry = self.run_one(new, flaky)
        self.assertEqual(seen[1:], [["Q13"], ["Q13"]])
        self.assertEqual(finished["answers"], dict(saved["completed"], Q13="A"))
        self.assertEqual(finished["calls"], first["calls"] + retry["calls"])
        self.assertEqual(finished["calls"], 3)
        with self.assertRaises(ValueError):
            handle("analyze", dict(data, responses=[finished]))
        self.assertEqual(handle("analyze", dict(data, responses=[finished],
                         receipts=[first["receipt"],retry["receipt"]]))["n"], 1)

    def test_retry_limit_preserves_last_valid_answer(self):
        data = form(items=13)

        def one_answer(connection, system, *, pilot):
            current = json.loads(connection["message"])["current_items"]
            return reply({current[0]["id"]: 2})

        record, status = self.run_one(data, one_answer)
        self.assertIn("reason", record)
        self.assertNotIn("answers", record)
        count = status["calls"]
        self.assertGreater(count, 1)
        self.assertLessEqual(count, handle("plan", data)["blocks"] + 8)
        saved = record["checkpoint"]
        self.assertEqual(saved["calls"], count)
        self.assertEqual(saved["completed"], {f"Q{i}": "B" for i in range(1, count + 1)})
        resumed, _ = self.run_one(dict(data, run=token(), resumes={"P001": saved}))
        for qid, answer in saved["completed"].items():
            self.assertEqual(resumed["answers"][qid], answer)

    def test_checkpoint_binds_person_model_route_form_and_language(self):
        data = form(people=2, items=13)
        data["ids"] = ["P001"]
        data["connection"] = dict(provider="custom", model="offline", endpoint="http://127.0.0.1/mock", wire="chat")

        def interrupted(connection, system, *, pilot):
            if json.loads(connection["message"])["recent_items"]:
                raise ValueError("Pause")
            return complete(connection, system, pilot=pilot)

        first, _ = self.run_one(data, interrupted)
        saved = first["checkpoint"]
        invalid = deepcopy(saved)
        invalid["completed"]["Q1"] = "B"
        changes = [
            (dict(ids=["P002"]), False, saved),
            (dict(instructions="Last year"), False, saved),
            (dict(format="docx"), False, saved),
            (dict(budget=16384), False, saved),
            (dict(), True, saved),
            (dict(), False, invalid),
        ]
        for choice in (dict(provider="local"), dict(model="different"),
                       dict(endpoint="http://127.0.0.1/elsewhere"), dict(wire="responses")):
            changes.append((dict(connection=dict(data["connection"], **choice)), False, saved))
        for change, zh, checkpoint in changes:
            with self.subTest(change=change, zh=zh, edited=checkpoint is invalid):
                request = dict(data, run=token(), **change)
                request["resumes"] = {request["ids"][0]: checkpoint}
                refused, status = self.run_one(request, forbidden, zh)
                self.assertIn("reason", refused)
                self.assertNotIn("answers", refused)
                self.assertEqual(status["calls"], 0)

    def test_no_combining_profiles_from_different_model_destinations(self):
        data = form(people=2)
        data["connection"] = dict(provider="custom", model="test", endpoint="http://127.0.0.1/a", wire="chat")
        first, original = self.run_one(dict(data, ids=["P001"]))
        for change in (dict(provider="local"), dict(model="test-2"),
                       dict(endpoint="http://127.0.0.1/b"), dict(wire="responses"),
                       dict(responsePath="outputs.0.body"), dict(template="different")):
            with self.subTest(change=change):
                # A retry that carries an earlier result's route is rejected before launch.
                with self.assertRaises(ValueError):
                    handle("start", dict(data, run=token(), ids=["P002"], route=first["route"],
                                         connection=dict(data["connection"], **change)))
                second, updated = self.run_one(dict(data, run=token(), ids=["P002"],
                                              connection=dict(data["connection"], **change)))
                self.assertIn("answers", second)
                batch = dict(data, responses=[first, second], receipts=[original["receipt"],updated["receipt"]])
                for action in ("analyze", "export"):
                    with self.assertRaises(ValueError):
                        handle(action, batch)
        same, other = self.run_one(dict(data, run=token(), ids=["P002"], route=first["route"]))
        self.assertEqual(handle("analyze", dict(data, responses=[first, same], receipts=[original["receipt"],other["receipt"]]))["n"], 2)

    def test_active_lease_expiry_is_scoped_to_one_batch(self):
        expired = form(people=2, items=13)
        healthy = form(people=2, items=13)
        entered, release = threading.Event(), self.gate()

        def wait_for_expiry(connection, system, *, pilot):
            entered.set()
            if not release.wait(10):
                raise RuntimeError("Test timeout")
            return complete(connection, system, pilot=pilot)

        self.start(expired, wait_for_expiry)
        self.assertTrue(entered.wait(8))
        with pilot_batch._GUARD:
            pilot_batch._JOBS[expired["run"]].touch -= pilot_batch._LEASE + 1
        self.start(healthy)
        self.assertTrue(handle("progress", dict(run=expired["run"]))["stopped"])
        release.set()
        records, status = self.finish(expired)
        self.assertEqual(status["calls"], 1)
        self.assertTrue(status["stopped"])
        self.assertFalse(any("answers" in r for r in records))
        healthy_records, healthy_status = self.finish(healthy)
        self.assertEqual(len(healthy_records), 2)
        self.assertEqual(healthy_status["calls"], 4)
        self.assertFalse(healthy_status["stopped"])

    def test_stop_prevents_queued_calls_and_preserves_prior_block(self):
        data = form(people=4, items=13, parallel=1)
        ready, release = threading.Event(), self.gate()

        def waiting(connection, system, *, pilot):
            if json.loads(connection["message"])["recent_items"]:
                ready.set()
                if not release.wait(10):
                    raise RuntimeError("Test timeout")
            return complete(connection, system, pilot=pilot)

        self.start(data, waiting)
        self.assertTrue(ready.wait(8))
        self.assertTrue(handle("stop", dict(run=data["run"]))["stopped"])
        self.assertTrue(handle("stop", dict(run=data["run"]))["stopped"])
        release.set()
        records, status = self.finish(data)
        self.assertTrue(status["stopped"])
        self.assertEqual(status["calls"], 2)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["id"], "P001")
        self.assertNotIn("answers", records[0])
        self.assertEqual(len(records[0]["checkpoint"]["completed"]), 12)

    def test_duplicate_ids_concurrency_limit_and_reuse_after_release(self):
        data = form(people=3, parallel=3)
        release = self.gate()

        def waiting(connection, system, *, pilot):
            if not release.wait(10):
                raise RuntimeError("Test timeout")
            return complete(connection, system, pilot=pilot)

        with patch.object(pilot_batch, "_LIMIT", 4):
            self.start(data, waiting)
            with self.assertRaises(ValueError):
                handle("start", data)
            with self.assertRaises(ValueError):
                handle("start", dict(data, run=token(), parallel=2))
            # The remaining slot accepts a one-profile job even with a larger requested limit.
            single = dict(data, run=token(), ids=["P001"], parallel=4)
            self.start(single, waiting)
            with self.assertRaises(ValueError):
                handle("start", dict(single, run=token()))
            release.set()
            self.finish(data)
            self.finish(single)
            self.start(data)
            self.pages(data)
            with self.assertRaises(ValueError):
                handle("start", data)
            self.finish(data)

    def test_twelve_retained_jobs_and_cursor_expiry(self):
        jobs = [form() for _ in range(12)]
        for job in jobs:
            self.start(job)
            self.pages(job)
        with self.assertRaises(ValueError):
            handle("start", form())
        first = jobs[0]["run"]
        with pilot_batch._GUARD:
            pilot_batch._JOBS[first].touch -= pilot_batch._RETAIN + 1
        with self.assertRaises(ValueError):
            handle("progress", dict(run=first))
        extra = form()
        self.start(extra)
        self.finish(extra)

    def test_invalid_requests_never_launch(self):
        data = form()
        for change in (dict(ids=[]), dict(ids=["P002"]), dict(ids=["P001", "P001"]),
                       dict(parallel=0), dict(parallel=True), dict(parallel=201),
                       dict(parallel=1.5), dict(approved=False), dict(run="short"),
                       dict(run=["invalid"]), dict(connection=None),
                       dict(resumes={"P002": {}}), dict(resumes=[])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                handle("start", dict(data, **change))
        with self.assertRaises(ValueError):
            handle("progress", dict(run=data["run"]))

    def test_rate_limit_halts_new_calls_and_generic_failures_are_bounded(self):
        for zh in (False, True):
            for message, expected in (("Provider returned HTTP 429. Too many requests.", 1),
                                      ("Temporary failure", 5)):
                with self.subTest(zh=zh, message=message):
                    def failing(connection, system, *, pilot):
                        raise ValueError(message)

                    data = form(people=20)
                    self.start(data, failing, zh)
                    records, status = self.finish(data)
                    self.assertTrue(status["halted"])
                    self.assertEqual(len(records), expected)
                    self.assertEqual(status["calls"], expected)
                    self.assertTrue(all("reason" in r and "answers" not in r for r in records))

    def test_rate_limit_stops_later_blocks_of_an_already_running_profile(self):
        data = form(people=3, items=26, parallel=2)
        entered, release = threading.Event(), self.gate()
        sent = []

        def first_call_limited(connection, system, *, pilot):
            packet = json.loads(connection["message"])
            pid = packet["fictional_profile"]["id"]
            sent.append((pid, packet["current_items"][0]["id"]))
            if pid == "P001":
                if not entered.wait(8):
                    raise RuntimeError("Expected two workers")
                raise ValueError("Provider returned HTTP 429. Too many requests.")
            entered.set()
            if not release.wait(10):
                raise RuntimeError("Test timeout")
            return complete(connection, system, pilot=pilot)

        self.start(data, first_call_limited)
        try:
            self.assertTrue(entered.wait(8))
            deadline = time.monotonic() + 8
            while True:
                before = handle("progress", dict(run=data["run"]))
                if before["halted"] and before["ready"]:
                    break
                if time.monotonic() >= deadline:
                    self.fail("Rate limit did not suspend the queue")
                time.sleep(.003)
            self.assertEqual((before["calls"], before["active"]), (2, 1))
        finally:
            release.set()
        records, final = self.finish(data)
        self.assertTrue(final["halted"])
        self.assertEqual(final["calls"], 2)
        self.assertCountEqual(sent, [("P001", "Q1"), ("P002", "Q1")])
        self.assertTrue(all("answers" not in r for r in records))
        saved = next(r["checkpoint"] for r in records if r["id"] == "P002")
        self.assertEqual(saved["calls"], 1)
        self.assertEqual(len(saved["completed"]), 12)

    @patch.object(pilot_batch, "_DELAYS", (0, 0))
    def test_auto_retry_reduces_width_and_revisits_only_failures(self):
        data = dict(form(people=8, parallel=8), retryRounds=2)
        hits = defaultdict(int)
        def unstable(connection, system, *, pilot):
            pid = json.loads(connection["message"])["fictional_profile"]["id"]
            hits[pid] += 1
            if int(pid[1:]) <= 4 and hits[pid] <= 2:
                raise TimeoutError()
            return complete(connection, system, pilot=pilot)

        self.start(data, unstable)
        records, status = self.finish(data)
        self.assertCountEqual([r["id"] for r in records], data["ids"])
        self.assertEqual([r["parallel"] for r in status["rounds"]], [8, 4, 2])
        self.assertEqual([r["requested"] for r in status["rounds"]], [8, 4, 4])
        self.assertEqual([r["passed"] for r in status["rounds"]], [4, 0, 4])
        self.assertEqual(status["calls"], 16)
        self.assertEqual(sum(r["calls"] for r in records), 16)

    @patch.object(pilot_batch, "_DELAYS", (0, 0))
    def test_auto_resume_replays_only_unfinished_block(self):
        data = dict(form(items=13), retryRounds=2)
        seen = []
        def interrupted(connection, system, *, pilot):
            packet = json.loads(connection["message"])
            seen.append([q["id"] for q in packet["current_items"]])
            if len(seen) == 2:
                raise ConnectionError()
            return reply({item: "A" if len(seen)==1 else "B" for item in seen[-1]})

        result, state = self.run_one(data, interrupted)
        self.assertEqual(seen[1:], [["Q13"], ["Q13"]])
        self.assertEqual(result["answers"]["Q1"], "A")
        self.assertEqual(result["answers"]["Q13"], "B")
        self.assertEqual((result["calls"], state["calls"], state["phase"]), (3, 3, 2))

    @patch.object(pilot_batch, "_BACKOFF", (0, 0))
    def test_automatic_rate_retry_keeps_queue_but_authentication_failure_stops(self):
        for code in (429, 401):
            data = dict(form(people=3), retryRounds=2)
            hit = []
            def fail_first(connection, system, *, pilot):
                hit.append(json.loads(connection["message"])["fictional_profile"]["id"])
                if len(hit) == 1:
                    raise ValueError(f"Provider returned HTTP {code}.")
                return complete(connection, system, pilot=pilot)
            self.start(data, fail_first)
            records, state = self.finish(data)
            self.assertEqual(state["rounds"][0]["queued"], 2)
            if code == 429:
                self.assertEqual(hit, ["P001", "P001", "P002", "P003"])
                self.assertTrue(state["rounds"][0]["rateLimited"])
                self.assertEqual(sum("answers" in r for r in records), 3)
            else:
                self.assertEqual(hit, ["P001"])
                self.assertTrue(state["halted"])
                self.assertEqual(len(state["rounds"]), 1)

    @patch.object(pilot_batch, "_DELAYS", (0, 0))
    def test_branch_conflict_is_reviewed_but_refusal_is_never_reasked(self):
        data = dict(form(items=3), retryRounds=2)
        data["questions"][1]["text"] = 'Only if Q1 is "A". What happened?'
        seen = []
        def review(connection, system, *, pilot):
            seen.append([q["id"] for q in json.loads(connection["message"])["current_items"]])
            if len(seen) == 1:
                return reply(dict(Q1="B", Q2="A", Q3=None))
            return reply(dict(Q2=None))
        result, status = self.run_one(data, review)
        self.assertEqual(seen, [["Q1", "Q2", "Q3"], ["Q2"]])
        self.assertEqual(result["answers"], dict(Q1="B", Q2="", Q3=""))
        self.assertEqual(result["reviews"], [dict(item="Q2", original="A", reason="unexpected")])
        report = handle("analyze", dict(data, responses=[result], receipts=[status["receipt"]]))
        self.assertEqual(report["audit"]["reviewedItems"], 1)

    def test_receipt_summary_requires_matching_completed_records(self):
        data = dict(form(people=2), retryRounds=2)
        self.start(data)
        records, status = self.finish(data)
        receipt = status["receipt"]
        summary = handle("analyze", dict(data, responses=records, receipts=[receipt]))
        self.assertEqual(summary["audit"]["batches"][0]["rounds"], status["rounds"])
        for forms, logs in ((records[:1], [receipt]), (records, [receipt, receipt]),
                            (records, [dict(receipt, calls=900)])):
            with self.assertRaises(ValueError):
                handle("analyze", dict(data, responses=forms, receipts=logs))

    def test_receipt_cannot_be_reused_for_another_run_of_the_same_profiles(self):
        data = form()
        original, first = self.run_one(data)
        # Reuse even the client-side run token after release and keep every answer identical.
        identical, second = self.run_one(data)
        self.assertEqual(original["answers"], identical["answers"])
        self.assertNotEqual(first["receipt"]["batchId"], second["receipt"]["batchId"])
        altered, _ = self.run_one(dict(data, run=token()), lambda *a, **kw: reply(dict(Q1="B")))
        alternate, _ = self.run_one(dict(data, run=token(),
                                         connection=dict(provider="other", model="offline-v2")))
        for rec in (identical, altered, alternate,
                    dict(identical, batchId=first["receipt"]["batchId"])):
            for action in ("analyze", "export"):
                with self.subTest(action=action, model=rec["model"]), self.assertRaises(ValueError):
                    handle(action, dict(data, responses=[rec], receipts=[first["receipt"]]))
        valid = dict(data, responses=[identical], receipts=[second["receipt"]])
        self.assertEqual(handle("analyze", valid)["n"], 1)
        self.assertNotIn("batchId", handle("analyze", valid)["audit"]["batches"][0])
        self.assertIn("batchId", identical)

    def test_disjoint_recovery_batches_accept_only_their_own_forms(self):
        data = form(people=2)
        first, a = self.run_one(dict(data, ids=["P001"]))
        other, b = self.run_one(dict(data, run=token(), ids=["P002"]))
        valid = dict(data, responses=[other, first], receipts=[a["receipt"], b["receipt"]])
        self.assertEqual(handle("analyze", valid)["n"], 2)
        substitute, _ = self.run_one(dict(data, run=token(), ids=["P001"]))
        with self.assertRaises(ValueError):
            handle("analyze", dict(valid, responses=[substitute, other]))

    def test_worker_start_failure_does_not_run_a_smaller_queue(self):
        data = form(people=4, parallel=4)
        start_thread = threading.Thread.start
        launches = []

        def fail_during_start(worker):
            launches.append(1)
            if len(launches) == 3:  # coordinator and one worker started
                raise RuntimeError("Thread unavailable")
            return start_thread(worker)

        with patch.object(threading.Thread, "start", fail_during_start):
            self.start(data, forbidden)
            records, status = self.finish(data)
        self.assertTrue(status["halted"])
        self.assertTrue(status["stopped"])
        self.assertEqual(status["calls"], 0)
        self.assertEqual(records, [])


    @patch.object(pilot_batch, "_DELAYS", (0, 0))
    def test_long_form_second_or_clause_and_retry_context(self):
        data = dict(form(items=120), retryRounds=2)
        data["questions"][0].update(type="multi", options=["A","B","C"])
        data["questions"][48]["text"] = 'Only if Q1 includes "C" and Q2 is "B". Contact?'
        data["questions"][117]["text"] = 'Only if Q49 is "A" or Q1 includes "B". Follow up?'
        data["questions"][118]["text"] = 'Only if Q49 is "A" and Q2 is "A". Further detail?'
        data["questions"][119]["text"] = 'Only if Q1 includes "B" or Q2 is "B". Optional?'
        packets = []
        def answer(connection, system, *, pilot):
            p = json.loads(connection["message"])
            packets.append(p)
            answers = {q["id"]:1 for q in p["current_items"]}
            if "Q1" in answers:
                answers["Q1"] = [2,3]
            if "Q49" in answers:
                answers["Q49"] = None
            if "Q120" in answers:
                answers.update(Q118=3,Q119=1,Q120={"blank":"optional"})
            elif "Q119" in answers:
                answers["Q119"] = None
            return reply(answers)
        rec, state = self.run_one(data,answer)
        self.assertEqual([r["passed"] for r in state["rounds"]],[0,1])
        self.assertEqual(rec["repairs"],[dict(call=10,items=["Q118"])])
        self.assertEqual(rec["answers"]["Q118"],"A")
        self.assertEqual(rec["answers"]["Q119"],"")
        self.assertEqual(rec["answers"]["Q120"],"")
        self.assertEqual(packets[-2]["current_items"][0]["branch"],"open")
        self.assertEqual(packets[-2]["referenced_prior_answers"]["Q1"],["B","C"])
        self.assertEqual(packets[-1]["skip_ids"],["Q119"])
        self.assertEqual(packets[-1]["current_items"][0]["return"],"null")
        report=handle("analyze",dict(data,responses=[rec],receipts=[state["receipt"]]))
        self.assertEqual(report["audit"]["formatChecksFailed"],1)
        self.assertEqual(report["audit"]["branchCounts"],
                         dict(conditionalItems=4,outsideBlank=2,outsideAnswered=0,eligibleBlank=1,unknown=0))

    def test_unabridged_recent_multiselect_and_explicit_bounds(self):
        data = form(items=13)
        labels = ["a"*95,"b"*95,"c"*95]
        data["questions"][11].update(type="multi",options=labels)
        data["questions"][12]["text"] = f'Only if Q12 includes "{labels[2]}". Follow-up?'
        packets=[]
        def answer(connection, system, *, pilot):
            p=json.loads(connection["message"])
            packets.append(p)
            return reply({q["id"]:[1,3] if q["id"]=="Q12" else 1 for q in p["current_items"]})
        self.run_one(data,answer)
        self.assertEqual(packets[0]["current_items"][-1]["positions"],[1,2,3])
        self.assertEqual(packets[-1]["referenced_prior_answers"]["Q12"],[labels[0],labels[2]])
        self.assertEqual(packets[-1]["current_items"][0]["branch"],"open")


    def test_explicit_blank_and_unresolved_downstream_are_not_retried(self):
        data = dict(form(items=120), retryRounds=2)
        data["questions"][104].update(type="multi",text='Only if Q43 is "A" or Q69 is "B". Which?')
        data["questions"][115]["text"] = 'Only if Q104 is "B" or Q105 includes "B". Follow up?'
        packets = []
        def answer(connection, system, *, pilot):
            packet = json.loads(connection["message"])
            packets.append(packet)
            answers = {q["id"]:1 for q in packet["current_items"]}
            if "Q105" in answers:
                answers["Q105"] = {"blank":"optional"}
            if "Q116" in answers:
                answers["Q116"] = None
            return reply(answers)
        rec, state = self.run_one(data,answer)
        self.assertEqual(len(packets),10)
        items = {q["id"]:q for p in packets for q in p["current_items"]}
        self.assertEqual(items["Q105"]["matched"],["Q43"])
        self.assertEqual(items["Q116"]["branch"],"unresolved")
        self.assertEqual(items["Q116"]["unresolved"],["Q105"])
        self.assertNotIn("Q116",packets[-1].get("skip_ids",[]))
        audit = handle("analyze",dict(data,responses=[rec],receipts=[state["receipt"]]))["audit"]
        self.assertEqual(audit["blankCodes"],{"P001":{"Q105":"optional"}})
        self.assertEqual(audit["branchCounts"],dict(conditionalItems=2,outsideBlank=0,
                                                   outsideAnswered=0,eligibleBlank=1,unknown=1))

    def test_parent_repair_reopens_only_newly_eligible_descendants(self):
        data = dict(form(items=120),retryRounds=1)
        items=data["questions"]
        items[74].update(type="multi",text="Pick topics. Select 1 to 2.",options=["A","B","C","D","E"])
        items[85]["text"]='Only if Q75 includes "A". Detail?'
        items[86]["text"]='Only if Q75 includes "B". Other?'
        items[105]["text"]='Only if Q75 includes "E". Detail?'
        items[106]["text"]='Only if Q86 is "A". Detail?'
        items[107]["text"]='Only if Q75 includes "B" or Q75 includes "E". Other?'
        packets=[]
        def answer(cx,system,**kwargs):
            p=json.loads(cx["message"])
            packets.append(p)
            out={q["id"]:1 for q in p["current_items"]}
            if "Q75" in out:out["Q75"]=[2,3,4] if len(out)>1 else [1,5]
            if "Q108" in out:out["Q108"]={"blank":"optional"}
            for q in p["current_items"]:
                if q.get("branch") in ("skip","unresolved") or q["id"]=="Q107" and len(out)>1:out[q["id"]]=None
            return reply(out)
        rec,state=self.run_one(data,answer)
        self.assertEqual(rec["answers"]["Q75"],["A","E"])
        for k in ("Q86","Q106","Q107"):self.assertEqual(rec["answers"][k],"A")
        self.assertEqual(rec["answers"]["Q87"],"")
        self.assertEqual(rec["blankCodes"],{"Q108":"optional"})
        self.assertEqual([r["item"]for r in rec["reviews"] if r["reason"]=="reopened"],["Q86","Q106","Q107"])
        self.assertEqual(sum(1 for p in packets for q in p["current_items"] if q["id"]=="Q108"),1)

    def test_open_blank_confirmed_before_child(self):
        data = dict(form(items=25), retryRounds=2)
        data["questions"][1].update(type="multi", options=["alpha","beta"])
        data["questions"][12]["text"] = 'Only if Q1 is "B" or Q2 includes "beta". Select?'
        data["questions"][24]["text"] = 'Only if Q13 is "B". Detail?'
        seen = []
        def answer(cx, system, **kwargs):
            p=json.loads(cx["message"])
            seen.append(p)
            out={q['id']:1 for q in p['current_items']}
            if "Q2" in out:out["Q2"]=[1,2]
            if "Q13" in out:out["Q13"]=None if len(out)>1 else "B"
            return reply(out)
        rec,state=self.run_one(data,answer)
        self.assertEqual(len(seen),4)
        check,=seen[2]["current_items"]
        self.assertEqual((check["id"],check["matched"],check["confirmBlank"]),("Q13",["Q2"],True))
        self.assertEqual(seen[2]["recent_items"],[])
        self.assertEqual(seen[2]["referenced_prior_answers"]["Q2"],["alpha","beta"])
        self.assertEqual(seen[3]["current_items"][0]["branch"],"open")
        self.assertEqual(rec["answers"]["Q13"],"B")
        self.assertEqual(rec["answers"]["Q25"],"A")
        audit=handle("analyze",dict(data,responses=[rec],receipts=[state["receipt"]]))["audit"]
        self.assertEqual(audit["reviewHistory"],[dict(id="P001",item="Q13",original="",reason="open_blank")])
        self.assertEqual(audit["branchCounts"]["unknown"],0)

    def test_confirm_only_once_even_for_repeat_null(self):
        for final in (None,{"blank":"declined"}):
            data = dict(form(items=25),retryRounds=2)
            data["questions"][12]["text"]='Only if Q1 is "A". Eligible?'
            data["questions"][24]["text"]='Only if Q13 is "B". Follow-up?'
            def answer(cx,system,**kwargs):
                p=json.loads(cx['message'])
                out={q['id']:1 for q in p['current_items']}
                if 'Q13' in out:out['Q13']=final if len(out)==1 else None
                if 'Q25' in out:out['Q25']=None
                return reply(out)
            rec,state=self.run_one(data,answer)
            self.assertEqual(rec["calls"],4)
            self.assertEqual(rec["answers"]["Q13"],"")
            self.assertEqual(rec["blankCodes"],{"Q13":"declined"} if final else {})
            self.assertEqual(len(rec["reviews"]),1)
            self.assertEqual(handle("analyze",dict(data,responses=[rec],receipts=[state["receipt"]]))["audit"]["branchCounts"]["unknown"],1)

    def test_single_repair_omits_neighbors_and_targets_only_failed_item(self):
        data = dict(form(items=60), retryRounds=2)
        packets=[]
        def answer(cx,system,**kwargs):
            p=json.loads(cx['message'])
            packets.append(p)
            out={q['id']:1 for q in p['current_items']}
            if 'Q58' in out and len(out)>1:out['Q58']='not a valid choice'
            return reply(out)
        rec,state=self.run_one(data,answer)
        self.assertEqual(rec["calls"],6)
        item,=packets[-1]["current_items"]
        self.assertEqual(item["id"],"Q58")
        self.assertTrue(item["retryItem"])
        self.assertEqual(packets[-1]["recent_items"],[])
        self.assertIn("Q58",packets[-1]["reminder"])
        self.assertEqual(rec["answers"]["Q58"],"A")

    def test_choice_protocol_keeps_numeric_labels_and_scales_positional(self):
        data=form(items=4)
        data["questions"][0].update(options=["Full time","Part time"],rotate=True)
        data["questions"][1].update(options=["0","1","Other"])
        data["questions"][2].update(type="scale")
        data["questions"][3].update(options=["x"*150,"other"])
        block=json.loads(handle("plan",data)["preview"])["current_items"]
        self.assertEqual([q["return"] for q in block],["label","int","int","int"])
        self.assertEqual(pilot.decode(reply(dict(Q1="Part time",Q2=1,Q3=2,Q4=2)),block),
                         dict(Q1="Part time",Q2="0",Q3="B",Q4="other"))

    def test_blank_confirmation_is_not_an_unbounded_retry(self):
        data = dict(form(items=13),retryRounds=0)
        data["questions"][12]["text"]='Only if Q1 is "A". Eligible?'
        def answer(cx,system,**kwargs):
            p=json.loads(cx['message'])
            return reply({q['id']:None if q['id']=='Q13' else 1 for q in p['current_items']})
        rec,state=self.run_one(data,answer)
        self.assertEqual(rec["calls"],2)
        self.assertEqual(rec["reviews"],[])

    def test_same_packet_and_repaired_parent_unlock_blank(self):
        for bad in (False, True):
            data = dict(form(items=3), retryRounds=2)
            data['questions'][1]['text'] = 'Only if Q1 is "A". Describe? Otherwise skip.'
            data['questions'][2]['text'] = 'Only if Q2 is "A". More?'
            packets = []
            def answer(cx, system, **kwargs):
                p = json.loads(cx['message'])
                packets.append(p)
                if len(packets)==1:
                    return reply(dict(Q1=9 if bad else 1, Q2=None, Q3=None))
                return reply({q['id']:1 for q in p['current_items']})
            rec, state = self.run_one(data, answer)
            self.assertEqual(rec['answers'], dict(Q1='A', Q2='A', Q3='A'))
            self.assertEqual([(r['item'],r['reason']) for r in rec['reviews']],
                             [('Q2','open_blank'),('Q3','reopened')])
            self.assertEqual(packets[-2]['current_items'][0]['text'],'Describe?')
            self.assertEqual(packets[-1]['current_items'][0]['text'],'More?')
            self.assertEqual(packets[-2]['referenced_prior_answers'],{'Q1':'A'})
            self.assertTrue(data['questions'][1]['text'].startswith('Only if'))

    def test_eligible_body_preserves_limits_and_compound_qualifiers(self):
        qs = form(items=4)['questions']
        qs[1].update(type='multi', text='仅当 Q1 选择“A”时回答。选择背景？选1至2项。否则跳过。')
        qs[2]['text']='Only if Q1 is "A", at weekends?'
        qs[3]['text']='Only if Q1 is "Z". Would you?'
        bodies = {}
        pilot.pilot_rules.compile_routes(qs,open_text=bodies)
        self.assertEqual(bodies,{'Q2':'选择背景？选1至2项。'})

    def test_failed_last_review_does_not_pass(self):
        data = dict(form(items=2), retryRounds=1)
        data['questions'][1]['text'] = 'Only if Q1 is "B". Detail?'
        rec, state = self.run_one(data, complete)
        self.assertNotIn('answers',rec)
        self.assertEqual(state['rounds'][-1]['passed'],0)
        self.assertEqual(rec['checkpoint']['completed'],{'Q1':'A'})
        self.assertEqual(rec['checkpoint']['reviews'][-1]['original'],'A')

    def test_generation_is_signed_and_independent_of_connection(self):
        data = dict(form(items=2), generation='focused',
                    connection={'provider':'deepseek','model':'test','pilotGeneration':'standard'})
        seen = []
        def answer(cx,system,**kwargs):
            seen.append(cx['pilotGeneration'])
            return complete(cx,system,**kwargs)
        rec, state = self.run_one(data,answer)
        reviewed = dict(data,responses=[rec],receipts=[state['receipt']])
        self.assertEqual(seen,['focused'])
        self.assertEqual(handle('analyze',reviewed)['audit']['temperatureRequested'],0.35)
        with self.assertRaises(ValueError):
            handle('analyze', dict(reviewed, generation='standard'))
        with self.assertRaises(ValueError):
            handle('plan', dict(data, generation='unknown'))

    def test_routines_and_current_partner_consistent_in_small_context(self):
        for lang in ('zh','en'):
            rows = pilot.pilot_profiles.profiles(lang)
            self.assertEqual(len({row['routine'] for row in rows}),200)
            for row in rows:
                brief=pilot.pilot_profiles.model_profile(row,lang,True)
                full=pilot.pilot_profiles.model_profile(row,lang)
                self.assertTrue(brief.items() <= full.items())
                self.assertIn('routine',brief)
                self.assertNotRegex(brief['routine'], r'Q[0-9]+')
                self.assertEqual(brief['partnered'],row['relationship'] in (
                    '未婚恋爱中','未婚同居','已婚','离异恋爱中','Unmarried, in a relationship',
                    'Unmarried, living with a partner','Married','Divorced, in a relationship'))

    def test_unreported_blank_motives_are_not_inferred(self):
        data = form(items=2)
        def answer(connection,system,*,pilot):
            return reply(dict(Q1=None,Q2=dict(blank="uncertain")))
        rec, state = self.run_one(data,answer)
        self.assertEqual(rec["blankCodes"],{"Q2":"uncertain"})
        self.assertEqual(rec["answers"],{"Q1":"","Q2":""})


if __name__ == "__main__":
    unittest.main()
