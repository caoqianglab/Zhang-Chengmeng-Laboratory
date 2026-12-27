"""Targeted numerical, workbook, suppression and interchange regression checks."""
import base64
import io
import json
import math
import re
import unittest
import zipfile

import numpy as np
from openpyxl import Workbook
from scipy.stats import binomtest

import quant


def run(text,**spec):
    ans=quant.handle('analyze',dict(text=text,spec=spec))
    json.dumps(ans,allow_nan=False)
    return ans


def count(text,group='group',**extra):
    return run("group,x,n\n"+text,kind='counts',outcome='x',total='n',group=group,**extra)


class QuantRegressions(unittest.TestCase):
    def test_summary_counts_agree_with_direct_wilson(self):
        out=count('one,35,50\ntwo,10,40')
        self.assertEqual(len(out['table'][0]),6)
        self.assertEqual(out['table'][1][:4],['one',50,35,.7])
        np.testing.assert_allclose(out['table'][1][-2:],binomtest(35,50).proportion_ci(method='wilson'))
        self.assertEqual(out['contrast'],[])

    def test_aggregate_uses_denominators(self):
        out=count('one,35,50\ntwo,10,40',group='')
        self.assertEqual(out['table'][1][:4],["All rows",90,45,.5])
        self.assertNotIn('one,35',json.dumps(out))
        self.assertEqual(len(out['points']),1)

    def test_invalid_counts_fail_closed(self):
        for bad in ['x,,100','x,5.00000000000000001,100','x,6,0','x,20,19','x,20,1e2','x,-1,30','x,5,','X,10,20\nx,20,30',',10,20']:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                count(bad+'\nother,20,40')
        with self.assertRaises(ValueError):count('q,20,40',second='x')
        with self.assertRaises(ValueError):count('q,20,40',reference='q')

    def test_threshold_blocks_complement_and_name(self):
        raw='RareX,3,20\nRareY,17,20\nshared,10,20'
        r=count(raw)
        self.assertEqual(len(r['points']),1)
        self.assertNotIn('Rare',json.dumps(r))
        with self.assertRaises(ValueError):count(raw,group='')
        with self.assertRaises(ValueError):count(raw,threshold=11)

    def test_profile_minimizes_rare_levels(self):
        p=quant.handle('profile',dict(text='group,x\nrare,7\ncommon,8\ncommon,9\ncommon,10'))
        self.assertEqual(p['fields'][0]['levels'],['common'])
        self.assertEqual(p['fields'][1]['levels'],[])

    def test_regression_location_invariance(self):
        def fit(a,b):
            x='x,y\n'+''.join(f'{i+a},{2*i+i%7+b}\n' for i in range(1,101))
            return run(x,kind='ols',predictors=['x'],outcome='y')['table'][2][1:]
        np.testing.assert_allclose(fit(0,0),fit(10**11,10**15),rtol=1e-10)

    def test_identical_studies_at_large_offsets(self):
        rows='label,y,se\n'+''.join(f'item{i},999999999,1e-10\n' for i in range(5))
        out=quant.handle('pool',dict(text=rows,spec=dict(study='label',estimate='y',se='se')))
        self.assertEqual([out[k] for k in ['tau','q','i2']],[0,0,0])
        self.assertTrue(all(r[-1]==0 for r in out['sensitivity'][1:]))
        self.assertIn('Cochran Q',out['methods'])
        self.assertIn('prediction interval',out['methods'])

    def test_no_silent_numeric_underflow(self):
        with self.assertRaises(ValueError):
            run("x\n1\n2\n3\n4\n1e-700",kind='mean',outcome='x')

    def test_report_split_when_group_name_matches_statistic(self):
        source="Valid n,context,x\n"+''.join(f'a,X,{i}\n' for i in range(10))
        result=run(source,kind='mean',outcome='x',group="Valid n",second='context')
        self.assertEqual(result['table'][0].index('Valid n'),2)

    def test_first_sheet_invalid_and_second_dimension_understated(self):
        book=Workbook()
        book.active.append(['Read this cover page'])
        data=book.create_sheet('Observations')
        data.append(['group','x'])
        for i in range(1,6):data.append(['a',i])
        data.append(['a',None])
        mem=io.BytesIO()
        book.save(mem)
        patched=io.BytesIO()
        with zipfile.ZipFile(mem) as original,zipfile.ZipFile(patched,'w') as output:
            for path in original.namelist():
                body=original.read(path)
                if path=='xl/worksheets/sheet2.xml':
                    body=body.replace(b'A1:B7',b'A1:B2')
                output.writestr(path,body)
        args={'name':'data.xlsx','b64':base64.b64encode(patched.getvalue()).decode()}
        preview=quant.handle('profile',args)
        self.assertIn('issue',preview)
        self.assertIn('Observations',preview['sheets'])
        report=quant.handle('analyze',dict(**args,sheet='Observations',spec={'kind':'mean','outcome':'x'}))
        self.assertEqual(report['table'][1][1:4],[5,'<5',3])

