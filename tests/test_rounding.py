"""Shared denominators, rounded release decisions and disclosure checks."""
from fractions import Fraction as Q
from pathlib import Path
from unittest import TestCase
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
import pairing as core

def example(u="35",r="35",v="12",s="12",precision=0):
    return dict(precision=precision,base="joint",mode="percent",cleared=True,paired=True,
                distinct=True,population="Respondents to both questions",period="Same period",
                weighting="Survey weights",source="Worked example",barrier="Barrier",contact="Contact",
                groups=[dict(label="Group A",u=u,r=r),dict(label="Group B",u=v,r=s)])

class Rounding(TestCase):
    def test_union_partition(self):
        obj=example('30','40','20','15','exact')
        obj['groups'][0]['h']='10'
        obj['groups'][1]['h']='8'
        result=core.handle(obj)
        for group in result['groups']+[dict(range={k:r['range']for k,r in result['comparisons'].items()})]:
            y=group['range']
            self.assertAlmostEqual(y['alone']['lo']+y['shared']['lo'],y['either']['lo'])
        self.assertAlmostEqual(result['groups'][0]['range']['alone']['hi'],100/3)
        self.assertAlmostEqual(result['groups'][1]['range']['shared']['hi'],800/27)
    def test_plan_uses_margins_only(self):
        obj=example()
        initial=core.handle(obj)
        for g,h in zip(obj['groups'],['6','3']):g.update(h=h)
        complete=core.handle(obj)
        for key,m in initial['comparisons'].items():
            row=complete['comparisons'][key]
            self.assertEqual(m['priority'],row['priority'])
            if key in ('u','r'):continue
            t=m['priority']
            self.assertLessEqual(row['first']['width'],t['after_a']+1e-10)
            self.assertLessEqual(row['second']['width'],t['after_b']+1e-10)
    def test_order_changes_when_rates_are_rounded(self):
        o=example()
        row=core.handle(o)
        x,y=[g['margins']['either']['width']for g in row['groups']]
        self.assertLess(x,y)
        self.assertEqual(row['comparisons']['either']['priority']['choice'],'A')
    def test_swap_groups(self):
        obj=example('43','79','61','42',1)
        result=core.handle(obj)
        obj['groups'].reverse()
        swapped=core.handle(obj)
        for k in result['comparisons']:
            a=result['comparisons'][k];b=swapped['comparisons'][k]
            self.assertEqual(a['range']['lo'],-b['range']['hi'])
            self.assertEqual(a['range']['hi'],-b['range']['lo'])
            if a['priority']:
                self.assertEqual(a['priority']['after_a'],b['priority']['after_b'])
                self.assertEqual(a['priority']['guaranteed'],b['priority']['guaranteed'])
    def test_no_assumed_denominators(self):
        r=core.handle(example("0","0"))
        for k in ('overlap','either','alone','shared'):
            self.assertIsNone(r['comparisons'][k]['range'])
            self.assertIsNone(r['comparisons'][k]['priority'])
    def test_high_precision(self):
        for decimal in range(5):
            r=core.handle(example('70','94','53','40',decimal))
            for key in ['h','alone','shared','overlap','either','without']:
                p=r['comparisons'][key]['priority']
                self.assertAlmostEqual(p['guaranteed'],p['start']-min(p['after_a'],p['after_b']))
    def test_all_feasible_bins(self):
        for i,j in [(0,0),(0,80),(1,1),(2,6),(9,30),(19,19),(24,10),(41,57),(65,99),(86,93),(94,100),(100,100)]:
            u,r=core.decimal(i,0),core.decimal(j,0)
            got=core.rounded_widths(i,j,0)
            observed={k:[]for k in got}
            for h in range(101):
                try:table=core.feasible(u,r,core.decimal(h,0))
                except ValueError:continue
                for k in observed:
                    lo,hi=table[k]
                    observed[k].append(hi-lo)
            self.assertEqual(got,{k:max(vals)for k,vals in observed.items()})
    def test_reject_inconsistent_grid(self):
        for level in (True,None,-1,5,"1"):
            with self.assertRaises(ValueError):core.rounded_widths('50','30',level)
        with self.assertRaises(ValueError):core.rounded_widths('1.5','7',0)
    def test_design_covariance(self):
        prefix='replicate,u_a,r_a,h_a,u_b,r_b,h_b\n'
        content=prefix+'\n'.join(f'{i},30,40,{10+(i>0)},20,15,{8+(i>0)}'for i in range(81))
        r=core.handle(example()|dict(mode='sdr',csv=content))
        error=2*abs(1100/59-900/26-1000/60+800/27)
        self.assertAlmostEqual(r['comparisons']['shared']['sampling']['se'],error)
    def test_disclosure_permission_still_required(self):
        for tag in ('cleared','paired','distinct'):
            with self.assertRaises(ValueError):core.handle(example()|{tag:False})
