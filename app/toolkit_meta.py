"""Summary-data methods for independent studies. Inputs are never persisted.

Methods, assumptions and worked checks are documented in Toolkit-meta.md.
"""
import math

import numpy as np
from scipy import optimize, special, stats

from methods import fmt
from toolkit_common import registry


TOOLS = {}
register = registry(TOOLS)
_CI = ("confidence", "Confidence level (%)", "置信水平（%）", 95., (80, 99.9))
_MODEL = ("pool", "Pooling model", "合并模型", "random",
          [("random","Random effects · PM","随机效应 · PM"),("common","Common effect","共同效应")])
_DIRECTION = ("direction","Contrast","对比方向","ab",
              [("ab","A relative to B","A 相对 B"),("ba","B relative to A","B 相对 A")])


def _quant(opts, df=None):
    a = (100-opts["confidence"])/200
    return stats.norm.isf(a) if df is None else stats.t.isf(a, df)


def _log_interval(y, se, zh, opts):
    h = _quant(opts)*se
    _check(abs(y)+h < 700, zh, "The interval exceeds the numerical range. Review the inputs.",
           "区间超出数值范围，请核实数据。")
    return [math.exp(y),math.exp(y-h),math.exp(y+h),y,se]


def _iv_limits(y, var, opts):
    if opts["pool"] == "random":
        return _random(y,var,opts)
    mu,se,_ = _iv(y,var)
    h = _quant(opts)*se
    return mu,mu-h,mu+h,0.


def _pool_note(opts, zh):
    if opts["pool"] == "random":
        return (" Paule–Mandel 方差，修正的 Knapp–Hartung t 区间。" if zh else
                " Paule–Mandel variance and modified Knapp–Hartung t interval.")
    return " 共同效应，正态区间。" if zh else " Common effect with a normal interval."


_SAMPLE = "0.16,0.08\n0.29,0.15\n0.12,0.09\n0.45,0.14\n-0.04,0.10\n0.33,0.12"
_BIAS = _SAMPLE + "\n0.06,0.06\n0.11,0.07\n0.25,0.13\n0.03,0.05\n0.48,0.18\n0.14,0.11"
_CONT = "38,13,4,42,11,5\n56,12,3,58,10,4"
_TRIAL = "1,100,4,100\n0,90,2,95\n3,160,5,155"
_Y = "One independent study per row. Enter an effect and its positive SE on the same additive or log scale."
_YZ = "每行一项独立研究。依次输入效应估计值和正标准误，两者应采用相同的线性或对数尺度。"
_C = "Each row gives n, mean, sample SD for arm A, then n, mean, sample SD for independent arm B."
_CZ = "每行先输入 A 组样本量、均值、样本标准差，再按相同顺序输入独立的 B 组数据。"
_T = "One independent trial per row. Enter events A, total A, events B, total B."
_TZ = "每行一项独立试验。依次输入 A 组事件数、A 组总人数、B 组事件数、B 组总人数。"


def _check(ok, zh, en, cn):
    if not ok:
        raise ValueError(cn if zh else en)


def _shape(x, zh, cols, low=1, high=200):
    _check(x.ndim == 2 and x.shape[1] == cols and low <= len(x) <= high, zh,
           f"Use {low}–{high} rows and {cols} columns.", f"请输入 {low} 至 {high} 行、{cols} 列。")
    _check(np.isfinite(x).all() and not ((x != 0) & (abs(x) < 1e-120)).any()
           and np.max(abs(x)) <= 1e12, zh,
           "Rescale extreme inputs before analysis.", "数值超出计算范围，请先换算单位。")


def _counts(values, zh, minimum=0):
    _check(np.all((values == np.floor(values)) & (values >= minimum) & (values <= 1e9)), zh,
           f"Use whole counts from {minimum} to 10⁹.", f"计数须为 {minimum} 至 10⁹ 的整数。")


def _scale(values, zh):
    _check(np.all((values >= 1e-9) & (values <= 1e9)), zh,
           "Use positive SDs, SEs or weights between 10⁻⁹ and 10⁹. Rescale if necessary.",
           "标准差、标准误或权重须介于 10⁻⁹ 与 10⁹ 之间，必要时请先换算单位。")


def _studies(x, zh, low=2, cols=2, high=200):
    _shape(x, zh, cols, low, high)
    y, se = x[:, 0], x[:, 1]
    _scale(se, zh)
    _check(se.max() / se.min() <= 1e6, zh,
           "Check the SE units. The largest exceeds the smallest by over a million times.",
           "最大标准误超过最小标准误的百万倍，请核查量纲。")
    return y, se


def _table(zh, methods, heads, body, notes):
    j = int(zh)
    return (methods[j], heads[j].split("|"),
            [[v if isinstance(v, str) else fmt(v) for v in row] for row in body], notes[j])


def _p(p):
    return "<1e-300" if p < 1e-300 else fmt(p)


def _iv(y, var, tau=0.):
    w = 1 / (var + tau)
    u = y - y[0]
    centre = np.dot(w, u) / w.sum()
    return y[0] + centre, 1 / math.sqrt(w.sum()), np.dot(w, (u - centre) ** 2)


