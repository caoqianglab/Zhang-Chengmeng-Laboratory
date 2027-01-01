"""Local, bilingual epidemiologic estimators. One synthetic example per estimator."""
import math
from fractions import Fraction
import numpy as np
from scipy import stats

from methods import fmt
from toolkit_common import registry


TOOLS = {}
register = registry(TOOLS)


_CI = ('confidence', 'Confidence level (%)', '置信水平（%）', 95., (80, 99.9))
_UNIT = ('unit', 'Person-years per rate', '每单位率的人年数', '1000',
         [(n, n, n) for n in ['1','100','1000','10000','100000']])
_DIRECTION = ('direction', 'Comparison', '比较方向', 'ab',
              [('ab','A relative to B','甲相对乙'), ('ba','B relative to A','乙相对甲')])
_COUNT_CI = ('interval', 'Interval method', '区间方法', 'exact',
             [('exact','Exact Poisson','精确泊松'), ('log','Log-normal approximation','对数正态近似')])
_REF = ('reference', 'Reference risk ratio', '参照风险比', 1, (1e-6, 1e6))


def _tail(opts):
    return (100-opts['confidence'])/200


def _z(opts):
    return float(stats.norm.isf(_tail(opts)))


def _check(ok, zh, en, cn):
    if not ok:
        raise ValueError(cn if zh else en)


def _shape(x, zh, columns, minimum=1, maximum=1):
    n, p = x.shape
    count = str(minimum) if minimum == maximum else f"{minimum}–{maximum}"
    _check(p == columns and minimum <= n <= maximum, zh,
           f"Enter {count} row(s) and {columns} columns.", f"请输入 {count} 行、{columns} 列。")
    _check(np.isfinite(x).all() and (np.abs(x) <= 1e12).all(), zh,
           "Enter finite numbers up to 10¹² in magnitude.", "请输入绝对值不超过 10¹² 的有限数值。")


def _counts(a, zh, minimum=0):
    _check((a >= minimum).all() and (a <= 1e9).all() and (a == np.floor(a)).all(), zh,
           f"Counts must be whole numbers from {minimum} to 10⁹.", f"计数须为 {minimum} 至 10⁹ 的整数。")


def _positive(a, zh):
    _check((a >= 1e-9).all(), zh, "Enter positive denominators, weights and ratios of at least 10⁻⁹.",
           "分母、权重与比值须为正数，且不小于 10⁻⁹。")


def _prob(a, zh):
    _check(((a >= 0) & (a <= 1)).all(), zh,
           "Enter probabilities from 0 to 1.", "概率须在 0 至 1 之间。")


def _row(zh, method, columns, values, note, opts=None):
    j = int(zh)
    if opts:
        columns = tuple(c.replace("95%", fmt(opts["confidence"])+"%") for c in columns)
    return (method[j], columns[j].split("|"),
            [[v if isinstance(v, str) else fmt(v) for v in values]], note[j])


def _count_interval(y, time, opts, zh):
    if opts['interval'] == 'log':
        _check(y > 0, zh, "Choose the exact interval when the count is zero.", "零事件请选精确区间。")
        half = _z(opts)/math.sqrt(y)
        return y/time*math.exp(-half), y/time*math.exp(half)
    a = _tail(opts)
    return (0. if y == 0 else stats.gamma.ppf(a, y)/time, stats.gamma.isf(a, y+1)/time)


def _exact(n):
    return str(int(n))


@register("epi_rate", 1, "Person-time incidence", "人时发生率",
          "Estimate a rate by pooling person-time, including zero counts.",
          "合并风险人时估算发生率，允许零事件。",
          "One row per period. Events, person-years at risk. Use disjoint periods.",
          "每个不重叠的时段一行。依次输入事件数、风险人年。",
          "4,620\n9,815\n6,700", "incidence density Poisson Garwood 人年 发生密度",
          options=[_UNIT, _CI, _COUNT_CI])
def incidence(x, zh, opts):
    _shape(x, zh, 2, 1, 50000)
    _counts(x[:, 0], zh)
    _positive(x[:, 1], zh)
    y, t = x.sum(axis=0)
    unit = int(opts["unit"])
    lo, hi = _count_interval(y, t/unit, opts, zh)
    exact = opts["interval"]=="exact"
    return _row(zh, ("Pooled rate. Exact Poisson interval." if exact else "Pooled rate. Approximate log interval.",
                     "合并发生率及泊松精确区间。" if exact else "合并发生率及对数近似区间。"),
                (f"Events|Person-years|Per {unit:,}|95% low|95% high", f"事件数|人年|每 {unit:,} 人年|95% 下限|95% 上限"),
                [_exact(y), t, y/t*unit, lo, hi],
                ("Independent increments and a common rate are assumed. Count time at risk only.",
                 "假设各时段增量独立且发生率相同。只计入处于风险中的时间。"), opts)


@register("epi_irr", 2, "Exact incidence rate ratio", "发生率比精确推断",
          "Compare two independent counts with unequal time at risk.",
          "比较风险人时不同的两组独立事件计数。",
          "One row. Events A, person-years A, events B, person-years B. At least one event overall.",
          "一行。依次输入甲组事件数、甲组人年、乙组事件数、乙组人年。合计至少一次事件。",
          "8,540,14,710", "IRR exact Poisson binomial 条件泊松检验",
          options=[_UNIT, _CI, _DIRECTION])
