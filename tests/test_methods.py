"""Independent arithmetic and boundary checks for the study methods toolkit."""
import json
import math
from fractions import Fraction
import unittest

import numpy as np
from scipy import stats
import methods


def calc(operation,**inputs):
    result=methods.handle(operation,inputs)
    json.dumps(result,allow_nan=False)
    return result["table"][1:]


class MethodTests(unittest.TestCase):
    def test_power(self):
        # Known two-sided 80% power values for d=0.5, alpha 5%.
        for name,n,achieved in [('paired',34,.80778),('independent',64,.80146)]:
            estimate=calc('power',effect=.5,alpha=.05,power=.8,type=name,loss=.2)[1]
            self.assertEqual(estimate[1],n)
            self.assertEqual(estimate[2],math.ceil(n*1.25))
            self.assertAlmostEqual(float(estimate[3]),achieved,4)

    def test_recruitment_exact_fraction(self):
        for loss in (.8,.9,.7):
            expected=math.ceil(385/(1-Fraction(str(loss))))
            self.assertEqual(calc("precision",proportion=.5,margin=.05,design_effect=1,loss=loss)[0][1],expected)
            estimate=calc('power',effect=.5,alpha=.05,power=.8,type='paired',loss=loss)[1]
            self.assertEqual(estimate[2],math.ceil(34/(1-Fraction(str(loss)))))

    def test_precision(self):
        self.assertEqual(calc('precision',proportion=.5,margin=.05,design_effect=1,loss=0)[0],[385,385,385])
        self.assertEqual(calc('precision',proportion=.1,margin=.05,design_effect=2,loss=.2)[0],[277,347,769])

    def test_adjustment_preserves_order(self):
        rows=calc('adjust',text='.04\n.01\n.4\n.03')
        np.testing.assert_allclose(np.array(rows,float)[:,2:],[[.0533333333,.09,.16],[.04,.04,.04],[.4,.4,1],[.0533333333,.09,.12]],rtol=1e-5)
        repeated=calc('adjust',text='0\n.1\n.1\n1')
        self.assertEqual(repeated[1][2:],repeated[2][2:])

    def test_missing(self):
        np.testing.assert_allclose(np.array(calc('missing',events=12,observed=48,eligible=60)[0],float),[.25,.2,.4,.2])
        with self.assertRaises(ValueError):calc('missing',events=12,observed=11,eligible=60)

    def test_binary(self):
        table=calc('binary',events_a=9,total_a=10,events_b=3,total_b=10)
        self.assertAlmostEqual(float(table[0][1]),.6)
        a,b=[stats.binomtest(i,10).proportion_ci(method="wilson") for i in (9,3)]
        self.assertAlmostEqual(float(table[0][2]),.6-math.hypot(.9-a.low,b.high-.3),5)
        self.assertAlmostEqual(float(table[0][3]),.6+math.hypot(a.high-.9,.3-b.low),5)
        self.assertAlmostEqual(float(table[1][1]),3)
        self.assertAlmostEqual(float(table[2][1]),21)
        edge=calc('binary',events_a=0,total_a=10,events_b=3,total_b=10)
        self.assertAlmostEqual(float(edge[0][1]),-.3)
        self.assertAlmostEqual(float(edge[1][1]),1/7,5)
        self.assertAlmostEqual(float(edge[2][1]),(.5*7.5)/(10.5*3.5),5)

    def test_reliability(self):
        # Three parallel items differing only by an offset are perfectly consistent.
        table='\n'.join(f'{i},{i+1},{i+2}' for i in range(1,11))
        a=methods.handle('scale',{'text':table})
        self.assertIn('α = 1.',a['method'])
        for row in a['table'][1:]:self.assertEqual(row[-2:],['1','1'])
        self.assertEqual(a,methods.handle('scale',{'text':table}))

    def test_policy(self):
        items=calc('policy',text='20,100\n30,100\n15,100\n18,100')
        self.assertEqual([float(x[1]) for x in items],[10,3,7])
        w=1.95996398454*math.sqrt(16+21+12.75+14.76)
        np.testing.assert_allclose(np.array(items[-1][2:],float),[7-w,7+w],rtol=5e-5)

    def test_weights(self):
        rows=calc('weights',text='1,1\n2,1\n3,1\n4,1\n5,2')
        expected=[(3,5,math.sqrt(.5)),(10/3,4.5,None),((10+5*1.8)/5.8,5.8**2/(4+1.8**2),None)]
        for row,(m,n,se) in zip(rows,expected):
            self.assertAlmostEqual(float(row[1]),m,4)
            self.assertAlmostEqual(float(row[2]),n,4)
            if se is not None:self.assertAlmostEqual(float(row[3]),se,4)

    def test_agreement(self):
        a=calc('agreement',text='1,0\n2,2\n3,4\n4,6\n5,8')
        expected=[1,1-2.7764451052/math.sqrt(2),1+2.7764451052/math.sqrt(2),1-1.95996398454*math.sqrt(2.5),1+1.95996398454*math.sqrt(2.5)]
        np.testing.assert_allclose(np.array(a[0],float),expected,rtol=5e-5)

    def test_tost(self):
        a=calc('equivalence',estimate=0,se=1,df=1,margin=1)[0]
        # With one degree of freedom t is standard Cauchy.
        w=math.tan(math.pi*.45)
        np.testing.assert_allclose(np.array(a,float),[-w,w,.25,.25,.25],rtol=5e-5)
        row=calc('equivalence',estimate=3,se=1,df=40,margin=3)[0]
        self.assertEqual(float(row[-1]),.5)

    def test_intersection(self):
        text='a,x\n'*5+'a,y\n'*2+'b,x\n'*3+'b,y\n'*5
        a=calc('intersection',text=text,minimum=5)
        self.assertEqual(a[0][1:],['2','0','0'])
        self.assertEqual(a[1][1:],['2','0','0'])
        self.assertEqual(a[2][1:],['4','0.5','0.33333'])
        self.assertEqual(calc('intersection',text=text,minimum=6)[2][1:],['Withheld']*3)

    def test_invalid_data(self):
        for operation,kw in [
            ('precision',dict(proportion=.2,margin=0,design_effect=1,loss=0)),
            ('binary',dict(events_a=0,total_a=10,events_b=0,total_b=10)),
            ('binary',dict(events_a=20,total_a=10,events_b=0,total_b=10)),
            ('adjust',dict(text='0.1\n1.2')),
            ('weights',dict(text='1,0\n'*5)),
            ('policy',dict(text='1,1\n'*4)),
            ('scale',dict(text='2,2\n'*6)),
            ('agreement',dict(text='NaN,1\n'*6)),
            ('intersection',dict(text='a,\n'*6,minimum=5))
        ]:
            with self.subTest(operation=operation),self.assertRaises(ValueError):
                calc(operation,**kw)

