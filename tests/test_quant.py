"""Numerical checks for grouping, pairing, robust regression and synthesis."""
import unittest
import math
import base64
import json
from io import BytesIO

import numpy as np
import openpyxl
from scipy.stats import t
import quant


def data(text,**kw):
    res=quant.handle("analyze",{"text":text,"spec":dict(outcome="value",**kw)})
    json.dumps(res,allow_nan=False)
    return res


def pool(text,**kw):
    res=quant.handle("pool",{"text":"study,y,se,id\n"+text,
        "spec":dict(study="study",estimate="y",se="se",**kw)})
    json.dumps(res,allow_nan=False)
    return res


class QuantTests(unittest.TestCase):
    def test_utf_and_profile(self):
        t='\ufeffsite\tvalue\n\u4e2d\u5fc3\t0\né\t\n\u4e2d\u5fc3\t2.1e-2'
        p=quant.handle('profile',{'text':t})
        self.assertEqual(p["n"],3)
        self.assertEqual(p['delimiter'],'\t')
        self.assertEqual(p['fields'][1]["missing"],1)
        self.assertEqual(p["fields"][1]["numeric"],2)
        self.assertEqual(p['fields'][0]['distinct'],2)
        self.assertEqual(p['fields'][0]['levels'],[])  # rare labels stay private

    def test_blank_or_malformed(self):
        for s in ['', 'a', 'a,a\n1,1', ',b\n1,2', 'a,b\n1', 'a,b\n1,2,3', 'a,b\n"x,3', 'a,b\n1,\x00']:
            with self.subTest(s=s),self.assertRaises(ValueError):
                quant.handle('profile',{'text':s})
        for x in ['NA','inf','1_2','1e200']:
            with self.subTest(x=x),self.assertRaises(ValueError):
                data('value\n1\n2\n3\n4\n5\n'+x)

    def test_xlsx(self):
        book=openpyxl.Workbook()
        sheet=book.active
        sheet.append(['sites','outcome'])
        sheet.append(['α',7])
        test=book.create_sheet('Second')
        test.append(['record','value'])
        for j in range(6):test.append([str(j),j])
        sheet2=book.create_sheet('Computed')
        sheet2.append(['x'])
        sheet2.append(['=SUM(1,1)'])
        mem=BytesIO()
        book.save(mem)
        inp={'b64':base64.b64encode(mem.getvalue()).decode(),'name':'in.xlsx'}
        self.assertEqual(quant.handle('profile',inp)['n'],1)
        r=quant.handle('analyze',dict(inp,sheet='Second',spec={'outcome':'value'}))
        self.assertAlmostEqual(r['points'][0][1],2.5)
        for invalid in ('Computed','No such sheet'):
            with self.assertRaises(ValueError):quant.handle('profile',dict(inp,sheet=invalid))

    def test_intersections_and_suppression(self):
        text='area,wave,value\n'
        for a in ('A','B'):
            for b in ('first','later'):
                for i in range(12):
                    text+=f'{a},{b},{int(i<(7 if a=="B" else 5))}\n'
        text+='Private label,later,1\nA,,1\nA,first,Missing\n'
        r=data(text,kind='binary',group='area',second='wave',reference='A',event='1',missing='Missing')
        self.assertEqual(len(r['points']),4)
        self.assertEqual(len(r['contrast']),3)
        self.assertNotIn('Private label',json.dumps(r))
        self.assertEqual(r['table'][1][3],'<5')
        d,l,h=r['contrast'][1][-3:]
        self.assertAlmostEqual(d,2/12)
        self.assertLess(l,d)
        self.assertGreater(h,d)
        self.assertEqual(r['table'][1][4],5)
        q=data(text,kind='binary',group='area',second='wave',reference='Private label',event='1',missing='Missing')
        self.assertNotIn('Private label',json.dumps(q))

    def test_binary_guard_both_counts(self):
        for n in [1,3,8,9]:
            with self.assertRaises(ValueError):
                data('value\n'+'y\n'*n+'n\n'*(10-n),kind='binary',event='y')
        r=data('value\n'+'y\n'*5+'n\n'*5,kind='binary',event='y')
        self.assertAlmostEqual(r['points'][0][2],0.236593090512564)
        self.assertAlmostEqual(r['points'][0][3],0.763406909487436)

    def test_newcombe(self):
        # Independently assembled from scipy.stats.binomtest Wilson intervals.
        raw='a,value\n'+'A,y\n'*27+'A,n\n'*3+'B,y\n'*9+'B,n\n'*21
        _,_,d,l,h=data(raw,threshold=3,group='a',kind='binary',event='y',reference='B')['contrast'][1]
        self.assertAlmostEqual(d,.6)
        self.assertAlmostEqual(l,.36260539218111143)
        self.assertAlmostEqual(h,.7485263223364522)

    def test_change_pairing_and_missing(self):
        raw='baseline,value\n1,2\n2,4\n3,6\n4,8\n5,10\n,9\n4,\n99,9\n'
        s=data(raw,kind='change',baseline='baseline',missing='99')['table'][1]
        self.assertEqual(s[1:4],[5,'<5',3])
        self.assertAlmostEqual(s[4],1.03675683852244)
        self.assertAlmostEqual(s[6],math.sqrt(2.5))

    def test_welch(self):
        raw='site,value\n'+''.join(f'A,{i}\nB,{i*2}\n' for i in range(1,6))
        _,_,d,l,h=data(raw,kind='mean',group='site',reference='A')['contrast'][1]
        self.assertEqual(d,3)
        self.assertAlmostEqual(h,3+t.ppf(.975,100/17)*math.sqrt(2.5))
        self.assertAlmostEqual(h+l,6)

    def test_regression_independent_sandwich(self):
        rng=np.random.default_rng(4242)
        x=rng.normal(size=(64,2))
        y=3+2*x[:,0]-5*x[:,1]+rng.normal(size=64)*x[:,1]
        raw='x,z,value\n'+''.join(f'{a},{b},{v}\n' for (a,b),v in zip(x,y))
        r=data(raw,kind='ols',predictors=['x','z'])
        X=np.column_stack((np.ones(len(y)),x))
        bread=np.linalg.inv(X.T@X)
        b=bread@X.T@y
        adj=(y-X@b)/(1-np.diag(X@bread@X.T))
        robust=bread@X.T@np.diag(adj**2)@X@bread
        np.testing.assert_allclose([t[1] for t in r['table'][1:]],b)
        np.testing.assert_allclose([t[2] for t in r['table'][1:]],np.sqrt(np.diag(robust)))

    def test_model_checks(self):
        for a in [dict(predictors=['value']),dict(predictors=['x']),dict(predictors=['x','x'])]:
            with self.assertRaises(ValueError):
                data('x,value\n'+''.join(f'{j},{j*2}\n' for j in range(1,10)),kind='ols',**a)
        with self.assertRaises(ValueError):
            data('value\n1\n2\n3\n4\n5',threshold=1)

    def test_common(self):
        p=pool('a,1,1,foo\nb,2,2,bar',model='fixed')
        self.assertAlmostEqual(p['points'][-1][1],1.2)
        self.assertAlmostEqual(p['points'][0][4],80)
        self.assertAlmostEqual(p['q'],.2)
        self.assertEqual(p['i2'],0)
        self.assertEqual(p['sensitivity'],[])

    def test_pm_and_omissions(self):
        p=pool('a,1,1,u\nb,3,1,v\nc,5,1,w',cohort='id')
        self.assertAlmostEqual(p["tau"],3)
        self.assertAlmostEqual(p["q"],8)
        self.assertAlmostEqual(p["i2"],75)
        self.assertAlmostEqual(p['points'][-1][3],3+t.ppf(.975,2)*math.sqrt(4/3))
        self.assertEqual([round(r[1],8) for r in p['sensitivity'][1:]],[4,3,2])
        self.assertIsNotNone(p['prediction'])

    def test_mkh_lower_bound(self):
        p=pool('a,0,1,u\nb,0,1,v\nc,0,1,w')
        self.assertEqual(p['tau'],0)
        self.assertAlmostEqual(p['points'][-1][3],t.ppf(.975,2)/math.sqrt(3))

    def test_log_scale_and_guards(self):
        p=pool('a,1,.25,u\nb,4,.25,v',scale='ratio',model='fixed')
        self.assertAlmostEqual(p['points'][-1][1],2)
        for raw in ['a,-1,.1,u\nb,3,.1,v','a,1,.1,u\na,1,.1,v','a,1,.1,u\nb,3,.1,u','a,1,.1,u\nb,3,-1,v']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                pool(raw,cohort='id',scale='ratio')

if __name__=="__main__":
    unittest.main()

