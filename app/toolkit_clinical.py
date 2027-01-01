"""Clinical research estimands for aggregate and de-identified inputs.

Every entry is a distinct analysis. Input examples are synthetic. All time
origins are zero. Survival inputs are independent and right-censored.
"""
from fractions import Fraction
from math import ceil, comb, exp, log, sqrt

import numpy as np
from scipy import optimize, special, stats

from methods import fmt
from toolkit_common import registry

TOOLS = {}
register = registry(TOOLS)
_CL = ('confidence', 'Confidence level (%)', '置信水平（%）', 95, (80, 99.9))
_POWER = ('power', 'Power (%)', '把握度（%）', 80, (51, 99.9))
_ALPHA = ('alpha', 'Two-sided α', '双侧 α', .05, (.001, .2))
_LOSS = ('loss', 'Loss fraction', '预期脱落比例', .1, (0, .8))
_DIR = ('direction', 'Positive score direction', '阳性评分方向', 'high',
        [('high', 'Higher', '较高'), ('low', 'Lower', '较低')])


def _z(opts):
    return float(stats.norm.isf((1-opts['confidence']/100)/2))


def _ci(labels, opts):
    return tuple(x.replace('95%', f"{opts['confidence']:g}%") for x in labels)


def _pick(zh):
    return lambda en, cn: cn if zh else en


def _check(ok, zh, en, cn):
    if not ok:
        raise ValueError(cn if zh else en)


def _shape(x, cols, zh, minimum=1, maximum=50000):
    span = str(minimum) if minimum == maximum else f'{minimum}–{maximum}'
    _check(x.ndim == 2 and x.shape[1] == cols and minimum <= len(x) <= maximum,
           zh, f'Use {cols} columns and {span} rows without headers.',
           f'请输入 {cols} 列、{span} 行数据，不含表头。')


def _single(x, cols, zh):
    _shape(x, cols, zh, maximum=1)
    return tuple(map(float, x[0]))


def _counts(values, zh):
    a = np.asarray(values)
    _check(((a >= 0) & (a <= 1e9) & (a == np.floor(a))).all(), zh,
           'Enter whole counts from 0 to 1 billion.', '计数须为 0 至 10 亿之间的整数。')
    return tuple(map(int, a))


def _binary(y, zh, both=False):
    _check(((y == 0) | (y == 1)).all() and (not both or y.min() < y.max()), zh,
           'Use 0 and 1. Include both levels for comparisons.',
           '请用 0 和 1 编码，比较时两类均须有观测。')


def _prob(a, zh, lower=0., upper=1.):
    _check(all(lower < v < upper for v in a), zh,
           f'Use probabilities strictly between {lower:g} and {upper:g}.',
           f'概率须严格介于 {lower:g} 和 {upper:g} 之间。')


def _show(v):
    if isinstance(v, str):
        return v
    if isinstance(v, (int, np.integer)):
        return str(v)
    return fmt(v)


def _p(v):
    return '<1e-300' if v < 1e-300 else fmt(v)


def _out(zh, method, labels, rows, note):
    cols = labels[zh].split('|')
    return method[zh], cols, [[_show(v) for v in r] for r in rows], note[zh]


def _wilson(k, n, z):
    p = k/n
    z2 = z**2
    centre = k + z2/2
    delta = z*sqrt(k*(1-p) + z2/4)
    return p, (centre-delta)/(n+z2) if k else 0., (centre+delta)/(n+z2) if k < n else 1.


# Ties are aggregated before building risk sets, including competing events.
def _history(x, zh, competing=False):
    _check((x[:, 0] >= 0).all(), zh, 'Times must be nonnegative.', '时间须为非负数。')
    t, idx, freq = np.unique(x[:, 0], return_inverse=True, return_counts=True)
    risk = freq[::-1].cumsum()[::-1]
    y = x[:, 1]
    if competing:
        _check(np.isin(y, [0, 1, 2]).all(), zh, 'Use status 0, 1 or 2.', '状态须为 0、1 或 2。')
    else:
        _binary(y, zh)
    d = np.bincount(idx[y == 1], minlength=len(t))
    return t, risk, d, freq-d


def _event_rows(d, zh):
    k = np.flatnonzero(d)
    _check(0 < len(k) <= 200, zh, 'Use 1–200 distinct event times for this table.',
           '此表要求 1 至 200 个不同的事件时间。')
    return k


_SURV = '2,1\n3,0\n4,1\n4,0\n5,0\n7,1\n8,1\n9,0'
_GROUPS = '1,1,0\n2,1,0\n3,0,0\n4,1,0\n5,0,0\n1,1,1\n2,0,1\n3,1,1\n4,0,1\n6,1,1'
_GROUP_EN = 'Time ≥ 0, event (1) or censoring (0), group (0 or 1). At least two independent records per group.'
_GROUP_ZH = '时间（非负）、结局（1 事件，0 删失）、组别（0 或 1）。每组至少两条独立记录。'


@register('clin_km', 2, 'Kaplan–Meier survival', 'Kaplan–Meier 生存估计',
          'Trace event-free survival and pointwise uncertainty.', '估计各事件时间的无事件生存率及区间。',
          'Time ≥ 0, status (1 event, 0 censored). One row per person. Use 1–200 distinct event times.',
          '时间（非负）、状态（1 事件，0 删失）。每人一行，事件时间最多 200 种。', _SURV, 'KM Greenwood 生存曲线', options=[_CL,
          ('transform','Greenwood interval','Greenwood 区间','loglog',
           [('loglog','Log–log','双对数变换'),('plain','Clipped normal','正态近似并截断')])])