def _root(y, var, target):
    # Solve the generalized Q equation. The unweighted residual sum of squares
    # divided by the target bounds the root from above.
    if _iv(y, var)[2] <= target:
        return 0.
    centred = y - y[0]
    bound = 2 * np.sum((centred - centred.mean()) ** 2) / target
    return optimize.brentq(lambda v: _iv(y, var, v)[2] - target, 0., bound,
                           xtol=1e-40, maxiter=240)


def _random(y, var, opts):
    df = len(y) - 1
    tau = _root(y, var, df)
    mu, se, q = _iv(y, var, tau)
    h = _quant(opts,df) * se * math.sqrt(max(1., q / df))
    return mu, mu - h, mu + h, tau


@register("meta_ratio_se", 1, "Ratio interval to log SE", "从比值区间反推标准误",
          "Recover log effects and check the centring of published confidence limits.",
          "将文献报告的比值转换为对数效应，并核对区间是否居中。",
          "One ratio, lower limit, upper limit per row. All must be positive.",
          "每行依次输入比值、置信下限、置信上限，三者均为正数。",
          "1.2,0.9,1.6\n0.8,0.64,1", "RR OR HR confidence interval 风险比 比值比 风险率比", options=[_CI])
def ratio_se(x, zh, opts):
    _shape(x, zh, 3)
    r, lo, hi = x.T
    _check(np.all((lo > 0) & (lo < r) & (r < hi)), zh,
           "Place each ratio strictly between positive limits.", "请确保比值严格位于两个正数界限之间。")
    # log1p preserves narrow intervals close to the estimate.
    left = np.log1p((r-lo)/lo)
    right = np.log1p((hi-r)/r)
    se = (left+right)/(2*_quant(opts))
    offset = (left-right)/2
    offset[abs(offset) <= 8*np.finfo(float).eps*(left+right)] = 0.
    return _table(zh, ("Log-scale normal limits. Offset is the log estimate minus the midpoint.",
                       "假设对数尺度服从正态近似。偏移量为对数估计值减去对数区间中点。"),
                  ("Row|Log ratio|Log SE|Log midpoint offset", "行号|对数比值|对数标准误|对数中点偏移量"),
                  zip(range(1,len(x)+1), np.log(r), se, offset),
                  ("Check asymmetric intervals against the original analysis before pooling.",
                   "若区间明显不对称，合并前请核查原文的区间估计方法。"))


@register("meta_combine_arms", 1, "Combine study arms", "合并同一研究的多个组",
          "Combine eligible arms before comparing them with a shared reference group.",
          "先合并符合方案的组，避免反复计入同一对照组。",
          "Use 2–200 disjoint arms from one study. Enter n, mean, sample SD in the same units.",
          "同一研究中互不重叠的 2 至 200 组。每行输入样本量、均值、样本标准差，单位一致。",
          "28,14,3\n27,12,4\n32,16,2", "split shared controls multiarm pooling 多臂试验", options=[_CI])
def combine_arms(x, zh, opts):
    _shape(x, zh, 3, 2)
    n, m, sd = x.T
    _counts(n, zh, 2)
    _check((sd >= 0).all(), zh, "SD cannot be negative.", "标准差不能为负。")
    total = int(n.sum())
    d = m-m[0]
    avg = np.average(d, weights=n)
    pooled = math.sqrt(np.sum((n-1)*sd**2+n*(d-avg)**2)/(total-1))
    h = _quant(opts,total-1)*pooled/math.sqrt(total)
    return _table(zh, ("Reconstruction using within-arm and between-arm sums of squares. A t interval describes the mean.",
                       "根据组内与组间离差平方和重建描述统计，并给出均值的 t 区间。"),
                  ("Arms|Combined n|Mean|Sample SD|Mean low|Mean high", "组数|合并样本量|均值|样本标准差|均值下限|均值上限"),
                  [[len(x),str(total),m[0]+avg,pooled,m[0]+avg-h,m[0]+avg+h]],
                  ("Combine only comparable arms measured at the same time point.",
                   "仅合并测量时点一致、研究问题相符的组。"))


@register("meta_change_sd", 1, "Recover change-score SD", "重建变化值标准差",
          "Examine how a paired correlation affects the uncertainty of mean change.",
          "评估配对相关性对平均变化量不确定性的影响。",
          "Per scenario enter paired n, baseline SD, follow-up SD and within-person correlation (−1 to 1).",
          "每行代表一种情景，输入配对人数、基线标准差、随访标准差、个体内相关系数（−1 到 1）。",
          "48,5,6,0.3\n48,5,6,0.6\n48,5,6,0.9", "baseline post pre crossover 配对 前后测", options=[_CI])
def change_sd(x, zh, opts):
    _shape(x, zh, 4)
    n, a, b, r = x.T
    _counts(n, zh, 2)
    _scale(x[:,1:3], zh)
    _check(np.all(abs(r) <= 1), zh, "Use correlations from −1 to 1.", "相关系数应在 −1 至 1 之间。")
    sd = np.sqrt((a-b)**2+2*a*b*(1-r))
    half = _quant(opts,n-1)*sd/np.sqrt(n)
    return _table(zh, ("Paired change variance combines both variances and subtracts twice the covariance.",
                       "配对变化量的方差为两次测量的方差之和减去两倍协方差。"),
                  ("Row|Correlation|SD of change|SE of mean change|t half-width", "行号|相关系数|变化值标准差|平均变化量标准误|均值 t 区间半宽"),
                  zip(range(1,len(x)+1),r,sd,sd/np.sqrt(n),half),
                  ("Vary assumed correlations in sensitivity analyses. Review any zero SD before weighting.",
                   "若相关系数来自假设，应进行敏感性分析。加权之前请核实零标准差的来源。"))


