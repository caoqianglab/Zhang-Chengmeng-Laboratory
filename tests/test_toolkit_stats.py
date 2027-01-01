"""Independent numerical checks for the twenty adjustable statistics tools."""
import math
from pathlib import Path
import re
import sys
import unittest

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
from methods import matrix
import toolkit_stats as s


def calculate(key, rows=None, **settings):
    spec = s.TOOLS['stat_'+key]
    x = matrix(spec[7]) if rows is None else np.asarray(rows, dtype=float)
    return spec[-1](x, False, settings)


def values(key, rows=None, **settings):
    return calculate(key, rows, **settings)[2]


def statistic(method):
    return float(re.search(r' = ([^,]+), df', method)[1])


class StatisticsTests(unittest.TestCase):
    def close(self, actual, expected):
        np.testing.assert_allclose(np.asarray(actual, float), expected, rtol=5.1e-5, atol=1e-10)

    def test_catalogue_options_and_both_languages(self):
        self.assertEqual(len(s.TOOLS), 20)
        for key, entry in s.TOOLS.items():
            x, fn = matrix(entry[7]), entry[-1]
            with self.subTest(key=key):
                self.assertTrue(fn.options)
                for zh in (False, True):
                    method, head, rows, note = fn(x, zh)
                    self.assertTrue(method and head and note and rows)
                    self.assertTrue(all(len(row)==len(head) for row in rows))
                    self.assertTrue(all(isinstance(v,str) and v.lower() not in ('nan','inf','undefined','-inf')
                                        for row in rows for v in row))
                    with self.assertRaises(ValueError):
                        fn(x, zh, {'unlisted': 0})
                    with self.assertRaises(ValueError):
                        fn(np.ones((2,25)), zh)
                for field, _, _, default, choices in fn.options:
                    with self.assertRaises(ValueError):
                        fn(x, False, {field:'bad setting'})
                    if isinstance(choices, list):
                        for code, _, _ in choices:
                            if code != default:
                                self.assertTrue(fn(x, False, {field:code})[2])
                    else:
                        for outside in (choices[0]-1, choices[1]+1):
                            with self.assertRaises(ValueError):
                                fn(x, False, {field:outside})

    def test_summary(self):
        x = [[1],[2],[4],[9]]
        self.close(values('summary', x)[0], [1,4,4,math.sqrt(38/3),1,1.75,3,5.25,9,3.5,1.5])
        self.close(values('summary', x, quantiles='inverted_cdf')[0][5:8], [1,2,4])
        with self.assertRaises(ValueError):
            values('summary', [[4]])

    def test_binomial(self):
        for method in ('exact','wilson','wilsoncc'):
            with self.subTest(interval=method):
                v=values('binomial', [[0,10],[10,10],[3,10]], interval=method, confidence=.90)
                self.close([v[0][3],v[1][4],v[0][5],v[2][5]], [0,1,2/1024,352/1024])
                if method=='exact':
                    self.close(v[0][4],1-.05**.1)
                if method=='wilson':
                    z2=stats.norm.isf(.05)**2
                    self.close(v[0][4], z2/(10+z2))
        self.close(values('binomial',[[1,10]],p0=0)[0][-1],0)
        for row in ([1.2,8],[9,8],[0,0],[-1,4]):
            with self.assertRaises(ValueError):
                values('binomial',[row])

    def test_one_t(self):
        x=[[1],[2],[3],[4],[5]]
        half=stats.t.isf(.05,4)*math.sqrt(.5)
        for side in ('less','greater','two-sided'):
            a=values('one_t',x,null_value=2,side=side,confidence=.90)[0]
            p=stats.t.sf(math.sqrt(2),4)
            self.close(a,[5,3,1,1-half,1+half,math.sqrt(2),4,
                          {'less':1-p,'greater':p,'two-sided':2*p}[side]])
        with self.assertRaises(ValueError):
            values('one_t',[[1]]*5)

    def test_signed(self):
        x=[[0,i] for i in range(1,6)]
        self.close(values('signed',x)[0], [5,0,3,0,2/32])
        self.close(values('signed',x,side='greater')[0], [5,0,3,15,1/32])
        z=x+[[1,1.001]]
        for zero,w in [('wilcox',15),('pratt',20),('zsplit',20.5)]:
            self.close(values('signed',z,zero=zero,digits='2',side='greater')[0][1:4],[1,2.5,w])
        with self.assertRaises(ValueError):
            values('signed',[[1,1]]*5)

    def test_normal(self):
        x=np.arange(20.)[:,None]
        self.close(values('normal',x)[0],[20,0,-1.2,*stats.shapiro(x[:,0])])
        k=stats.kurtosistest(x[:,0]).statistic**2
        self.close(values('normal',x,test='dp')[0],[20,0,-1.2,k,math.exp(-k/2)])
        self.close(values('normal',x**2,test='dp')[0][-2:],stats.normaltest(x[:,0]**2))
        self.close(values('normal',(np.arange(21.)-10)[:,None],test='dp')[0][-2],
                   stats.kurtosistest(np.arange(21.)).statistic**2)
        self.assertEqual(values('normal',x[:3])[0][2], '—')
        with self.assertRaises(ValueError):
            values('normal',x[:15],test='dp')

    def test_corr(self):
        x=matrix(s.P)
        for name,f in [('pearson',stats.pearsonr),('spearman',stats.spearmanr),('kendall',stats.kendalltau)]:
            self.close(values('corr',x,method=name,side='greater')[0][1:],f(*x.T,alternative='greater'))
        with self.assertRaises(ValueError):
            values('corr',np.ones((6,2)))

    def test_partial(self):
        x=matrix(s.R)
        for scale,z in [('raw',x),('rank',stats.rankdata(x,axis=0))]:
            r=np.corrcoef(z.T)
            p=(r[0,1]-r[0,2]*r[1,2])/math.sqrt((1-r[0,2]**2)*(1-r[1,2]**2))
            t=p*math.sqrt(7/(1-p*p))
            self.close(values('partial',x,scale=scale,side='less')[0],[p,t,7,stats.t.cdf(t,7)])
        with self.assertRaises(ValueError):
            values('partial',np.column_stack([x,x[:,0]]))

    def test_anova(self):
        x=matrix(s.G)[1:]
        groups=[x[x[:,0]==i,1] for i in (1,2,3)]
        for model in ('equal','unequal'):
            a=values('anova',x,variance=model)[0]
            self.close([a[1],a[4]],stats.f_oneway(*groups,equal_var=model=='equal'))
            self.close(a[4],stats.f.sf(float(a[1]),2,float(a[3])))
        # Tiny within-group variance compared with separation must remain estimable.
        x=[[1,1],[1,2],[1,3],[2,1e11],[2,1e11+1],[2,1e11+2]]
        self.close(values('anova',x,variance='equal')[0][1],1.5*(1e11-1)**2)
        with self.assertRaises(ValueError):
            values('anova',[[1,2]]*3+[[2,3]]*3)

    def test_variance(self):
        x=matrix(s.V)
        groups=[x[x[:,0]==i,1] for i in (1,2,3)]
        for centre in ('mean','median','trimmed'):
            f={'median':np.median,'mean':np.mean,'trimmed':lambda a: np.sort(a)[1:-1].mean()}[centre]
            residual=[abs(a-f(a)) for a in groups]
            result=stats.f_oneway(*residual)
            self.close(values('variance',x,centre=centre)[0],
                       [result.statistic,2,sum(map(len,groups))-3,result.pvalue])
        with self.assertRaises(ValueError):
            values('variance',matrix(s.G),centre='trimmed')
        with self.assertRaises(ValueError):
            values('variance',[[1,1],[1,2]]*3+[[2,5],[2,7]]*3)

    def test_posthoc(self):
        # For two groups, both simultaneous procedures reduce to corresponding t tests.
        x=matrix(s.G)[1:10]
        for model in ('equal','unequal'):
            a=values('posthoc',x[::-1],variance=model,confidence=.90)[0]
            test=stats.ttest_ind(x[:4,1],x[4:,1],equal_var=model=='equal')
            lo,hi=test.confidence_interval(.90)
            self.close(a,[1,2,x[:4,1].mean()-x[4:,1].mean(),lo,hi,test.pvalue])
        with self.assertRaises(ValueError):
            values('posthoc',x[:6])

    def test_kw(self):
        x=matrix(s.G)
        ranks=stats.rankdata(x[:,1])
        ss=sum(len(v)*(v.mean()-ranks.mean())**2 for v in np.split(ranks,3))
        h=ss/ranks.var(ddof=1)
        self.close(values('kw',x)[0],[h,2,stats.chi2.sf(h,2),h/14])
        self.close(values('kw',x,effect='eta')[0][-1],(h-2)/12)
        with self.assertRaises(ValueError):
            values('kw',np.column_stack([x[:,0],np.ones(len(x))]))

    def test_contingency(self):
        x=np.array([[20,10],[10,20]])
        for metric,reference in [('pearson',100/15),('log-likelihood',4*(20*math.log(20/15)+10*math.log(10/15)))]:
            method,_,rows,_=calculate('contingency',x,metric=metric)
            self.close(statistic(method),reference)
            self.close(rows[0],[1,1,20,15,5/math.sqrt(15*.25)])
        with self.assertRaises(ValueError):
            values('contingency',[[1,0],[2,0]])

    def test_gof(self):
        x=[[4,1],[0,2],[12,1]]
        for metric,reference in [('pearson',8+64/4),('log-likelihood',24*math.log(3))]:
            method,_,rows,_=calculate('gof',x,metric=metric)
            self.close(statistic(method),reference)
            self.close(rows[-1],[3,12,4,4])
        with self.assertRaises(ValueError):
            values('gof',[[1,0],[2,1]])

    def test_friedman(self):
        x=[[1,2,3]]*6
        self.close(values('friedman',x,alpha=.01)[0],[12,2,math.exp(-6),-2*math.log(.01),1])
        with self.assertRaises(ValueError):
            values('friedman',[[1,1,1]]*6)

    def test_cochran(self):
        x=[[0,0,1]]*5+[[1,1,1]]*2
        self.close(values('cochran',x,alpha=.1)[0],[5,10,2,math.exp(-5),-2*math.log(.1)])
        with self.assertRaises(ValueError):
            values('cochran',x+[[0,1,2]])
        with self.assertRaises(ValueError):
            values('cochran',[[1,1,1]]*6)

    def test_repeated(self):
        x=matrix(s.R)
        n,k=x.shape
        total=((x-x.mean())**2).sum()
        subjects=k*((x.mean(axis=1)-x.mean())**2).sum()
        occasions=n*((x.mean(axis=0)-x.mean())**2).sum()
        error=total-subjects-occasions
        f=occasions*(n-1)/error
        h=np.eye(k)-np.ones((k,k))/k
        ev=np.linalg.eigvalsh(h@np.cov(x.T)@h)
        eps=ev.sum()**2/((k-1)*(ev@ev))
        for setting,adj in [('gg',eps),('raw',1.)]:
            d1,d2=(k-1)*adj,(n-1)*(k-1)*adj
            self.close(values('repeated',x,sphericity=setting)[0],
                       [f,eps,d1,d2,stats.f.sf(f,d1,d2),occasions/(occasions+error)])
        with self.assertRaises(ValueError):
            values('repeated',[[a,a+1,a+3] for a in range(7)])

    def test_pca(self):
        x=matrix(s.R)
        for basis,ref in [('corr',np.corrcoef(x.T)),('cov',np.cov(x.T))]:
            out=np.asarray(values('pca',x,basis=basis),float)
            self.close(out[:,1],np.linalg.eigvalsh(ref)[::-1])
            self.close(out[:,2],out[:,1]/np.trace(ref))
            self.close(out[-1,3],1)
            for v in out[:,4:]:
                self.assertGreater(v[np.argmax(abs(v))],0)
            np.testing.assert_allclose(out[:,4:].T@np.diag(out[:,1])@out[:,4:],ref,rtol=.0002)
        with self.assertRaises(ValueError):
            values('pca',np.ones((7,3)))

    def test_kmo(self):
        x=matrix(s.R)
        for scale,z in [('raw',x),('rank',stats.rankdata(x,axis=0))]:
            r=np.corrcoef(z.T)
            a,b=[],[]
            for i,j,h in [(0,1,2),(1,2,0),(0,2,1)]:
                a.append(r[i,j]**2)
                b.append((r[i,j]-r[i,h]*r[j,h])**2/((1-r[i,h]**2)*(1-r[j,h]**2)))
            method,_,rows,_=calculate('kmo',x,scale=scale)
            self.close(rows[0][1],sum(a)/(sum(a)+sum(b)))
            if scale=='raw':
                self.close(statistic(method),-(9-11/6)*math.log(np.linalg.det(r)))
            else:
                self.assertNotIn('χ²',method)
        with self.assertRaises(ValueError):
            values('kmo',np.c_[x,x[:,0]])

    def test_quantile(self):
        x=np.arange(1,6)[:,None]
        self.close(values('quantile',x,confidence=.9375)[0],[3,1,5,1,5,.9375])
        with self.assertRaises(ValueError):
            values('quantile',x,confidence=.95)
        for p in (.25,.5,.75):
            y=values('quantile',np.arange(1,61)[:,None],probability=p)[0]
            lo,hi=int(y[1]),int(y[2])
            exact=sum(math.comb(60,j)*p**j*(1-p)**(60-j) for j in range(lo,hi))
            self.close(y,[1+p*59,lo,hi,lo,hi,exact])
            self.assertGreaterEqual(exact,.95)

    def test_deming(self):
        a,b=matrix(s.P).T
        for ratio in (1,.1,10):
            # Orthogonal regression in coordinates scaled by measurement error.
            coords=np.c_[a,b/math.sqrt(ratio)]
            v=np.linalg.eigh(np.cov(coords.T))[1][:,-1]
            slope=math.sqrt(ratio)*v[1]/v[0]
            self.close(values('deming',ratio=ratio)[0],[10,b.mean()-slope*a.mean(),slope,(b-a).mean()])
        with self.assertRaises(ValueError):
            values('deming',[[-2,4],[-1,1],[0,0],[1,1],[2,4]])

    def test_large_baseline_invariance(self):
        # Delta between neighbouring representable values at this baseline.
        base=1e12-2
        x=np.array([[0,2,1],[1,4,2],[1,3,5],[2,2,6],[3,1,3],[4,8,9]])*math.ulp(base)
        for key,cols in [('corr',2),('pca',3),('partial',3),('repeated',3)]:
            with self.subTest(key=key):
                a=x[:,:cols]
                self.close(values(key,a+base),np.asarray(values(key,a),float))
        self.close(values('one_t',x[:,:1]+base,null_value=base)[0][2:],
                   np.asarray(values('one_t',x[:,:1])[0][2:],float))


if __name__ == '__main__':
    unittest.main()