def km(x, zh, opts):
    _shape(x, 2, zh)
    t, risk, d, _ = _history(x, zh)
    rows = []
    s, green = 1., 0.
    z = _z(opts)
    ll = opts['transform']=='loglog'
    for i in _event_rows(d, zh):
        n, e = int(risk[i]), int(d[i])
        s *= (n-e)/n
        if n == e:
            lo = hi = '—'
        else:
            green += e/(n*(n-e))
            if ll:
                h = z*sqrt(green)/abs(log(s))
                lo, hi = exp(log(s)*exp(h)), exp(log(s)*exp(-h))
            else:
                half = z*sqrt(green)*s
                lo, hi = max(0.,s-half), min(1.,s+half)
        rows.append([t[i], n, e, s, lo, hi])
    how = ('log–log','双对数变换') if ll else ('clipped normal','正态近似并截断')
    return _out(zh,
        (f'Product limit with Greenwood {how[0]} intervals. Events precede tied censorings.',
         f'乘积极限法，使用 Greenwood 方差和{how[1]}计算逐点区间。同一时间先计事件再计删失。'),
        _ci(('Time|At risk|Events|Survival|95% low|95% high', '时间|风险集人数|事件数|生存率|95% 下限|95% 上限'), opts),
        rows, ('Assumes independent censoring. Intervals are undefined at zero survival.',
               '假定独立删失。生存率降至零时不报告区间。'))


@register('clin_followup', 2, 'Reverse Kaplan–Meier follow-up', '反向 Kaplan–Meier 随访时间',
          'Estimate the distribution of potential follow-up.', '估计潜在随访时间的分布及分位数。',
          'Time ≥ 0, original status (1 endpoint, 0 censored). One row per person, at least two rows.',
          '时间（非负）、原始状态（1 事件，0 删失）。每人一行，至少两行。', _SURV, 'reverse KM median follow-up 中位随访',
          options=[('quantile', 'Additional quantile', '额外分位数', .9, (.01,.99))])
def followup(x, zh, opts):
    _shape(x, 2, zh, 2)
    t, risk, d, c = _history(x, zh)
    # Reverse the status, as in a standard KM fit to (time, 1 - status).
    s = np.cumprod((risk-c)/risk)
    rows = []
    for p in sorted({.25, .5, .75, opts['quantile']}):
        k = np.flatnonzero(s <= 1-p+1e-14)
        if len(k):
            i = k[0]
            rows.append([p, t[i], risk[i], c[i]])
        else:
            rows.append([p, _pick(zh)('Not reached', '未达到'), '—', '—'])
    return _out(zh,
        ('Reverse status. Original censorings count as events before tied endpoints.',
         '将原始删失视为事件，同一时点先计原始删失再计原始终点。'),
        ('Quantile|Follow-up|At risk|Original censorings', '分位数|随访时间|风险集人数|原始删失数'),
        rows, ('First crossing of each quantile. Interpret under independent censoring.',
               '报告首次达到相应分位数的时间，假定独立删失。'))


def _by_group(x, zh):
    _shape(x, 3, zh, 4)
    _binary(x[:, 2], zh, both=True)
    a, b = x[x[:, 2] == 0], x[x[:, 2] == 1]
    _check(min(len(a), len(b)) >= 2, zh, 'Supply at least two records per group.', '每组至少需要两条记录。')
    return a, b


def _risk_sets(x, zh):
    a, b = _by_group(x, zh)
    t, _, d, _ = _history(x, zh)
    t, d = t[d > 0], d[d > 0]
    n0, n1 = (len(g)-np.searchsorted(np.sort(g[:, 0]), t) for g in (a, b))
    d1 = np.bincount(np.searchsorted(t, b[b[:, 1] == 1, 0]), minlength=len(t))
    return n0, n1, d, d1


@register('clin_logrank', 2, 'Log-rank test', '对数秩检验',
          'Compare two survival distributions with tied times.', '比较两组生存曲线，处理并列事件时间。',
          _GROUP_EN, _GROUP_ZH, _GROUPS, 'Mantel Cox survival logrank 生存分析',
          options=[('weights', 'Test weights', '检验权重', 'equal', [('equal','Log-rank', '对数秩'),
                    ('early','Gehan–Breslow', 'Gehan–Breslow 早期加权'), ('tarone','Tarone–Ware','Tarone–Ware 加权')])])
def logrank(x, zh, opts):
    n0, n1, d, d1 = _risk_sets(x, zh)
    n = n0+n1
    p = n1/n
    w = {'equal':np.ones_like(n), 'early':n, 'tarone':np.sqrt(n)}[opts['weights']]
    obs = np.dot(d1, w)
    e = np.dot(d*p, w)
    v = np.sum(w*w*d*p*(1-p)*(n-d)/np.maximum(n-1, 1))
    _check(v > 0, zh, 'No informative difference in the risk sets.', '风险集中没有可用于比较的变异。')
    chi = (obs-e)**2/v
    mode = {'early':'Gehan–Breslow','tarone':'Tarone–Ware','equal':'Log-rank'}[opts['weights']]
    return _out(zh,
        (f'{mode} two-sided test with hypergeometric tie variance and 1 degree of freedom.',
         f'{mode} 双侧检验，并列时间使用超几何方差，自由度为 1。'),
        ('Weighted O (1)|Weighted E (1)|Variance|χ²|p', '组 1 加权实际值|组 1 加权期望值|方差|χ²|p'),
        [[obs, e, v, chi, _p(stats.chi2.sf(chi, 1))]],
        ('Assumes independent censoring within groups. Crossing curves can mask differences.',
         '假定组内独立删失，生存曲线交叉时可能掩盖差异。'))


def _restricted(group, tau, zh):
    t, risk, d, _ = _history(group, zh)
    _check(tau <= t[-1], zh, 'The horizon exceeds the observed follow-up in a group.',
           '截断时间不能超过任一组的最长随访时间。')
    k = (t < tau) & (d > 0)
    t, n, d = t[k], risk[k], d[k]
    s = np.r_[1., np.cumprod((n-d)/n)]
    area = s*np.diff(np.r_[0., t, tau])
    tail = np.cumsum(area[:0:-1])[::-1]
    # A jump to zero makes the remaining area exactly zero.
    v = np.sum(tail**2*d/(n*np.maximum(n-d, 1)))
    return area.sum(), v