def _arms(x, zh):
    _shape(x, zh, 6)
    _counts(x[:,[0,3]], zh, 2)
    _scale(x[:,[2,5]], zh)
    return x.T


@register("meta_hedges", 2, "Hedges’ g", "Hedges g 标准化均差",
          "Express independent group differences in pooled SD units with small-sample correction.",
          "用合并标准差表示独立组间均差，并作小样本校正。",
          _C, _CZ, _CONT, "SMD Cohen d standardized mean difference 效应量", options=[_DIRECTION,_CI])
def hedges(x, zh, opts):
    a, m, s, b, n, t = _arms(x, zh)
    df = a+b-2
    pooled = np.sqrt(((a-1)*s*s+(b-1)*t*t)/df)
    d = (m-n)/pooled * (1 if opts["direction"]=="ab" else -1)
    # J(df) = Gamma(df/2) / (sqrt(df/2) Gamma((df-1)/2)).
    # Use log beta to avoid cancellation for large trials.
    j = np.exp(.5*np.log(2*np.pi/df)-special.betaln((df-1)/2,.5))
    g = d*j
    se = np.sqrt(1/a+1/b+g*g/(2*(a+b)))
    h = _quant(opts)*se
    return _table(zh, ("Exact gamma correction J and conventional large-sample sampling variance.",
                       "采用精确伽马函数校正因子 J 和常用大样本抽样方差。"),
                  ("Row|Cohen d|J|Hedges g|SE of g|Low|High", "行号|Cohen d|校正因子 J|Hedges g|标准误|下限|上限"),
                  zip(range(1,len(x)+1),d,j,g,se,g-h,g+h),
                  ("Align scale direction first. Pool studies measuring the same construct.",
                   "请先统一量表方向，并确认研究测量的是同一概念。"))


@register("meta_rom", 2, "Ratio of means", "均值比",
          "Estimate relative differences between positive means and their log-scale uncertainty.",
          "以均值比衡量两个正均值的相对差异并估计对数标准误。",
          _C+" Both means must be positive.", _CZ+" 两组均值须为正。", _CONT,
          "response ratio ROM LRR lnRR 对数响应比", options=[_DIRECTION,_CI])
def rom(x, zh, opts):
    a,m,s,b,n,t = _arms(x, zh)
    _check(np.all((m >= 1e-9) & (n >= 1e-9)), zh, "Both means must be at least 10⁻⁹.",
           "两组均值均须不小于 10⁻⁹。")
    se = np.hypot(s/m/np.sqrt(a),t/n/np.sqrt(b))
    effects = np.log(m/n) * (1 if opts['direction']=='ab' else -1)
    return _table(zh, ("The delta method estimates the log-ratio SE.",
                       "用德尔塔法估算对数均值比的标准误。"),
                  ("Row|Mean ratio|Low|High|Log ratio|Log SE","行号|均值比|下限|上限|对数均值比|对数标准误"),
                  [[i,*_log_interval(y,s,zh,opts)] for i,(y,s) in enumerate(zip(effects,se),1)],
                  ("Use a meaningful zero and compatible measurement scales. Means near zero can make this unstable.",
                   "请使用具有实质零点且可比的量尺。接近零的均值可使估计不稳定。"))


def _trials(x,zh,opts):
    _shape(x,zh,4,2)
    _counts(x,zh)
    a,m,c,n = x.T
    _check(np.all((m>0)&(n>0)&(a<=m)&(c<=n)),zh,
           "Both totals must be positive and at least their respective event counts.",
           "两组总人数须为正，且不少于对应事件数。")
    return (a,m,c,n) if opts['direction']=='ab' else (c,n,a,m)


@register("meta_peto", 2, "Peto odds ratio", "Peto 法合并比值比",
          "Synthesize sparse event counts using observed minus expected events.",
          "利用观察与期望事件数之差合并稀有事件证据。",
          _T, _TZ, _TRIAL, "OR rare events 稀有事件 meta-analysis", options=[_DIRECTION,_CI])
def peto(x,zh,opts):
    a,m,c,n = _trials(x,zh,opts)
    total = m+n
    variance = m*n*(a+c)*(total-a-c)/(total**2*(total-1))
    mask = variance>0
    _check(mask.sum()>=2,zh,"Include two trials with events and non-events.",
           "至少两项试验须同时有事件和非事件。")
    score = np.sum(((a*n-c*m)/total)[mask])
    v = variance.sum()
    return _table(zh, ("One-step common log odds ratio using the conditional score and variance.",
                       "按条件得分及其方差一步估计共同对数比值比。"),
                  ("Informative|Zero variance|OR|Low|High|Log OR|Log SE",
                   "有效研究数|零方差研究数|比值比|下限|上限|对数比值比|对数标准误"),
                  [[int(mask.sum()),int((~mask).sum()),*_log_interval(score/v,1/math.sqrt(v),zh,opts)]],
                  ("Best suited to rare outcomes, balanced allocations and modest effects. Zero-variance trials carry no weight.",
                   "适用于事件罕见、分配均衡且效应较小的情况。零方差试验不提供权重。"))


