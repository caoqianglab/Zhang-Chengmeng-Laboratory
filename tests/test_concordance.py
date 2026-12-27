"""Independent checks using ordered pair enumeration and fixed bootstrap draws."""
import itertools
import json
import unittest
from math import isclose
import numpy as np

from concordance import handle


def ordinal(rows, lo=1, hi=5):
    return handle('ordinal', dict(text='\n'.join(','.join(map(str, r)) for r in rows),
                                  min_score=lo, max_score=hi))


def nominal(rows):
    return handle('multi_rater', dict(text='\n'.join('\t'.join(r) for r in rows)))


def explicit_kappa(rows, power):
    n = len(rows)
    actual = sum(abs(a-b)**power for a, b in rows) / n
    chance = sum(abs(ra[0]-rb[1])**power for ra in rows for rb in rows) / n**2
    return None if not chance else 1 - actual/chance


def explicit_alpha(rows):
    keep = [list(filter(bool, r)) for r in rows if sum(map(bool, r)) >= 2]
    all_values = sum(keep, [])
    n = len(all_values)
    obs = sum(sum(a != b for a, b in itertools.permutations(row, 2)) / (len(row)-1)
              for row in keep) / n
    exp = sum(a != b for a, b in itertools.permutations(all_values, 2)) / (n*(n-1))
    return None if not exp else 1 - obs/exp


def explicit_ci(rows, estimator):
    rng = np.random.default_rng(28413)
    values = [estimator([rows[i] for i in rng.integers(len(rows), size=len(rows))]) for _ in range(1000)]
    return np.quantile([x for x in values if x is not None], [.025, .975])


class Concordance(unittest.TestCase):
    def close(self, x, y):
        self.assertTrue(isclose(float(x), y, rel_tol=.00006, abs_tol=1e-9), (x,y))

    def test_weighted_and_item_bootstrap(self):
        rows = [(1,1),(2,2),(3,2),(4,5),(5,5),(1,4)]
        out = ordinal(rows)
        for power, table_row in enumerate(out['table'][1:], 1):
            self.close(table_row[1], explicit_kappa(rows, power))
            for got, expected in zip(table_row[2:4], explicit_ci(rows, lambda r:explicit_kappa(r, power))):
                self.close(got, expected)
        self.assertEqual(out, ordinal(rows))
        json.dumps(out, allow_nan=False)

    def test_ordinal_empty_levels_and_negative_scores(self):
        rows = [(-2, 1),(-2, 3),(3, 3),(1, 1),(3,-2)]
        out = ordinal(rows, -3, 5)
        for power, line in enumerate(out['table'][1:], 1):
            self.close(line[1], explicit_kappa(rows, power))

    def test_nominal_missing_coincidences_and_bootstrap(self):
        rows = [('x','x','z'),('x','','x'),('z','z','z'),('z','','x'),('x','z','z')]
        out = nominal(rows+[('private rare label','','')])
        self.assertNotIn('private rare label', json.dumps(out))
        self.assertEqual(out['table'], nominal(rows)['table'])
        self.assertEqual(out['table'], nominal([r[::-1] for r in rows])['table'])
        value = out['table'][1]
        self.close(value[1], explicit_alpha(rows))
        for got, expected in zip(value[2:4], explicit_ci(rows, explicit_alpha)):
            self.close(got, expected)
        self.close(value[4], 6/13)
        self.close(value[5], 7/13)
        json.dumps(out, allow_nan=False)

    def test_nominal_negative_and_perfect(self):
        self.close(nominal([('x','y')]*6)['table'][1][1], -5/6)
        self.close(nominal([('x','x'),('y','y')]*4)['table'][1][1], 1)
        self.close(ordinal([(1,1),(2,2)]*4)['table'][1][1], 1)

    def test_bootstrap_unstable_and_disconnected(self):
        r = ordinal([(1,1)]*9+[(2,2)])
        self.assertEqual(r['table'][1][2:4], ['Unstable','Unstable'])
        self.assertEqual(nominal([('x','x')]*9+[('y','y')])['table'][1][2], 'Unstable')
        out = nominal([('x','y','',''),('','','x','y')]*3)
        self.assertIn('no overlapping items', out['note'])

    def test_invalid_or_degenerate_input(self):
        for pair in [(1,1),('',2),('1.25',2),('1.00000000000000001',2),(6,1),('NaN',1),(0,1)]:
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                ordinal([pair]*5)
        for lo, hi in [(1,1),(2,1),(0,101),('inf',1),(False,1),('x',5)]:
            with self.subTest(lo=lo,hi=hi),self.assertRaises(ValueError):
                ordinal([(1,2)]*5,lo,hi)
        for row in [('x','x'),('x','',''),('x',)]:
            with self.assertRaises(ValueError):
                nominal([row]*6)
        with self.assertRaises(ValueError):
            handle('other', {})


if __name__ == '__main__':
    unittest.main()