@register('clin_rmst', 3, 'Restricted mean survival', '限制平均生存时间差',
          'Contrast average event-free time up to a shared horizon.', '比较统一截断时间内的平均无事件时间。',
          _GROUP_EN+' Set a horizon covered in both groups.',
          _GROUP_ZH+'在参数区设定两组均有随访覆盖的截断时间。',
          _GROUPS, 'RMST area 曲线下面积',
          options=[('tau', 'Horizon τ', '截断时间 τ', 5, (1e-9,1e12)), _CL])
def rmst(x, zh, opts):
    tau = opts['tau']
    (a, va), (b, vb) = [_restricted(g, tau, zh) for g in _by_group(x, zh)]
    se = sqrt(va+vb)
    lo, hi = (b-a-_z(opts)*se, b-a+_z(opts)*se) if se else ('—', '—')
    return _out(zh,
        ('Area under each Kaplan–Meier curve from zero to τ. Independent Greenwood variances and normal limits.',
         '积分计算从零到 τ 的生存曲线下面积。合并两组独立的 Greenwood 方差，使用正态近似。'),
        _ci(('τ|Group 0|Group 1|1 − 0|SE|95% low|95% high', 'τ|组 0|组 1|差值 1 − 0|标准误|95% 下限|95% 上限'), opts),
        [[tau, a, b, b-a, se, lo, hi]],
        ('Prespecify τ. Censoring must be independent. Zero estimated variance gives no interval.',
         '预先指定 τ 并满足独立删失假定。估计方差为零时不报告区间。'))


@register('clin_competing', 3, 'Competing risks', '竞争风险累积发生率',
          'Partition cumulative incidence between two competing endpoints.', '分解两种互斥首发事件的累积发生概率。',
          'Time ≥ 0, status (0 censoring, 1 or 2 first event type). One row per person. Up to 200 event times.',
          '时间（非负）、状态（0 删失，1 或 2 表示首发事件类型）。每人一行，事件时间最多 200 种。',
          '1,2\n2,1\n2,0\n3,1\n3,2\n4,0', 'Aalen Johansen CIF 累积发生函数',
          options=[('scale','Report probabilities as','概率显示方式','prob',[('prob','Proportions','比例'),('pct','Percentages','百分比')]),
                   ('focus','Cause-specific cumulative hazard','同时计算原因别累积风险','1',
                    [('1','Endpoint 1','事件 1'),('2','Endpoint 2','事件 2')])])
def competing(x, zh, opts):
    _shape(x, 2, zh)
    t, risk, d1, _ = _history(x, zh, competing=True)
    d2 = np.bincount(np.searchsorted(t, x[x[:, 1] == 2, 0]), minlength=len(t))
    rows = []
    factor = 100 if opts['scale']=='pct' else 1
    s, a, b = float(factor), 0., 0.
    focus = opts['focus']
    hazard = 0.
    for i in _event_rows(d1+d2, zh):
        a += s*d1[i]/risk[i]
        b += s*d2[i]/risk[i]
        s *= (risk[i]-d1[i]-d2[i])/risk[i]
        hazard += (d1[i] if focus=='1' else d2[i])/risk[i]
        rows.append([t[i], risk[i], d1[i], d2[i], a, b, s, hazard])
    suffix = ' (%)' if factor==100 else ''
    return _out(zh,
        ('Aalen–Johansen cumulative incidence from a common initial state.'+suffix+' H is the unscaled Nelson–Aalen cause-specific cumulative hazard.',
         '使用 Aalen–Johansen 法估计从同一起点出发的竞争事件累积发生概率。'+suffix+' H 为 Nelson–Aalen 原因别累积风险，不作百分比换算。'),
        ('Time|At risk|Events 1|Events 2|CIF 1|CIF 2|Event-free|H '+focus, '时间|风险集人数|事件 1|事件 2|累积概率 1|累积概率 2|无事件概率|H '+focus),
        rows, ('Independent censoring. Tied events share the risk set just before the event time.',
               '假定独立删失，并列事件共享该时点之前的风险集。'))


@register('clin_cox', 3, 'Cox proportional hazards', 'Cox 比例风险回归',
          'Estimate an unadjusted hazard ratio for two groups.', '估计两组间未经调整的风险比及区间。',
          _GROUP_EN, _GROUP_ZH, _GROUPS, 'Breslow HR Cox PH 生存回归',
          options=[_CL, ('reference', 'Reference group', '参照组', '0', [('0','Group 0','组 0'), ('1','Group 1','组 1')])])
def cox(x, zh, opts):
    n0, n1, d, d1 = _risk_sets(x, zh)
    k = (n0 > 0) & (n1 > 0)
    # If all participants in every mixed risk set fail together, there
    # is no event ordering. A Breslow fit could still give a spurious SE.
    _check((k & (d < n0+n1)).any(), zh,
           'At least one shared risk set must include a person without an event at that time.',
           '至少有一个共同风险集须包含在该时点未发生事件的人。')
    y, total = int(d1[k].sum()), int(d[k].sum())
    _check(0 < y < total, zh, 'Each group needs events while both are at risk.',
           '两组同时处于风险集时，各组均须有事件。')
    offset = np.log(n1[k]/n0[k])
    def score(beta):
        return y-np.dot(d[k], special.expit(offset+beta))
    beta = optimize.brentq(score, -40, 40)
    p = special.expit(offset+beta)
    se = 1/sqrt(np.dot(d[k], p*(1-p)))
    ref = int(opts['reference'])
    beta *= 1-2*ref
    return _out(zh,
        (f'Binary predictor, group {ref} reference. Breslow partial likelihood for tied events. Wald inference.',
         f'二分类自变量，以组 {ref} 为参照。并列事件采用 Breslow 部分似然法，使用 Wald 推断。'),
        _ci(('Events|log HR|SE|HR|95% low|95% high|p',
         '事件总数|对数风险比|标准误|风险比|95% 下限|95% 上限|p'), opts),
        [[d.sum(), beta, se, exp(beta), exp(beta-_z(opts)*se), exp(beta+_z(opts)*se), _p(2*stats.norm.sf(abs(beta/se)))]],
        ('Assess proportional hazards and independent censoring. Sparse events can make Wald limits unreliable.',
         '请核对比例风险与独立删失假定。事件稀少时，Wald 区间可能不稳定。'))



