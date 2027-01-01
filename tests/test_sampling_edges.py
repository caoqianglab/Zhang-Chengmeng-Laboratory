"""Offline sampling regressions covering editing, filtering and extreme inputs."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'app'))
from pilot_profiles import profiles
from pilot_sample import sample


class SamplingEdges(unittest.TestCase):
    rows = [dict(id=f'P{i:03d}', group=g) for i, g in enumerate('AAABCC', 1)]

    def replay(self, **options):
        result = sample(self.rows, options)
        config = json.loads(json.dumps(result['config'], allow_nan=False))
        self.assertEqual(sample(self.rows, config, zh=True), result)
        return result

    def test_hidden_target_cannot_override_size_on_method_change(self):
        cases = [
            ('manual', dict(ids=['P006', 'P002']), 2),
            ('census', {}, 6),
            ('quota', dict(params=dict(A=0, B=1, C=2)), 3),
            ('cluster', dict(clusters=3), 6),
            ('twoStage', dict(clusters=3, per=1), 3),
            ('bernoulli', dict(probability=1), 6),
            ('bernoulli', dict(probability=1e-12), 0),
        ]
        for method, args, count in cases:
            for stale in (None, 0, 2.5, 100, 201):
                with self.subTest(method=method, stale=stale, size=count):
                    result = self.replay(method=method, n=stale, **args)
                    self.assertEqual(result['config']['n'], count)
                    self.assertEqual(len(result['draws']), count)

    def test_reselecting_cannot_edit_a_previous_manual_draw(self):
        spec = dict(method='manual', ids=['P002', 'P001'], filters={'group': ['A']})
        first = sample(self.rows, spec)
        old = deepcopy(first)
        spec['filters']['group'].append('C')
        spec['ids'][:] = ['P006']
        self.assertEqual(sample(self.rows, spec)['ids'], ['P006'])
        self.assertEqual(first, old)
        first['draws'].clear()
        self.assertEqual(first['config']['ids'], ['P002', 'P001'])
        self.assertEqual(sample(self.rows, first['config']), old)

    def test_saved_quota_and_weight_values_survive_a_subsequent_edit(self):
        for method in ('quota', 'pps', 'weightedWR', 'neyman'):
            params = dict(A=2, B=0, C=2)
            first = self.replay(method=method, n=3, params=params)
            params['B'] = 1
            self.assertEqual(first, sample(self.rows, first['config']))
            self.assertEqual(first['config']['params']['B'], 0)

    def test_filtered_snowball_skips_ineligible_links_and_preserves_seeds(self):
        # P006 is reachable only through the excluded intermediary P004.
        graph = dict(P001=['P001', 'P002', 'P004'], P002=['P001', 'P005'],
                     P004=['P006'], P005=['P002'])
        starts = ['P001']
        result = self.replay(method='snowball', n=200, ids=starts, params=graph,
                             filters=dict(group=['A', 'C']))
        self.assertEqual(result['ids'], ['P001', 'P002', 'P005'])
        self.assertEqual(result['config']['n'], 200)
        self.assertEqual(result['eligible'], 5)
        starts.append('P003')
        graph['P001'].clear()
        self.assertEqual(result['config']['ids'], ['P001'])
        self.assertEqual(result, sample(self.rows, result['config']))
        expanded = sample(self.rows, dict(result['config'], filters={}))
        self.assertEqual(set(expanded['ids']), {'P001', 'P002', 'P004', 'P005', 'P006'})

    def test_snowball_seed_order_cycles_and_invalid_nodes(self):
        request = dict(method='snowball', n=3, ids=['P003', 'P001'],
                       params={'P003': ['P002', 'P001'], 'P001': ['P003', 'P002']})
        self.assertEqual(self.replay(**request)['ids'], ['P003', 'P001', 'P002'])
        for change in (dict(n=1), dict(ids=['P001', 'P001']), dict(ids=[]),
                       dict(filters=dict(group=['C'])), dict(params={'P007': []}),
                       dict(params={'P001': ['P007']}), dict(params={'P001': [['P002']]}),
                       dict(params={'P003': ['P002', 'P002']})):
            with self.subTest(change=change), self.assertRaises(ValueError):
                sample(self.rows, dict(request, **change))

    def test_decimal_remainders_have_the_same_ties_as_scaled_integers(self):
        # Three A members at 0.1 and one B at 0.3 have identical allocation weight.
        observed = set()
        for seed in range(25):
            opts = dict(method='neyman', n=1, seed=seed)
            small = self.replay(**opts, params=dict(A=.1, B=.3, C=0))
            integer = self.replay(**opts, params=dict(A=1, B=3, C=0))
            self.assertEqual(small['ids'], integer['ids'])
            observed.update(small['counts'])
        self.assertEqual(observed, {'A', 'B'})

    def test_capacity_and_numeric_domain(self):
        for method in ('neyman', 'pps', 'weightedWR'):
            for invalid in (-1, 1e-7, 1000001, float('inf'), float('nan'),
                            None, True, [], '1', 10**100):
                with self.subTest(method=method, value=invalid), self.assertRaises(ValueError):
                    self.replay(method=method, n=1, params=dict(A=invalid, B=1, C=0))
            with self.assertRaises(ValueError):
                self.replay(method=method, n=1, params=dict(A=0, B=0, C=0))
        for method in ('neyman', 'pps'):
            opts = dict(method=method, params=dict(A=1e-6, B=1e6, C=0))
            self.assertEqual(self.replay(**opts, n=4)['counts'], {'A': 3, 'B': 1})
            with self.assertRaisesRegex(ValueError, '4'):
                self.replay(**opts, n=5)
        for invalid in (0, -1, .5, True, 4):
            with self.assertRaises(ValueError):
                self.replay(method='quota', params=dict(A=invalid, B=0, C=0))

    def test_largest_panel_and_boundary_seeds(self):
        panel = profiles()
        weights = {p['id']: 1e6 if i % 3 else 1e-6 for i, p in enumerate(panel)}
        for seed in (0, 2**32 - 1):
            result = sample(panel, dict(method='pps', n=200, seed=seed, params=weights))
            self.assertEqual(len(set(result['draws'])), 200)
            self.assertEqual(result, sample(profiles('zh'), result['config']))
            graph = {k: list(weights) for k in weights}
            full = sample(panel, dict(method='snowball', n=200, seed=seed,
                                      params=graph, ids=['P200', 'P002']))
            self.assertEqual(full['draws'][:2], ['P200', 'P002'])
            self.assertEqual(len(set(full['draws'])), 200)


if __name__ == '__main__':
    unittest.main()