@register("meta_mh_rr",2,"Mantel–Haenszel risk ratio","Mantel–Haenszel 法合并风险比",
          "Pool risk ratios from study counts, including single-zero trials.",
          "按研究计数合并风险比，支持单组无事件的试验。",
          _T,_TZ,_TRIAL,"MH RR stratified binary meta-analysis 分层 二分类",options=[_DIRECTION,_CI])
def mh_rr(x,zh,opts):
    a,m,c,n = _trials(x,zh,opts)
    total = m+n
    r = (a*n/total).sum()
    s = (c*m/total).sum()
    # Sum nonnegative terms instead of subtracting two large products.
    top = np.sum((a*m*(n-c)+c*n*(m-a))/total**2)
    used = int(np.count_nonzero(a+c))
    _check(used>=2 and min(r,s,top)>0,zh,
           "Require events in both arms overall, two event-bearing trials and nonzero log variance.",
           "两组总体均须出现事件，至少两项研究有事件，对数方差须大于零。")
    return _table(zh, ("Common risk ratio with a Mantel–Haenszel log-scale variance.",
                       "估计共同风险比，用 Mantel–Haenszel 对数方差计算区间。"),
                  ("Studies with events|RR|Low|High|Log RR|Log SE","有事件研究数|风险比|下限|上限|对数风险比|对数标准误"),
                  [[used,*_log_interval(math.log(r/s),math.sqrt(top/(r*s)),zh,opts)]],
                  ("No continuity correction. Studies with zero events in both arms contribute zero weight.",
                   "不作连续性校正，双组均无事件的研究权重为零。"))


@register("meta_prevalence",2,"Prevalence synthesis","患病率与比例的合并分析",
          "Pool independent proportions on the logit scale and return the result as a proportion.",
          "在 logit 尺度合并独立比例，并转换回原始比例。",
          "One independent sample per row. Enter event count and total.",
          "每行一份独立样本，输入事件数和样本总数。","23,100\n38,120\n16,95\n32,143\n24,90",
          "single arm proportion 单臂率 meta-analysis",
          options=[_MODEL,_CI,("correction","Zero-cell correction","零格校正","half",
                               [("half","Add 0.5 to both cells in boundary studies","边界研究两格各加 0.5"),
                                ("stop","Require interior proportions","仅接受严格介于 0 与 1 的比例")])])
def prevalence(x,zh,opts):
    _shape(x,zh,2,2)
    _counts(x,zh)
    a,n=x.T
    _check(np.all((a<=n)&(n>0)),zh,"Check totals and event counts.","请检查样本总数和事件数。")
    boundary=(a==0)|(a==n)
    _check(not boundary.any() or opts['correction']=='half',zh,
           "A proportion is zero or one. Review the correction setting.",
           "存在比例为零或一的研究，请核对校正方式。")
    b=n-a+boundary*.5
    a=a+boundary*.5
    mu,lo,hi,tau=_iv_limits(np.log(a/b),1/a+1/b,opts)
    return _table(zh, ("Logit inverse-variance synthesis."+_pool_note(opts,False),
                       "logit 尺度逆方差合并。"+_pool_note(opts,True)),
                  ("Studies|Corrected|Proportion|Low|High|τ² (logit)",
                   "研究数|校正研究数|比例|下限|上限|τ²（logit 尺度）"),
                  [[len(x),int(boundary.sum()),*special.expit([mu,lo,hi]),tau]],
                  ("Assumes binomial sampling within studies. Sparse counts can be sensitive to correction.",
                   "假设研究内为二项抽样。稀疏计数对校正方式可能较敏感。"))


@register("meta_fisher_z",2,"Correlation synthesis","相关系数合并",
          "Combine independent Pearson correlations using Fisher’s z transformation.",
          "使用 Fisher z 变换合并独立样本的皮尔逊相关系数。",
          "One row per study. Enter Pearson r strictly between −1 and 1, sample size ≥4.",
          "每行一项研究，输入皮尔逊相关系数（严格介于 −1 与 1 之间）和样本量（至少 4）。",
          "0.29,75\n0.41,91\n0.32,110\n0.19,85","Fisher z Pearson r meta-analysis",options=[_MODEL,_CI])
def fisher_z(x,zh,opts):
    _shape(x,zh,2,2)
    r,n=x.T
    _counts(n,zh,4)
    _check((abs(r)<1).all(),zh,"Exclude perfect correlations.","相关系数的绝对值须小于 1。")
    mu,lo,hi,tau=_iv_limits(np.arctanh(r),1/(n-3),opts)
    return _table(zh, ("Fisher z with sampling variance 1/(n − 3)."+_pool_note(opts,False),
                       "Fisher z 变换的抽样方差为 1/(n − 3)。"+_pool_note(opts,True)),
                  ("Studies|Pooled r|Low|High|Fisher z|τ² (z)","研究数|合并相关系数|下限|上限|Fisher z|τ²（z 尺度）"),
                  [[len(x),*np.tanh([mu,lo,hi]),mu,tau]],
                  ("Use unadjusted Pearson coefficients with comparable constructs and direction.",
                   "请使用未经调整、概念可比且方向一致的皮尔逊相关系数。"))


@register("meta_cumulative",2,"Cumulative synthesis","累积 Meta 分析",
          "Trace the pooled effect as successive studies enter in a planned order.",
          "按预先指定的顺序逐项加入研究，观察合并效应如何变化。",
          _Y+" Enter 2–100 studies in the intended order.",_YZ+" 按指定顺序输入 2 至 100 项研究。",
          _SAMPLE,"chronological meta-analysis 时间趋势 累积",options=[_MODEL,_CI])