@register('clin_accuracy', 1, 'Diagnostic accuracy', '诊断准确性',
          'Estimate sensitivity, specificity and predictive values.', '计算灵敏度、特异度和预测值。',
          'One row of four whole counts. True positives, false positives, false negatives, true negatives.',
          '按顺序输入一行整数计数。真阳性、假阳性、假阴性、真阴性。',
          '82,12,18,88', 'PPV NPV confusion matrix 混淆矩阵',
          options=[_CL, ('interval', 'Interval method', '区间方法', 'wilson',
                         [('wilson','Wilson','Wilson 得分法'), ('exact','Clopper–Pearson','二项精确法')])])
def accuracy(x, zh, opts):
    a, b, c, d = _counts(_single(x, 4, zh), zh)
    _check(a+c and b+d, zh, 'Both reference classes are required.', '参考标准的阳性与阴性两类均不可缺少。')
    t = _pick(zh)
    rows = []
    alpha = 1-opts['confidence']/100
    for lab, k, n in [(t('Sensitivity','灵敏度'), a, a+c), (t('Specificity','特异度'), d, b+d),
                      (t('PPV','阳性预测值'), a, a+b), (t('NPV','阴性预测值'), d, c+d),
                      (t('Accuracy','准确率'), a+d, a+b+c+d)]:
        if not n:
            rows.append([lab,k,n,'—','—','—'])
        elif opts['interval']=='wilson':
            rows.append([lab,k,n,*_wilson(k,n,_z(opts))])
        else:
            lo = stats.beta.ppf(alpha/2,k,n-k+1) if k else 0.
            hi = stats.beta.isf(alpha/2,k+1,n-k) if k<n else 1.
            rows.append([lab,k,n,k/n,lo,hi])
    method = 'Wilson' if opts['interval']=='wilson' else 'Clopper–Pearson'
    return _out(zh, (f'Binary index test against a reference standard. {method} intervals.',
                     f'用参考标准评估二分类检测结果，采用 {method} 区间。'),
        _ci(('Measure|Count|Base|Estimate|95% low|95% high','指标|计数|分母|估计值|95% 下限|95% 上限'), opts),
        rows, ('Predictive values require representative prevalence. Dashes indicate an empty denominator.',
               '预测值依赖样本的患病率代表性。横线表示分母为零。'))


@register('clin_transport', 2, 'Predictive values across settings', '不同患病率下的预测值',
          'Project expected test yields over a range of prevalences.', '比较不同患病率下的预计检测结果。',
          'One target prevalence per row, strictly between 0 and 1. Up to 100 settings.',
          '每行输入一个目标患病率，严格介于 0 和 1 之间，最多 100 行。',
          '0.01\n0.05\n0.10\n0.25', 'Bayes PPV NPV prior odds 贝叶斯 预测值',
          options=[('sensitivity','Sensitivity','灵敏度',.9,(0,1)),('specificity','Specificity','特异度',.95,(0,1)),
                   ('population','Target population size','目标人群规模',1000,(1,1000000000))])
def transport(x, zh, opts):
    _shape(x, 1, zh, maximum=100)
    _prob(x[:, 0], zh)
    se, sp = opts['sensitivity'], opts['specificity']
    n, = _counts([opts['population']], zh)
    rows = []
    for p in x[:,0]:
        a, b, c, d = p*se, (1-p)*(1-sp), p*(1-se), (1-p)*sp
        rows.append([p,a/(a+b) if a+b else '—',d/(c+d) if c+d else '—',n*a,n*b,n*c,n*d])
    method = f'{fmt(se)} / {fmt(sp)}'
    return _out(zh,
        (f'Bayes projections for {n} people at sensitivity / specificity {method}.',
         f'以 {n} 人为基数，灵敏度与特异度为 {method}，采用贝叶斯公式推算。'),
        ('Prevalence|PPV|NPV|True +|False +|False −|True −','患病率|阳性预测值|阴性预测值|真阳性|假阳性|假阴性|真阴性'),
        rows, ('Assumes stable sensitivity and specificity. Counts are expectations. An absent test category has no predictive value.',
               '假定灵敏度与特异度不随场景变化，计数为期望值。某类检测结果缺失时不计算相应预测值。'))


def _size(n, zh):
    _check(0<n<=1e10, zh, 'Design size is outside the supported range (1–10¹⁰).',
           '预计样本量超出可计算范围（1 至 100 亿）。')
    return ceil(n)


@register('clin_diag_size', 2, 'Diagnostic study size', '诊断研究样本量',
          'Plan precision for sensitivity and specificity jointly.', '按灵敏度和特异度的精度要求规划入组数。',
          'One row of expected sensitivity, specificity and prevalence. Each must be strictly between 0 and 1.',

          '一行输入预期灵敏度、特异度和患病率，均须严格介于 0 和 1 之间。',
          '0.90,0.85,0.15', 'precision confidence half-width Buderer 诊断试验',
          options=[_CL, ('halfwidth','Absolute half-width','绝对半宽',.05,(.0001,.49)),_LOSS])
def diag_size(x, zh, opts):
    se, sp, p = _single(x, 3, zh)
    _prob([se,sp,p], zh)
    z2 = (_z(opts)/opts['halfwidth'])**2
    pos, neg = _size(z2*se*(1-se), zh), _size(z2*sp*(1-sp), zh)
    prev = Fraction(str(p))
    needed = _size(max(pos/prev, neg/(1-prev)), zh)
    return _out(zh,
        (f"Normal planning approximation for separate {opts['confidence']:g}% intervals. Round each stratum up first.",
         f"分别按 {opts['confidence']:g}% 区间正态近似规划，各层需求先向上取整。"),
        ('Reference +|Reference −|Evaluable total|Recruit','参考阳性人数|参考阴性人数|可评价总数|拟招募人数'),
        [[pos,neg,needed,_size(needed/(1-Fraction(str(opts['loss']))), zh)]],
        ('Check the expected counts and recruitment mix. Very few errors favour exact planning.',
         '请复核预期计数和入组构成。预期错误数极少时宜采用精确规划。'))


