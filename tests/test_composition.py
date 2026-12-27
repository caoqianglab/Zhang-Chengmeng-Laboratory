"""Independent arithmetic and boundary checks for the three composition tools."""
import json
import math
import unittest
import numpy as np
from scipy.stats import t
import composition


def rows(action,text):
    r=composition.handle(action,{"text":text})
    json.dumps(r,allow_nan=False)
    return r["table"][1:]


class CompositionChecks(unittest.TestCase):
    def test_reweighting_and_dependent_shift(self):
        # Positive A − B in both strata, negative difference in the observed mix.
        res=rows("standardize","20,100,5,50,1\n45,50,80,100,1")
        np.testing.assert_allclose([[float(v) for v in row[1:4]] for row in res],
             [[100*65/150,100*85/150,-100*20/150],[55,45,10],[100*17.5/150,-100*17.5/150,100*35/150]],rtol=5e-5)
        var=2*(.2*.8/100+.1*.9/50)
        self.assertAlmostEqual(float(res[1][4]),100*math.sqrt(var)/2,4)
        self.assertAlmostEqual(float(res[2][4]),100*math.sqrt(var)/6,4)
        self.assertAlmostEqual(float(res[1][5]),10-1.959963985*100*math.sqrt(var)/2,4)

    def test_target_weight_units(self):
        a=rows("standardize","10,20,20,40,2\n50,100,40,80,3")
        b=rows("standardize","10\t20\t20\t40\t200\n50\t100\t40\t80\t300")
        self.assertEqual(a,b)
        self.assertAlmostEqual(float(a[1][3]),0)

    def test_same_mix_zero_shift(self):
        r=rows("standardize","60,100,15,50,2\n10,50,8,25,1")
        np.testing.assert_allclose(list(map(float,r[2][1:])),[0]*6,atol=1e-10)

    def test_imputation(self):
        out=dict(rows("rubin","1,0.2\n2,0.3\n3,0.4"))
        w=.29/3
        v=w+4/3
        self.assertEqual(float(out['Pooled estimate']),2)
        self.assertAlmostEqual(float(out['Within-imputation variance W']),w,5)
        self.assertEqual(float(out['Between-imputation variance B']),1)
        self.assertAlmostEqual(float(out['Total variance T']),v,4)
        self.assertAlmostEqual(float(out['Pooled standard error']),math.sqrt(v),4)
        df=2*(1+w/(4/3))**2
        self.assertAlmostEqual(float(out['Rubin degrees of freedom']),df,4)
        self.assertAlmostEqual(float(out['95% upper limit']),2+t.ppf(.975,df)*math.sqrt(v),4)
        self.assertAlmostEqual(float(out['Added variance share (%)']),100*(4/3)/v,3)

    def test_imputation_normal_limit(self):
        out=dict(rows("rubin","0.3,0.2\n"*7))
        self.assertTrue(out['Rubin degrees of freedom'].startswith('∞'))
        self.assertEqual(float(out['Total variance T']),.04)
        self.assertAlmostEqual(float(out['95% lower limit']),.3-1.959964*.2,6)

    def test_exact_pair(self):
        out=dict(rows("mcnemar","30,12,4,54"))
        self.assertEqual(float(out['Initial yes (%)']),58)
        self.assertEqual(float(out['Follow-up yes (%)']),66)
        self.assertEqual(float(out['Follow-up minus initial (pp)']),8)
        self.assertEqual(float(out['No to yes among discordant (%)']),75)
        p=2*sum(math.comb(16,i) for i in range(5))/2**16
        self.assertAlmostEqual(float(out['Exact two-sided p']),p,6)
        reverse=dict(rows("mcnemar","30,4,12,54"))
        self.assertEqual(out['Exact two-sided p'],reverse['Exact two-sided p'])
        self.assertEqual(float(reverse['Follow-up minus initial (pp)']),-8)

    def test_exact_pair_boundaries(self):
        out=dict(rows("mcnemar","0,10,0,0"))
        self.assertAlmostEqual(float(out['Directional 95% lower (%)']),100*(.025**.1),3)
        self.assertEqual(float(out['Directional 95% upper (%)']),100)
        out=dict(rows("mcnemar","12,0,0,10"))
        self.assertEqual(out['Exact two-sided p'],'1')
        self.assertEqual(out['No to yes among discordant (%)'],'No discordance')

    def test_input_rejections(self):
        for key,txt in [
          ("standardize","20,30,20,30,1"),
          ("standardize","20,30,20,30,1\n4,20,6,20,1"),
          ("standardize","20,30,20,30,1\n16,20,6,20,1"),
          ("standardize","20,30,20,30,1\n10,20,6,20,0"),
          ("standardize","20,30,20,30,1\n10,20,6.5,20,1"),
          ("rubin","1,1"),
          ("rubin","1,-1\n2,1"),
          ("rubin","1,0\n2,1"),
          ("mcnemar","0,0,0,0"),
          ("mcnemar","1,2,3.4,5"),
          ("mcnemar","1,-1,1,1"),
          ("mcnemar","1,2,3,4\n1,2,3,4"),
        ]:
            with self.subTest(key=key,txt=txt),self.assertRaises(ValueError):
                rows(key,txt)

