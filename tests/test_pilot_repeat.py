"""Synthetic fixtures for the offline repeated-run comparison."""
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from pilot_repeat import compare


def digest(value):
    return sha256(json.dumps(value, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def export(no, rows, types=None):
    ids = [f'P{k:03d}' for k in range(1, len(rows)+1)]
    questions = [dict(id=f'Q{j}', type=kind, text='Private form', reverse=False, rotate=False,
                      options=[] if kind=='text' else ['A','B','不愿回答','不适用'])
                 for j,kind in enumerate(types or ['single']*len(rows[0]),1)]
    shas = {'SYNTHETIC-summary.xlsx':digest(no)}
    idx = {}
    for pid,row in zip(ids, rows):
        shas[f'SYNTHETIC-{pid}.xlsx'] = digest([no,pid])
        pos, blanks, hashes = {}, [], {}
        for q,x in zip(questions,row):
            k = q['id']
            if x is None:
                blanks.append(k)
                v = None
            elif q['type']=='text':
                v = x
            elif q['type']=='multi':
                pos[k] = x
                v = [q['options'][j-1] for j in x]
            else:
                pos[k] = [x]
                v = q['options'][x-1]
            hashes[k] = digest([pid,k,v])
        idx[pid] = dict(positions=pos,blankItems=blanks,answerSHA256=hashes)
    calls = [dict(id=pid,model='test',provider='local',returnedModels=['test']) for pid in ids]
    audit = dict(synthetic=True,incompleteIDs=[],sampling=dict(ids=ids),promptSHA256=digest('prompt'),
                 formAndSampleSHA256=digest('signature'),profileRevision='v3',context=8192,
                 formDirections='',initialBlocks=1,optionLeftShifts={},calls=calls,runId=str(no))
    return dict(synthetic=True,format='xlsx',n=len(rows),questions=questions,sha256=shas,
                answerIndex=idx,audit=audit)


class RepeatTests(unittest.TestCase):
    def test_cross_profile_intersection(self):
        a = export(1,[[1,1],[1,None],[2,1],[None,2]])
        b = export(2,[[1,1],[2,1],[1,None],[2,None]])
        result = compare(dict(runs=[a,b]))
        c = result['comparisons'][0]
        self.assertEqual((c['same'],c['shared'],c['contrastN']),(2,4,3))
        self.assertAlmostEqual(c['contrastAgreement'],1/3)
        self.assertAlmostEqual(c['otherRoleAgreement'],2/3)
        self.assertAlmostEqual(c['excessPP'],-100/3)

    def test_rotation_multiset_and_exclusions(self):
        kinds = ['multi','single','single','single','text']
        a = export(1,[[[1,2],1,3,None,'private']],kinds)
        b = export(2,[[[2,1],4,2,1,'private']],kinds)
        for d in (a,b):
            d['questions'][0]['rotate'] = True
            d['audit']['optionLeftShifts'] = dict(Q1=dict(P001=1))
        result = compare(dict(runs=[a,b]),True)
        c = result['comparisons'][0]
        self.assertEqual((c['shared'], c['same']),(1,1))
        self.assertIsNone(c['otherRoleAgreement'])
        self.assertIn('合成',result['notes'][0])
        self.assertNotIn('private',json.dumps(result,allow_nan=False).lower())

    def test_pair_recurrence_and_concentration(self):
        runs = [export(i,[[1]*5]*4+[[1]*4+[2]]) for i in range(3)]
        result = compare(dict(runs=runs))
        self.assertEqual(len(result['comparisons']),3)
        self.assertEqual(result['recurrentCount'],10)
        self.assertEqual(result['rounds'][0]['ge80'],10)
        self.assertEqual(len(result['rounds'][1]['concentrated']),5)
        self.assertEqual(result['sections'][-1]['rows'][-1][-2],'15 / 15')
        self.assertEqual(compare(dict(runs=runs,prefix=4))['recurrentCount'],0)
        for tab in result['sections']:
            self.assertTrue(all(len(r)==len(tab['columns']) for r in tab['rows']))

    def test_no_comparison(self):
        docs = [export(k,[['private',4]],['text','single']) for k in range(2)]
        for prefix in (1,2,3,True,-1):
            with self.assertRaises(ValueError):
                compare(dict(runs=docs,prefix=prefix))

    def test_reject_duplicates_and_bad_input(self):
        a = export(1,[[1,1]])
        for field in ('sha256','id','profile','signature','rotation','model','synthetic','mix','bool','tamper','missing'):
            b = export(2,[[1,1]])
            au, record = b['audit'],b['answerIndex']['P001']
            if field=='sha256':
                b['sha256']=a['sha256']
            elif field=='id':
                au['runId']='1'
            elif field=='profile':
                au['profileRevision']='v2'
            elif field=='signature':
                au['formAndSampleSHA256']=digest('different')
            elif field=='rotation':
                au['optionLeftShifts']={'Q2':{'P001':0}}
            elif field=='model':
                au['calls'][0]['returnedModels']=['different']
            elif field=='synthetic':
                b['synthetic']=False
            elif field=='mix':
                b['questions'][1]['text']='other'
            elif field=='bool':
                record['positions']['Q2']=[True]
            elif field=='tamper':
                record['positions']['Q2']=[2]
            elif field=='missing':
                del record['answerSHA256']['Q2']
            with self.subTest(field=field),self.assertRaises(ValueError):
                compare(dict(runs=[a,b],prefix=1))

    def test_run_count(self):
        for n in (0,1,6):
            with self.assertRaises(ValueError):
                compare(dict(runs=[export(i,[[1]]) for i in range(n)]))