def _placement(scores, y):
    cases = scores[y==1]
    controls = scores[y==0]
    def wins(a, b):
        ordered = np.sort(b)
        return (np.searchsorted(ordered,a,'left') + np.searchsorted(ordered,a,'right'))/(2*len(b))
    return wins(cases,controls), 1-wins(controls,cases)


@register('clin_delong', 3, 'Paired ROC comparison', '配对 ROC 曲线比较',
          'Compare two AUCs measured in the same individuals.', '比较同一批参与者两种评分的曲线下面积。',
          'Outcome (0 or 1), score A, score B. One row per person. At least two people per outcome.',
          '结局（0 或 1）、评分 A、评分 B。每人一行，每种结局至少两人。',
          '1,.9,.8\n1,.5,.6\n1,.7,.3\n1,.65,.55\n0,.1,.2\n0,.5,.7\n0,.3,.4\n0,.6,.3',
          'DeLong correlated AUC 判别力 配对', options=[_DIR,_CL])
def delong(x, zh, opts):
    _shape(x, 3, zh, 4)
    y = x[:,0]
    _binary(y, zh, True)
    _check(min(y.sum(), len(y)-y.sum()) >= 2, zh, 'At least two cases and two controls are required.',
           '阳性和阴性至少各需两人。')
    sign = 1 if opts['direction']=='high' else -1
    (a,b), (c,d) = [_placement(sign*s,y) for s in x[:,1:].T]
    diff = (a-c).mean()
    se = sqrt(np.var(a-c,ddof=1)/len(a)+np.var(b-d,ddof=1)/len(b))
    if se > 1e-14:
        lo,hi,p = diff-_z(opts)*se, diff+_z(opts)*se, _p(2*stats.norm.sf(abs(diff/se)))
    else:
        lo=hi=p='—'
    return _out(zh,
        ('Paired DeLong covariance from within-class placement differences. Ties receive half credit.',
         '以类别内排序位置差计算配对 DeLong 方差，并列各计一半。'),
        _ci(('AUC A|AUC B|A − B|SE|95% low|95% high|p','AUC A|AUC B|差值 A − B|标准误|95% 下限|95% 上限|p'),opts),
        [[a.mean(),c.mean(),diff,se,lo,hi,p]],
        ('Use independent validation observations. Zero placement variance precludes normal inference.',
         '使用独立验证记录。排序位置差无变异时不报告正态推断。'))


_PREDICT = '0,.08\n0,.14\n1,.2\n0,.25\n0,.4\n1,.47\n0,.51\n1,.58\n1,.69\n0,.78\n1,.85\n1,.9'
_PEN = 'Outcome (0 or 1), predicted probability (0–1). One independent row per person, both outcomes present.'
_PZH = '结局（0 或 1）、预测概率（0 至 1）。每人一行独立记录，两类结局均须出现。'


def _pred(x, zh):
    _shape(x, 2, zh, 2)
    _binary(x[:,0], zh, True)
    _check(((x[:,1]>=0)&(x[:,1]<=1)).all(), zh, 'Predicted probabilities must lie in [0, 1].',
           '预测概率须在 0 和 1 之间。')
    return x.T


@register('clin_calibration', 3, 'Logistic recalibration', '逻辑回归再校准',
          'Estimate calibration intercept and slope on the logit scale.', '估计对数优势尺度上的校准截距与斜率。',
          'Outcome (0 or 1), probability strictly between 0 and 1. Use at least two per outcome.',
          '结局（0 或 1）、预测概率（严格介于 0 和 1 之间）。每种结局至少两人。',
          _PREDICT, 'validation prediction model 校准度 calibration in the large',
          options=[_CL, ('slope', 'Slope', '斜率', 'fit', [('fit','Estimate','自由估计'),('fixed','Fixed at 1','固定为 1')])])
def calibration(x, zh, opts):
    y,p = _pred(x,zh)
    _prob(p,zh)
    _check(min(y.sum(), len(y)-y.sum())>=2, zh, 'Each class needs at least two records.', '每类至少两条记录。')
    t = _pick(zh)
    z = special.logit(p)
    mean, sd = z.mean(), z.std()
    free = opts['slope']=='fit'
    if free:
        a,b = z[y==0],z[y==1]
        _check(sd>1e-10 and a.max()>b.min() and b.max()>a.min(), zh,
               'Constant scores or separation prevent a finite slope.', '评分无变异或发生分离，无法估计有限斜率。')
        design = np.column_stack([np.ones(len(z)), (z-mean)/sd])
        transform = np.array([[1., -mean/sd],[0.,1/sd]])
        offset = 0.
    else:
        design, transform, offset = np.ones((len(z),1)), np.eye(1), z
    beta = (np.zeros(2) if free else np.array([optimize.brentq(
        lambda b: special.expit(z+b).mean()-y.mean(), -1024., 1024.)]))
    msg = t('Recalibration did not reach a stable solution.', '再校准模型未得到稳定解。')
    for _ in range(80):
        pred = special.expit(design @ beta + offset)
        hess = (design.T * (pred*(1-pred))) @ design
        if np.linalg.eigvalsh(hess)[0] < 1e-10:
            raise ValueError(msg)
        delta = np.linalg.solve(hess, design.T @ (y-pred))
        if np.max(np.abs(delta)) < 1e-10:
            break
        beta += delta
    else:
        raise ValueError(msg)
    coef = transform @ beta
    se = np.sqrt(np.diag(transform @ np.linalg.inv(hess) @ transform.T))
    labels = (t('Intercept','截距'), t('Slope','斜率'))
    rows = [[lab, v, err, v-_z(opts)*err, v+_z(opts)*err] for lab,v,err in zip(labels,coef,se)]
    mode = ('Logistic fit on predicted log odds with a free slope.', '以预测对数优势为自变量，联合拟合截距和斜率。') if free else (
        'Calibration in the large. Predicted log odds enter as an offset.', '整体校准。将预测对数优势作为偏移量，斜率固定为 1。')
    return _out(zh, mode, _ci(('Term|Estimate|SE|95% low|95% high','参数|估计值|标准误|95% 下限|95% 上限'),opts),
        rows, ('Use out-of-sample predictions. Ideal intercept 0 and slope 1. Wald limits require adequate information.',
               '使用样本外预测值，理想截距为 0、斜率为 1。Wald 区间需要足够信息量。'))


