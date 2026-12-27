"""Reference arithmetic for independent binary models and two-sample contrasts."""
from itertools import combinations
import json
import math
import unittest

import numpy as np
from scipy import stats

import advanced_models as am


def binary_table(cells):
    """Expand independent test fixtures for checking the individual-row API."""
    rows = []
    for covariates, n, events in cells:
        suffix = ",".join(map(str,covariates))
        rows.extend([f"0,{suffix}"]*(n-events))
        rows.extend([f"1,{suffix}"]*events)
    return "\n".join(rows)


def sample_table(first,second):
    return "\n".join([f"A,{x}" for x in first]+[f"B,{x}" for x in second])


def evaluate(key,text):
    result=am.handle(key,{"text":text})
    json.dumps(result,allow_nan=False)
    assert all(isinstance(result[k],str) for k in ('title','method','note'))
    width=len(result['table'][0])
    assert 1<=width<=8 and all(len(row)==width for row in result['table'])
    return result


class ModelChecks(unittest.TestCase):
    simple=binary_table([((0,),20,8),((1,),20,14)])

    def test_two_by_two_odds_and_risk(self):
        odds=14*12/(6*8)
        prevalence=(14/20)/(8/20)
        # Wald log-odds and Katz log-risk standard errors, directly from counts.
        for key,value,se in (
            ('logistic',odds,math.sqrt(1/14+1/6+1/8+1/12)),
            ('modified_poisson',prevalence,math.sqrt(1/14-1/20+1/8-1/20)),
        ):
            row=evaluate(key,self.simple)['table'][1]
            radius=1.959963984540054*se
            expected=[math.log(value),se,value,value*math.exp(-radius),value*math.exp(radius),
                      math.erfc(abs(math.log(value)/se)/math.sqrt(2))]
            np.testing.assert_allclose(np.asarray(row[1:],float),expected,rtol=5e-5)

    def test_known_adjusted_effects_and_covariances(self):
        # Group response fractions exactly satisfy the fitted link in each design.
        design=np.array([[1,0,0],[1,1,0],[1,0,1],[1,1,1]],float)
        for key,n,events in (('logistic',105,[21,35,45,63]),('modified_poisson',100,[10,20,30,60])):
            prob=np.asarray(events,float)/n
            rates=n*prob*(1-prob)
            info=design.T@np.diag(rates)@design
            if key=='logistic':
                covariance=np.linalg.inv(info)
            else:
                bread=np.linalg.inv(design.T@np.diag(events)@design)
                covariance=bread@info@bread.T
            text=binary_table([(row[1:],n,count) for row,count in zip(design,events)])
            rows=evaluate(key,text)['table'][1:]
            self.assertEqual([row[0] for row in rows],['X1','X2'])
            np.testing.assert_allclose([float(row[3]) for row in rows],[2,3],rtol=5e-5)
            np.testing.assert_allclose([float(row[2]) for row in rows],
                                       np.sqrt(covariance.diagonal()[1:]),rtol=5e-5)

    def test_continuous_predictor_translation_and_rescaling(self):
        for key in ['logistic','modified_poisson']:
            levels=[(-2,10),(-1,12),(0,16),(1,17),(2,22)]
            a=binary_table([((x,),32,k) for x,k in levels])
            b=binary_table([((10**10+5*x,),32,k) for x,k in levels[::-1]])
            before=evaluate(key,a)['table'][1]
            after=evaluate(key,b.replace(',','\t'))['table'][1]
            self.assertAlmostEqual(float(before[1])/5,float(after[1]),5)
            self.assertAlmostEqual(float(before[2])/5,float(after[2]),5)
            self.assertAlmostEqual(float(before[-1]),float(after[-1]),7)

    def test_unit_effect_has_zero_slope(self):
        raw=binary_table([((0,),50,16),((1,),50,16)])
        for key in ('logistic','modified_poisson'):
            row=evaluate(key,raw)['table'][1]
            self.assertAlmostEqual(float(row[3]),1)
            self.assertAlmostEqual(float(row[-1]),1)

    def test_separation_complete_quasi_and_poisson_boundary(self):
        complete='\n'.join(f'{int(i>0)},{i}' for i in range(-19,21))
        quasi=binary_table([((-1,),20,0),((0,),20,10),((1,),20,20)])
        for text in (complete,quasi):
            with self.assertRaisesRegex(ValueError,'separation'):
                evaluate('logistic',text)
        no_finite_poisson=binary_table([((0,),20,20),((1,),20,0),((2,),20,0)])
        with self.assertRaisesRegex(ValueError,'separation'):
            evaluate('modified_poisson',no_finite_poisson)

    def test_above_one_warning(self):
        raw=binary_table([((0,0),100,5),((1,0),100,95),((0,1),100,95),((1,1),100,95)])
        self.assertIn('exceeds one',evaluate('modified_poisson',raw)['note'])

    def test_invalid_binary(self):
        invalid=[
            'group,value\n'+self.simple,
            '1,0\n'*25,
            '1,0\n'*13+'0,0\n'*13,
            self.simple+'\n1.000000000000000000001,1',
            self.simple+'\n2,0',
            self.simple+'\n1,',
            self.simple+'\n1,NaN',
            self.simple+'\n0,1,1',
            binary_table([((0,),20,4),((1,),20,15)]),
            binary_table([((0,1),30,15),((1,2),30,15),((2,3),30,15)]),
            binary_table([((0,),10,5),((1,),10,4)]),
            binary_table([((0,),10,5),((1,),10,6)]),
            '\n'.join(['1','0']*12),
        ]
        for key in ['logistic','modified_poisson']:
            for i,raw in enumerate(invalid):
                with self.subTest(key=key,i=i),self.assertRaises(ValueError):
                    evaluate(key,raw)

    def test_welch_against_summary_reference(self):
        output=evaluate('welch','20,5,30\n15,4,25')['table']
        check=stats.ttest_ind_from_stats(20,5,30,15,4,25,equal_var=False)
        self.assertAlmostEqual(float(output[1][1]),5)
        self.assertAlmostEqual(float(output[1][5]),float(check.pvalue),8)
        self.assertAlmostEqual(5/float(output[1][2]),float(check.statistic),3)
        self.assertAlmostEqual(float(output[1][3]),2.5653,4)
        self.assertAlmostEqual(float(output[1][4]),7.4347,4)
        d=5/math.sqrt((29*25+24*16)/53)
        j=math.gamma(53/2)/(math.sqrt(53/2)*math.gamma(52/2))
        self.assertAlmostEqual(float(output[2][1]),j*d,4)
        self.assertAlmostEqual(float(output[4][1]),j,5)

    def test_welch_small_samples_and_sign(self):
        a=evaluate("welch","3,2,2\n1,2,2")['table']
        b=evaluate("welch","1,2,2\n3,2,2")['table']
        self.assertAlmostEqual(float(a[2][1]),1/math.sqrt(math.pi),5)
        self.assertAlmostEqual(float(b[2][1]),-float(a[2][1]))
        self.assertAlmostEqual(float(b[1][3]),-float(a[1][4]))
        self.assertEqual(a[1][-1],b[1][-1])

    def test_welch_large_and_invalid(self):
        r=evaluate("welch","2001,300,1000000000\n2000,300,1000000000")
        self.assertAlmostEqual(float(r['table'][2][1]),1/300,7)
        for raw in ['1,2,3', '2,3,4\n3,4,5\n4,5,6','1,2,3\n4,5,1',
                    '1,0,30\n4,5,18','1,2,30\n4,-5,18','1,2,3.00000000000000001\n4,5,10']:
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                evaluate('welch',raw)

    def test_rank_sum_pair_counts_and_exact_p(self):
        a=[3,5,7,8,10]
        b=[1,2,4,6,9]
        rows=evaluate('rank_sum',sample_table(a,b))['table']
        self.assertEqual(rows[1][1],18)
        self.assertAlmostEqual(float(rows[2][1]),78/252,5)
        self.assertEqual(float(rows[3][1]),.72)
        self.assertEqual(float(rows[4][1]),.44)
        self.assertEqual(float(rows[5][1]),0)

    def test_tied_permutations_with_unequal_groups(self):
        first=[0,0,0,1,1,1,3]
        second=[0,0,1,3,3]
        joined=first+second
        def score(a,b):
            return sum((x>y)-(x<y) for x in a for y in b)
        direct=score(first,second)
        total_pairs=len(first)*len(second)
        observed=abs(direct)
        tails=0
        for selected in combinations(range(12),7):
            a=[v for i,v in enumerate(joined) if i in selected]
            b=[v for i,v in enumerate(joined) if i not in selected]
            tails+=abs(score(a,b))>=observed
        result=evaluate("rank_sum",sample_table(first,second))
        rows=result['table']
        self.assertAlmostEqual(float(rows[2][1]),tails/math.comb(12,7),5)
        self.assertAlmostEqual(float(rows[4][1]),direct/total_pairs,5)
        self.assertAlmostEqual(float(rows[5][1]),100*11/35,3)

    def test_rank_sum_normal_path(self):
        a=list(range(15))
        b=list(range(3,18))
        rows=evaluate('rank_sum',sample_table(a,b))['table']
        u=sum((x>y)+.5*(x==y) for x in a for y in b)
        var=225/12*(31-12*(2**3-2)/(30*29))
        reference=math.erfc((abs(u-112.5)-.5)/math.sqrt(2*var))
        self.assertAlmostEqual(float(rows[2][1]),reference,5)

    def test_rank_sum_precision_and_rejection(self):
        r=evaluate("rank_sum","A,1.0000000000000001\n"*5+"B,1.0000000000000002\n"*5)
        self.assertEqual(float(r["table"][4][1]),-1)
        for raw in ['A,1\n'*10,'A,1\n'*5+'B,1\n'*5,'A,0\n'*6+'B,1\n'*4,
                    'A,0\n'*5+'Z,1\n'*5,'A,0\n'*5+'B,abc\n'*5]:
            with self.subTest(raw=raw),self.assertRaises(ValueError):
                evaluate('rank_sum',raw)