def rate_ratio(x, zh, opts):
    _shape(x, zh, 4)
    _counts(x[:, ::2], zh)
    _positive(x[:, 1::2], zh)
    a, t, b, u = x[0]
    _check(a+b > 0, zh, "At least one event is needed.", "两组合计至少需要一次事件。")
    unit = int(opts["unit"])
    reverse = opts["direction"]=="ba"
    if reverse:
        a,t,b,u = b,u,a,t
    tail = _tail(opts)
    ratio = u/t
    no_upper = "无上界" if zh else "Unbounded"

    def transform(p):
        return ratio*p/(1-p) if p < 1 else no_upper

    lower = transform(stats.beta.ppf(tail, a, b+1)) if a else 0.
    # Invert the complementary tail directly to avoid cancelling a small probability.
    upper = (1/stats.beta.ppf(tail, b, a+1)-1)*ratio if b else no_upper
    pa, pb = t/(t+u), u/(t+u)
    k, p0 = (a, pa) if t <= u else (b, pb)
    p = stats.binomtest(int(k), int(a+b), p=p0).pvalue
    return _row(zh, (f"Poisson rates per {unit:,} person-years. Conditional binomial test.",
                     f"每 {unit:,} 人年的泊松发生率。给定总事件数，采用条件二项检验。"),
                (("Rate B|Rate A|Ratio B/A|" if reverse else "Rate A|Rate B|Ratio A/B|")+"95% low|95% high|Two-sided p",
                 ("乙组发生率|甲组发生率|乙/甲率比|" if reverse else "甲组发生率|乙组发生率|甲/乙率比|")+"95% 下限|95% 上限|双侧 p"),
                [unit*a/t, unit*b/u, a*ratio/b if b else no_upper, lower, upper, p if p else "<1e-300"],
                ("The interval uses equal tails. The exact test uses probability ordering. Compare independent groups.",
                 "区间采用等尾法，精确检验按概率排序。两组须相互独立。"), opts)


@register("epi_dsr", 3, "Age-standardized incidence", "年龄标化发生率",
          "Weight stratum rates by a standard population with a gamma interval.",
          "按标准人口加权各层发生率并计算伽马区间。",
          "At least two age bands. Events, person-years, standard population weight. All weights positive.",
          "至少两个年龄层。每行依次输入事件数、人年、标准人口权重。权重均须为正。",
          "3,500,20\n14,650,50\n16,210,30", "Fay Feuer DSR direct standardisation 人时 直接标化",
          options=[_UNIT, _CI])
def dsr(x, zh, opts):
    _shape(x, zh, 3, 2, 50000)
    _counts(x[:, 0], zh)
    _positive(x[:, 1:], zh)
    y, t, w = x.T
    unit = int(opts["unit"])
    a = unit*(w/w.sum())/t
    rate = np.sum(a*y)
    var = np.sum(a*a*y)
    high_rate = rate+a.max()
    high_var = var+a.max()**2
    lo = stats.gamma.ppf(_tail(opts), rate**2/var, scale=var/rate) if rate else 0.
    hi = stats.gamma.isf(_tail(opts), high_rate**2/high_var, scale=high_var/high_rate)
    return _row(zh, (f"Direct standardization per {unit:,} person-years with the Fay–Feuer gamma interval.",
                     f"直接标化的每 {unit:,} 人年发生率，采用 Fay–Feuer 伽马区间。"),
                ("Crude|Standardized|SE|95% low|95% high", "粗率|标化率|标准误|95% 下限|95% 上限"),
                [unit*y.sum()/t.sum(), rate, math.sqrt(var), lo, hi],
                ("Weights are normalized. Use independent Poisson counts and identical age bands across populations.",
                 "权重自动归一化。各层计数须为独立泊松变量，各人群年龄分组应一致。"), opts)


@register("epi_smr", 2, "Indirect standardization", "间接标化比",
          "Contrast observed events with expected events under reference rates.",
          "比较实际事件数与根据参照人群发生率计算的期望事件数。",
          "One row per stratum. Observed events, person-years, reference rate per 1,000 person-years.",
          "每层一行。依次输入观察事件数、人年、参照人群每千人年发生率。",
          "9,300,20\n13,500,24", "SMR SIR mortality standardized incidence ratio 标准化死亡比 标准化发病比",
          options=[_CI, _COUNT_CI])
def smr(x, zh, opts):
    _shape(x, zh, 3, 1, 50000)
    _counts(x[:, 0], zh)
    _positive(x[:, 1], zh)
    _check((x[:, 2] >= 0).all(), zh, "Reference rates cannot be negative.", "参照率不能为负。")
    expected = np.sum(x[:, 1]*x[:, 2])/1000
    _check(expected >= 1e-12, zh, "Expected events must reach 10⁻¹².", "期望事件数不得小于 10⁻¹²。")
    y = x[:, 0].sum()
    return _row(zh, ("Observed over expected. " + ("Exact Poisson interval." if opts["interval"]=="exact" else "Log approximation."),
                     "观察数除以期望数。" + ("泊松精确区间。" if opts["interval"]=="exact" else "对数近似区间。")),
                ("Observed|Expected|Ratio|95% low|95% high|Excess events",
                 "观察数|期望数|标化比|95% 下限|95% 上限|超额事件数"),
                [_exact(y), expected, y/expected, *_count_interval(y, expected, opts, zh), y-expected],
                ("A ratio of one denotes the reference level. Reference rates are treated as fixed.",
                 "比值为 1 表示与参照水平一致。参照率视为固定值。"), opts)


@register("epi_mh_rate", 3, "Stratified incidence ratio", "分层发生率比",
          "Pool incidence rate ratios across comparable strata with person-time denominators.",
          "通过各层的人时分母合并发生率比。",
          "At least two strata. Events A, person-years A, events B, person-years B. Both groups need events overall.",
          "至少两层。每行输入甲组事件数、甲组人年、乙组事件数、乙组人年。两组各自合计均须有事件。",
          "11,600,8,820\n25,800,18,900\n12,200,19,550", "Mantel Haenszel IRR incidence density 人时 曼特尔",
          options=[_CI, _DIRECTION])