def cumulative(x,zh,opts):
    y,se=_studies(x,zh,high=100)
    body=[[n,*_iv_limits(y[:n],se[:n]**2,opts)] for n in range(2,len(y)+1)]
    return _table(zh, ("Each row includes the first k studies."+_pool_note(opts,False),
                       "每行合并前 k 项研究。"+_pool_note(opts,True)),
                  ("k|Effect|Low|High|τ²","研究数 k|效应|下限|上限|τ²"),body,
                  ("Successive intervals share data. Repeated looks require a separate sequential design for stopping decisions.",
                   "各步区间共用数据。若据此决定何时停止，应另行设计序贯分析。"))


@register("meta_subgroups",2,"Subgroup heterogeneity","亚组间异质性检验",
          "Partition Cochran’s Q into within-group and between-group contributions.",
          "将 Cochran Q 分解为组内和组间异质性。",
          "Effect, positive SE and integer subgroup code. Use 2–30 groups with ≥2 studies each.",
          "每行输入效应估计值、正标准误、整数亚组编码。2 至 30 个亚组，每组至少两项独立研究。",
          "0.1,0.1,1\n0.2,0.15,1\n0.5,0.12,2\n0.46,0.18,2",
          "interaction moderator meta-analysis 交互作用",options=[_CI])
def subgroups(x,zh,opts):
    y,se=_studies(x,zh,4,3)
    code=x[:,2]
    _counts(code,zh)
    groups,counts=np.unique(code,return_counts=True)
    _check(2<=len(groups)<=30 and counts.min()>=2,zh,
           "Use 2–30 groups with at least two studies in each.", "请输入 2 至 30 组，每组至少两项研究。")
    h=_quant(opts)
    rows=[]; means=[]; variances=[]
    for grp,n in zip(groups,counts):
        mask=code==grp
        m,s,q=_iv(y[mask]-y[0],se[mask]**2)
        means.append(m)
        variances.append(s*s)
        mu=m+y[0]
        rows.append([str(int(grp)),int(n),mu,mu-h*s,mu+h*s,q,n-1,_p(stats.chi2.sf(q,n-1))])
    _,_,between=_iv(np.array(means),np.array(variances))
    df=len(groups)-1
    rows.append(["组间" if zh else "Between",len(x),"—","—","—",between,df,_p(stats.chi2.sf(between,df))])
    return _table(zh,("Common effect within each subgroup. Between-group Q tests equality of subgroup means.",
                      "各亚组内采用共同效应。组间 Q 检验各亚组平均效应是否相同。"),
                  ("Group|Studies|Effect|Low|High|Q|df|p","亚组|研究数|效应|下限|上限|Q|自由度|p"),rows,
                  ("Prespecify subgroups. Within-study subgroup effects can be correlated and require different weights.",
                   "请预先确定亚组。同一研究内的亚组效应可能相关，需另行处理权重。"))


@register("meta_q_profile",3,"Q-profile interval for τ²","τ² 的 Q 剖面区间",
          "Quantify uncertainty in between-study variance by inverting a heterogeneity test.",
          "通过反演异质性检验，量化研究间方差的不确定性。",
          _Y,_YZ,_SAMPLE,"heterogeneity Q profile Paule Mandel 异质性 方差",options=[_CI])
def q_profile(x,zh,opts):
    y,se=_studies(x,zh)
    v=se**2
    df=len(y)-1
    tail=(100-opts['confidence'])/200
    q0=_iv(y,v)[2]
    low=_root(y,v,stats.chi2.isf(tail,df))
    tau=_root(y,v,df)
    high=_root(y,v,stats.chi2.ppf(tail,df))
    notes=("Uses independent normal estimates with known sampling variances. The lower limit is bounded at zero.",
           "假设各研究独立、估计值服从正态分布且抽样方差已知。下限约束在零以上或等于零。")
    if q0<stats.chi2.ppf(tail,df):
        notes=("Q at zero is below the lower critical value. The inverted set is empty. Both displayed limits use the zero-boundary convention.",
               "零方差时的 Q 已低于临界下界，严格反演的集合为空。按边界惯例，两端均显示为零。")
    return _table(zh,("Generalized Q inversion with a Paule–Mandel point estimate.",
                      "反演广义 Q 检验，以 Paule–Mandel 法计算点估计。"),
                  ("Q(0)|df|τ²|τ² low|τ² high|τ low|τ high",
                   "Q(0)|自由度|τ²|τ² 下限|τ² 上限|τ 下限|τ 上限"),
                  [[q0,df,tau,low,high,math.sqrt(low),math.sqrt(high)]],notes)


@register("meta_tau_sensitivity",3,"Heterogeneity estimator sensitivity","异质性估计方法敏感性分析",
          "Compare three estimates of τ² and their implications for pooled uncertainty.",
          "比较三种研究间方差估计及其对合并效应不确定性的影响。",
          _Y,_YZ,_SAMPLE,"DerSimonian Laird Hedges Paule Mandel DL HE PM 异质性",
          options=[_CI,("interval","Interval method","区间估计方法","mkh",
                       [("mkh","Modified Knapp–Hartung","修正 Knapp–Hartung"),
                        ("normal","Normal approximation","正态近似")])])
