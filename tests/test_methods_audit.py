"""Synthetic cross-checks. Run with --record for machine-readable arithmetic."""
from itertools import product
import json
import math
from pathlib import Path
import sys
import unittest

from scipy.integrate import quad
from scipy.special import ndtr, chdtri, stdtrit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import methods


def conditional_power(n, paired=False, effect=.001, alpha=1e-5):
    """Integrate two normal tails conditional on a chi-square variance.
    This calculation uses neither the noncentral F nor noncentral t CDF.
    The normal probability transform keeps integration stable at high df.
    """
    factor = 1 if paired else 2
    df = factor*(n-1)
    critical = -stdtrit(df, alpha/2)
    shift = effect*math.sqrt(n/factor)

    def conditional_beta(z):
        variance = chdtri(df, ndtr(-z))/df
        bound = critical*math.sqrt(variance)
        return (ndtr(bound-shift)-ndtr(-bound-shift))*math.exp(-.5*z*z)/math.sqrt(2*math.pi)

    return 1-quad(conditional_beta, -8, 8, epsabs=1e-15, epsrel=1e-13)[0]


def response(action, **d):
    r = methods.handle(action,d)
    json.dumps(r,allow_nan=False)
    return r


def reference():
    # A single auditable scalar for each method, separate from the extended tests.
    # Each tuple gives action, input, one-based result row, zero-based column,
    # and the independently worked value. No person-level source is used.
    sample='0,0\n'*12+'1,0\n'*8+'0,1\n'*6+'1,1\n'*14
    cases = [
        ('meta_regression',dict(text='\n'.join(f'{j/10+(j%2)*.1},0.2,{j}' for j in range(10))),2,1,8.5/82.5),
        ('prediction_interval',dict(text='0.2,0.1,0.15,12'),1,3,math.exp(.2)),
        ('paired_tost',dict(text='30,10,2,10.2,2,.7,1'),1,2,math.sqrt((4+4-8*.7)/30)),
        ('reliability_icc',dict(text='\n'.join(f'{j},{j}' for j in range(10))),1,1,1),
        ('auc',dict(text='0,1\n0,2\n0,3\n0,4\n0,5\n1,3\n1,4\n1,6\n1,7\n1,8'),1,1,21/25),
        ('clustered',dict(text='5,20\n8,20\n12,20\n9,20\n6,20'),1,4,math.sqrt(30*5/4)/100),
        ('paired_rates',dict(text='50,20,10,40'),3,1,10/120),
        ('trend',dict(text='10,50\n20,50\n30,50'),1,1,20/math.sqrt(100*60*90/(150*149))),
        ('equity_index',dict(text='10,50\n25,50\n40,50'),3,1,700/9),
        ('agreement_limits',dict(text='45,100,43,100,0.15'),1,0,2/100),
        ('logistic',dict(text=sample),1,3,(14*12)/(6*8)),
        ('modified_poisson',dict(text=sample),1,3,14/8),
        ('welch',dict(text='20,5,30\n15,4,25'),1,2,math.sqrt(25/30+16/25)),
        ('rank_sum',dict(text='A,3\nA,5\nA,7\nA,8\nA,10\nB,1\nB,2\nB,4\nB,6\nB,9'),1,1,sum(a>b for a in [3,5,7,8,10] for b in [1,2,4,6,9])),
        ('fisher',dict(text='1,10\n11,14'),5,4,2*(math.comb(12,10)+12*math.comb(12,9))/math.comb(24,10)),
        ('mh',dict(text='12,40,6,35\n8,30,7,45'),1,1,(12*29+8*38)/(28*6+22*7)),
        ('composition_gap',dict(text='15,20,18,30\n8,40,6,20'),1,7,100*(23/60-24/50)),
        ('cascade',dict(text='100\n75\n55\n40'),4,6,40),
        ('selection',dict(text='30,60,80\n20,50,75'),2,5,100*(30/80-45/75)),
        ('care',dict(text='45,20,5,25'),2,3,20/65),
        ('rounding',dict(text='30,50.0,110'),1,5,60),
        ('omnibus',dict(text='10,20\n28,40\n33,60'),1,4,71/6),
        ('power',dict(type='independent',effect=.001,power=.9999,alpha=.00001,loss=0),2,1,132395178),
        ('precision',dict(proportion=.5,margin=.05,design_effect=1,loss=0),1,0,385),
        ('adjust',dict(text='.04\n.01\n.4\n.03'),1,2,.04*4/3),
        ('missing',dict(events=8,observed=20,eligible=32),1,2,(8+12)/32),
        ('binary',dict(events_a=9,total_a=10,events_b=3,total_b=10),3,1,9*7/3),
        ('scale',dict(text='1,2,3\n2,3,4\n3,4,5\n4,5,6\n5,6,7'),1,2,1),
        ('policy',dict(text='20,100\n30,100\n15,100\n18,100'),3,1,(30-20)-(18-15)),
        ('weights',dict(text='1,1\n2,1\n3,1\n4,1\n5,2'),2,2,6**2/8),
        ('agreement',dict(text='1,0\n2,2\n3,4\n4,6\n5,8'),1,0,(-1+0+1+2+3)/5),
        ('equivalence',dict(estimate=0,se=1,df=1,margin=1),1,4,.5-math.atan(1)/math.pi),
        ('intersection',dict(text='a,x\n'*5+'a,y\n'*2+'b,x\n'*3+'b,y\n'*5,minimum=5),3,3,5/15),
        ('standardize',dict(text='20,100,5,50,1\n45,50,80,100,1'),2,3,50*(.2-.1+.9-.8)),
        ('rubin',dict(text='1,.2\n2,.3\n3,.4'),8,1,(.04+.09+.16)/3+4/3),
        ('mcnemar',dict(text='30,12,4,54'),11,1,2*sum(math.comb(16,i) for i in range(5))/2**16),
        ('ordinal',dict(text='1,1\n2,2\n3,2\n4,5\n5,5\n1,4',min_score=1,max_score=5),1,1,1-(5/24)/(16/36)),
        ('multi_rater',dict(text='a,a,b\na,,a\nb,b,b\nb,,a\na,b,b\na,,'),1,1,1-6/7),
        ('screening',dict(neither=78,a_only=8,b_only=2,both=12),5,1,46/71),
        ('overlap',dict(unique_a=40,unique_b=20,shared=40),5,1,40/100)
    ]
    run = {'synthetic':True,'methods':{}}
    for task, inputs, row, col, expected in cases:
        tab = response(task,**inputs)['table']
        actual = float(tab[row][col])
        if not math.isclose(actual,expected,rel_tol=5.1e-5,abs_tol=1e-12):
            raise AssertionError((task,actual,expected))
        run['methods'][task] = dict(inputs=inputs,field=tab[0][col],row=row,
                                  expected=expected,displayed=actual,passed=True)
    n = int(run['methods']['power']['displayed'])
    run['independent_power_check'] = {str(i):conditional_power(i) for i in (n-1,n)}
    if not run['independent_power_check'][str(n-1)] < .9999 <= run['independent_power_check'][str(n)]:
        raise AssertionError('Noncentral F search failed its independent integral')
    return run


