"""Boundary, nonresponse and exhaustive feasibility tests."""
from pathlib import Path
import sys,itertools,unittest,math
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import pairing as p

def request():
    return dict(paired=True,cleared=True,distinct=True,mode='percent',precision='exact',
        population='All respondents with both answers',period='Previous year',source='Survey table',
        weighting='Survey weights',barrier='Cost barrier',contact='Appointment',
        groups=[dict(label='First',u='30',r='40',h='10'),dict(label='Second',u='20',r='15',h='8')])

class PairingTests(unittest.TestCase):
    def test_contract(self):
        obj=request()
        result=p.handle(obj)
        a=result['groups'][0]['range']
        self.assertAlmostEqual(a['overlap']['lo'],100/3)
        self.assertEqual(a['either']['lo'],50)
        self.assertAlmostEqual(result['comparisons']['either']['range']['lo'],50-2000/27)
        self.assertEqual(result['comparisons']['either']['margins']['sign'],'unresolved')
        self.assertEqual(result['comparisons']['either']['range']['sign'],'negative')
        self.assertAlmostEqual(result['comparisons']['without']['range']['lo'],8)
        for k in ['cleared','paired','distinct','population','source','weighting','barrier','contact','period','precision']:
            bad=obj.copy();bad.pop(k)
            with self.assertRaises(ValueError):p.handle(bad)
        for field,val in [('u','-1'),('u','nan'),('r','10%'),('h','20.1.4'),('r','101'),('h',31),('u',80)]:
            bad=request();bad['groups'][0][field]=val
            with self.assertRaises(ValueError):p.handle(bad)
    def test_counts(self):
        r=request()|dict(mode='counts',groups=[dict(label='Local group',n=60,u=29,r=38,h=16)])
        result=p.handle(r)
        self.assertAlmostEqual(result['groups'][0]['range']['either']['lo'],2900/51)
        self.assertIsNone(result['comparisons'])
        r['groups'][0]['h']=''
        v=p.handle(r)['groups'][0]['range']
        self.assertAlmostEqual(v['either']['lo'],2900/60)
        self.assertAlmostEqual(v['either']['hi'],2900/38)
        for h in (7,6,30,3.5,0,26):
            r['groups'][0]['h']=h
            with self.assertRaises(ValueError):p.handle(r)
    def test_rounding(self):
        obj=request()|dict(precision=0)
        a=p.handle(obj)['groups'][0]['range']
        self.assertAlmostEqual(a['either']['lo'],100*29.5/(29.5+40.5-9.5))
        self.assertAlmostEqual(a['either']['hi'],100*30.5/(30.5+39.5-10.5))
        obj['groups'][0]['r']='29.9'
        with self.assertRaises(ValueError):p.handle(obj)
        obj['groups'][0].update(u='0',r='0',h='')
        z=p.handle(obj)
        self.assertIsNone(z['groups'][0]['range']['overlap'])
        self.assertIsNone(z['comparisons']['either']['range'])
        obj['groups'][0].update(u='48',r='55',h='1')
        with self.assertRaises(ValueError):p.handle(obj)
    def test_eligibility(self):
        o=request()|dict(base="separate")
        for g in o["groups"]:g.update(validU="110",validR="110",pairedN="110")
        self.assertEqual(p.handle(o)["base"],"separate")
        for key,val in [("validU","109"),("validR","111"),("pairedN","109"),("pairedN",""),("pairedN",0)]:
            g=o["groups"][1];g[key]=val
            with self.assertRaises(ValueError):p.handle(o)
            g[key]="110"
        for g in o["groups"]:g.update(n=100)
        with self.assertRaises(ValueError):p.handle(o|dict(mode="counts"))
    def test_discrete_grid(self):
        n=4
        dom=list(itertools.combinations_with_replacement(range(n+1),2))
        tab=[(u,r,h) for u,r,h in itertools.product(range(n+1),repeat=3) if h<=min(u,r) and u+r-h<=n]
        for ui,ri,hi in itertools.product(dom,repeat=3):
            a=[(u,r,h) for u,r,h in tab if ui[0]<=u<=ui[1] and ri[0]<=r<=ri[1] and hi[0]<=h<=hi[1]]
            args=[tuple(F(k,n) for k in pair) for pair in [ui,ri,hi]]
            if not a:
                with self.assertRaises(ValueError):p.feasible(*args)
                continue
            res=p.feasible(*args)
            for key,fn in [('u',lambda u,r,h:F(u,n)),('r',lambda u,r,h:F(r,n)),('h',lambda u,r,h:F(h,n)),
                           ('without',lambda u,r,h:F(u-h,n)),('overlap',lambda u,r,h:F(h,u) if u else None),
                           ('either',lambda u,r,h:F(u,u+r-h) if u+r-h else None),
                           ('alone',lambda u,r,h:F(u-h,u+r-h) if u+r-h else None),
                           ('shared',lambda u,r,h:F(h,u+r-h) if u+r-h else None)]:
                vals=[fn(*v) for v in a]
                self.assertEqual(res[key],None if None in vals else (min(vals),max(vals)))
    def test_sdr(self):
        head='replicate,u_a,r_a,h_a,u_b,r_b,h_b'
        lines=[head,'0,30,40,10,20,15,8']+[f'{i},30,40,11,20,15,9' for i in range(1,81)]
        o=request()|dict(mode='sdr',csv='\n'.join(lines))
        a=p.handle(o)
        self.assertAlmostEqual(a['groups'][0]['sampling']['h']['se'],2)
        self.assertAlmostEqual(a['comparisons']['h']['sampling']['se'],0)
        self.assertAlmostEqual(a['comparisons']['either']['sampling']['se'],2*abs(3000/59-2000/26-50+2000/27))
        for variant in (lines[:-1],lines+[lines[-1]],lines[:4]+[lines[3]]+lines[5:],['replicate,record']+lines[1:]):
            with self.assertRaises(ValueError):p.handle(o|dict(csv='\n'.join(variant)))
if __name__=='__main__':unittest.main()
