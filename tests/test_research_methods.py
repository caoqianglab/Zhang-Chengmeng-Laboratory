"""Independent numerical checks using constructed, nonparticipant data only."""
from decimal import Decimal
import json
import math
import unittest

import numpy as np
from scipy import optimize, stats
from scipy.linalg import null_space
import research_methods as rm


def rows(data):
    return '\n'.join(','.join(map(str,row)) for row in data)


def run(action, table):
    output = rm.handle(action, {'text':table})
    json.dumps(output,allow_nan=False)
    width = len(output['table'][0])
    assert 0 < width <= 8 and all(len(r) == width for r in output['table'])
    return output


class Synthesis(unittest.TestCase):
    def test_equal_se_reml_closed_form(self):
        x = np.arange(12)
        y = x*.25 + np.cos(x)
        line = stats.linregress(x,y)
        d = run('meta_regression',rows(zip(y,np.full(12,.1),x)))
        self.assertAlmostEqual(d['metrics']['slope'],line.slope,places=10)
        expected = np.sum((y - line.intercept - line.slope*x)**2)/10 - .01
        self.assertAlmostEqual(d['metrics']['tau2'],expected,places=6)
        self.assertAlmostEqual(float(d['table'][2][2]),line.stderr,places=5)

    def test_unequal_errors_independent_restricted_likelihood(self):
        x = np.linspace(.01,1,14)
        y = np.cos(np.arange(14)) + x
        s = x/3 + .07
        z = np.c_[np.ones(14),x]
        # Use orthogonal error contrasts to eliminate the regression coefficients.
        h = null_space(z.T)
        r = h.T@y
        def criterion(tau2):
            v = h.T @ np.diag(s*s+tau2) @ h
            return np.linalg.slogdet(v)[1]+r@np.linalg.solve(v,r)
        variance = optimize.minimize_scalar(criterion,method='bounded',bounds=(0,3),options={'xatol':1e-12}).x
        w = np.diag(1/(s*s+variance))
        beta = np.linalg.solve(z.T@w@z,z.T@w@y)
        d = run('meta_regression',rows(zip(y,s,x)))
        self.assertAlmostEqual(d['metrics']['tau2'],variance,places=6)
        self.assertAlmostEqual(d['metrics']['slope'],beta[1],places=6)
        self.assertAlmostEqual(float(d['table'][1][1]),beta[0]+beta[1]*x.mean(),places=4)

    def test_kh_boundary_and_exact_decimal_slope(self):
        d = run('meta_regression',rows((Decimal('1e11')+Decimal('.000001')*i,.01,i)for i in range(10)))
        self.assertEqual(d['metrics']['tau2'],0)
        self.assertEqual(d['metrics']['inflation'],1)
        self.assertAlmostEqual(d['metrics']['slope'],1e-6,places=14)
        self.assertAlmostEqual(float(d['table'][2][2]),.01/math.sqrt(82.5),places=7)

    def test_meta_invalid(self):
        for raw in ['1,.2,1\n'*10,'1,.2,1\n'*9+'1,0,2','1,.2,1\n'*8+'2,.2,2']:
            with self.assertRaises(ValueError):
                run('meta_regression',raw)

    def test_prediction_intervals(self):
        d = run('prediction_interval','0,.1,.2,10\n0,.1,.4,10')['table']
        lo,hi = stats.t.interval(.95,8,scale=math.sqrt(.05))
        self.assertAlmostEqual(float(d[1][6]),math.exp(lo),places=5)
        self.assertAlmostEqual(float(d[1][7]),math.exp(hi),places=4)
        self.assertLess(float(d[2][6]),float(d[1][6]))
        self.assertGreater(float(d[2][7]),float(d[1][7]))
        self.assertEqual(d[1][3:6],d[2][3:6])

    def test_prediction_input_checks(self):
        for raw in ['1,1,1,2','1,1,1,11.3','0,1,-1,10','0,0,1,10','700,1,1,10']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                run('prediction_interval',raw)


