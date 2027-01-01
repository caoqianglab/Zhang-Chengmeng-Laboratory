"""Regression checks for bilingual reading, stable samples and every model packet."""
import json
import re
import unittest

import pilot
from pilot_profiles import profiles
from pilot_sample import sample


class PortraitTests(unittest.TestCase):
    def test_distinct_names_and_histories(self):
        for lang in ('en','zh'):
            rows = profiles(lang)
            for field in ('label','background','context','voice','familyStory','choice'):
                self.assertEqual(len({r[field] for r in rows}),200,(lang,field))
            for r in rows:
                biography = ' '.join(r[k] for k in ('background','context','voice'))
                self.assertIn(r['label'][1:] if lang=='zh' else r['label'].split()[0], biography)
                self.assertNotRegex(biography, r'(?i)\bQ[1-9]\d*\b|第\d+题')
                self.assertGreater(len(biography) if lang=='zh' else len(biography.split()),160 if lang=='zh' else 93)
                if lang=='zh':
                    self.assertRegex(r['label'],r'^[\u4e00-\u9fff]{3,4}$')
                else:
                    self.assertGreaterEqual(len(r['label'].split()),2)
                    self.assertNotRegex(biography, r'[\u4e00-\u9fff]')

    def test_circumstances_match_between_languages(self):
        for field,expected in [('family',4),('finances',3),('education',15),('relationship',7)]:
            pairs = {(a[field],b[field]) for a,b in zip(profiles(),profiles('zh'))}
            self.assertEqual(len(pairs),expected)
            self.assertEqual(len({x for x,y in pairs}),expected)
            self.assertEqual(len({y for x,y in pairs}),expected)
        self.assertTrue(any(p['family']=='家人不支持' and p['finances']=='经济独立' for p in profiles('zh')))

    def test_profile_filters_match_both_editions(self):
        for key in ('family','finances','education','relationship'):
            en,zh=profiles(),profiles('zh')
            for a,b in {(r[key],s[key]) for r,s in zip(en,zh)}:
                def draw(panel,level):
                    return sample(panel,dict(method='census',field=key,filters={key:[level]}))['ids']
                self.assertEqual(set(draw(en,a)),{p['id'] for p in en if p[key]==a})
                self.assertEqual(draw(en,a),draw(zh,b))

    def test_seeded_draws_do_not_depend_on_the_language_of_a_biography(self):
        for key in ('family','finances','education','relationship'):
            for method in ('equal','proportional','neyman','quota','cluster','twoStage','pps','weightedWR'):
                pairs = []
                for lang in ('en','zh'):
                    rows = profiles(lang)
                    config = dict(seed=61,method=method,field=key,n=48,clusters=2,per=3)
                    if method in ('neyman','quota','pps','weightedWR'):
                        config['params'] = {p[key]:1 for p in rows}
                    pairs.append(sample(rows,config)['draws'])
                self.assertEqual(*pairs,(key,method))

    def test_every_packet_retains_facts_at_low_and_normal_budgets(self):
        block=[{'id':'Q13','type':'single','text':'Only if Q1 is "A". Select.',
                'positions':[1,2],'options':['A','B'],'return':'int'}]
        for lang in ('en','zh'):
            for r in profiles(lang):
                for size in (4096,8192):
                    history=[({'id':'Q1','text':'Choose'},'A')]
                    raw=pilot.packet(r,block,history,'',lang,size,{'Q13':True},{'Q13':{'matched':['Q1']}})
                    self.assertLessEqual(len(raw.encode())+len(pilot._SYSTEM[lang].encode())+480,size)
                    message=json.loads(raw)
                    self.assertEqual(message['referenced_prior_answers']['Q1'],'A')
                    facts=message['fictional_profile']
                    self.assertEqual(facts['name'],r['label'])
                    for field in ('family','finances','education','relationship','choice'):
                        self.assertEqual(r[field],facts[field])
                    if size==8192:
                        self.assertEqual(facts['background'],r['background'])
                        self.assertEqual(facts['familyStory'],r['familyStory'])
                        self.assertEqual(facts['voice'],r['voice'])