def stratified_rate(x, zh, opts):
    _shape(x, zh, 4, 2, 50000)
    _counts(x[:, ::2], zh)
    _positive(x[:, 1::2], zh)
    a, t, b, u = x.T
    reverse = opts['direction']=='ba'
    if reverse:
        a, t, b, u = b, u, a, t
    z = _z(opts)
    f, g = t/(t+u), u/(t+u)
    top, bottom = np.sum(a*g), np.sum(b*f)
    _check(min(top, bottom)>0, zh, "Both groups must have events overall.", "两组分别至少需要一次事件。")
    rr = top/bottom
    se = math.sqrt(np.sum((a+b)*f*g)/(top*bottom))
    centre, width = math.log(rr), z*se
    _check(abs(centre)+width < 700, zh,
           "The interval exceeds the ratio scale. Check person-time overlap and units.",
           "区间超出比值尺度可表示的范围，请核对各层人时重叠情况和单位。")
    return _row(zh, ("Mantel–Haenszel rate ratio with a log-scale interval, " + ("B/A." if reverse else "A/B."),
                     "Mantel–Haenszel 发生率比及对数尺度大样本区间，" + ("乙/甲。" if reverse else "甲/乙。")),
                ("Strata|Crude ratio|Adjusted ratio|Log SE|95% low|95% high",
                 "层数|粗率比|调整率比|对数标准误|95% 下限|95% 上限"),
                [len(x), a.sum()*u.sum()/(b.sum()*t.sum()), rr, se, math.exp(centre-width), math.exp(centre+width)],
                ("Assumes a common rate ratio and independent counts. Sparse events can distort the interval.",
                 "假设各层率比相同且计数相互独立。事件稀少时区间近似可能不可靠。"), opts)


_BURDEN = ('burden', 'Events in target population', '目标人群事件总数', 1000, (1, 1e9))


def _burden(o, zh):
    n = o['burden']
    _check(n.is_integer(), zh, "Enter a whole event count.", "目标人群事件总数须为整数。")
    return n


@register("epi_paf", 2, "Population attributable fraction", "人群归因分值",
          "Combine exposure frequencies among cases with adjusted risk ratios.",
          "用病例中的暴露构成与调整风险比估算归因分值。",
          "One row per exposure category, including the reference. Enter case count, adjusted risk ratio.",
          "各暴露类别分别一行，包含参照组。依次输入病例数、调整风险比。",
          "480,1\n180,1.4\n90,2.3", "Miettinen Bruzzi PAF 归因危险度", options=[_REF, _BURDEN])
def paf(x, zh, o):
    _shape(x, zh, 2, 2, 50000)
    n, rr = x.T
    _counts(n, zh)
    _positive(rr, zh)
    _check(n.sum() > 0, zh, "Include at least one case.", "至少需要一名病例。")
    target = _burden(o, zh)
    ratio = o['reference']/rr
    f = np.sum(n*(1-ratio))/n.sum()
    remaining = np.sum(n*ratio)/n.sum()
    return _row(zh, ("Case-weighted fraction relative to the selected target risk ratio.",
                     "按病例构成加权，使用所设定的目标风险比。"),
                ("Sample cases|Reference RR|Fraction|Attributable events|Remaining events",
                 "样本病例数|参照风险比|归因分值|归因事件数|剩余事件数"),
                [_exact(n.sum()), o['reference'], f, target*f, target*remaining],
                ("Requires representative cases, comparable adjusted risks and causal assumptions. Negative values imply an increase under the scenario.",
                 "病例应有代表性，风险比应可比。因果解释需要额外假设。负值表示情景下事件数增加。"))


@register("epi_pif", 2, "Potential impact fraction", "潜在影响分值",
          "Model a shift in the distribution of a modifiable exposure.",
          "估算可改变因素的分布变化可能带来的群体影响。",
          "One row per category. Current population weight, target weight, relative risk. Weights are normalized separately.",
          "每类一行。依次输入当前人群权重、目标权重、相对风险。两列权重各自归一化。",
          "60,75,1\n30,20,1.5\n10,5,2", "PIF intervention scenario 部分干预",
          options=[('uptake','Fraction of shift achieved','分布改变的实现比例',1,(0,1)), _BURDEN])
def pif(x, zh, o):
    _shape(x, zh, 3, 2, 50000)
    a,b,r=x.T
    _positive(r, zh)
    _check((x[:,:2]>=0).all() and min(a.sum(),b.sum())>=1e-9, zh,
           "Use nonnegative weights with positive totals.", "权重须非负且各列权重之和为正。")
    target = _burden(o, zh)
    old, new = float((a/a.sum())@r), float((b/b.sum())@r)
    # Avoid a spurious impact under a constant relative risk.
    delta = math.fsum((a/a.sum()-b/b.sum())*(r-r.min()))
    f = delta/old*o['uptake']
    return _row(zh, ("Mixture of the current and proposed risk distributions at the selected uptake.",
                     "根据实现比例混合当前与目标风险分布。"),
                ("Current mean RR|Target mean RR|Achieved fraction|Events avoided|Projected events",
                 "当前平均风险比|目标平均风险比|实际情景影响分值|减少事件数|预计事件数"),
                [old,new,f,target*f,target*((1-o['uptake'])+o['uptake']*new/old)],
                ("Use mutually exclusive categories of modifiable conditions. Risks must be transportable to the target population.",
                 "使用可以改变且互斥的情境类别。相对风险须可推广至目标人群。"))


@register("epi_interaction", 3, "Joint exposure interaction", "联合暴露交互作用",
          "Assess departure from additivity and multiplicativity of cohort risks.",
          "评估两种因素联合作用偏离风险相加和相乘模型的程度。",
          "Four rows of events, total. Order neither, A only, B only, both. At least five events and five non-events per row.",
          "四行，每行事件数、总人数。按均无、仅甲、仅乙、两者均有排序。各格事件与非事件均至少 5 人。",
          "20,200\n30,200\n40,200\n76,200", "RERI multiplicative synergy 相加交互 相乘交互",
          options=[_CI,('outcome','Endpoint','结局','event',[('event','Event','事件'),('none','Non-event','非事件')])])