@register('clin_reliability', 2, 'Calibration by risk band', '分段校准分析',
          'Compare observed and mean predicted risk by band.', '比较各风险段的观察概率与平均预测概率。',
          _PEN, _PZH, _PREDICT, 'bins reliability diagram 校准曲线',
          options=[('bands','Equal-width bands','等宽分段数','5',[(str(n),str(n),str(n)) for n in (3,5,10,20)]),_CL])
def reliability(x, zh, opts):
    y,p = _pred(x, zh)
    bands = int(opts['bands'])
    idx = np.searchsorted(np.arange(1,bands)/bands,p,side='right')
    rows = []
    for i in np.unique(idx):
        k = idx==i
        events,n = int(y[k].sum()), int(k.sum())
        rows.append([i/bands, (i+1)/bands, n, events, p[k].mean(), *_wilson(events,n,_z(opts))])
    return _out(zh,
        ('Equal-width bands. Wilson limits for observed event fractions.',
         '按预测概率等宽分段，用 Wilson 法估计观察比例区间。'),
        _ci(('From|To|n|Events|Predicted|Observed|95% low|95% high','下界|上界|人数|事件数|平均预测概率|观察比例|95% 下限|95% 上限'),opts),
        rows, ('Left endpoint included. Last band includes 1. Empty bands omitted. Small bands can be unstable.',
               '左闭右开，末段包含 1，省略空段。小样本分段的估计可能不稳定。'))


@register('clin_scores', 1, 'Probability scoring', '概率预测评分',
          'Benchmark the Brier score and log loss against a constant prediction.', '与恒定概率基准比较布里尔评分和对数损失。',
          _PEN, _PZH, _PREDICT, 'Brier skill proper scoring rule 预测误差',
          options=[('benchmark','Benchmark probability','基准概率',.5,(.000001,.999999))])
def scores(x, zh, opts):
    y,p = _pred(x, zh)
    q = opts['benchmark']
    base = np.mean((y-q)**2)
    t = _pick(zh)
    rows = []
    for lab,u in [(t('Model','预测模型'),p),(t('Benchmark','基准'), np.full(len(y),q))]:
        b = np.mean((y-u)**2)
        ll = -np.mean(special.xlogy(y,u) + special.xlog1py(1-y,-u))
        rows.append([lab,b,1-b/base,ll if np.isfinite(ll) else t('Unbounded','无穷大')])
    return _out(zh,
        (f'Mean squared probability error and negative natural log score. Benchmark {fmt(q)}.',
         f'计算概率均方误差与负自然对数评分，基准概率 {fmt(q)}。'),
        ('Prediction|Brier|Brier skill|Log loss','预测|布里尔评分|技能评分|对数损失'),
        rows, ('Lower Brier and log loss are better. A wrong prediction with certainty gives infinite loss.',
               '布里尔评分和对数损失越低越好。确定性预测发生错误时，对数损失为无穷大。'))


@register('clin_netbenefit', 3, 'Decision curve analysis', '决策曲线分析',
          'Evaluate net benefit across threshold probabilities.', '比较模型在各概率阈值下的净获益。',
          _PEN, _PZH, _PREDICT, 'DCA clinical utility 净获益',
          options=[('lower','First threshold','起始阈值',.05,(.0001,.9999)), ('upper','Last threshold','末个阈值',.5,(.0001,.9999)),
                   ('steps','Number of thresholds','阈值数量','10',[(str(n),str(n),str(n)) for n in (2,5,10,20,50)])])
def netbenefit(x, zh, opts):
    y,p = _pred(x, zh)
    _check(opts['lower']<opts['upper'], zh, 'Thresholds must increase.', '起始阈值须小于末个阈值。')
    rows = []
    lower,upper = Fraction(str(opts['lower'])),Fraction(str(opts['upper']))
    count = int(opts['steps'])
    events = int(y.sum())
    for j in range(count):
        threshold = lower+(upper-lower)*j/(count-1)
        above = p>=float(threshold)
        tp = int(y[above].sum())
        fp = int(above.sum())-tp
        # Keep exact grid odds through subtraction so equivalent policies
        # yield the same benefit even at a zero crossing.
        w = threshold/(1-threshold)
        model = (tp-fp*w)/len(y)
        all_positive = (events-(len(y)-events)*w)/len(y)
        gain = model-max(0,all_positive)
        rows.append([float(threshold),tp,fp,float(model),float(all_positive),0,float(gain)])
    return _out(zh,
        ('Positive at or above threshold t. Net benefit = (TP − FP × t/(1−t)) / n.',
         '预测概率达到阈值 t 即判为阳性。净获益 =（真阳性数 − 假阳性数 × t/(1−t)）/ 总人数。'),
        ('Threshold|TP|FP|Model|All|None|Gain vs best default','阈值|真阳性|假阳性|模型|全部阳性|全部阴性|相对较优基准的增益'),
        rows, ('For research comparisons, use prespecified thresholds and validation data with representative event rates.',
               '用于研究比较。预先指定阈值，验证数据需具有代表性的事件率。'))


@register('clin_pr', 2, 'Precision–recall analysis', '精确率与召回率',
          'Estimate average precision while preserving tied scores.', '保留同分组，计算平均精确率。',
          'Binary outcome (0 or 1), score. Include both classes, with at most 199 distinct scores.',
          '二分类结局（0 或 1）、评分。两类结局均须出现，评分最多 199 种。',
          _PREDICT, 'PR curve AP precision recall F1 查准率 查全率', options=[_DIR])
