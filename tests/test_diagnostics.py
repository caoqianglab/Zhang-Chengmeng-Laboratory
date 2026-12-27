"""Arithmetic, denominators and input checks for literature diagnostics."""
import json
import unittest
from itertools import product
from fractions import Fraction as F

import diagnostics


def call(action, **counts):
    response = diagnostics.handle(action, counts)
    json.dumps(response, allow_nan=False)
    assert {"title","method","table","note","metrics"} <= set(response)
    assert all(len(row)==3 for row in response["table"])
    return response["metrics"]


def screening(no, a, b, yes):
    return call("screening", neither=no, a_only=a, b_only=b, both=yes)


def overlap(a, b, shared):
    return call("overlap", unique_a=a, unique_b=b, shared=shared)


class TestScreening(unittest.TestCase):
    def test_documented_screening_example(self):
        x = screening("78","8","2","12")
        self.assertEqual(x["records"],100)
        self.assertEqual(x["disagreements"],10)
        self.assertEqual(x["observed"],0.9)
        self.assertAlmostEqual(x["positive"],24/34)
        self.assertAlmostEqual(x["negative"],156/166)
        self.assertAlmostEqual(x["kappa"],46/71)
        self.assertAlmostEqual(x["ac1"],3089/3589)

    def test_small_tables_replicate_direct_probability_definitions(self):
        checked = 0
        for no, a, b, yes in product(range(5), repeat=4):
            n = no + a + b + yes
            if not n:
                continue
            x = screening(no,a,b,yes)
            p = F(a+yes,n)
            q = F(b+yes,n)
            pooled = (p+q)/2
            po = F(no+yes,n)
            self.assertAlmostEqual(x["observed"],float(po))
            self.assertAlmostEqual(x["disagreement_rate"],float(1-po))
            for k,chance in (("kappa",p*q+(1-p)*(1-q)),("ac1",2*pooled*(1-pooled))):
                self.assertAlmostEqual(x[k+"_expected"],float(chance))
                if chance==1:
                    self.assertIsNone(x[k])
                else:
                    self.assertAlmostEqual(x[k],float((po-chance)/(1-chance)))
            for key,rate,cell in (("positive",pooled,yes),("negative",1-pooled,no)):
                if rate:
                    self.assertAlmostEqual(x[key],float(F(cell,n)/rate))
                else:
                    self.assertIsNone(x[key])
            checked += 1
        self.assertEqual(checked,624)

    def test_single_category_and_complete_disagreement(self):
        no = screening(27,0,0,0)
        self.assertIsNone(no["positive"])
        self.assertIsNone(no["kappa"])
        self.assertEqual(no["ac1"],1)
        self.assertIsNone(screening(0,0,0,27)["negative"])
        opposite = screening(0,7,7,0)
        self.assertEqual(opposite["ac1"],-1)
        self.assertEqual(opposite["kappa"],-1)

    def test_rare_event_stability(self):
        self.assertEqual(screening(10**12,0,0,1)["kappa"],1)
        self.assertEqual(screening(10**12,1,0,0)["kappa"],0)

    def test_symmetry(self):
        one = screening(1,2,3,4)
        two = screening(1,3,2,4)
        for k in ("observed","positive","negative","kappa","ac1","disagreements"):
            self.assertEqual(one[k],two[k])
        self.assertEqual(one["include_a"],two["include_b"])


class TestOverlap(unittest.TestCase):
    def test_documented_overlap_example(self):
        x=overlap("40","20","40")
        self.assertEqual(x["union"],100)
        self.assertEqual(x["jaccard"],0.4)
        self.assertEqual(x["growth_from_a"],0.25)
        self.assertAlmostEqual(x["growth_from_b"],2/3)
        self.assertAlmostEqual(x["redundancy"],40/140)

    def test_retrieval_counts_checked_against_sets(self):
        checks = 0
        for a,b,c in product(range(5), repeat=3):
            if not a+b+c:
                continue
            left=set(range(a+c))
            right=set(range(a,a+c+b))
            union=left|right
            x=overlap(a,b,c)
            self.assertEqual(x["union"],len(union))
            self.assertEqual(x["shared"],len(left&right))
            self.assertEqual(x["count_a"],len(left))
            self.assertEqual(x["count_b"],len(right))
            self.assertEqual(x["jaccard"],len(left&right)/len(union))
            self.assertAlmostEqual(x["contribution_a"]+x["contribution_b"]+x["jaccard"],1)
            self.assertAlmostEqual(x["redundancy"],1-len(union)/(len(left)+len(right)))
            self.assertEqual(x["growth_from_a"],len(right-left)/len(left) if left else None)
            self.assertEqual(x["growth_from_b"],len(left-right)/len(right) if right else None)
            checks += 1
        self.assertEqual(checks,124)

    def test_identical_and_empty(self):
        self.assertEqual(overlap(0,0,5)["redundancy"],0.5)
        self.assertEqual(overlap(0,0,5)["jaccard"],1)
        self.assertIsNone(overlap(0,35,0)["growth_from_a"])
        self.assertEqual(overlap(1,50,0)["growth_from_a"],50)


class TestValidation(unittest.TestCase):
    def test_counts_required(self):
        for val in (None,True,-1,1.5,float("nan"),float("inf"),10**12+1,"", "1e3", "1.1","zero",[],{}):
            with self.subTest(val=val):
                with self.assertRaises(ValueError):
                    screening(val,0,0,10)
                with self.assertRaises(ValueError):
                    overlap(2,1,val)

    def test_no_records_and_unknown_operation(self):
        with self.assertRaises(ValueError):
            screening(0,0,0,0)
        with self.assertRaises(ValueError):
            overlap(0,0,0)
        with self.assertRaises(ValueError):
            call("screening", neither=10)
        with self.assertRaises(ValueError):
            call("unavailable")


if __name__=="__main__":
    unittest.main()

