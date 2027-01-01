"""Offline, descriptive comparisons of independent synthetic survey exports."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
import re

import numpy as np

from pilot_metrics import _agreement_matrices, _excluded, _fraction, _pct


def _require(ok):
    if not ok:
        raise ValueError()


def _bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      allow_nan=False, separators=(',', ':')).encode('utf8')


def _digest(value):
    return sha256(_bytes(value)).hexdigest()


def _hash(v):
    return isinstance(v, str) and re.fullmatch('[a-f0-9]{64}', v)


def _read(run, prefix):
    """Trust neither the supplied item statistics nor the within-run pair lists."""
    _require(run['synthetic'] is True and run['format'] in ('xlsx', 'docx'))
    audit, questions, idx = run['audit'], run['questions'], run['answerIndex']
    _require(audit['synthetic'] is True and audit['incompleteIDs'] == [])
    _require(isinstance(questions, list) and 1 <= len(questions) <= 200 and prefix <= len(questions))
    _require(isinstance(idx, dict) and type(run['n']) is int and 1 <= run['n'] == len(idx) <= 200)
    ids = sorted(idx)
    _require(all(re.fullmatch(r'P\d{3}', pid, re.ASCII) and 1 <= int(pid[1:]) <= 200 for pid in ids))
    _require(isinstance(audit['sampling']['ids'], list) and sorted(audit['sampling']['ids']) == ids)
    _require(type(audit['initialBlocks']) is int and 1 <= audit['initialBlocks'] <= len(questions))
    _require(_hash(audit['promptSHA256']) and _hash(audit['formAndSampleSHA256']))
    _require(isinstance(audit['profileRevision'], str) and 0 < len(audit['profileRevision']) <= 128)
    _require(type(audit['context']) is int and audit['context'] in (4096,8192,16384,32768))
    _require(isinstance(audit['formDirections'],str) and len(audit['formDirections']) <= 1000)
    shas = run['sha256']
    _require(isinstance(shas, dict) and set(shas) == {'SYNTHETIC-summary.xlsx'} |
             {'SYNTHETIC-' + pid + '.' + run['format'] for pid in ids})
    _require(all(_hash(x) for x in shas.values()))
    calls = audit['calls']
    _require(isinstance(calls, list) and len(calls) == len(ids) and sorted(x['id'] for x in calls) == ids)
    models = set()
    for c in calls:
        reported = c['returnedModels']
        _require(isinstance(reported, list) and len(reported) <= 1)
        _require(all(isinstance(s,str) and 0 < len(s) <= 120 for s in [c['model'],c['provider'],*reported]))
        models.add((c['provider'],c['model'],tuple(reported)))
    _require(len(models)==1)
    shifts, rotated = audit['optionLeftShifts'], set()
    _require(isinstance(shifts,dict))
    keys, closed, excluded, total = set(), [], {}, 0
    for i,q in enumerate(questions,1):
        k, kind, opts = q['id'],q['type'],q['options']
        _require(k=='Q'+str(i) and kind in ('single','scale','multi','text'))
        _require(isinstance(q['text'], str) and q['text'].strip() and len(q['text']) <= 1200)
        _require(isinstance(q.get('construct', ''), str) and len(q.get('construct', '')) <= 128)
        _require(isinstance(opts,list) and (not opts if kind=='text' else 2 <= len(opts) <= 50))
        _require(all(isinstance(label,str) and 0<len(label)<=240 and label==label.strip() for label in opts))
        _require(len(set(opts))==len(opts) and type(q['rotate']) is bool and type(q['reverse']) is bool)
        total += len(q['text']) + sum(map(len,opts))
        keys.add(k)
        if q['rotate']:
            rotated.add(k)
            _require(kind in ('single','multi') and sorted(shifts[k])==ids)
            _require(all(type(j) is int and 0<=j<len(opts) for j in shifts[k].values()))
        if kind!='text':
            excluded[k] = {j for j,v in enumerate(opts,1) if _excluded(v)}
            if not prefix or i<=prefix:
                closed.append(k)
    _require(set(shifts)==rotated and total<=65000)
    signature = _digest([run['format'], questions, sorted(models), audit['sampling'], shifts,
                         audit['formAndSampleSHA256'],audit['profileRevision'],audit['promptSHA256'],
                         audit['context'],audit['formDirections'],audit['initialBlocks']])
    # Use an integer bit mask for an unordered choice set. Hashes, in contrast,
    # cover the exact returned order, including rotated multi-select responses.
    values = np.zeros((len(ids),len(closed)),dtype=np.int64)
    columns = {key:j for j,key in enumerate(closed)}
    for i,pid in enumerate(ids):
        record = idx[pid]
        pos, blanks, hashes = record['positions'], record['blankItems'], record['answerSHA256']
        _require(isinstance(blanks,list) and len(blanks)<=len(keys))
        empty = set(blanks)
        _require(len(empty)==len(blanks) and empty<=keys and isinstance(pos,dict))
        _require(set(pos)==set(excluded)-empty and isinstance(hashes,dict) and set(hashes)==keys)
        for q in questions:
            k = q['id']
            _require(_hash(hashes[k]))
            if k in empty:
                v = None
            elif q['type']=='text':
                continue
            else:
                xs = pos[k]
                opts = q['options']
                _require(isinstance(xs,list) and 1<=len(xs)<=len(opts))
                _require(all(type(x) is int and 1<=x<=len(opts) for x in xs) and len(set(xs))==len(xs))
                _require(q['type']=='multi' or len(xs)==1)
                v = [opts[x-1] for x in xs] if q['type']=='multi' else opts[xs[0]-1]
                if k in columns and not excluded[k].intersection(xs):
                    values[i,columns[k]] = sum(1 << (x-1) for x in xs)
            _require(_digest([pid,k,v])==hashes[k])
    batches = audit.get('batches', [])
    _require(isinstance(batches, list) and len(batches) <= 200 and all(isinstance(r, dict) for r in batches))
    run_ids = [r['runId'] for r in [run, audit, *batches] if 'runId' in r]
    _require(all(isinstance(k,str) and 0<len(k)<=256 for k in run_ids))
    return signature, _digest(shas), set(run_ids), ids, closed, values


def _run_stats(matrix):
    k, compared, same = _agreement_matrices(matrix)
    minimum=max(5,(3*k+4)//5)
    enough=np.triu(compared>=minimum,1)
    high=np.argwhere(enough & (5*same>=4*compared)).tolist()
    frac=same[enough]/compared[enough]
    return (dict(minimum=minimum,eligible=int(frac.size),ge80=len(high),
                 median=float(np.median(frac)) if frac.size else None,
                 maximum=float(frac.max()) if frac.size else None),high)


def _contrast(x,y,counts):
    valid=(x!=0)&(y!=0)
    matched=(x==y)&valid
    n=s=0
    other=0.
    for k in range(x.shape[1]):
        both=valid[:,k]
        total=int(both.sum())
        same=int(matched[:,k].sum())
        counts[k][0]+=same
        counts[k][1]+=total
        if total<2:
            continue
        a,b=Counter(x[both,k]),Counter(y[both,k])
        s+=same
        n+=total
        # Sum over all ordered pairs in the intersection, minus the diagonal.
        # Weight each item's cross-role rate by its paired-profile denominator.
        other+=(sum(v*b[label] for label,v in a.items())-same)/(total-1)
    all_same, shared=int(matched.sum()),int(valid.sum())
    return dict(same=all_same,shared=shared,agreement=_fraction(all_same,shared),
                contrastN=n,contrastAgreement=_fraction(s,n),otherRoleAgreement=_fraction(other,n),
                excessPP=100*(s-other)/n if n else None)


def compare(data, zh=False):
    """The prefix counts questionnaire positions including text, before exclusions."""
    def t(en,cn):
        return cn if zh else en
    try:
        runs=data['runs']
        prefix=data.get('prefix',0)
        _require(type(prefix) is int and prefix>=0 and isinstance(runs,list) and 2<=len(runs)<=5)
        docs=[]
        size=0
        for run in runs:
            size+=len(_bytes(run))
            _require(size<=48*1024*1024)
            docs.append(_read(run,prefix))
    except (ValueError, KeyError, AttributeError, TypeError, IndexError, RecursionError, OverflowError):
        raise ValueError(t('Check 2–5 complete synthetic summaries, prefix, limits, option positions and hashes.',
                           '请核对 2–5 份完整合成问卷清单、题号范围、容量、选项位置和校验值。')) from None
    ids,closed=docs[0][3:5]
    if len({doc[0] for doc in docs})!=1:
        raise ValueError(t('Use the same full form, sample, rotation, context, panel, prompt and model.',
                           '请使用问卷全文、抽样、轮换、上下文、角色库、提示词和模型一致的结果。'))
    if len({doc[1] for doc in docs})<len(docs) or any(a[2]&b[2] for a,b in combinations(docs,2)):
        raise ValueError(t('Duplicate export or run identifier. Use separate runs.',
                           '发现重复导出或相同运行编号，请使用不同轮次。'))
    if not closed:
        raise ValueError(t('Include closed questions in the selected range.', '所选范围内须有封闭题。'))
    rounds, comparisons, sections, peaks, concentration = [], [], [], [], []
    flagged=defaultdict(list)
    def table(title,note,cols,rows):
        if rows:
            sections.append(dict(title=title,note=note,columns=cols,rows=rows))
    counts=[[0,0] for _ in closed]
    for i,j in combinations(range(len(docs)),2):
        rec=_contrast(docs[i][-1],docs[j][-1],counts)
        if not rec['shared']:
            raise ValueError(t('A run pair has no jointly answered closed items.',
                               '有两轮在所选范围内没有同一角色共同有效作答的封闭题。'))
        comparisons.append(dict(a=i+1,b=j+1,**rec))
    table(t('Repeat agreement','跨轮一致率'),
          t('Pool matches over comparable profile–item cells. The contrast uses items with at least two profiles valid in both runs. Compare all ordered pairs of different profiles in that same intersection, weighting each item by its number of matched profiles.',
            '总一致率按共同有效的角色与题目组合合并。对照限两轮均有效的角色至少两位的题。异角色基准在同一交集内比较不同角色的全部有序配对，按各题共同有效的角色数加权。'),
          t(['Runs','Same / shared','Agreement','Contrast n','Matched','Different profiles','Gap (pp)'],
            ['轮次','一致 / 共同有效','总一致率','对照题位数','同角色','异角色','差值（百分点）']),
          [[f"{r['a']} × {r['b']}",f"{r['same']} / {r['shared']}",_pct(r['agreement']),r['contrastN'],
            _pct(r['contrastAgreement']),_pct(r['otherRoleAgreement']),
            '—' if r['excessPP'] is None else f"{r['excessPP']:.2f}"] for r in comparisons])
    for run_no,doc in enumerate(docs,1):
        matrix=doc[-1]
        stats,pairs=_run_stats(matrix)
        for i,j in pairs:
            flagged[ids[i],ids[j]].append(run_no)
        row={}
        for k,q in enumerate(closed):
            freq=Counter(int(v) for v in matrix[:,k] if v)
            n=sum(freq.values())
            mode=max(freq.values(),default=0)
            high=n>=5 and 5*mode>=4*n
            row[q]=(mode,n,high)
            if high:
                concentration.append([run_no,q,mode,n,_pct(mode/n)])
        peaks.append(row)
        rounds.append(dict(run=run_no,**stats,concentrated=[q for q,x in row.items() if x[2]]))
    table(t('Within-run comparisons','逐轮相似度与集中度'),
          t('Pairs need at least five shared valid closed items and 60% coverage. A flag means at least 80% agreement on those items. An item needs five valid answers and at least 80% in the same category or complete choice set.',
            '角色对至少共同有效回答五道封闭题且覆盖 60%，其共同题一致率达到 80% 时标记。集中题须至少五份有效回答，其中至少 80% 选择同一选项或完全相同的多选集合。'),
          t(['Run','Shared minimum','Eligible pairs','Median','Maximum','Pairs ≥80%','Concentrated'],
            ['轮次','共同题下限','可比对数','中位数','最大值','≥80% 对数','集中题数']),
          [[r['run'],r['minimum'],r['eligible'],_pct(r['median']),_pct(r['maximum']),r['ge80'],
            len(r['concentrated'])] for r in rounds])
    recurrent=sorted([(p,waves) for p,waves in flagged.items() if len(waves)>1],
                     key=lambda x:(-len(x[1]),x[0]))
    table(t('Recurring high agreement','重复出现的高相似组合'),
          t(f'{len(recurrent)} pairs met the threshold in at least two runs. Up to 200 are listed.',
            f'共有 {len(recurrent)} 对在至少两轮达到门槛，最多列出 200 对。'),
          t(['Profile A','Profile B','Times','Runs'],['角色 A','角色 B','次数','轮次']),
          [[x,y,len(r),', '.join(map(str,r))] for (x,y),r in recurrent[:200]])
    table(t('Concentrated items','各轮集中题'),
          t('Substantive responses only. A full set counts as one response.',
            '只使用实质性作答，多选的整套选择算作一个回答。'),
          t(['Run','Item','Modal count','Valid','Share'],['轮次','题号','众数频数','有效数','占比']),
          concentration)
    table(t('Item stability','逐题跨轮稳定性'),
          t('Each run shows modal share and valid n. Modes may change. Matched counts pool the same profiles over every pair of runs.',
            '各轮显示最常见回答占比及有效数。不同轮次的最常见回答可能不同。同角色的计数合并所有轮次对。'),
          [t('Item','题号')]+[t(f'Run {i+1} (n)',f'第 {i+1} 轮（有效数）') for i in range(len(docs))]+
          t(['Same / shared','Agreement'],['一致 / 共同有效','一致率']),
          [[q]+[f"{_pct(_fraction(p[q][0],p[q][1]))} ({p[q][1]})" for p in peaks]+
           [f'{s} / {n}',_pct(_fraction(s,n))] for q,(s,n) in zip(closed,counts)])
    end=prefix or len(runs[0]['questions'])
    notes=[t(f'Synthetic pretest. {len(ids)} profiles, {len(docs)} runs, {len(closed)} closed items in Q1–Q{end}. '
             'Skips, opt-outs and inapplicable items are excluded. Multi-selects must match as sets. '
             'These descriptive comparisons do not estimate reliability in people.',
             f'合成预试，共 {len(ids)} 位角色、{len(docs)} 轮，Q1–Q{end} 范围内 {len(closed)} 道封闭题。'
             '排除跳题、拒答和不适用，多选按完整集合比较。结果用于描述模拟作答，不能推断真人信度。'),
           t('Checked option positions against the supplied answer hashes. The comparison cannot verify the source of a file or independent execution.',
             '已按清单中的作答校验值核对选项位置。清单本身不能证明文件来源或各轮独立执行。')]
    if not recurrent and any(r['eligible'] for r in rounds):
        notes.append(t('No pair reached 80% agreement in two or more runs.',
                       '没有同一对角色在两轮或更多轮次达到 80% 一致率。'))
    return dict(synthetic=True,notes=notes,sections=sections,runs=len(docs),profiles=len(ids),
                prefix=end,closedItems=len(closed),rounds=rounds,comparisons=comparisons,
                recurrentCount=len(recurrent))
