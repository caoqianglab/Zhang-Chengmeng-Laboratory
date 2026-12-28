"""Checks for exclusive demand categories, rounded components and interpretation."""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product, combinations_with_replacement
import unittest, sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
import demand


def request():
    return dict(exclusive=True, comparable=True, cleared=True, precision=0, basis="both",
                population="Eligible respondents", period="Survey year", source="Illustrative table",
                weighting="Survey weights",items=[
                    dict(label="Appointments",unmet="48",receipt=["31","1"],demand="80"),
                    dict(label="Follow-up",unmet="30",receipt=["5"],demand="35")])


class DemandTest(unittest.TestCase):
    def test_reversal(self):
        x=demand.handle(request())
        for key in ("comparison","components"):
            self.assertEqual(x[key]["order"],"reversed")
            self.assertGreater(x[key]["all"]["lo"],0)
            self.assertLess(x[key]["among"]["hi"],0)
        self.assertAlmostEqual(x["items"][0]["results"]["among"]["lo"],100*47.5/80.5)

    def test_gate(self):
        for gate in ("exclusive","comparable","cleared"):
            for v in (False,None,"yes",1):
                with self.assertRaises(ValueError):demand.handle(dict(request(),**{gate:v}))

    def test_distinct(self):
        x=request()
        x["items"][1]["label"]="appointments "
        with self.assertRaises(ValueError):demand.handle(x)

    def test_bad_inputs(self):
        for a in ("",None,-1,"0.8","<1","10%","nan","100.1",True,"7,0","1e2"):
            x=request()
            x["items"][0]["unmet"]=a
            with self.assertRaises(ValueError):demand.handle(x)
        for p in ("0",True,0.0,-1,5):
            with self.assertRaises(ValueError):demand.handle(dict(request(),precision=p))

    def test_tables(self):
        for basis in ("components","total","both"):
            for r in (None,{},[None],["<1",">90","<1"],["*"],["<0"],[">100"],[""],["<1","N/A"]):
                x=dict(request(),basis=basis)
                x["items"][0]["receipt"]=r
                with self.assertRaises(ValueError):demand.handle(x)

    def test_boundary(self):
        for r in (["<1"],[">1"],["<0.5","<0.5"]):
            with self.assertRaises(ValueError):demand.quantify("40",r,"41",None)
        for r in (["<1"],[">0.75"],["0.25","<1"]):
            obj,_=demand.quantify("40",r,"40.90",None)
            self.assertEqual(obj["among"],(Q(400,409),)*2)

    def test_alternative(self):
        x=request()
        x["items"][1].update(unmet="10",receipt=["2"],demand="11")
        r=demand.handle(x)["items"][1]
        self.assertLess(r["results"]["all"]["hi"],r["components"]["all"]["hi"])
        x["items"][1]["demand"]="16"
        with self.assertRaises(ValueError):demand.handle(x)
        x["basis"]="components"
        with self.assertRaises(ValueError):demand.handle(x)
        for k in x["items"]:k.pop("demand")
        self.assertIsNone(demand.handle(x)["components"])

    def test_count_unknown(self):
        for u,r,d in [("0",[],"0"),("0",["0"],"")]:
            self.assertIsNone(demand.quantify(u,r,d,0)[0]["among"])
        u=demand.partition((Q(0),Q(1)),(Q(0),Q(1),False,False),(Q(1),Q(1)))
        self.assertEqual(u["among"],(0,1))
        with self.assertRaises(ValueError):demand.quantify("72",[],"38",None)

    def test_no_forced_sign(self):
        x=request()
        x["items"][1].update(unmet="47",demand="52")
        self.assertEqual(demand.handle(x)["comparison"]["order"],"undetermined")
        x["items"][1].update(unmet="0",demand="0",receipt=["0"])
        self.assertEqual(demand.handle(x)["comparison"]["order"],"undefined")
        x["items"][1].update(unmet="10",demand="30",receipt=["20"])
        self.assertEqual(demand.handle(x)["comparison"]["order"],"same")

    def test_total_only(self):
        x=request()
        x["items"]=x["items"][:1]
        x.update(basis="total",comparable=False)
        x["items"][0].pop("receipt")
        r=demand.handle(x)
        self.assertIsNone(r["comparison"])
        self.assertAlmostEqual(r["items"][0]["results"]["among"]["hi"],100*48.5/79.5)
        x["items"][0]["receipt"]=["18"]
        with self.assertRaises(ValueError):demand.handle(x)

    def test_integer_polygons(self):
        # All vertices of these triangles clipped by integer box and sum
        # constraints lie on the integer lattice. Enumerate the lattice directly.
        for n in range(1,5):
            pairs=list(combinations_with_replacement(range(n+1),2))
            for u,r,d in product(pairs,repeat=3):
                pts=[(x,y) for x in range(u[0],u[1]+1)for y in range(r[0],r[1]+1)if d[0]<=x+y<=d[1]]
                convert=lambda a:tuple(Q(i,n)for i in a)
                args=(convert(u),(*convert(r),False,False),convert(d))
                if not pts:
                    with self.assertRaises(ValueError):demand.partition(*args)
                    continue
                v=demand.partition(*args)
                for key,g in [("all",[Q(x,n)for x,y in pts]),("demand",[Q(x+y,n)for x,y in pts]),
                              ("among",[]if (0,0)in pts else[Q(x,x+y)for x,y in pts])]:
                    self.assertEqual(v[key],(min(g),max(g)) if g else None)