class RegressionAudit(unittest.TestCase):
    def test_all_40_reference_checks(self):
        self.assertEqual(len(reference()['methods']),40)

    def test_large_power_integral_and_tiny_design(self):
        for paired in (True, False):
            design='paired' if paired else 'independent'
            r=response('power',effect=.001,alpha=.00001,power=.9999,type=design,loss=.95)
            n=next(row[1] for row in r['table'] if row[0]=='Minimum')
            self.assertLess(conditional_power(n-1,paired),.9999)
            self.assertGreaterEqual(conditional_power(n,paired),.9999)
            self.assertNotIn('Undefined',str(r))
            small=response('power',effect=5,alpha=.25,power=.5,type=design,loss=0)['table'][1:]
            self.assertEqual(small[0][:2],['Minimum',2])
            self.assertNotIn('Smaller',str(small))

    def test_power_boundaries(self):
        for e,a,p,t in product((.001,.01,.1,.3,1,2,5),(.00001,.01,.05,.25),(.5,.8,.99,.9999),('paired','independent')):
            with self.subTest(effect=e,alpha=a,power=p,design=t):
                out=response('power',effect=e,alpha=a,power=p,type=t,loss=0)
                self.assertNotIn('Undefined',str(out))
                ns=[v[1] for v in out['table'][1:]]
                self.assertEqual(ns,sorted(set(ns)))

    def test_empty_observed_sample(self):
        self.assertEqual(response('missing',events=0,observed=0,eligible=12)['table'][1],
                         ['Undefined','0','1','1'])

    def test_decimal_sums_and_scale_invariance(self):
        with self.assertRaisesRegex(ValueError,'no variability'):
            response('scale',text='0.1,0.2\n0.2,0.1\n0.3,0.0\n0.0,0.3\n0.15,0.15')
        for suffix in ('','e-250'):
            report=response('scale',text='\n'.join(f'{i}{suffix},{i}{suffix}' for i in range(1,6)))
            self.assertIn('α = 1.',report['method'])
        self.assertEqual(response('weights',text='0.1,1\n'*5)['table'][2][3],'0')

    def test_equal_policy_changes(self):
        result=response('policy',text='20,100\n30,100\n10,100\n20,100')
        self.assertEqual(result['table'][-1][1],'0')

    def test_input_formats(self):
        self.assertEqual(response('adjust',text='\ufeff.03\r.05\r.15\r'),response('adjust',text='.03\n.05\n.15'))
        self.assertEqual(response('intersection',text='"study\tA",y\n'*5,minimum=5)['table'][3][1],'1')
        self.assertEqual(response('multi_rater',text='x,y\n'*5+',\n')['table'],
                         response('multi_rater',text='x,y\n'*5)['table'])

    def test_rejects_ambiguous_input(self):
        for task,d in [
            ('binary',dict(events_a=True,total_a=10,events_b=3,total_b=10)),
            ('missing',dict(events='2.00000000000000001',observed=5,eligible=6)),
            ('power',dict(type='other',effect=.5,alpha=.05,power=.8,loss=0)),
            ('agreement',dict(text='1,2\n'*5+',\n')),
            ('standardize',dict(text='5,10,5,10,1\n6.00000000000000001,11,5,10,2')),
            ('mcnemar',dict(text='4,1.000000000000000001,1,1')),
            ('policy',dict(text='4.0000000000000001,10\n'*4)),
            ('ordinal',dict(text='1_0,2\n'*5,min_score=1,max_score=10)),
            ('adjust',dict(text='1e-500\n.03')),
            ('adjust',dict(text='.01\n.1_0'))
        ]:
            with self.subTest(task=task),self.assertRaises(ValueError):
                response(task,**d)
        with self.assertRaises(ValueError):
            methods.handle('policy',None)

    def test_tail_underflow_is_not_exact_zero(self):
        r=response('equivalence',estimate=0,se=1,df=10000,margin=50)
        self.assertEqual(r['table'][1][-1],'<1e-300')


if __name__ == '__main__':
    if '--record' in sys.argv:
        print(json.dumps(reference(),ensure_ascii=True,allow_nan=False,indent=2))
    else:
        unittest.main()