def interaction(x, zh, o):
    _shape(x, zh, 2, 4, 4)
    _counts(x, zh)
    y,n=x.T
    _check((y>=5).all() and (n-y>=5).all(),zh,"Require five events and five non-events per group.",
           "各组至少需要 5 个事件和 5 个非事件。")
    events=y if o['outcome']=='event' else n-y
    p=events/n
    v=events*(n-events)/n**3
    # Exact count ratios preserve zero additive interaction and a null ratio.
    none, one, two, both = (Fraction(int(count),int(total)) for count,total in zip(events,n))
    diff=both-one-two+none
    d=float(diff)
    reri=float(diff/none)
    ratio=float(none*both/(one*two))
    z=_z(o)
    a=z*math.sqrt(v.sum())
    b=z*math.sqrt(v[1:].sum()+(1-reri)**2*v[0])/p[0]
    c=z*math.sqrt((v/(p*p)).sum())
    return (("四组独立队列风险，采用德尔塔法。分析结局为" + ("事件。" if o['outcome']=='event' else "非事件。")) if zh
            else "Delta method on independent cohort risks of "+("events." if o['outcome']=='event' else "non-events."),
            (["对比","估计值","下限","上限","无交互"] if zh else ["Contrast","Estimate","Low","High","Null"]),
            [[name,*map(fmt,[val,lo,hi,null])] for name,val,lo,hi,null in (
                ("绝对风险交互" if zh else "Absolute interaction",d,d-a,d+a,0),
                ("相对超额风险 RERI" if zh else "RERI",reri,reri-b,reri+b,0),
                ("风险比之比" if zh else "Ratio of risk ratios",ratio,ratio*math.exp(-c),ratio*math.exp(c),1))],
            fmt(o['confidence'])+("% 区间。相加模型与相乘模型针对不同问题，以均无暴露组为参照。" if zh else
                             "% intervals. The unexposed group is the reference. Interaction depends on the scale."))


@register("epi_evalue", 2, "E-value sensitivity", "E 值敏感性分析",
          "Quantify the confounding strength needed to shift a risk ratio toward a target.",
          "估算使风险比移至目标值所需的未测量混杂强度。",
          "One row. Risk ratio, lower bound, upper bound. All must be positive.",
          "一行。依次输入风险比、区间下限、区间上限，三者均须为正。",
          "2.5,1.4,4.2", "VanderWeele Ding E-value unmeasured confounding 未测量混杂", options=[_REF])
def evalue(x, zh, o):
    _shape(x, zh, 3)
    _positive(x, zh)
    rr,lo,hi=x[0]
    _check(lo<=rr<=hi,zh,"Bounds must contain the risk ratio.","区间须包含风险比。")
    target=o['reference']
    def e(r):
        a=max(r/target,target/r)
        return a+math.sqrt(a*(a-1))
    nearest=min(max(target,lo),hi)
    return _row(zh, ("Equal-strength confounder associations on the risk ratio scale.",
                     "风险比尺度上两条混杂关联取相同强度。"),
                ("RR|Target|E-value|Nearest interval point|Interval E-value",
                 "风险比|目标值|点估计 E 值|区间最近点|区间 E 值"),
                [rr,target,e(rr),nearest,e(nearest)],
                ("An interval covering the target has E-value 1. This sensitivity bound addresses unmeasured confounding only.",
                 "区间覆盖目标时区间 E 值为 1。该界值只考察未测量混杂。"))


@register("epi_confounder", 2, "Binary confounder correction", "二元混杂因素校正",
          "Explore imbalance in an unmeasured factor between exposure groups.",
          "量化未测量二元因素在暴露组与非暴露组间分布不均的影响。",
          "One row. Observed risk ratio, prevalence of the factor in exposed, prevalence in unexposed.",
          "一行。输入观察风险比、暴露组中混杂因素的比例、非暴露组中混杂因素的比例。",
          "1.8,0.6,0.25", "bias factor sensitivity confounding 偏倚因子",
          options=[('risk','Risk ratio for the confounder','混杂因素与结局的风险比',2,(1e-6,1e6))])
def confounder(x, zh, o):
    _shape(x, zh, 3)
    _positive(x[:,0], zh)
    _prob(x[:,1:], zh)
    rr,a,b=x[0]
    u=o['risk']
    factor=((1-a)+a*u)/((1-b)+b*u)
    return _row(zh, ("Ratio of two prevalence-weighted confounder multipliers.",
                     "以混杂因素在两组中的比例加权风险倍数，再求其比值。"),
                ("Observed RR|Confounder RR|Bias factor|Adjusted RR", "观察风险比|混杂风险比|偏倚因子|校正风险比"),
                [rr,u,factor,rr/factor],
                ("Assumes a common confounder risk ratio across exposure groups. Parameters describe a scenario.",
                 "假设混杂因素对结局的风险比在两组相同。校正结果依据所设情景。"))


@register("epi_misclass", 2, "Outcome misclassification", "结局错分校正",
          "Recover risks under differential outcome ascertainment in two cohorts.",
          "在两组结局测量准确度不同时校正风险。",
          "Two rows, A then B. Observed events, total, sensitivity, specificity. Use fractions from 0 to 1.",
          "甲、乙各一行。依次输入观察事件数、总人数、灵敏度、特异度。后两列使用 0 到 1 间的比例。",
          "28,100,0.85,0.95\n19,100,0.9,0.98", "Rogan Gladen differential misclassification 差异性错分",
          options=[_DIRECTION,('model','Accuracy assumptions','准确度假设','different',
                               [('different','Group specific','分组设定'),('shared','Use A for both','两组均用甲组参数')])])
def misclass(x, zh, o):
    _shape(x, zh, 4, 2, 2)
    _counts(x[:,:2], zh)
    _prob(x[:,2:], zh)
    y,n,s,c=x.T
    _check((n>0).all() and (y<=n).all(),zh,"Use positive totals at least as large as event counts.",
           "总人数须为正且不小于事件数。")
    # Subtracting nearly equal binary floats can turn true boundary risks
    # into impossible values when Youden's index is small. Work with ratios
    # of the decimal accuracy parameters and the original integer counts.
    observed=[Fraction(int(yi),int(ni)) for yi,ni in zip(y,n)]
    corrected=[]
    for i, obs in enumerate(observed):
        k = 0 if o['model']=='shared' else i
        sens, spec = Fraction(str(float(s[k]))), Fraction(str(float(c[k])))
        j=sens+spec-1
        _check(j>Fraction(1,10**8),zh,"Sensitivity plus specificity must exceed 1 by more than 10⁻⁸.",
               "灵敏度与特异度之和须超过 1，且差值须大于 10⁻⁸。")
        risk=(obs+spec-1)/j
        _check(0<=risk<=1,zh,"These accuracy assumptions imply risks outside [0, 1].",
               "当前准确度假设使校正风险超出 0 至 1。")
        corrected.append(risk)
    a,b=corrected
    ab=o['direction']=='ab'
    return _row(zh, ("Rogan–Gladen correction of observed proportions. Contrast "+("A − B." if ab else "B − A."),
                     "Rogan–Gladen 法校正观察比例。比较方向为"+("甲减乙。" if ab else "乙减甲。")),
                ("Corrected A|Corrected B|Observed difference|Corrected difference",
                 "甲组校正风险|乙组校正风险|观察风险差|校正风险差"),
                [a,b,(observed[0]-observed[1])*(1 if ab else -1),(a-b)*(1 if ab else -1)],
                ("Use externally justified accuracy values. No uncertainty in those inputs is propagated.",
                 "应以外部依据设定测量准确度。未计入准确度参数本身的不确定性。"))