def tau_sensitivity(x,zh,opts):
    y,se=_studies(x,zh,3)
    v=se**2
    w=1/v
    df=len(y)-1
    q=_iv(y,v)[2]
    # Accumulating all off-diagonal products avoids cancellation when one study dominates.
    den=2*float(w[1:]@np.cumsum(w[:-1]))/w.sum()
    estimates=[("DL",max(0.,(q-df)/den)),
               ("HE",max(0.,np.var(y-y[0],ddof=1)-v.mean())),
               ("PM",_root(y,v,df))]
    rows=[]
    for label,tau in estimates:
        mu,s,r=_iv(y,v,tau)
        if opts['interval']=="mkh":
            s*=math.sqrt(max(1.,r/df))
            h=_quant(opts,df)*s
        else:
            h=_quant(opts)*s
        rows.append([label,tau,mu,s,mu-h,mu+h])
    return _table(zh,("DerSimonian–Laird (DL), Hedges (HE) and Paule–Mandel (PM) random-effects estimates.",
                      "采用 DerSimonian–Laird（DL）、Hedges（HE）和 Paule–Mandel（PM）估计研究间方差。"),
                  ("Estimator|τ²|Effect|SE|Low|High","估计方法|τ²|合并效应|标准误|下限|上限"),rows,
                  ("Each method uses the same studies. Specify the primary estimator before examining the results.",
                   "三种方法使用同一组研究，请在查看结果前确定主要估计方法。"))


def _wls(y,t,p,zh):
    """Intercept and slope from centred weighted least squares with residual scale."""
    w=p**2
    mean=np.average(t,weights=w)
    dx=t-mean
    _check(abs(dx).max()>1e-9*abs(t).max(),zh,
           "Study precision must vary across studies.", "各项研究的精度需要有足够差异。")
    z=y-y[0]
    ym=np.average(z,weights=w)
    dz=z-ym
    ss=np.dot(w,dx*dx)
    slope=np.dot(w*dx,dz)/ss
    rss=np.dot(w,(dz-slope*dx)**2)
    _check(rss>1e-24*np.dot(w,dz*dz),zh,
           "Residual variation is too small for an asymmetry test.", "残差变异过小，无法检验不对称性。")
    s=math.sqrt(rss/(len(y)-2))
    return ((y[0]+ym-mean*slope,s*math.sqrt(1/w.sum()+mean**2/ss)),
            (slope,s/math.sqrt(ss)))


def _coeff(label,pair,df,opts):
    b,s=pair
    h=_quant(opts,df)*s
    return [label,b,s,b-h,b+h,_p(2*stats.t.sf(abs(b/s),df))]


@register("meta_egger",3,"Egger regression test","Egger 回归检验",
          "Examine funnel asymmetry through the intercept of a precision regression.",
          "通过精度回归的截距检查漏斗图不对称性。",
          _Y+" Use 10–200 studies with varying precision.",_YZ+" 需 10 至 200 项精度不同的研究。",
          _BIAS,"funnel small study effects publication bias 发表偏倚 小样本效应",options=[_CI])
def egger(x,zh,opts):
    y,se=_studies(x,zh,10)
    intercept,slope=_wls(y/se,1/se,np.ones(len(x)),zh)
    df=len(x)-2
    rows=[_coeff("截距" if zh else "Intercept",intercept,df,opts),
          _coeff("斜率" if zh else "Slope",slope,df,opts)]
    return _table(zh,("Standard normal deviate regressed on precision. Two-sided t tests use k − 2 degrees of freedom.",
                      "用标准正态离差对精度做回归，双侧 t 检验采用 k − 2 个自由度。"),
                  ("Term|Estimate|SE|Low|High|p","系数|估计值|标准误|下限|上限|p"),rows,
                  ("An intercept away from zero may also reflect heterogeneity or dependence of an effect on its SE.",
                   "截距偏离零也可能源于异质性或效应估计与其标准误之间的关联。"))


@register("meta_begg",3,"Begg–Mazumdar rank test","Begg–Mazumdar 秩相关检验",
          "Assess small-study effects through the ranks of standardized residuals and variances.",
          "通过标准化残差和抽样方差的秩相关性评估小样本效应。",
          _Y+" Use 10–200 independent studies.",_YZ+" 需 10 至 200 项独立研究。",
          _BIAS,"funnel Kendall tau publication bias 漏斗图 发表偏倚",
          options=[("kendall","Kendall p-value","Kendall 检验方法","auto",
                    [("auto","Automatic","自动"),("exact","Exact, no ties","精确法，要求无并列秩"),
                     ("asymptotic","Normal approximation","正态近似")])])
def begg(x,zh,opts):
    y,se=_studies(x,zh,10)
    v=se**2
    z=y-y[0]
    mean,s,_=_iv(z,v)
    _check((v>s*s).all(),zh,"One study dominates the weights. Review the SEs.",
           "单项研究的权重过高，请核查标准误。")
    r=(z-mean)/np.sqrt(v-s*s)
    sizes=[len(np.unique(a)) for a in (r,v)]
    _check(min(sizes)>1,zh,"Both study variances and residual ranks must vary.",
           "研究间抽样方差和残差的秩均须有变异。")
    _check(opts["kendall"]!="exact" or min(sizes)==len(x),zh,
           "Exact testing requires untied ranks.", "精确检验要求无并列秩。")
    tau,p=stats.kendalltau(r,v,method=opts["kendall"])
    return _table(zh,("Kendall τ-b of adjusted standardized residuals and sampling variance. Two-sided test.",
                      "对校正的标准化残差与抽样方差计算 Kendall τ-b，采用双侧检验。"),
                  ("Studies|Distinct variances|τ-b|p","研究数|方差取值数|τ-b|p"),
                  [[len(x),sizes[1],tau,_p(p)]],
                  ("An association with study precision has several possible causes. Inspect heterogeneity and design differences.",
                   "与研究精度相关的现象可能有多种成因，请结合异质性与设计差异解读。"))


