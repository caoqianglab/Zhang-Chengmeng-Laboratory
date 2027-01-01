"""Independent checks of epidemiology calculators and their option contracts."""
from pathlib import Path
import math
import sys
import unittest

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"app"))
from methods import matrix
from toolkit_epi import TOOLS
from toolkit_epi_cols import COLS
from toolkit_new_guides import GUIDE


def run(name, text=None, zh=False, **kwargs):
    tool=TOOLS["epi_"+name]
    return tool[-1](matrix(text if text is not None else tool[7]), zh, kwargs)


def row(name, text=None, **params):
    return run(name, text, **params)[2][0]


class EpidemiologyChecks(unittest.TestCase):
    def close(self, got, want):
        self.assertTrue(math.isclose(float(got), want, rel_tol=6e-5, abs_tol=1e-10),
                        f"{got} differs from {want}")

    def test_bilingual_samples_options_and_boundaries(self):
        self.assertEqual(len(TOOLS), 20)
        for key, spec in TOOLS.items():
            name=key[4:]
            self.assertTrue(spec[-1].options)
            with self.subTest(tool=key):
                for zh in (True,False):
                    method, columns, rows, note=run(name,zh=zh)
                    self.assertTrue(method and columns and rows and note)
                    if zh:
                        for s in [method,note]:
                            self.assertRegex(s, "[一-龥]")
                    self.assertTrue(all(len(cols)==len(columns) for cols in rows))
                    with self.assertRaises(ValueError):
                        run(name,"1",zh)
                    with self.assertRaises(ValueError):
                        run(name,zh=zh,wrong=True)
                for k,en,zn,default,opts in spec[-1].options:
                    if isinstance(opts, list):
                        for value,*_ in opts:
                            run(name,**{k:value})
                    else:
                        with self.assertRaises(ValueError):
                            run(name,**{k:opts[1]+1})

    def test_guides_and_grid_columns(self):
        self.assertEqual(TOOLS.keys(), COLS.keys())
        for key, tool in TOOLS.items():
            with self.subTest(tool=key):
                context, context_zh, interpretation, interpretation_zh = GUIDE[key]
                for s in (context_zh, interpretation_zh):
                    self.assertRegex(s, "[一-龥]")
                self.assertTrue(context.strip() and interpretation.strip())
                expected = matrix(tool[7]).shape[1]
                for labels in COLS[key]:
                    self.assertEqual(len(labels.split(",")), expected)
                    self.assertTrue(all(t.strip() for t in labels.split(",")))

    def test_rate_chisquare_and_zero(self):
        point=row("rate","15,100\n4,90",unit="100",confidence=90)
        for val,expected in zip(point[2:], [10, stats.chi2.ppf(.05,38)/3.8,stats.chi2.isf(.05,40)/3.8]):
            self.close(val,expected)
        point=row("rate","0,1000")
        self.close(point[4],-math.log(.025))
        self.assertEqual(point[3],"0")
        with self.assertRaises(ValueError):
            run("rate","0,1000",interval="log")

    def test_irr_conditional_limits_and_zero(self):
        q=row("irr","3,100,7,200")
        self.close(q[2],6/7)
        lo,hi=stats.binomtest(3,10,1/3).proportion_ci()
        self.close(q[3],2*lo/(1-lo))
        self.close(q[4],2*hi/(1-hi))
        reverse=row("irr","3,100,7,200",direction="ba")
        self.close(reverse[3],(1-hi)/(2*hi))
        self.assertEqual(q[5],reverse[5])
        self.assertEqual(row("irr","0,100,7,200")[2:4],["0","0"])
        self.assertEqual(row("irr","3,100,0,50")[4],"Unbounded")
        self.assertEqual(row("irr","3,100,0,50",zh=True)[4],"无上界")

    def test_equal_person_time_weights_match_exact_poisson(self):
        crude=row("rate","2,100\n8,400")
        standardized=row("dsr","2,100,1\n8,400,4")
        self.assertEqual(standardized[1],crude[2])
        self.assertEqual(standardized[3:],crude[3:])
        low=row("dsr","0,100,1\n0,400,4")
        self.close(low[4],-2*math.log(.025))
        self.close(low[3],0)

    def test_indirect_standardization(self):
        res=row("smr","2,100,10\n7,200,25",interval="log")
        self.assertEqual(res[:3],["9","6","1.5"])
        self.close(res[3],1.5*math.exp(-1.95996398454/3))
        self.assertEqual(res[5],"3")

    def test_mh_ratio_balance_reduces_to_simple_ratio(self):
        q=row("mh_rate","3,900,4,300\n17,1800,6,600")
        self.close(q[2],2/3)
        self.close(q[3],math.sqrt(1/20+1/10))
        self.close(row("mh_rate","3,900,4,300\n17,1800,6,600",direction="ba")[2],1.5)

    def test_case_distribution_attributable_fraction(self):
        q=row("paf","100,1\n150,3",burden=500)
        self.close(q[2],.4)
        self.close(q[3],200)
        self.close(q[4],300)
        self.close(row("paf","100,1\n150,3",reference=2)[2],-.2)

    def test_population_impact_under_partial_shift(self):
        q=row("pif","1,1,1\n1,0,3", uptake=.5)
        self.assertEqual(q,["2","1","0.25","250","750"])
        self.close(row("pif",uptake=0)[2],0)

    def test_joint_exposures(self):
        x="10,100\n20,100\n30,100\n60,100"
        vals=run("interaction",x)[2]
        self.close(vals[0][1],.2)
        self.close(vals[1][1],2)
        self.close(vals[2][1],1)
        self.close(run("interaction",x,outcome="none")[2][0][1],-.2)

    def test_evalue_inversion_and_interval_crossing(self):
        self.close(row("evalue","2,1.1,3")[2],2+math.sqrt(2))
        q=row("evalue","0.5,0.1,1.1")
        self.close(q[2],2+math.sqrt(2))
        self.close(q[4],1)
        self.close(row("evalue","2,1.1,3",reference=2)[2],1)

    def test_binary_confounder(self):
        self.close(row("confounder","3,.75,.25",risk=5)[3],1.5)
        self.close(row("confounder","3,.75,.25",risk=1)[3],3)

    def test_misclassification_reconstructs_underlying_risks(self):
        r=row("misclass","34,100,.7,.9\n28,100,.9,.9")
        self.close(r[0],.4)
        self.close(r[1],.225)
        self.close(r[3],.175)
        self.close(row("misclass","34,100,.7,.9\n28,100,.9,.9",model="shared")[3],.1)

    def test_selection_inverse_probability_reconstruction(self):
        q=row("selection","10,.5\n20,1\n4,.2\n5,.25")
        self.close(q[3],1)
        self.close(q[1],.625)
        self.close(row("selection","0,.5\n20,1\n4,.2\n5,.25",correction="half")[0],.5)

    def test_finite_population_correction(self):
        q=row("strata","1,2,2\n1,2,6")
        self.close(q[3],.5)
        self.close(q[4],math.sqrt(.75**2*(2/3)*.25))
        self.close(row("strata","1,2,2\n1,2,6",population="large")[4],math.sqrt(.25*(.75**2+.25**2)))
        self.close(row("strata","0,2,2\n2,2,2")[4],0)

    def test_brr_mean_and_fay_scaling(self):
        q=row("brr","2,1,2,0\n4,1,0,2")
        self.close(q[2],3)
        self.close(q[3],1)
        self.close(row("brr","2,1,1.5,.5\n4,1,.5,1.5",fay=.5)[3],1)
        self.close(row("brr","2,1,2,0\n4,1,0,2",quantity="total")[3],2)

    def test_raking_independent_cross_product(self):
        q=row("rake","1,1,1,1,.2,.3\n0,1,1,2,.2,.7\n0,1,2,1,.8,.3\n0,1,2,2,.8,.7")
        self.close(q[3],.06)
        self.close(q[6],.8*.7*4)
        with self.assertRaises(ValueError):
            run("rake",passes=1,precision=1e-10)

    def test_estimand_specific_weights(self):
        x="1,1,.25\n1,0,.75\n0,1,.25\n0,0,.75"
        self.close(row("ipw",x)[3],.5)
        self.close(row("ipw",x,estimand="att")[3],.4)
        self.close(row("ipw",x,estimand="ato")[3],.5)
        with self.assertRaises(ValueError):
            run("ipw",x,trim=.3)

    def test_balance_reference_and_zero_sd(self):
        x="0,1,1,2\n0,1,3,2\n1,3,1,4\n1,1,5,4"
        r=run("balance",x)[2]
        self.close(r[0][1],1/math.sqrt(5))
        self.close(r[0][2],0)
        self.assertEqual(r[1][1],"—")
        self.close(row("balance",x,denom="exp")[1],1/math.sqrt(8))

    def test_concentration_reverses_with_rank(self):
        q=row("concentration","0,100\n100,100")
        self.close(q[3],.5)
        self.close(q[4],1)
        self.close(row("concentration","100,100\n0,100",correction="wagstaff")[4],-1)

    def test_theil_decomposes_grouped_data(self):
        x="1,10,0\n1,10,2\n2,20,3"
        q=row("theil",x)
        self.close(q[3],.75*math.log(1.5))
        self.close(q[4],.25*math.log(.5)+.75*math.log(1.5))
        self.close(q[5],.25*math.log(2))
        self.close(row("theil",x,unit="areas")[2],5/3)

    def test_chapman(self):
        q=row("capture","12,18,5",limit=5)
        self.close(q[1],13*19/6-1)
        self.close(q[2],7*13/6)
        self.close(q[5],13*19/6-1+1.95996398454*math.sqrt(13*19*7*13/(6**2*7)))
        self.assertEqual(row("capture","12,18,5")[4:],["—","—"])

    def test_inclusive_ipw_endpoints_and_constant_outcomes(self):
        # Both endpoint decimal scores belong to a symmetric 7% trim.
        result=row("ipw","1,0,.07\n1,1,.93\n0,1,.07\n0,0,.93",trim=.07)
        self.assertEqual(result[0],"4")
        self.close(result[1],.07)
        self.close(result[2],.07)
        self.close(result[3],0)
        with self.assertRaises(ValueError):
            run("ipw","1,0,.07\n1,1,.93001\n0,1,.07\n0,0,.93",trim=.07)
        constant="1,999999999999,.7\n1,999999999999,.4\n0,999999999999,.5\n0,999999999999,.3"
        result=row("ipw",constant)
        self.assertEqual(result[3:6],["0","—","—"])

    def test_ipw_and_replicate_mean_translation_invariance(self):
        for method,data,columns in [
            ("ipw", [[1,0,.7],[1,3,.4],[0,5,.5],[0,8,.3]], [3,4,5]),
            ("brr", [[0,.7,.2,.4],[1,.3,.1,.6],[4,.3,.5,.6]], [3])]:
            values=np.array(data,dtype=float)
            def get(x):
                return TOOLS["epi_"+method][-1](x)[2][0]
            before=get(values)
            values[:,int(method=="ipw")]+=999999999990
            after=get(values)
            for c in columns:
                self.close(after[c],float(before[c]))

    def test_wagstaff_bounds_for_near_universal_outcomes(self):
        text="0,1\n755167508,755167508\n950463696,950463696"
        self.assertEqual(row("concentration", text, correction="wagstaff")[-1],"1")
        self.assertEqual(row("concentration", text, outcome="none", correction="wagstaff")[-1],"-1")

    def test_weak_misclassification_identification_boundaries(self):
        text="10000002,100000000,.10000002,.9\n10,100,.10000002,.9"
        self.assertEqual(row("misclass",text),["1","0","2e-08","1"])
        with self.assertRaises(ValueError):
            run("misclass","20,100,.20000001,.8\n30,100,.6,.8")
        with self.assertRaises(ValueError):
            run("misclass","15,100,.149999999999,.9\n30,100,.6,.8")

    def test_exact_zero_for_additive_interaction(self):
        text="10,100\n20,100\n30,100\n40,100"
        for outcome in ["event","none"]:
            rows=run("interaction",text,outcome=outcome)[2]
            self.assertEqual([rows[0][1],rows[1][1]],["0","0"])

    def test_rate_ratio_interval_rejects_out_of_range_before_exponentiation(self):
        with self.assertRaisesRegex(ValueError,"person-time"):
            run("mh_rate","1,1,0,.00004\n0,.00004,1,1",confidence=99.9)

    def test_equal_risks_no_impact_at_any_uptake(self):
        self.assertEqual(row("pif","5,8,1.4\n13,2,1.4\n1,4,1.4",uptake=.75)[2],"0")

    def test_invalid_analytical_inputs_do_not_yield_estimates(self):
        cases={"rate":"1.5,2","irr":"0,1,0,2","dsr":"0,1,0\n1,2,1","smr":"1,100,0",
               "mh_rate":"1,100,0,100\n2,200,0,200","paf":"0,1\n0,3","pif":"1,0,1\n1,0,3",
               "interaction":"2,6\n3,20\n6,20\n8,30","evalue":"2,3,4","confounder":"1,.5,2",
               "misclass":"0,100,.9,.9\n5,100,.9,.9","selection":"0,.5\n2,.3\n3,.6\n4,.1",
               "strata":"1,5,4\n3,5,6","brr":"1,1,1,0\n0,1,1,0",
               "rake":"1,1,1,1,.2,.3\n0,1,1,2,.3,.7\n0,1,2,1,.8,.3\n0,1,2,2,.8,.7",
               "ipw":"1,2,.9\n1,1,1\n0,1,.2\n0,1,.2","balance":"1,1,2\n1,2,4\n0,0,1\n0,0,2",
               "concentration":"0,1\n0,2","theil":"1,1,3\n1,2,4","capture":"5,6,7"}
        self.assertEqual(len(cases),len(TOOLS))
        for key,text in cases.items():
            with self.subTest(key=key):
                with self.assertRaisesRegex(ValueError, "[一-龥]"):
                    run(key,text,zh=True)


if __name__=="__main__":
    unittest.main()