@register("epi_selection", 3, "Case–control selection bias", "病例对照研究选择偏倚",
          "Reconstruct an odds ratio under unequal inclusion probabilities.",
          "根据不同的入选概率估算来源人群的优势比。",
          "Four rows, each count and inclusion probability. Exposed case, exposed control, unexposed case, unexposed control.",
          "每行输入计数和入选概率。顺序为暴露病例、暴露对照、非暴露病例、非暴露对照。",
          "80,0.8\n60,0.5\n90,0.6\n120,0.5", "selection bias odds ratio 病例对照 比值比",
          options=[_CI, ('correction','Add to all cells if any zero','有零格时各格增加','none',
                         [('none','No correction','不校正'),('half','Add 0.5','加 0.5')])])
def selection(x, zh, o):
    _shape(x, zh, 2, 4, 4)
    y,p=x.T
    _counts(y, zh)
    _positive(p, zh)
    _prob(p, zh)
    _check(min(y[0]+y[1],y[2]+y[3],y[0]+y[2],y[1]+y[3])>0,zh,
           "All exposure and outcome margins must be positive.","暴露和结局的各边际合计均须为正。")
    half=0
    if min(y)==0:
        _check(o['correction']=='half',zh,"A zero cell requires the 0.5 correction.","零格需要启用 0.5 校正。")
        half=.5
        y=y+half
    obs=y[0]*y[3]/(y[1]*y[2])
    factor=p[0]*p[3]/(p[1]*p[2])
    a=obs/factor
    b=_z(o)*math.sqrt(np.sum(1/y))
    return _row(zh, ("Selected-sample odds ratio divided by the inclusion probability cross-product ratio.",
                     "样本优势比除以入选概率的交叉乘积比。"),
                ("Cell addition|Sample OR|Bias factor|Corrected OR|95% low|95% high",
                 "各格增加量|样本优势比|偏倚因子|校正优势比|95% 下限|95% 上限"),
                [half,obs,factor,a,a*math.exp(-b),a*math.exp(b)],
                ("Approximate log interval conditional on fixed selection probabilities. Sparse data need caution.",
                 "对数近似区间将入选概率视为固定值。稀疏计数时谨慎解释。"),o)


_FPC = ('population','Target population','推断总体','finite',
        [('finite','Finite, without replacement','有限总体不放回抽样'),
         ('large','No population correction','不使用有限总体校正')])


@register("epi_strata", 2, "Stratified survey prevalence", "分层调查现患率",
          "Combine independent random samples using known population sizes.",
          "按各层总体大小合并分层随机抽样结果。",
          "At least two strata. Events, sample size ≥ 2, population size. Use equal selection probabilities within each stratum.",
          "至少两层。各行输入事件数、样本量（至少 2）、总体人数。每层内等概率抽样。",
          "17,80,200\n94,250,5000\n25,120,700", "finite population FPC poststratification 有限总体 分层抽样",
          options=[_CI, _FPC])
def strata(x, zh, o):
    _shape(x, zh, 3, 2, 50000)
    _counts(x,zh)
    y,n,N=x.T
    _check(((y<=n)&(n>=2)&(n<=N)).all(), zh,
           "Require events ≤ sample size ≤ population and at least two sampled per stratum.",
           "各层应满足事件数不超过样本量，样本量不超过总体数，且样本量至少为 2。")
    w=N/N.sum()
    p=y/n
    finite=o['population']=='finite'
    factor=1-n/N if finite else 1.
    est=w@p
    se=math.sqrt(np.sum(w*w*p*(1-p)*factor/(n-1)))
    width=_z(o)*se
    _check(se>0 or (finite and (n==N).all()),zh,
           "No within-stratum variation to estimate uncertainty.","非普查各层均无变异，无法估计不确定性。")
    return _row(zh, ("Stratum-weighted proportion with normal limits. "+
                     ("Finite population correction." if finite else "No population correction."),
                     "分层加权比例及正态近似区间。"+("使用有限总体校正。" if finite else "未作总体校正。")),
                ("Sample|Population|Unweighted|Weighted|SE|95% low|95% high",
                 "样本量|总体人数|未加权|加权后|标准误|95% 下限|95% 上限"),
                [_exact(n.sum()), _exact(N.sum()),y.sum()/n.sum(),est,se,max(0,est-width),min(1,est+width)],
                ("Limits truncated to [0, 1]. Check sparse strata, clusters and nonresponse before using them.",
                 "区间限制在 0 至 1。请核查稀疏分层、整群抽样和无应答的影响。"),o)


@register("epi_brr", 3, "Replicate-weight analysis", "重复权重分析",
          "Use balanced repeated replication or Fay weights for a survey mean or total.",
          "用平衡重复复制权重或 Fay 权重估算调查均值或总量。",
          "Per person enter outcome, full weight, then 2–200 supplied BRR weights in the same order for everyone.",
          "每人一行。依次输入结局值、完整权重、调查方提供的 2 至 200 列平衡重复复制权重，所有人列序相同。",
          "1,2,4,4,0,0\n0,2,0,0,4,4\n1,3,6,0,6,0\n0,3,0,6,0,6",
          "BRR Fay replication survey weights 复杂抽样",
          options=[('fay','Fay coefficient (0 for ordinary BRR)','Fay 系数（普通 BRR 填 0）',0,(0,.99)),
                   ('quantity','Statistic','统计量','mean',[('mean','Mean','均值'),('total','Total','总量')]),_CI])