@register("meta_pet_peese",3,"PET and PEESE extrapolation","PET 与 PEESE 外推",
          "Compare two estimates extrapolated to zero sampling error.",
          "比较两种模型在抽样误差趋于零时的外推结果。",
          _Y+" Use 10–200 studies with a spread of SEs.",_YZ+" 需 10 至 200 项标准误有差异的研究。",
          _BIAS,"publication bias sensitivity meta analysis 小样本效应 发表偏倚",options=[_CI])
def pet_peese(x,zh,opts):
    y,se=_studies(x,zh,10)
    df=len(x)-2
    rows=[]
    for label,t in (("PET",se),("PEESE",se**2)):
        intercept,_=_wls(y,t,1/se,zh)
        rows.append(_coeff(label,intercept,df,opts))
    return _table(zh,("Weighted regression of effects on SE (PET) or variance (PEESE). Both use inverse-variance weights.",
                      "以标准误（PET）或方差（PEESE）为自变量拟合效应量回归，均采用逆方差权重。"),
                  ("Model|Intercept|SE|Low|High|p","模型|截距|标准误|下限|上限|p"),rows,
                  ("Treat both intercepts as sensitivity analyses. Extrapolation depends on the chosen functional form.",
                   "两种截距均用于敏感性分析。外推结果取决于所选函数形式。"))


@register("meta_combine_p",2,"Combine independent p-values","合并独立检验的 p 值",
          "Evaluate a global null with Fisher’s or weighted Stouffer’s method.",
          "用 Fisher 法或加权 Stouffer 法检验联合原假设。",
          "Two to 200 independent p-values strictly between 0 and 1. Weighted Stouffer requires a second column of positive weights.",
          "输入 2 至 200 个严格介于 0 与 1 之间的独立 p 值。加权 Stouffer 法需另加一列正权重。",
          "0.043,1\n0.36,1.5\n0.08,2\n0.12,1.2","omnibus significance 元分析 联合检验",
          options=[("test","Combination method","合并方法","stouffer",
                    [("stouffer","Weighted Stouffer","加权 Stouffer 法"),("fisher","Fisher, first column only","Fisher 法，仅用首列")])])
def combine_p(x,zh,opts):
    weighted=opts["test"]=="stouffer"
    _shape(x,zh,2 if weighted or x.shape[1]==2 else 1,2)
    p=x[:,0]
    _check(np.all((p>0)&(p<1)),zh,"Use unrounded p-values strictly between zero and one.",
           "请输入严格介于零与一之间的未舍入 p 值。")
    kwargs={}
    if weighted:
        _scale(x[:,1],zh)
        kwargs=dict(weights=x[:,1])
    stat,prob=stats.combine_pvalues(p,method=opts["test"],**kwargs)
    return _table(zh,("Combination of continuous p-values under independent null tests.",
                      "在原假设下，合并来自独立检验的连续型 p 值。"),
                  ("Tests|Statistic|Value|Combined p","检验数|统计量|数值|合并 p 值"),
                  [[len(x),"Z" if weighted else "χ²",stat,_p(prob)]],
                  ("For directional Stouffer analyses use one-sided p-values with aligned directions and prespecified weights.",
                   "有方向的 Stouffer 分析应使用方向统一的单侧 p 值和预先指定的权重。"))


@register("meta_bucher",3,"Anchored indirect comparison","基于共同对照的间接比较",
          "Estimate the A versus B contrast from independent A versus C and B versus C evidence.",
          "根据相互独立的 A 对 C 和 B 对 C 证据，间接估计 A 与 B 的差异。",
          "Per row enter effect A vs C, SE, effect B vs C, SE. For ratios use natural logs and log SEs.",
          "每行依次输入 A 对 C 的效应、标准误、B 对 C 的效应、标准误。比值类数据请使用自然对数及其对数标准误。",
          "-0.31,0.13,-0.12,0.11\n-0.23,0.09,-0.05,0.08","Bucher network meta-analysis indirect treatment comparison 网状",
          options=[_DIRECTION,_CI,("scale","Input scale","输入尺度","log",
                                  [("log","Natural log ratios","自然对数比值"),("linear","Differences","差值")])])
