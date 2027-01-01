"""Numerical regression and failure checks for the 20 clinical methods."""
import math
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy import stats

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from methods import matrix
import toolkit_clinical as c


def run(key, inputs=None, **settings):
    entry = c.TOOLS['clin_'+key]
    if inputs is None:
        inputs = matrix(entry[7])
    return entry[-1](np.asarray(inputs, dtype=float), False, settings)[2]


class ClinicalTests(unittest.TestCase):
    def equal(self, values, reference):
        np.testing.assert_allclose(np.array(values,dtype=float),reference,rtol=5.1e-5,atol=1e-10)

    def test_catalogue(self):
        self.assertEqual(len(c.TOOLS),20)
        for key,entry in c.TOOLS.items():
            with self.subTest(key=key):
                x = matrix(entry[7])
                f = entry[-1]
                self.assertTrue(f.options)
                for lang in (True,False):
                    method,labels,rows,note = f(x,lang)
                    self.assertTrue(method and note and labels)
                    self.assertTrue(1<=len(rows)<=200)
                    self.assertTrue(all(len(r)==len(labels) for r in rows))
                    for row in rows:
                        for v in row:
                            self.assertIsInstance(v,str)
                            self.assertNotIn(v.lower(), ('nan','inf','-inf','undefined'))
                    with self.assertRaises(ValueError):
                        f(np.c_[x,x[:,0]],lang)
                    with self.assertRaises(ValueError):
                        f(x,lang,{'unsupported':1})
                    for k,_,_,_,choices in f.options:
                        with self.assertRaises(ValueError):
                            f(x,lang,{k:'bad-input'})
                        if isinstance(choices,list):
                            for option in choices:
                                self.assertTrue(f(x,lang,{k:option[0]})[2])

    def test_km(self):
        x=matrix(c._SURV)
        reference=stats.ecdf(stats.CensoredData.right_censored(x[:,0], x[:,1]==0)).sf
        result=np.array(run('km'),float)
        self.equal(result[:,3],reference.evaluate(result[:,0]))
        limit=reference.confidence_interval(method='log-log')
        self.equal(result[:,4],limit.low.evaluate(result[:,0]))
        self.equal(result[:,5],limit.high.evaluate(result[:,0]))
        self.assertEqual(run('km',[[1,1],[1,1]])[0][3:],['0','—','—'])

    def test_followup(self):
        x=[[1,0],[2,1],[2,0],[3,0]]
        rows=run('followup',x)
        self.equal(rows[1],[.5,2,3,1])
        self.assertEqual(run('followup',[[1,1],[2,1]])[0][1],'Not reached')

    def test_logrank(self):
        x=matrix(c._GROUPS)
        group=[stats.CensoredData.right_censored(g[:,0],g[:,1]==0) for g in [x[:5],x[5:]]]
        self.equal(run('logrank')[0][-1],stats.logrank(*group).pvalue)
        self.assertEqual(run('logrank',x[::-1])[0],run('logrank')[0])
        with self.assertRaises(ValueError):
            run('logrank',[[1,1,0],[1,1,0],[1,1,1],[1,1,1]])

    def test_rmst(self):
        x=[[1,1,0],[2,1,0],[3,1,0],[1,1,1],[3,1,1],[4,1,1]]
        # No censoring before horizon. RMST reduces to a mean of truncated times.
        a,b=np.array([1,2,3]),np.array([1,3,3])
        self.equal(run('rmst',x,tau=3)[0][1:5],
                   [a.mean(),b.mean(),b.mean()-a.mean(),math.sqrt((a.var()+b.var())/3)])
        with self.assertRaises(ValueError):
            run('rmst',x,tau=4)
        self.assertEqual(run('rmst',x,tau=.1)[0][-2:],['—','—'])

    def test_competing(self):
        rows=run('competing',[[1,1],[1,2],[1,0],[2,2]],focus='2')
        self.equal(rows[0],[1,4,1,1,.25,.25,.5,.25])
        self.equal(rows[1],[2,1,0,1,.25,.75,0,1.25])
        self.equal(run('competing',[[1,1],[1,2]],scale='pct')[0][4:7],[50,50,0])

    def test_cox(self):
        # At one tied event time, Breslow likelihood gives the ratio of event fractions.
        x=[[1,1,0],[2,0,0],[2,0,0],[1,1,1],[1,1,1],[2,0,1]]
        self.equal(run('cox',x)[0][:4],[3,math.log(2),math.sqrt(1.5),2])
        self.equal(run('cox',x,reference='1')[0][3],.5)
        with self.assertRaises(ValueError):
            run('cox',[[1,0,0],[2,0,0],[1,1,1],[2,0,1]])

    def test_cox_fully_tied(self):
        with self.assertRaises(ValueError):
            run('cox', [[1,1,0],[1,1,0],[1,1,1],[1,1,1]])

    def test_accuracy(self):
        for mode in ['wilson','exact']:
            ref=stats.binomtest(82,100).proportion_ci(method=mode)
            self.equal(run('accuracy',interval=mode)[0][3:],[.82,ref.low,ref.high])
        self.assertEqual(run('accuracy',[[0,0,4,6]])[2][3:],[ '—','—','—'])
        with self.assertRaises(ValueError):
            run('accuracy',[[.5,0,1,1]])

    def test_transport(self):
        row=run('transport',[[.2]],sensitivity=.8,specificity=.9,population=100)
        self.equal(row[0],[.2,16/24,72/76,16,8,4,72])
        with self.assertRaises(ValueError):
            run('transport',[[.5]],population=8.8)

    def test_diag_size(self):
        self.equal(run('diag_size',[[.5,.5,.5]],loss=0)[0],[385,385,770,770])

    def test_delong(self):
        y,a,b=matrix(c.TOOLS['clin_delong'][7]).T
        def pairs(z):
            return .5+.5*np.sign(z[y==1,None]-z[None,y==0])
        A,B=pairs(a),pairs(b)
        delta=A-B
        se=math.sqrt(sum(delta.mean(axis=j).var(ddof=1)/delta.shape[1-j] for j in (0,1)))
        self.equal(run('delong')[0][:4],[A.mean(),B.mean(),delta.mean(),se])
        self.equal(run('delong',direction='low')[0][2],-delta.mean())
        self.assertEqual(run('delong',np.column_stack([y,a,a]))[0][-1],'—')

    def test_calibration(self):
        x=[[0,.25]]*3+[[1,.25],[0,.75]]+[[1,.75]]*3
        rows=run('calibration',x)
        self.equal([r[1]for r in rows],[0,1])
        self.equal(run('calibration',[[1,.2],[1,.2],[0,.2],[0,.2]],slope='fixed')[0][1],math.log(4))
        with self.assertRaises(ValueError):
            run('calibration',[[0,.2],[0,.3],[1,.5],[1,.6]])

    def test_reliability(self):
        results=run('reliability',[[0,.2],[1,.39],[1,1.]])
        self.equal(results[0][:6],[.2,.4,2,1,.295,.5])
        self.equal(results[-1][:4],[.8,1,1,1])

    def test_scores(self):
        self.equal(run('scores',[[0,.25],[1,.75]])[0][1:],[.0625,.75,-math.log(.75)])
        self.assertEqual(run('scores',[[0,1],[1,0]])[0][-1],'Unbounded')

    def test_netbenefit(self):
        x=[[0,.3],[1,.3],[1,.2],[0,.1]]
        rows=run('netbenefit',x,lower=.1,upper=.5,steps='5')
        self.equal(rows[2],[.3,1,1,1/7,2/7,0,-1/7])

    def test_netbenefit_exact_zero(self):
        x=[[1,.8]]*7+[[0,.8]]*3
        self.equal(run('netbenefit',x,lower=.7,upper=.9,steps='2')[0], [.7,7,3,0,0,0,0])
        self.assertEqual(run('netbenefit',x,lower=.7,upper=.9,steps='2')[0][-1], '0')

    def test_pr(self):
        x=[[1,.9],[0,.9],[1,.1],[0,0]]
        rows=run('pr',x)
        self.equal(rows[0],[.9,2,.5,.5,.5])
        self.equal(rows[1],[.1,3,2/3,1,.8])
        self.assertIn('0.58333',c.pr(np.asarray(x))[0])

    def test_schoenfeld(self):
        self.equal(run('schoenfeld')[0],[.75,.5,380,.6,634])
        self.assertGreater(float(run('schoenfeld',allocation=.7)[0][2]),380)
        with self.assertRaises(ValueError):
            run('schoenfeld',[[1,.5]])

    def test_schoenfeld_no_empty_arm(self):
        with self.assertRaises(ValueError):
            run('schoenfeld',[[2000,1]])
        with self.assertRaises(ValueError):
            run('schoenfeld',[[100,1]],allocation=.99)

    def test_trial_size(self):
        self.equal(run('binary_size')[0],[.1,329,366,732])
        self.equal(run('binary_size',[[.25,.35]],loss=0)[0],[-.1,329,329,658])

    def test_noninferiority(self):
        x=[[11,80,15,100]]
        y=[[69,80,85,100]]
        a,b=run('noninferiority',x,better='lower'),run('noninferiority',y)
        self.assertEqual(a,b)
        p=stats.binomtest(69,80).proportion_ci(method='wilson')
        q=stats.binomtest(85,100).proportion_ci(method='wilson')
        self.equal(a[0][3],.0125-math.hypot(.8625-p.low,q.high-.85))

    def test_tipping(self):
        x=[[20,50,100,30,50,100]]
        rows=run('tipping',x,target=.1,grid='11')
        self.equal(rows[0],[0,50,20,-.1,.4])
        self.equal(rows[6][2],50)
        self.assertEqual(rows[7][2],'Unattainable')

    def test_fragility_exact_tail(self):
        for a,b,n in [(0,5,8),(15,2,17),(2,28,28),(58,80,80),(15,157,200)]:
            u,v = sorted([a,b])
            out=run('fragility', [[a,n,b,n]])[0]
            d=int(out[2])
            def fisher(k):
                return stats.fisher_exact([[u+k,n-u-k],[v,n-v]]).pvalue
            self.equal([out[1],out[4]],[fisher(0),fisher(d)])
            self.assertLess(fisher(d-1),.05)
            self.assertGreaterEqual(fisher(d),.05)

    def test_fragility(self):
        row=run('fragility')[0]
        self.assertEqual(row[2],'5')
        self.assertLess(stats.fisher_exact([[11,69],[22,58]]).pvalue,.05)
        self.assertGreater(stats.fisher_exact([[12,68],[22,58]]).pvalue,.05)
        with self.assertRaises(ValueError):
            run('fragility',[[20,70,2,80]])


if __name__ == '__main__':
    unittest.main()