def brr(x, zh, o):
    n,k=x.shape
    _check(4<=k<=202,zh,"Use 2–200 replicate weights.","请提供 2 至 200 列重复权重。")
    _shape(x,zh,k,2,50000)
    weights=x[:,1:]
    _check((weights>=0).all() and (weights.sum(0)>=1e-9).all(),zh,
           "All weights must be nonnegative with a positive total per column.","权重须非负，各列总和须为正。")
    means=o['quantity']=='mean'
    # A common shift cancels for replicate means. Subtract it before the
    # weighted products, since the replicate weight totals can differ.
    y=x[:,0]
    anchor=y[0] if means and np.ptp(y)<abs(y[0])*.25 else 0.
    estimates=(y-anchor)@weights
    if means:
        estimates/=weights.sum(0)
    est=estimates[0]+anchor
    se=math.sqrt(np.mean((estimates[1:]-estimates[0])**2))/(1-o['fay'])
    half=se*_z(o)
    return _row(zh, ("Balanced repeated replication around the full estimate with Fay scaling.",
                     "用平衡重复复制法估计方差，以完整样本估计值为中心并校正 Fay 系数。"),
                ("Replicates|Fay|"+("Mean" if means else "Total")+"|SE|95% low|95% high",
                 "重复次数|Fay 系数|"+("均值" if means else "总量")+"|标准误|95% 下限|95% 上限"),
                [k-2,o['fay'],est,se,est-half,est+half],
                ("Use the coefficient specified by the survey provider. Normal limits require sufficient independent sampling units.",
                 "请使用调查方指定的系数。正态近似区间需要足够多的独立抽样单元。"),o)


def _ess(w):
    return float(w.sum()**2/np.sum(w*w))


@register("epi_rake", 3, "Two-margin raking", "双边际迭代校准",
          "Calibrate a survey estimate to two sets of known population margins.",
          "用两个已知总体边际分布校准调查估计。",
          "One row per person. Outcome, weight, category A, category B, target share A, target share B. Use integer codes. Repeat shares within categories.",
          "每人一行。输入结局、权重、分类甲、分类乙、甲类目标比例、乙类目标比例。分类用整数编码，同类的目标比例须一致。",
          "1,1,1,1,.55,.4\n0,1,1,2,.55,.6\n0,1,2,1,.45,.4\n1,2,2,2,.45,.6",
          "IPF iterative proportional fitting survey 校准加权 配额",
          options=[('precision','Margin tolerance','边际误差限',1e-7,(1e-10,1e-3)),
                   ('passes','Maximum iterations','最大迭代次数',200,(1,500))])
def rake(x, zh, o):
    _shape(x,zh,6,4,20000)
    _positive(x[:,1], zh)
    _counts(x[:,2:4], zh)
    _prob(x[:,4:], zh)
    _positive(x[:,4:], zh)
    _check(o['passes'].is_integer(),zh,"Iterations must be an integer.","迭代次数须为整数。")
    targets=[]
    for k in (2,3):
        labels,idx,inv=np.unique(x[:,k],return_index=True,return_inverse=True)
        goal=x[idx,k+2]
        _check(len(labels)>=2 and (goal[inv]==x[:,k+2]).all() and abs(goal.sum()-1)<1e-9,zh,
               "Each margin needs two or more categories. Unique target shares must sum to 1 and be constant within category.",
               "每个边际至少分成两类。同类各行的目标比例应一致，每类取一次后合计应为 1。")
        targets.append((inv,goal/goal.sum()))
    w=x[:,1]/x[:,1].sum()
    original=w.copy()
    for iteration in range(1,int(o['passes'])+1):
        for inv,goal in targets:
            cur=np.bincount(inv,weights=w)
            _check((cur>=1e-200).all(),zh,"Check for unsupported margins.","请核对边际分布是否可行。")
            w*=(goal/cur)[inv]
        err=max(np.max(np.abs(np.bincount(inv,weights=w)-goal)) for inv,goal in targets)
        if err<=o['precision']:
            break
    else:
        raise ValueError("迭代未收敛。检查空交叉格、目标比例及迭代上限。" if zh else
                         "Raking did not converge. Check empty cells, target shares and the iteration limit.")
    return _row(zh, ("Alternately calibrate each margin until the largest discrepancy meets tolerance.",
                     "交替校准两个边际，直至最大绝对误差达到指定要求。"),
                ("Iterations|Max error|Initial mean|Calibrated mean|Initial ESS|Final ESS|Max weight multiplier",
                 "迭代次数|最大误差|初始均值|校准均值|初始有效样本量|校准有效样本量|最大权重倍数"),
                [iteration,err,original@x[:,0],w@x[:,0],_ess(original),_ess(w),max(w/original)],
                ("Check effective sample size and influential weights. Marginal calibration does not recover an unknown joint distribution.",
                 "请检查有效样本量和极端权重。边际校准无法恢复未知的联合分布。"))


@register("epi_ipw", 3, "Propensity score weighting", "倾向评分加权",
          "Estimate a weighted outcome contrast and inspect effective sample size.",
          "估算不同目标人群中的加权结局差异并检查有效样本量。",
          "One row per person. Exposure (1 or 0), numeric outcome, fitted probability of exposure strictly between 0 and 1.",
          "每人一行。输入暴露状态（1 或 0）、数值结局、估算的暴露概率（严格大于 0 且小于 1）。",
          "1,1,.6\n1,0,.4\n1,1,.5\n0,0,.3\n0,1,.4\n0,0,.5","IPW IPTW overlap ATE ATT ATO 逆概率 加权 观察性研究",
          options=[('estimand','Target','目标人群','ate',[('ate','Population (ATE)','全体（ATE）'),
                    ('att','Exposed (ATT)','暴露组（ATT）'),('ato','Overlap (ATO)','重叠人群（ATO）')]),
                   ('trim','Symmetric exclusion threshold','对称剔除阈值',0,(0,.49)), _CI])
