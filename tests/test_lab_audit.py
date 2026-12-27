"""Small offsets and delimiter ambiguity in analytical inputs."""
import math
import unittest
from decimal import Decimal
import quant, composition

class LabAudit(unittest.TestCase):
    def test_field_name_contains_another_delimiter(self):
        for separator in ('\t',';'):
            d=quant.handle('profile',dict(text=f'label, title{separator}y\nA{separator}2\nB{separator}3'))
            self.assertEqual(d['delimiter'],separator)
            self.assertEqual([f['name'] for f in d['fields']],['label, title','y'])

    def test_multiline_header(self):
        names,rows,info=quant.load({'text':'"a,b\nline";x\n1;2\n3;4'})
        self.assertEqual(names,['a,b\nline','x'])
        self.assertEqual(info['delimiter'],';')

    def test_ambiguous_fields_require_explicit_choice(self):
        data='name,region;wave\none,north;1\ntwo,south;2'
        with self.assertRaisesRegex(ValueError,'separator'):
            quant.load(dict(text=data))
        self.assertEqual(quant.load(dict(text=data,delimiter=';'))[1][0],['one,north','1'])

    def test_undetectable_float_spread(self):
        raw='g,y\n'+'A,100000000000.000002\n'*5+'B,100000000000.000004\n'*4+'B,100000000000.000006\n'
        r=quant.handle('analyze',dict(text=raw,spec=dict(outcome='y',group='g',reference='A')))
        self.assertEqual(Decimal(r['table'][2][3]),Decimal('100000000000.0000044'))
        self.assertAlmostEqual(r['table'][2][6],2e-6/math.sqrt(5),places=16)
        self.assertAlmostEqual(r['contrast'][1][2],2.4e-6,places=16)
        self.assertLess(Decimal(r['table'][2][4]),Decimal(r['table'][2][5]))
        self.assertEqual(r['points'],[])

    def test_decimal_rubin_spread(self):
        data='100000000000.000002,.000001\n100000000000.000004,.000001'
        r=composition.handle('rubin',dict(text=data))
        values=dict(r['table'][1:])
        self.assertEqual(float(values['Between-imputation variance B']),2e-12)
        self.assertEqual(float(values['Pooled standard error']),2e-6)
        self.assertEqual(Decimal(values['Pooled estimate']),Decimal('100000000000.000003'))
        self.assertLess(Decimal(values['95% lower limit']),Decimal(values['95% upper limit']))

if __name__=='__main__':unittest.main()