def pr(x, zh, opts):
    _shape(x, 2, zh, 2)
    y,s = x.T
    _binary(y, zh, True)
    sign = -1 if opts['direction']=='high' else 1
    score,idx,count = np.unique(sign*s, return_inverse=True, return_counts=True)
    _check(len(score)<=199, zh, 'Use at most 199 distinct scores.', '评分最多 199 种。')
    tp = np.cumsum(np.bincount(idx,weights=y))
    precision = tp/np.cumsum(count)
    recall = tp/y.sum()
    ap = np.dot(np.diff(np.r_[0,recall]),precision)
    rows = [[v,int(n),a,b,2*a*b/(a+b) if a+b else 0.] for v,n,a,b in zip(sign*score,np.cumsum(count),precision,recall)]
    op = '≥' if sign<0 else '≤'
    return _out(zh,
        (f'Average precision {fmt(ap)}. Positive when score {op} threshold. Event fraction {fmt(y.mean())}.',
         f'平均精确率 {fmt(ap)}。评分 {op} 阈值视为阳性。实际事件比例 {fmt(y.mean())}。'),
        ('Threshold|Predicted positives|Precision|Recall|F1','阈值|预测阳性数|精确率|召回率|F1'),
        rows, ('Average precision weights precision by increases in recall. It is sensitive to event frequency.',
               '用召回率增量对精确率加权。平均精确率受事件发生频率影响。'))



@register('clin_schoenfeld', 2, 'Survival trial event target', '生存试验目标事件数',
          'Plan events and recruitment for a log-rank comparison.', '为对数秩检验估算事件数和招募人数。',
          'One row. Target hazard ratio (> 0 and ≠ 1), expected fraction with an observed event (0 to 1, excluding 0).',
          '一行输入预期风险比（大于 0 且不为 1）和预计可观察到事件的比例（大于 0 且不超过 1）。',
          '0.75,0.60', 'Schoenfeld sample size 生存样本量',
          options=[_POWER,_ALPHA,('allocation','Group 1 fraction','组 1 分配比例',.5,(.01,.99))])
def schoenfeld(x, zh, opts):
    hr, p = _single(x,2,zh)
    _check(hr>0 and hr!=1 and 0<p<=1, zh,
           'Use HR > 0 different from 1 and an observed event fraction in (0, 1].',
           '风险比须大于 0 且不为 1，预计事件比例须大于 0 且不超过 1。')
    q = opts['allocation']
    z = stats.norm.isf(opts['alpha']/2)+stats.norm.ppf(opts['power']/100)
    d = _size(z**2/(q*(1-q)*log(hr)**2), zh)
    n = _size(d/Fraction(str(p)), zh)
    allocation = Fraction(str(q))
    _check(n*min(allocation,1-allocation) >= 1, zh,
           'The approximation assigns fewer than one expected person to an arm. Reassess the effect and allocation.',
           '近似计算所得某组预期人数不足一人。请复核目标效应与分配比例。')
    return _out(zh,
        (f"Schoenfeld approximation, two-sided α = {opts['alpha']:g}, power {opts['power']:g}%.",
         f"Schoenfeld 近似，双侧 α = {opts['alpha']:g}，把握度 {opts['power']:g}%。"),
        ('Target HR|Group 1 fraction|Events|Observed event fraction|Recruit',
         '目标风险比|组 1 比例|事件数|可观察事件比例|总招募人数'), [[hr,q,d,p,n]],
        ('Assumes proportional hazards. Include accrual, censoring and loss in the event fraction. Check small designs by simulation.',
         '假定风险比恒定。估计事件比例时需考虑入组进度、删失与脱落，小样本设计宜再经模拟核查。'))


@register('clin_binary_size', 2, 'Binary superiority trial size', '二分类结局优效试验样本量',
          'Plan equal independent arms for a difference in event risk.', '按两组事件概率差规划等比例入组人数。',
          'One row of two distinct anticipated event probabilities, each between 0 and 1, excluding endpoints.',
          '一行输入两组不同的预期事件概率，均须严格介于 0 和 1 之间。',
          '0.35,0.25', 'binary proportions recruitment 样本量 率差', options=[_POWER,_ALPHA,_LOSS])
def binary_size(x, zh, opts):
    a,b = _single(x,2,zh)
    _prob([a,b],zh)
    _check(a!=b, zh, 'Specify a nonzero target difference.', '目标概率差不能为零。')
    mu = (a+b)/2
    z = stats.norm.isf(opts['alpha']/2)*sqrt(2*mu*(1-mu))
    z += stats.norm.ppf(opts['power']/100)*sqrt(a*(1-a)+b*(1-b))
    _check(abs(a-b)>0 and abs(a-b)>=z/1e5, zh, 'Planning estimate exceeds 10¹⁰.', '规划样本量超过 100 亿。')
    n = max(2, _size((z/(a-b))**2,zh))
    recruit = _size(n/(1-Fraction(str(opts['loss']))),zh)
    return _out(zh,
        (f"Equal allocation, two-sided α = {opts['alpha']:g}, power {opts['power']:g}%. Normal approximation.",
         f"等比例分组，双侧 α = {opts['alpha']:g}，把握度 {opts['power']:g}%。采用正态近似。"),
        ('Risk difference A − B|Evaluable per arm|Recruit per arm|Total recruitment',
         '概率差 A − B|每组可评价人数|每组招募人数|招募总人数'),
        [[a-b,n,recruit,2*recruit]],
        ('Pooled null and unpooled alternative variances. Check rare events and small samples with an exact design.',
         '原假设下采用合并方差，备择假设下采用各组方差。稀有事件和小样本设计需再用精确方法复核。'))


_ARMS = 'One row. Events A, total A, events B, total B. Use whole counts and independent groups.'
_ARMS_CN = '按顺序输入一行整数计数。A 组事件数、A 组总人数、B 组事件数、B 组总人数。两组独立。'


def _arms(x, zh):
    a,n,b,m = _counts(_single(x,4,zh),zh)
    _check(n>=2 and m>=2 and a<=n and b<=m, zh,
           'Each arm needs at least two participants and events cannot exceed its total.',
           '每组至少两人，事件数不得超过组内总人数。')
    return a,n,b,m


