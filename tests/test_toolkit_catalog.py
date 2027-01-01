"""Catalogue contracts including language parity, field projection and option validation."""
from pathlib import Path
import json
import sys
import unittest

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE/'app'))
import methods
import toolkit
import toolkit_legacy


class TestMethodCatalogue(unittest.TestCase):
    def test_registered(self):
        self.assertEqual([len(m.TOOLS) for m in toolkit.FAMILIES], [20]*4)
        self.assertEqual(len(toolkit.TOOLS), 80)
        for k, spec in toolkit.TOOLS.items():
            with self.subTest(k=k):
                self.assertTrue(spec[-1].options)
                answers = []
                for zh in (False, True):
                    obj = methods.handle(k, dict(text=spec[7]), zh)
                    self.assertEqual(obj.pop('_localized', False), zh)
                    self.assertEqual(obj['title'], spec[1+zh])
                    self.assertIn(' = ', obj['method'])
                    self.assertTrue(obj['note'] and len(obj['table']) > 1)
                    self.assertEqual(len(set(map(len, obj['table']))), 1)
                    json.dumps(obj, allow_nan=False)
                    answers.append(obj['table'])
                self.assertEqual(len(answers[0]),len(answers[1]))
                for a,b in zip(*answers):
                    self.assertEqual(len(a),len(b))
                    for x,y in zip(a,b):
                        try:
                            val = float(x)
                        except ValueError:
                            continue
                        self.assertEqual(val,float(y),k)

    def test_column_order(self):
        for key,spec in toolkit.TOOLS.items():
            with self.subTest(key=key):
                rows = methods.matrix(spec[7], numeric=False)
                raw = '\n'.join('ignore,'+','.join(reversed(r)) for r in rows)
                order = list(range(len(rows[0])+1, 1, -1))
                projected = methods.handle(key, dict(text=raw,columns=','.join(map(str,order))))
                self.assertEqual(projected.pop('columnOrder'), order)
                self.assertEqual(projected, methods.handle(key, dict(text=spec[7])))

    def test_incomplete_mapping(self):
        for order in ['1,1', '0,1','9,1','a,2','1,','',None,'1']:
            with self.subTest(order=order),self.assertRaises(ValueError):
                methods.handle('stat_summary', dict(text='2,3\n,4\n5,6',columns=order))

    def test_no_silent_fallback(self):
        for key,spec in toolkit.TOOLS.items():
            with self.subTest(key=key):
                for text in ('','inf','1,NaN','1,1\n2','1.000000000000000000001'):
                    with self.assertRaises(ValueError):
                        methods.handle(key,dict(text=text))
                for options in ([1], {'unknown':0}, *({a[0]:'unknown'} for a in spec[-1].options)):
                    with self.assertRaises(ValueError):
                        methods.handle(key, dict(text=spec[7],options=options))

    def test_legacy_defaults(self):
        old = json.loads((BASE/'tools/toolkit_examples.json').read_text('utf8'))
        self.assertEqual(len(old), 40)
        for key, opts in toolkit_legacy.OPTIONS.items():
            with self.subTest(key=key):
                raw = old[key]
                configured = dict(raw,options={option[0]:str(option[3]) for option in opts})
                self.assertEqual(methods.handle(key,configured), methods.handle(key,raw))