def ipw(x, zh, o):
    _shape(x,zh,3,4,50000)
    a,y,p=x.T
    _check(np.isin(a,[0,1]).all() and ((p>=1e-9)&(p<=1-1e-9)).all(), zh,
           "Exposure must be 0 or 1, probability between 10⁻⁹ and 1 − 10⁻⁹.",
           "暴露须为 0 或 1，概率范围为 10⁻⁹ 至 1 − 10⁻⁹。")
    # Both decimal endpoints are inclusive. For example, 1 - 0.07 in
    # binary arithmetic falls just below 0.93.
    upper=float(1-Fraction(str(o['trim'])))
    keep=(p>=o['trim'])&(p<=upper)
    h={'ate':np.ones(len(p)),'att':p,'ato':p*(1-p)}[o['estimand']]
    points=[]
    for exposed in [1,0]:
        mask=(a==exposed)&keep
        _check(mask.sum()>=2,zh,"Retain at least two people in each group.","每组至少保留两人。")
        w=(h/(p if exposed else 1-p))[mask]
        w/=w.sum()
        values=y[mask]
        anchor=values[0] if np.ptp(values)<abs(values[0])*.25 else 0.
        centred=values-anchor
        mean=math.fsum(w*centred)
        points.append((anchor,mean,np.sum((w*(centred-mean))**2),_ess(w)))
    (a1,m1,v1,e1),(a0,m0,v0,e0)=points
    diff=math.fsum([a1,m1,-a0,-m0])
    half=_z(o)*math.sqrt(v0+v1)
    bounds=[diff-half,diff+half] if half>0 else ["—","—"]
    name=o['estimand'].upper()
    return _row(zh, (name+" normalized weighted contrast with HC0 uncertainty conditional on fitted scores.",
                     name+" 归一化加权差异。HC0 标准误将倾向评分视为固定值。"),
                ("Retained|Exposed mean|Unexposed mean|Difference|95% low|95% high|Exposed ESS|Unexposed ESS",
                 "保留人数|暴露组均值|非暴露组均值|差值|95% 下限|95% 上限|暴露组有效样本量|非暴露组有效样本量"),
                [keep.sum(),a1+m1,a0+m0,diff,*bounds,e1,e0],
                ("Trimming changes the target. Review overlap, balance and confounding. Limits omit score uncertainty and are withheld at zero variance.",
                 "剔除会改变目标人群。请评估重叠、平衡和混杂。区间未涵盖评分模型的不确定性，估计方差为零时不显示区间。"),o)


@register("epi_balance", 2, "Covariate balance", "协变量平衡诊断",
          "Inspect standardized differences before and after matching or weighting.",
          "比较匹配或加权前后的标准化均值差。",
          "One row per person. Exposure 1 or 0, nonnegative analysis weight, then 1–100 numeric covariates. Zero weight denotes exclusion.",
          "每人一行。输入暴露（1 或 0）、非负分析权重、1 至 100 个数值协变量。权重为零表示剔除。",
          "1,1,22,1\n1,2,30,0\n1,1,26,1\n0,1,19,0\n0,1,25,1\n0,2,28,0","SMD propensity balance matching 匹配",
          options=[('denom','Unweighted SD reference','加权前标准差基准','pool',
                    [('pool','Root mean variance','两组方差均值的平方根'),('exp','Exposed','暴露组')]),
                   ('limit','Absolute SMD threshold','标准化差绝对值阈值',.1,(.001,10))])
def balance(x, zh, o):
    n,k=x.shape
    _check(3<=k<=102,zh,"Supply 1–100 covariates.","请提供 1 至 100 个协变量。")
    _shape(x,zh,k,4,50000)
    a,w,z=x[:,0],x[:,1],x[:,2:]
    _check(np.isin(a,[0,1]).all() and (w>=0).all(),zh,"Use 0 or 1 and nonnegative weights.","暴露填 0 或 1，权重须非负。")
    loc=[]
    for j in [1,0]:
        mask=a==j
        _check(mask.sum()>=2 and w[mask].sum()>=1e-9,zh,"Each group needs two people and positive total weight.",
               "每组至少两人且权重合计为正。")
        # Center before differencing the two locations.
        values=z[mask]-z[0]
        loc.append((values.mean(0),np.average(values,axis=0,weights=w[mask]),values.var(0,ddof=1)))
    (u1,w1,v1),(u0,w0,v0)=loc
    denom=np.sqrt(v1 if o['denom']=='exp' else (v1+v0)/2)
    rows=[]
    for i,d in enumerate(denom):
        if d==0:
            rows.append([str(i+1),'—','—','无标准差' if zh else 'Zero SD'])
        else:
            before=(u1[i]-u0[i])/d
            after=(w1[i]-w0[i])/d
            status=('复核' if zh else 'Review') if abs(after)>=o['limit'] else ('阈值内' if zh else 'Below threshold')
            rows.append([str(i+1),fmt(before),fmt(after),status])
    return ("基于加权前样本标准差的均值差，方向为暴露组减非暴露组。" if zh else
            "Exposed minus unexposed means standardized by pre-weighting sample SDs.",
            ["协变量序号","加权前","加权后","绝对值检查"] if zh else ["Covariate","Before","After","Absolute check"], rows,
            ("复核阈值为 " if zh else "Threshold for review is ")+fmt(o['limit'])+
            ("。该诊断不排除未测量混杂。" if zh else ". This diagnostic does not exclude unmeasured confounding."))


@register("epi_concentration", 2, "Health concentration index", "健康集中指数",
          "Assess whether a binary outcome concentrates along an ordered resource gradient.",
          "评估二元结局沿资源水平梯度的集中程度。",
          "Two or more resource strata, ordered from low to high. Events, population total. Combine tied strata first.",
          "资源水平由低到高，每层一行。输入事件数、总体人数。至少两层，排序相同的层请先合并。",
          "18,120\n35,200\n42,160\n82,220", "Erreygers Wagstaff rank inequality 卫生公平性 集中曲线",
          options=[('correction','Binary scaling','二元结局校正','erreygers',
                    [('erreygers','Erreygers','Erreygers 校正'),('wagstaff','Wagstaff','Wagstaff 校正')]),
                   ('outcome','Endpoint','结局','event',[('event','Event','事件'),('none','Non-event','非事件')])])
