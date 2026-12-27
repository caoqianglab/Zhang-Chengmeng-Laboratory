"""Separate item bases, retained person weights and overlap priorities."""
from pathlib import Path
import itertools,sys,unittest
from fractions import Fraction as F
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import pairing as p

def req():
    return dict(retained=True,cleared=True,distinct=True,mode='percent',base='retained',precision='exact',
        population='Respondents with both items answered',period='Previous year',source='Survey',
        weighting='One set of person weights',barrier='Cost barrier',contact='Checkup',
        groups=[dict(label='First',u='30',r='40',minU='90',minR='80'),
                dict(label='Second',u='20',r='15',minU='100',minR='100')])

class RetentionTests(unittest.TestCase):
    def test_boundaries(self):
        q=p.handle(req())
        l=q['groups'][0]
        self.assertAlmostEqual(l['range']['u']['lo'],100*2/9)
        self.assertAlmostEqual(l['range']['u']['hi'],100/3)
        self.assertAlmostEqual(l['range']['r']['lo'],25)
        self.assertAlmostEqual(l['range']['r']['hi'],50)
        self.assertEqual(l['limits'],dict(minU='90',minR='80'))
        self.assertTrue(q['groups'][1]['range']['u']['point'])
        self.assertIsNone(q['comparisons']['h']['priority'])
    def test_intervals_apply_before_restriction(self):
        obj=req();obj['precision']=1
        v=p.handle(obj)['groups'][0]['range']['u']
        self.assertAlmostEqual(v['lo'],(29.95-10)/.9)
        self.assertAlmostEqual(v['hi'],30.05/.9)
    def test_bad_weight(self):
        for k in ('minU','minR'):
            for s in ('0','-1','100.01','',None,'1e6'):
                obj=req();obj['groups'][0][k]=s
                with self.assertRaises(ValueError):p.handle(obj)
    def test_mixed_values_rejected(self):
        for attr in [dict(retained=False),dict(mode='sdr'),dict(mode='counts'),dict(cleared=False)]:
            with self.assertRaises(ValueError):p.handle(req()|attr)
        obj=req();obj['groups'][0]['h']='0'
        with self.assertRaises(ValueError):p.handle(obj)
    def test_degenerate_cases(self):
        obj=req();obj['groups'][0].update(minU='50',minR='50')
        a=p.handle(obj)
        self.assertIsNone(a['groups'][0]['range']['either'])
        self.assertIsNone(a['comparisons']['overlap']['range'])
        self.assertIsNone(a['comparisons']['either']['range'])
    def test_grid_of_all_assignments(self):
        for n in range(1,14):
            for common in range(1,n+1):
                t=F(common,n)
                for i,j in itertools.combinations_with_replacement(range(n+1),2):
                    potential=[F(x,common) for x in range(common+1)for y in range(n-common+1)if i<=x+y<=j]
                    self.assertEqual(p.paired_margin((F(i,n),F(j,n)),t),(min(potential),max(potential)))
    def test_priority_depends_on_measure(self):
        obj=req()|dict(base='joint',paired=True)
        obj['groups'][0].update(u='40',r='24')
        obj['groups'][1].update(u='11',r='10')
        q=p.handle(obj)['comparisons']
        self.assertEqual(q['h']['priority'],dict(choice='A',start=34.,after_a=10.,after_b=24.))
        self.assertEqual(q['either']['priority']['choice'],'B')
        self.assertIsNone(q['u']['priority'])
        obj['precision']=1
        self.assertTrue(p.handle(obj)['comparisons']['h']['priority']['worst_case'])
    def test_priority_no_use_of_overlap(self):
        obj=req()|dict(base='joint',paired=True)
        a=p.handle(obj)['comparisons']
        obj['groups'][0]['h']='2'
        obj['groups'][1]['h']='8'
        b=p.handle(obj)['comparisons']
        for key in a:
            p1=a[key]['priority']
            self.assertEqual(p1,b[key]['priority'])
            if p1:
                self.assertAlmostEqual(p1['after_a'],b[key]['first']['width'])
                self.assertAlmostEqual(p1['after_b'],b[key]['second']['width'])
    def test_priority_tie(self):
        obj=req()|dict(base='joint',paired=True)
        obj['groups'][0].update(u='20',r='15')
        q=p.handle(obj)['comparisons']
        self.assertEqual(q['either']['priority']['choice'],'tie')
    def test_one_group(self):
        obj=req();obj['groups']=obj['groups'][:1]
        answer=p.handle(obj)
        self.assertIsNone(answer['comparisons'])
        self.assertEqual(len(answer['groups']),1)
