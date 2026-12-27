"""Reference calculations for aggregate survey procedures."""
import math
import unittest

import numpy as np
from scipy import stats
from scipy.optimize import root
from scipy.special import expit

from survey_methods import handle


def run(action, data):
    table=handle(action,{"text":data})["table"]
    assert 1<=len(table[0])<=8 and all(len(r)==len(table[0]) for r in table)
    return table[1:]


class SurveyChecks(unittest.TestCase):
    def check(self, actual, expected):
        np.testing.assert_allclose(np.array(actual,dtype=float),expected,rtol=5.1e-5,atol=1e-11)

    def test_equal_clusters(self):
        r=run("clustered","5,20\n8,20\n12,20\n9,20\n6,20")[0]
        self.check(r[:5],[5,100,40,.4,stats.sem(np.array([5,8,12,9,6])/20)])
        self.check(r[-1],1.5625)
        low,high=stats.t.interval(.95,4,loc=math.log(2/3),scale=math.sqrt(.00375)/.24)
        self.check(r[5:7],expit([low,high]))

    def test_unequal_clusters(self):
        r=run("clustered","5,20\n10,25\n40,70\n20,80\n12,20\n15,40")[0]
        influence=np.array([5,10,40,20,12,15])-.4*np.array([20,25,70,80,20,40])
        self.check(r[3:5],[.4,influence.std(ddof=1)*math.sqrt(6)/255])

    def test_constant_clusters(self):
        row=run("clustered","10,20\n"*5)[0]
        self.assertEqual(row[4:7],["0","—","—"])

    def test_paired(self):
        first=np.repeat([0.,0.,1.,1.],[50,20,10,40])
        later=np.repeat([0.,1.,0.,1.],[50,20,10,40])
        r=run("paired_rates","50,20,10,40")
        self.check(r[2][1:],[np.mean(later-first),*stats.ttest_rel(later,first).confidence_interval()])
        self.check(r[3][1],stats.pearsonr(later,first).statistic)
        for row,y in zip(r[:2],[50,60]):
            self.check(row[2:],stats.binomtest(y,120).proportion_ci(method="wilson"))

    def test_paired_phi_delta(self):
        # Numerical derivative of the four-cell functional under a multinomial covariance.
        p=np.array([50,20,10,40])/120
        def z(q):
            a,b,c,d=q
            return np.arctanh((a*d-b*c)/math.sqrt((a+b)*(a+c)*(b+d)*(c+d)))
        h=1e-5*np.eye(4)
        gradient=np.array([(z(p+t)-z(p-t))/2e-5 for t in h])
        variance=gradient@(np.diag(p)-np.outer(p,p))@gradient/120
        self.check(run("paired_rates","50,20,10,40")[3][2:],
                   np.tanh(stats.norm.interval(.95,loc=z(p),scale=math.sqrt(variance))))

    def test_trend_matches_individual_score_association(self):
        y=np.r_[np.ones(10),np.zeros(40),np.ones(20),np.zeros(30),np.ones(30),np.zeros(20)]
        scores=np.repeat([1.,2.,3.],50)
        expected=math.sqrt(149)*stats.pearsonr(y,scores).statistic
        r=run("trend","10,50\n20,50\n30,50")
        self.check(r[0][1],expected)
        self.check(r[0][4],stats.chi2.sf(expected**2,1))
        self.check(r[2][1],100*stats.linregress(scores,y).slope)

    def test_equity_endpoints_and_delta(self):
        # Independent solution in uncentered cumulative rank coordinates.
        sizes=np.array([35.,70.,45.])
        obs=np.array([10.,40.,35.])
        x=np.array([[1., (sum(sizes[:j])+n/2)/150] for j,n in enumerate(sizes)])
        fit=root(lambda b:x.T@(obs-sizes*expit(x@b)),np.zeros(2))
        self.assertTrue(fit.success)
        b=fit.x
        def outputs(coef):
            u,v=expit([coef[0],sum(coef)])
            return np.array([u,v,100*(v-u),math.log(v/u)])
        pred=expit(x@b)
        cov=np.linalg.inv(x.T@np.diag(sizes*pred*(1-pred))@x)
        gradient=np.column_stack([(outputs(b+j)-outputs(b-j))/2e-5 for j in np.eye(2)*1e-5])
        dev=np.sqrt(np.diag(gradient@cov@gradient.T))
        u,v,s,l=outputs(b)
        r=run("equity_index","10,35\n40,70\n35,45")
        self.check([row[1] for row in r],[u,v,s,math.exp(l)])
        self.check(r[2][2:],stats.norm.interval(.95,s,dev[2]))
        self.check(r[3][2:],np.exp(stats.norm.interval(.95,l,dev[3])))

    def test_rank_order(self):
        for action in ("trend","equity_index"):
            a=run(action,"10,50\n20,50\n30,50")
            b=run(action,"30,50\n20,50\n10,50")
            self.check(a[2][1],-float(b[2][1]))
        self.assertAlmostEqual(float(a[3][1])*float(b[3][1]),1,places=4)
        same=run("equity_index","20,100\n10,50\n30,150")
        self.check([same[2][1],same[3][1]],[0,1])

    def test_equivalence_decision(self):
        one=stats.binomtest(45,100).proportion_ci(.9,method="wilson")
        two=stats.binomtest(43,100).proportion_ci(.9,method="wilson")
        r=run("agreement_limits","45,100,43,100,0.15")[0]
        self.check(r[:3],[.02,.02-math.hypot(.45-one.low,two.high-.43),
                          .02+math.hypot(one.high-.45,.43-two.low)])
        self.assertEqual(r[-1],"Yes")
        threshold=run("agreement_limits","45,100,43,100,"+r[2])[0]
        self.assertEqual(threshold[-1],"Not established")
        self.assertEqual(run("agreement_limits","45,100,43,100,.10")[0][-3:],["Yes","No","Not established"])

    def test_safeguards(self):
        for name,raw in [("paired_rates","4,10,10,10"),("paired_rates","9,10,10,10\n"*2),
                         ("agreement_limits","55,50,6,20,.02"),("agreement_limits","10,20,10,20,1"),
                         ("agreement_limits","10,20,10,20,-.5"),("clustered","8,12\n"*6),
                         ("clustered","5,25\n"*4),("clustered","6.00000000000000001,25\n"*7),
                         ("trend","6,12\n45,50\n45,50"),("equity_index","6,11\n"*2),
                         ("equity_index","5,50\n"*101),("trend","5,1000000001\n"*3)]:
            with self.subTest(name=name,raw=raw),self.assertRaises(ValueError):
                run(name,raw)


if __name__=="__main__":
    unittest.main()