def concentration(x, zh, o):
    _shape(x,zh,2,2,50000)
    _counts(x, zh)
    y,n=x.T
    _check((n>0).all() and (n>=y).all() and 0<y.sum()<n.sum(),zh,
           "Supply positive totals covering events and both outcomes overall.",
           "各层人数须为正且不小于事件数，合计应同时有事件与非事件。")
    if o['outcome']=='none':
        y=n-y
    # Accumulate twice the centred rank numerator in integer arithmetic.
    # Rounding prevalence to nearly one can otherwise put Wagstaff outside
    # [-1, 1], even with valid integer counts.
    total,events=int(n.sum()),int(y.sum())
    previous=score=0
    for count,size in zip(y,n):
        score+=int(count)*(2*previous+int(size)-total)
        previous+=int(size)
    p=events/total
    ci=score/(total*events)
    er=o['correction']=='erreygers'
    value=4*score/(total*total) if er else score/(events*(total-events))
    label="Erreygers" if er else "Wagstaff"
    return _row(zh, ("Population midranks, ordered from fewer to more resources. Endpoint "+
                     ("event." if o['outcome']=='event' else "non-event."),
                     "按人群加权的组内中位秩，资源从少到多。结局为"+("事件。" if o['outcome']=='event' else "非事件。")),
                ("Strata|Population|Prevalence|Concentration index|"+label,
                 "层数|总体人数|结局比例|集中指数|"+label),
                [len(n),_exact(n.sum()),p,ci,value],
                ("Positive values indicate concentration toward higher ranks. Use a meaningful resource ordering, never a ranking of identities.",
                 "正值表示结局更集中于高资源组。应依据有意义的资源顺序分层，不能对身份排序。"))


@register("epi_theil", 3, "Theil inequality decomposition", "泰尔指数分解",
          "Partition inequality in a nonnegative resource across and within aggregate regions.",
          "将非负资源分配的不平等程度分解为区域间与区域内两部分。",
          "One subregion per row. Parent region code (nonnegative integer), population, mean resource per person. At least two parent regions.",
          "每个子区一行。输入上级区域编号（非负整数）、人口数、人均资源量。至少两个上级区域。",
          "1,500,8\n1,800,14\n2,400,5\n2,700,6", "Theil T GE1 entropy equity 熵指数 资源分配公平性",
          options=[('unit','Unit of comparison','比较单位','people',
                    [('people','People','个人'),('areas','Equally weighted subregions','等权子区')])])
def theil(x, zh, o):
    _shape(x,zh,3,2,50000)
    _counts(x[:,:2],zh)
    group,n,y=x.T
    _check((n>0).all() and (y>=0).all() and y.max()>=1e-9,zh,
           "Use positive populations, nonnegative means and a positive overall mean.",
           "人口数须为正，各区均值须非负，总体均值须为正。")
    groups,index=np.unique(group,return_inverse=True)
    _check(len(groups)>=2,zh,"Use at least two parent regions.","至少需要两个上级区域。")
    by_population=o['unit']=='people'
    w=n/n.sum() if by_population else np.full(len(y),1/len(y))
    mean=w@y
    shares=w*y/mean
    def entropy(a,b):
        nz=a>0
        return max(0.,float(a[nz]@np.log(a[nz]/b[nz])))
    total=entropy(shares,w)
    between=entropy(np.bincount(index,weights=shares),np.bincount(index,weights=w))
    if (y==y[0]).all():
        total=0.
    between=min(between,total)
    return _row(zh, ("Theil T from subregion means, weighted "+("by population." if by_population else "equally by subregion."),
                     "按子区均值计算泰尔 T 指数，"+("按人口数加权。" if by_population else "各子区等权。")),
                ("Regions|Subregions|Mean|Total T|Between|Within",
                 "区域数|子区数|均值|泰尔 T|区域间|区域内"),
                [len(groups),len(n),mean,total,between,total-between],
                ("Within-region inequality compares subregions. Individual variation within a subregion is unobserved.",
                 "区域内不平等反映本区域子区间的差异。无法从子区均值还原其内部个体差异。"))


@register("epi_capture", 3, "Two-source population size", "双来源总体规模估计",
          "Estimate incomplete ascertainment in an aggregate register using Chapman correction.",
          "根据两个汇总登记来源的重叠计数，估算未被记录的数量。",
          "One row. Total in source A, total in B, overlap. Both totals include the overlap. Aggregate counts only.",
          "一行。依次输入甲来源总数、乙来源总数、重叠数。两个总数都要包含重叠部分。仅用汇总计数。",
          "120,90,40", "capture recapture Chapman Lincoln Petersen 双样本 捕获再捕获 漏报",
          options=[_CI,('limit','Minimum overlap for interval','显示区间的最小重叠数',10,(2,1000000000))])
def capture(x, zh, o):
    _shape(x,zh,3)
    _counts(x,zh,1)
    a,b,m=map(int,x[0])
    _check(m<=min(a,b),zh,"Overlap exceeds a source total.","重叠数不能超过任一来源的总数。")
    _check(o['limit'].is_integer(),zh,"Use an integer minimum overlap.","最小重叠数须为整数。")
    union=a+b-m
    missing=(a-m)*(b-m)/(m+1)
    est=union+missing
    se=math.sqrt((a+1)*(b+1)*(a-m)*(b-m)/((m+2)*(m+1)**2))
    show=se>0 and m>=o['limit']
    lo,hi=(max(union,est-_z(o)*se),est+_z(o)*se) if show else ('—','—')
    return _row(zh, ("Chapman two-list estimate with an approximate normal interval bounded below by the observed union.",
                     "Chapman 双来源估计，采用正态近似区间，下限不低于已观察到的并集数。"),
                ("Observed union|Estimated total|Estimated missed|Observed fraction|95% low|95% high",
                 "观察并集数|估计总数|估计遗漏数|观察比例|95% 下限|95% 上限"),
                [_exact(union),est,missing,union/est,lo,hi],
                ("Assumes closure, independent sources, homogeneous capture and accurate linkage. Intervals withheld below threshold or at zero variance.",
                 "假设总体封闭、来源独立、捕获概率同质、重叠匹配准确。重叠数低于阈值或方差为零时不显示区间。"),o)
