"""Precision, source-label integrity and input bounds for quantitative tools."""
import unittest
from unittest.mock import patch
import methods
import quant


def analyze(text, **spec):
    return quant.handle('analyze',dict(text=text,spec=spec))


def table(method,text,**extra):
    return methods.handle(method,dict(text=text,**extra))['table']


class StatisticalAudit(unittest.TestCase):
    def test_large_offset_contrast(self):
        rows='g,Y\n'+'A,1000000000000000\n'*10+'B,1000000000000000\n'*9+'B,1000000000000001\n'
        r=analyze(rows,outcome='Y',group='g',reference='A')
        self.assertAlmostEqual(r['contrast'][1][-3],.1)
        self.assertAlmostEqual(sum(r['contrast'][1][-2:])/2,.1)

    def test_paired_decimals_preserved(self):
        d='100000000000,100000000000.000002\n'*5
        r=analyze('before,after\n'+d,outcome='after',baseline='before',kind='change')
        self.assertAlmostEqual(r['table'][1][3],2e-6,places=15)
        self.assertEqual(list(map(float,table('agreement',d)[1])),[2e-6]*5)

    def test_welch_decimal_shift(self):
        d='100000000000.000002,1,20\n100000000000,1,20'
        self.assertAlmostEqual(float(table('welch',d)[1][1]),2e-6,places=15)

    def test_weighted_se_offset(self):
        d='999999999999,1\n'*9+'999999999999.0001,1\n'
        for r in table('weights',d)[1:]:
            self.assertAlmostEqual(float(r[3]),1e-5,places=13)

    def test_probability_exact_bounds(self):
        for bad in ['-0.'+'0'*350+'1','1.000000000000000000001','1e-550']:
            with self.subTest(bad=bad),self.assertRaises(ValueError):
                table('adjust',bad+'\n.01')
        self.assertEqual(table('adjust','-0\n1')[1][1],'0')

    def test_matrix_rejects_decimal_underflow(self):
        with self.assertRaises(ValueError):
            methods.matrix('0.'+'0'*350+'1\n.5',1)

    def test_equal_target_decimal_weights(self):
        d='5,10,5,10,0.1\n5,30,12,30,0.3'
        self.assertEqual(list(map(float,table('standardize',d)[3][1:])),[0]*6)

    def test_duplicate_header_names(self):
        d='Mean,Mean (group),Y\n'+'A,X,1\n'*5+'B,X,2\n'*5
        r=analyze(d,outcome='Y',group='Mean',second='Mean (group)',reference='A')
        for k in ['contrast','table']:
            self.assertEqual(len(r[k][0]),len(set(r[k][0])))
        r=analyze('Events,y,n\nA,5,10',kind='counts',outcome='y',total='n',group='Events')
        self.assertEqual(r['table'][0].count('Events'),1)

    def test_plot_labels_are_distinct(self):
        d='group,context,y\n'+'A,B / C,1\n'*5+'A / B,C,2\n'*5
        r=analyze(d,outcome='y',group='group',second='context')
        self.assertNotEqual(r['points'][0][0],r['points'][1][0])

    def test_sparse_worksheet_cell_budget(self):
        with patch.object(quant,'MAX_CELLS',8),self.assertRaises(ValueError):
            quant.read_rows([['g','x','y'],['A'],['B']],workbook=True)

    def test_intercept_column(self):
        d='Intercept,Y\n'+''.join(f'{i},{i+i%3}\n' for i in range(12))
        r=analyze(d,outcome='Y',kind='ols',predictors=['Intercept'])
        self.assertNotEqual(r['table'][1][0],r['table'][2][0])


if __name__=='__main__':
    unittest.main()