class Measurement(unittest.TestCase):
    def test_tost_matches_individual_differences(self):
        a = np.arange(12,dtype=float)
        b = a + 0.2*np.cos(a)
        d = run('paired_tost',rows([[len(a),a.mean(),a.std(ddof=1),b.mean(),b.std(ddof=1),np.corrcoef(a,b)[0,1],.15]]))
        r = list(map(float,d['table'][1][1:]))
        self.assertAlmostEqual(r[0],(b-a).mean(),places=7)
        self.assertAlmostEqual(r[1],stats.sem(b-a),places=6)
        self.assertAlmostEqual(r[-2],stats.ttest_1samp(b-a,-.15,alternative='greater').pvalue,places=6)
        self.assertAlmostEqual(r[-1],stats.ttest_1samp(b-a,.15,alternative='less').pvalue,places=6)
        self.assertIn('Equivalence supported',d['method'])

    def test_paired_difference_offset_and_limits(self):
        d = run('paired_tost','50,100000000000,1,100000000000.000003,1,.5,.01')
        self.assertEqual(float(d['table'][1][1]),3e-6)
        self.assertIn('not established',d['method'])
        for raw in ['3,0,1,0,1,.2,1','10,0,1,0,1,1,1','10,0,1,0,1,1.00000000000000001,1',
                    '10,0,1,0,1,.5,0','10,0,1,0,1,.5,1\n'*2]:
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                run('paired_tost',raw)

    def test_icc_rater_offset(self):
        x = np.arange(10)
        data = np.c_[x,x+1,x+2]
        v = run('reliability_icc',rows(data))
        # No interaction. Rater offset variance is one, target variance is 55/6.
        self.assertAlmostEqual(float(v['table'][1][1]),55/61,places=5)
        self.assertAlmostEqual(float(v['table'][3][1]),55/57,places=5)
        self.assertEqual(float(v['table'][2][1]),1)
        self.assertEqual(float(v['table'][4][1]),1)
        self.assertEqual(v,run('reliability_icc',rows(data)))

    def test_icc_degenerate_design(self):
        for raw in ['1,1\n'*10,'2,1\n'*10,'1\n'*10,'1,0\n'*9,'1,2\n'*9+'2,']:
            with self.assertRaises(ValueError):
                run('reliability_icc',raw)

    def test_auc_direct_pair_matrix(self):
        a,b = [1,2,3,4,5],[3,4,6,7,8]
        raw = rows([(0,i) for i in a]+[(1,i) for i in b])
        d = run('auc',raw)['table']
        concordance = np.array([[float(y>x)+.5*(y==x) for x in a]for y in b])
        self.assertAlmostEqual(float(d[1][1]),concordance.mean(),places=7)
        se = math.sqrt(sum(np.var(concordance.mean(axis=j),ddof=1)/5 for j in (0,1)))
        self.assertAlmostEqual(float(d[1][2]),se,places=5)
        self.assertEqual(list(map(lambda row:float(row[1]),d[2:])),[.6,.6,.6,.6,.8,1])

    def test_auc_orientation_and_decimal_ties(self):
        for a,b,auc in [('100000000000.000001','100000000000.000002',1),('3','1',0)]:
            d = run('auc',f'0,{a}\n'*5+f'1,{b}\n'*5)['table'][1]
            self.assertEqual(float(d[1]),auc)
            self.assertEqual(d[3:],['—','—'])

    def test_auc_invalid(self):
        for raw in ['0,1\n'*5+'1,1\n'*5,'0,1\n'*4+'1,2\n'*6,'0,1\n'*5+'2,2\n'*5,'0,1\n'*5+'1.00000000000001,2\n'*5]:
            with self.assertRaises(ValueError):
                run('auc',raw)


if __name__=='__main__':
    unittest.main()

