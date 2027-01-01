"""Checks against independent formulas and SciPy reference distributions."""
from pathlib import Path
import sys
import math
import unittest
import warnings

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"app"))
import toolkit_meta as meta
from toolkit_meta_cols import COLS
from methods import matrix


class MetaMethods(unittest.TestCase):
    def run_tool(self,key,raw=None,**params):
        spec=meta.TOOLS["meta_"+key]
        x=matrix(spec[7]) if raw is None else np.asarray(raw,dtype=float)
        return spec[-1](x,False,params)[2]

    def close(self,observed,target):
        self.assertTrue(math.isclose(float(observed),target,rel_tol=5.1e-5,abs_tol=1e-11),
                        f'{observed} vs {target}')

    def test_all_examples_and_controls(self):
        self.assertEqual(len(meta.TOOLS),20)
        self.assertEqual(meta.TOOLS.keys(), COLS.keys())
        for key,record in meta.TOOLS.items():
            with self.subTest(key=key):
                fn=record[-1]
                self.assertTrue(fn.options)
                x=matrix(record[7])
                for labels in COLS[key]:
                    self.assertEqual(len(labels.split(',')),x.shape[1])
                    self.assertTrue(all(labels.split(',')))
                method,head,rows,note=fn(x)
                self.assertTrue(rows and head and method and note)
                cn,cols,body,tip=fn(x,True)
                self.assertNotEqual(method,cn)
                self.assertNotEqual(note,tip)
                self.assertEqual(len(cols),len(head))
                self.assertEqual(len(rows),len(body))
                for row in rows+body:
                    self.assertEqual(len(row),len(head))
                    self.assertTrue(all(isinstance(v,str) and v and v.lower() not in
                                        ('nan','inf','-inf','undefined') for v in row))
                with self.assertRaises(ValueError):
                    fn(np.ones((2,9)))
                for field,_,_,default,choices in fn.options:
                    with self.assertRaises(ValueError):
                        fn(x,False,{field:"bad"})
                    if isinstance(choices,list):
                        for code,_,_ in choices:
                            self.assertTrue(fn(x,False,{field:code})[2])
                    else:
                        self.assertTrue(fn(x,True,{field:default})[2])

    def test_log_se_uses_requested_level(self):
        z=stats.norm.ppf(.95)
        row=self.run_tool("ratio_se",[[2.,2.*math.exp(-.3*z),2.*math.exp(.3*z)]],confidence=90)[0]
        self.close(row[1],math.log(2))
        self.close(row[2],.3)
        self.close(row[3],0)
        narrow=self.run_tool("ratio_se",[[1.,1.-1e-13,1.+1e-13]])[0]
        self.assertGreater(float(narrow[2]),0)

    def test_combined_summary_matches_individual_data(self):
        values=[[3,4,5],[1,4,5,7,10],[3,3]]
        raw=[[len(x),np.mean(x),np.std(x,ddof=1)]for x in values]
        x=np.concatenate(values)
        r=self.run_tool("combine_arms",raw)[0]
        self.assertEqual(r[:2],["3","10"])
        self.close(r[2],x.mean())
        self.close(r[3],x.std(ddof=1))
        self.close(r[5],stats.t.interval(.95,len(x)-1,loc=x.mean(),scale=stats.sem(x))[1])

    def test_paired_reconstruction_with_negative_correlation(self):
        a=np.array([2,3,4,5,7])
        b=np.array([7,1,3,4,2])
        r=self.run_tool("change_sd",[[5,a.std(ddof=1),b.std(ddof=1),np.corrcoef(a,b)[0,1]]])[0]
        self.close(r[2],np.std(a-b,ddof=1))
        self.close(r[3],stats.sem(a-b))

    def test_exact_hedges_adjustment(self):
        # df=2 gives J=1/sqrt(pi). Both SDs are 2, hence d=1.
        r=self.run_tool("hedges",[[2,4,2,2,2,2]])[0]
        self.close(r[2],1/math.sqrt(math.pi))
        self.close(r[3],1/math.sqrt(math.pi))
        self.close(r[4],math.sqrt(1+1/(8*math.pi)))
        r=self.run_tool("hedges",[[2,4,2,2,2,2]],direction="ba")[0]
        self.close(r[3],-1/math.sqrt(math.pi))

    def test_ratio_of_means_delta(self):
        r=self.run_tool("rom",[[20,6,3,10,3,1.5]])[0]
        self.close(r[1],2)
        self.close(r[5],math.sqrt(.25/20+.25/10))
        self.close(r[4],math.log(2))

    def test_peto_against_hypergeometric(self):
        data=[[1,10,4,11],[0,25,2,16],[0,20,0,22]]
        r=self.run_tool("peto",data)[0]
        ev=0.
        var=0.
        for a,n,b,m in data:
            if a+b==0:
                continue  # Degenerate distribution contributes zero to both moments.
            dist=stats.hypergeom(n+m,a+b,n)
            ev+=a-dist.mean()
            var+=dist.var()
        self.assertEqual(r[:2],["2","1"])
        self.close(r[5],ev/var)
        self.close(r[6],math.sqrt(1/var))

    def test_mh_rr_balanced_and_unequal_arms(self):
        data=[[10,100,5,120],[2,30,5,40],[0,52,2,65],[0,20,0,60]]
        r=self.run_tool("mh_rr",data)[0]
        numerator=sum(a*n/(m+n)for a,m,c,n in data)
        denominator=sum(c*m/(m+n)for a,m,c,n in data)
        v=sum(((a+c)*m*n-a*c*(m+n))/(m+n)**2 for a,m,c,n in data)
        self.close(r[1],numerator/denominator)
        self.close(r[-1],math.sqrt(v/numerator/denominator))
        self.assertEqual(r[0],"3")
        self.close(self.run_tool("mh_rr",data,direction="ba")[0][1],denominator/numerator)

    def test_logit_weight_and_boundary_policy(self):
        data=[[0,10],[10,10]]
        self.close(self.run_tool("prevalence",data)[0][2],.5)
        with self.assertRaises(ValueError):
            self.run_tool("prevalence",data,correction="stop")
        data=[[10,40],[25,50]]
        b=math.log(1/3)*7.5/(7.5+12.5)
        self.close(self.run_tool("prevalence",data,pool="common")[0][2],1/(1+math.exp(-b)))

    def test_correlation_precision(self):
        r=self.run_tool("fisher_z",[[.5,13],[0.,23]],pool="common")[0]
        self.close(r[4],math.atanh(.5)/3)
        self.close(r[1],math.tanh(math.atanh(.5)/3))

    def test_cumulative_common_effect(self):
        r=self.run_tool("cumulative",[[3,2],[1,1],[5,1]],pool="common")
        self.assertEqual(len(r),2)
        self.close(r[0][1],1.4)
        self.close(r[1][1],3)
        self.close(r[1][2],3-stats.norm.ppf(.975)/1.5)

    def test_subgroup_q_decomposition(self):
        data=[[1,1,0],[3,1,0],[6,1,1],[8,1,1]]
        r=self.run_tool("subgroups",data)
        self.close(float(r[0][5])+float(r[1][5])+float(r[-1][5]),
                   np.var([1,3,6,8])*4)
        self.close(r[-1][-1],stats.chi2.sf(25,1))

    def test_equal_precision_q_profile_exact_interval(self):
        data=[[0,1],[2,1],[4,1],[6,1]]
        r=self.run_tool("q_profile",data)[0]
        self.close(r[2],20/3-1)
        self.close(r[3],20/stats.chi2.ppf(.975,3)-1)
        self.close(r[4],20/stats.chi2.ppf(.025,3)-1)
        r=self.run_tool("q_profile",[[1,.1],[1,.1]])[0]
        self.assertEqual(r[2:5],["0","0","0"])

    def test_all_tau_estimators_equal_precision(self):
        for r in self.run_tool("tau_sensitivity",[[1,1],[2,1],[5,1],[8,1]]):
            self.close(r[1],np.var([1,2,5,8],ddof=1)-1)
            self.close(r[2],4)

    def test_egger_against_linregress(self):
        y,s=matrix(meta._BIAS).T
        ref=stats.linregress(1/s,y/s)
        r=self.run_tool("egger")
        self.close(r[0][1],ref.intercept)
        self.close(r[0][2],ref.intercept_stderr)
        self.close(r[1][-1],ref.pvalue)

    def test_begg_against_pair_enumeration(self):
        y,s=matrix(meta._BIAS).T
        w=1/s**2
        z=(y-np.average(y,weights=w))/np.sqrt(s**2-1/w.sum())
        diffs=[np.sign((z[i]-z[j])*(s[i]-s[j]))for i in range(len(s))for j in range(i)]
        self.close(self.run_tool("begg")[0][2],np.mean(diffs))
        with self.assertRaises(ValueError):
            self.run_tool("begg",[[i,1+i%2]for i in range(10)],kendall="exact")

    def test_pet_peese_against_normal_equations(self):
        y,s=matrix(meta._BIAS).T
        r=self.run_tool("pet_peese")
        for i,t in enumerate([s,s*s]):
            mat=np.column_stack([1/s,t/s])
            cov=np.linalg.inv(mat.T@mat)
            b=cov@mat.T@(y/s)
            scale=np.linalg.norm(y/s-mat@b)/math.sqrt(len(s)-2)
            self.close(r[i][1],b[0])
            self.close(r[i][2],scale*math.sqrt(cov[0,0]))

    def test_combined_significance(self):
        r=self.run_tool("combine_p",[[.5,1],[.5,2]])
        self.close(r[0][3],.5)
        r=self.run_tool("combine_p",[[.05],[.25]],test="fisher")
        self.close(r[0][2],-2*math.log(.05*.25))
        self.close(r[0][3],stats.chi2.sf(-2*math.log(.05*.25),4))

    def test_bucher_contrast(self):
        r=self.run_tool("bucher",[[math.log(3),.3,math.log(2),.4]])[0]
        self.close(r[1],1.5)
        self.close(r[4],.5)
        r=self.run_tool("bucher",[[3,.3,2,.4]],scale="linear",direction="ba")[0]
        self.close(r[1],-1)

    def test_correlated_gls_against_full_covariance(self):
        y=np.array([1,2,3,4])
        s=np.array([.1,.2,.13,.15])
        codes=np.array([0,0,0,1])
        for rho in [-.32,0,.6]:
            corr=np.eye(4)
            corr[:3,:3]=np.eye(3)*(1-rho)+rho
            inv=np.linalg.inv(corr*np.outer(s,s))
            r=self.run_tool("correlated",np.column_stack([y,s,codes]),rho=rho)[0]
            self.close(r[2],np.sum(inv@y)/inv.sum())
            self.close(r[3],1/math.sqrt(inv.sum()))
        with self.assertRaises(ValueError):
            self.run_tool("correlated",np.column_stack([y,s,codes]),rho=-.5)

    def test_normal_posterior(self):
        r=self.run_tool("bayes",[[1,1],[2,1]],prior=0,prior_sd=1,tau=0,threshold=1)[0]
        self.close(r[0],1.)
        self.close(r[1],1/math.sqrt(3))
        self.close(r[4],1/3)
        self.close(r[-1],.5)

    def test_invalid_inputs_rejected(self):
        bad={"ratio_se":[[1,2,3]],"combine_arms":[[2.1,3,4],[2,2,3]],
             "change_sd":[[20,5,5,1.1]],"hedges":[[4,1,-3,6,2,1]],
             "rom":[[10,0,1,12,4,3]],"peto":[[0,10,0,12]]*2,
             "mh_rr":[[0,10,1,15]]*2,"prevalence":[[12,10]]*3,
             "fisher_z":[[1,100],[.2,10]],"subgroups":[[1,2,1]]*6,
             "egger":[[n,1]for n in range(11)],"begg":[[n,1]for n in range(11)],
             "pet_peese":[[1,1]]*12,"combine_p":[[.01,1],[0,1]],
             "bucher":[[0,0,1,1]],"correlated":[[1,1,1],[2,1,2]],
             "bayes":[[.1,.2],[.2,-.3]],"q_profile":[[.1,.2]],
             "tau_sensitivity":[[.1,.2]]*2,"cumulative":[[.5,.1],[1,1e-10]]}
        with warnings.catch_warnings():
            warnings.simplefilter("error",RuntimeWarning)
            for key,x in bad.items():
                with self.subTest(key=key),self.assertRaises(ValueError):
                    self.run_tool(key,x)


if __name__=="__main__":
    unittest.main()