def bucher(x,zh,opts):
    _shape(x,zh,4)
    a,s,b,t=x.T
    _scale(x[:,[1,3]],zh)
    diff=(a-b)*(1 if opts['direction']=='ab' else -1)
    se=np.hypot(s,t)
    ratio=opts["scale"]=="log"
    rows=[]
    for j,(est,err) in enumerate(zip(diff,se),1):
        h=_quant(opts)*err
        values=_log_interval(est,err,zh,opts)[:3] if ratio else [est,est-h,est+h]
        rows.append([j,*values,err])
    return _table(zh, ("Bucher contrast with independent sources. Sampling variances add.",
                       "Bucher 间接比较，独立证据来源的抽样方差相加。"),
                  (("Row|Ratio|Low|High|Log SE","行号|比值|下限|上限|对数标准误") if ratio else
                   ("Row|Difference|Low|High|SE","行号|差值|下限|上限|标准误")),rows,
                  ("Requires comparable effect modifiers and a common comparator. Shared study arms invalidate independence.",
                   "效应修饰因素的分布应可比，且对照应一致。两份证据若共用研究臂，独立性假设不成立。"))


@register("meta_correlated",3,"Correlated effects within studies","研究内相关效应合并",
          "Account for dependence when studies contribute multiple estimates of the same effect.",
          "单项研究报告同一效应的多项估计时，按设定的相关性调整权重。",
          "Enter effect, positive SE and integer study code. Use 2–200 estimates, with at most 30 per study.",
          "每行输入效应、正标准误和整数研究编码。输入 2 至 200 项估计，每项研究最多 30 个估计。",
          "0.2,0.1,1\n0.15,0.11,1\n0.14,0.12,2\n0.32,0.17,3\n0.28,0.19,3",
          "GLS multivariate dependent outcomes dependence repeated endpoints 多结局 广义最小二乘",
          options=[_CI,("rho","Within-study correlation","研究内相关系数",.5,(-.99,.99))])
def correlated(x,zh,opts):
    y,se=_studies(x,zh,2,3)
    code=x[:,2]
    _counts(code,zh)
    rho=opts['rho']
    groups,counts=np.unique(code,return_counts=True)
    _check(2<=counts.max()<=30,zh,"Include repeated estimates with at most 30 per study.",
           "应包含至少一项有重复估计的研究，每项研究最多 30 个估计。")
    _check(1+(counts.max()-1)*rho>1e-7,zh,
           "Increase the correlation to keep every covariance matrix positive definite.",
           "请增大相关系数，以保证各研究的协方差矩阵正定。")
    # Analytic inverse of the compound-symmetric correlation matrix.
    weights=np.empty_like(y,dtype=float)
    for grp,n in zip(groups,counts):
        mask=code==grp
        p=1/se[mask]
        weights[mask]=p*(p-rho*p.sum()/(1+(n-1)*rho))/(1-rho)
    _check(weights.sum()>0,zh,"Check the assumed covariance.", "请检查假设的协方差结构。")
    s=1/math.sqrt(weights.sum())
    mu=y[0]+np.dot(y-y[0],weights)/weights.sum()
    h=_quant(opts)*s
    return _table(zh,("Common-effect generalized least squares with equal pairwise correlations inside each study.",
                      "共同效应广义最小二乘法，假设同一研究内任意两个估计间的相关系数相同。"),
                  ("Studies|Estimates|Effect|SE|Low|High|Negative weights",
                   "研究数|估计数|效应|标准误|下限|上限|负权重数"),
                  [[len(groups),len(y),mu,s,mu-h,mu+h,int((weights<0).sum())]],
                  ("Vary the correlation assumption. Unequal precision and high correlation can give negative weights.",
                   "建议改变相关系数做敏感性分析。精度不同且相关性高时可能出现负权重。"))


@register("meta_bayes",3,"Bayesian synthesis with known τ","给定 τ 的贝叶斯合并",
          "Update a normal prior and estimate the probability of exceeding a chosen effect.",
          "更新正态先验，估计总体平均效应超过给定阈值的后验概率。",
          _Y+" Specify the prior and a fixed between-study SD on the effect scale.",
          _YZ+" 在效应尺度上指定先验参数和固定的研究间标准差。",
          _SAMPLE,"normal normal conjugate posterior prior credibility Bayesian 正态共轭 后验概率",
          options=[("prior","Prior mean","先验均值",0.,(-1e6,1e6)),
                   ("prior_sd","Prior SD","先验标准差",.5,(1e-6,1e6)),
                   ("tau","Between-study SD τ","研究间标准差 τ",.1,(0.,1e6)),
                   ("threshold","Effect threshold","效应阈值",0.,(-1e6,1e6)),
                   ("mass","Credible mass (%)","可信区间概率（%）",95.,(80,99.9))])
def bayes(x,zh,opts):
    y,se=_studies(x,zh)
    m=opts["prior"]
    prior_w=1/opts['prior_sd']**2
    w=1/(se**2+opts['tau']**2)
    total=w.sum()+prior_w
    mu=math.fsum([m*prior_w,*list(w*y)])/total
    s=1/math.sqrt(total)
    h=s*stats.norm.isf((100-opts['mass'])/200)
    p=stats.norm.sf((opts['threshold']-mu)/s)
    return _table(zh,("Conjugate normal posterior for the mean effect with fixed heterogeneity and equal-tail limits.",
                      "给定异质性，总体平均效应采用正态共轭后验及等尾可信区间。"),
                  ("Posterior mean|Posterior SD|Low|High|Prior weight|Pr(mean > threshold)",
                   "后验均值|后验标准差|下限|上限|先验权重|均值超过阈值的概率"),
                  [[mu,s,mu-h,mu+h,prior_w/total,_p(p)]],
                  ("Use a prior independent of these observations. Vary the prior and τ to examine sensitivity.",
                   "先验应独立于当前观测数据。请改变先验和 τ 评估敏感性。"))