@register('clin_noninferiority', 3, 'Noninferiority by risk difference', '率差非劣效检验',
          'Compare a one-sided score bound with a prespecified absolute margin.', '将单侧得分区间界限与预设的绝对非劣效界值比较。',
          _ARMS+' A is the study arm and B the comparator.',_ARMS_CN+'A 为试验组，B 为对照组。',
          '87,100,85,100', 'Newcombe Wilson margin 非劣性',
          options=[('margin','Absolute margin','绝对界值',.10,(.000001,.999999)),
                   ('alpha','One-sided α','单侧 α',.025,(.001,.2)),
                   ('better','Favourable event direction','有利的事件方向','higher',
                    [('higher','More events','事件率较高'),('lower','Fewer events','事件率较低')])])
def noninferiority(x, zh, opts):
    a,n,b,m = _arms(x,zh)
    if opts['better']=='lower':
        a,b = n-a,m-b
    z = stats.norm.isf(opts['alpha'])
    p,lo,_ = _wilson(a,n,z)
    q,_,hi = _wilson(b,m,z)
    lower = p-q-np.hypot(p-lo,hi-q)
    bound = -opts['margin']
    t = _pick(zh)
    verdict = t('Above margin','高于界值') if lower > bound else t('Not above margin','未高于界值')
    return _out(zh,
        (f"One-sided Newcombe lower bound at α = {opts['alpha']:g}. Positive differences favour A.",
         f"单侧 Newcombe 下限，α = {opts['alpha']:g}。正差值有利于 A 组。"),
        ('Favourable A|Favourable B|A − B|Lower bound|−Margin|Comparison',
         'A 组有利比例|B 组有利比例|差值 A − B|单侧下限|负界值|下限比较'),
        [[p,q,p-q,lower,bound,verdict]],
        ('Noninferiority requires a justified margin, appropriate comparator and sensitivity analyses by analysis set.',
         '非劣效推断还需论证界值，选择适当对照，并按不同分析集开展敏感性分析。'))


@register('clin_tipping', 2, 'Missing outcome tipping point', '缺失结局临界点',
          'Find how many additional events change a risk-difference comparison.', '计算缺失者中需发生多少事件才达到给定率差。',
          'One row. Observed events, observed total, randomized total for A, then the same three for B.',
          '一行输入 A 组已观察事件数、已观察结局人数、随机分组人数，再依次输入 B 组的三项计数。',
          '70,90,100,64,80,100', 'missing data attrition sensitivity trial 失访 缺失值',
          options=[('target','Risk difference target A − B','目标率差 A − B',0,(-1,1)),
                   ('grid','Maximum scenarios','最多情境数','11',[(str(k),str(k),str(k)) for k in (5,11,21,51)])])
def tipping(x, zh, opts):
    a,n,r,b,m,s = _counts(_single(x,6,zh),zh)
    _check(0<n<=r and 0<m<=s and a<=n and b<=m and (r>n or s>m), zh,
           'Check arm totals, events and missing outcomes. At least one outcome must be missing.',
           '请核对各组的总人数、事件数和缺失人数。至少须有一个缺失结局。')
    target = Fraction(str(opts['target']))
    rows = []
    for j in np.unique(np.rint(np.linspace(0,s-m,int(opts['grid'])))):
        j = int(j)
        req = max(0,ceil((Fraction(b+j,s)+target)*r-a))
        rows.append([j,r-n,req if req<=r-n else _pick(zh)('Unattainable','无法达到'),
                     a/r-(b+j)/s,(a+r-n)/r-(b+j)/s])
    return _out(zh,
        (f"Minimum additional A events for A − B ≥ {opts['target']:g} at each assumed missing-event count in B.",
         f"按 B 组缺失者中的事件数，求使 A − B ≥ {opts['target']:g} 所需的 A 组最少新增事件数。"),
        ('B added events|A missing|A events needed|Min difference|Max difference',
         'B 组补入事件数|A 组缺失人数|A 组需补入事件数|最小率差|最大率差'),rows,
        ('Scenario grid for the point difference using randomized denominators. It does not test significance.',
         '使用随机分组人数作分母，考察率差点估计的不同情境，不检验显著性。'))


@register('clin_fragility', 3, 'Fragility index', '脆弱性指数',
          'Measure how many event switches remove Fisher significance.', '计算需转换多少个结局才使 Fisher 检验失去显著性。',
          _ARMS+' Equal arm sizes up to 500 each.',_ARMS_CN+'两组人数相同，每组最多 500 人。',
          '7,80,22,80','Walsh Fisher fragility quotient 脆弱性商',options=[_ALPHA])
def fragility(x, zh, opts):
    a,n,b,m = _arms(x, zh)
    _check(n==m and n<=500, zh, 'Use equal arms of up to 500 people each.', '两组人数需相同，每组最多 500 人。')
    low,high = sorted([a,b])
    # For equal arms the conditional table probabilities are symmetric.
    # Double the smaller tail and compare exact fractions at the α boundary.
    choose = [comb(n,i) for i in range(n+1)]
    def pvalue(u):
        if u == high:
            return Fraction(1)
        total = u+high
        tail = sum(choose[i]*choose[total-i] for i in range(max(0,total-n),u+1))
        return Fraction(2*tail,comb(2*n,total))
    alpha = Fraction(str(opts['alpha']))
    original = pvalue(low)
    _check(original<alpha, zh,
           'The initial two-sided Fisher test must have p below the selected α.',
           '初始双侧 Fisher 检验的 p 值须小于所选 α。')
    for change in range(1,high-low+1):
        p = pvalue(low+change)
        if p>=alpha:
            break
    return _out(zh,
        (f"Switch non-events to events in the arm with fewer events until two-sided Fisher p ≥ {opts['alpha']:g}.",
         f"在事件较少的一组依次把非事件改为事件，直到双侧 Fisher 检验 p ≥ {opts['alpha']:g}。"),
        ('Arm|Original p|Index|Index / total n|New p','转换组|原 p 值|脆弱性指数|指数占总人数比例|转换后 p 值'),
        [['A' if a<b else 'B',_p(float(original)),change,change/(n+m),_p(float(p))]],
        ('For parallel, equally randomized groups with a binary outcome. Retain the original effects and intervals.',
         '适用于等比例随机分组的平行二分类试验。请同时保留原效应估计与区间。'))
