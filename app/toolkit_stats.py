"""Core exploratory statistics and comparisons. No row labels are exported."""
import math

import numpy as np
from scipy import stats

from methods import fmt
from toolkit_common import registry

TOOLS = {}
register = registry(TOOLS)
CI = ('confidence', 'Confidence level (fraction)', '置信水平（小数）', .95, (.80, .999))
SIDE = ('side', 'Alternative', '备择假设', 'two-sided', [
    ('two-sided', 'Two-sided', '双侧'), ('less', 'Lower', '小于'), ('greater', 'Higher', '大于')])
CENTER = ('null_value', 'Reference value', '参考值', 0, (-1e12, 1e12))
S = '3\n5\n4\n6\n8\n3\n7\n9\n4\n6\n10\n8'
P = '2,4\n4,6\n8,7\n3,5\n6,9\n1,5\n5,11\n7,8\n10,8\n9,12'
G = '1,7\n1,6\n1,9\n1,4\n1,10\n2,12\n2,9\n2,11\n2,8\n2,13\n3,5\n3,4\n3,7\n3,8\n3,3'
V = G + '\n1,8\n1,9\n1,16\n1,5\n1,8\n2,7\n2,15\n2,14\n2,7\n2,8\n3,6\n3,4\n3,5\n3,7\n3,9'
R = '2,4,6\n4,7,5\n8,7,6\n3,5,4\n6,9,8\n1,5,4\n5,11,7\n7,8,6\n10,8,12\n9,12,10'
GROUP = ('Group code, measurement. Independent rows, 2–12 numeric groups and ≥3 values per group.',
         '组别编号、测量值。每行一个独立观测，组别用数字编码，2 至 12 组，每组至少 3 个值。')
REPEAT = ('One complete row per person. Use 3–20 matched conditions in a consistent order and at least five people.',
          '每人一行，按固定次序填写 3 至 20 个配对条件下的测量值。至少 5 人，每人资料完整。')
CORR = ('scale', 'Association scale', '相关性尺度', 'raw', [
    ('raw', 'Pearson · values', 'Pearson · 原始值'), ('rank', 'Spearman · ranks', 'Spearman · 秩次')])


def _t(zh):
    return lambda en, cn: cn if zh else en


def _need(ok, zh, en, cn):
    if not ok:
        raise ValueError(cn if zh else en)


def _cols(x, zh, lo, hi, n=1):
    size = str(lo) if lo == hi else f'{lo}–{hi}'
    _need(lo <= x.shape[1] <= hi and len(x) >= n, zh,
          f'Use {size} columns and at least {n} rows.', f'请输入 {size} 列，至少 {n} 行。')


def _vary(x, zh):
    _need(np.ptp(x, axis=0).min() > 0, zh, 'Use data with variation in each input.',
          '每列输入都须有变异。')


def _unit_columns(x):
    # Remove the offset before centering so small differences survive large baselines.
    # Call only after checking that every column varies.
    return (x-x[0])/np.ptp(x,axis=0)


def _counts(x, zh):
    _need(np.all((x >= 0) & (x == np.floor(x))) and x.sum() <= 1e9, zh,
          'Use whole nonnegative counts totalling at most one billion.', '请用非负整数计数，合计不超过十亿。')


def _rows(a):
    return [[fmt(c) if not isinstance(c, str) else c for c in row] for row in a]


def _positive(v, zh):
    _need(math.isfinite(v) and v > 0, zh,
          'The variance or denominator is zero. Check constant or redundant inputs.',
          '方差或分母为零，请核对是否有常量或重复信息。')


@register('stat_summary', 1, 'Distribution summary', '分布与离散程度',
          'Compare the mean and median with robust measures of spread.', '并列查看均值、中位数和稳健离散指标。',
          'One numeric column per measure. Use 2 or more rows and up to 24 columns in common units per column.',
          '每列一项指标，同一列使用相同单位。至少两行，最多 24 列。', R, 'IQR MAD descriptive quartiles 描述性统计 四分位数',
          options=[('quantiles','Quartile rule','四分位数算法','linear',[
              ('linear','Linear interpolation','线性插值'),('median_unbiased','Median unbiased','中位数无偏法'),
              ('inverted_cdf','Empirical inverse CDF','经验分布反函数')])])
def summary(x, zh, o):
    t = _t(zh)
    _cols(x, zh, 1, 24, 2)
    q = np.quantile(x, [.25, .5, .75], axis=0, method=o['quantiles'])
    centred = x-x[0]
    mad = stats.median_abs_deviation(centred, axis=0)
    values = [[str(i+1), str(len(a)), a.mean(), centred[:,i].std(ddof=1), a.min(), *q[:, i], a.max(),
               q[2,i]-q[0,i], mad[i]] for i, a in enumerate(x.T)]
    return (t('Column summaries with sample SD and unscaled median absolute deviation.',
              '逐列计算样本标准差与未缩放的中位绝对偏差。'),
            t(['Column','n','Mean','SD','Min','Q1','Median','Q3','Max','IQR','MAD'],
              ['列序','例数','均值','标准差','最小值','下四分位数','中位数','上四分位数','最大值','四分位距','中位绝对偏差']),
            _rows(values), t('Inspect the range and skew before choosing a location summary.',
                             '先检查取值范围与偏态，再选择合适的集中趋势指标。'))


@register('stat_binomial', 1, 'Single proportion', '单组率与区间估计',
          'Estimate a binomial proportion and test a specified probability.', '估计单组二项比例，并检验指定概率。',
          'Events, total. One row per independent sample. Up to 60 rows. No weights.',
          '事件数、总数。每行一个独立样本，最多 60 行。请勿使用加权计数。','0,25\n12,50\n20,40','Wilson Clopper Pearson binomial exact 二项检验',
          options=[CI, ('p0','Null probability','原假设概率',.5,(0,1)),
                   ('interval','Interval method','区间算法','wilson',[
                       ('wilson','Wilson score','Wilson 得分法'), ('exact','Clopper–Pearson','精确法'),
                       ('wilsoncc','Continuity-corrected Wilson','连续性校正 Wilson 法')])])
def binomial(x, zh, o):
    t = _t(zh)
    _cols(x, zh, 2, 2)
    _counts(x, zh)
    _need(len(x)<=60 and np.all((x[:,1]>0)&(x[:,0]<=x[:,1])), zh,
          'Use at most 60 samples. Require events ≤ positive total.', '最多 60 个样本，事件数不得超过正的总数。')
    rows = []
    for a,b in x.astype(int):
        out = stats.binomtest(a,b,o['p0'])
        ci = out.proportion_ci(o['confidence'],method=o['interval'])
        rows.append([str(a),str(b),out.statistic,ci.low,ci.high,out.pvalue])
    return (t('Two-sided exact binomial test with a separate two-sided interval.',
              '双侧精确二项检验，置信区间按所选方法独立计算。'),
            t(['Events','Total','Proportion','Lower','Upper','Exact p'],['事件数','总数','比例','下限','上限','精确 p 值']),
            _rows(rows),t('Treat each row separately. Intervals are pointwise and tests are unadjusted.',
                          '逐行解释，区间为单组区间，检验未校正多重比较。'))


@register('stat_one_t',1,'One-sample t test','单样本 t 检验',
          'Estimate the mean departure from a reference value.', '估计样本均值相对预设值的偏离程度。',
          'Enter one continuous measurement per independent unit, at least three rows.',
          '每行填写一个独立观察单位的连续测量值，至少 3 行。', S, 'student t mean 单组均值',options=[CENTER,SIDE,CI])
def one_t(x,zh,o):
    t = _t(zh)
    _cols(x,zh,1,1,3)
    a=x[:,0]
    _vary(a,zh)
    n=len(a)
    shifted=a-a[0]
    se=stats.sem(shifted)
    _positive(se,zh)
    mean=a[0]+shifted.mean()
    delta=shifted.mean()-(o['null_value']-a[0])
    h=se*stats.t.ppf((1+o['confidence'])/2,n-1)
    test=stats.ttest_1samp(shifted,o['null_value']-a[0],alternative=o['side'])
    return (t('One-sample t inference. The interval always covers the mean difference on both sides.',
              '单样本 t 推断，均值与参考值之差始终报告双侧区间。'),
            t(['n','Mean','Difference','Lower','Upper','t','df','p'],['例数','均值','差值','下限','上限','t','自由度','p 值']),
            _rows([[str(n),mean,delta,delta-h,delta+h,test.statistic,str(n-1),test.pvalue]]),
            t('Assume independent units and approximate normality of the sample mean. Set the direction before analysis.',
              '要求观测独立，样本均值近似正态。检验方向应事先确定。'))


@register('stat_signed',2,'Wilcoxon signed ranks','Wilcoxon 配对符号秩检验',
          'Compare paired measurements with an explicit rule for zero differences.', '比较配对资料，明确零差值的处理规则。',
          'Before, after. Enter at least five complete pairs with a common measurement precision.',
          '测量前、测量后。至少 5 对完整数据，各列精度一致。',P,'signed rank 非参数 配对 秩和',
          options=[SIDE,('zero','Zero differences','零差值处理','wilcox',[
              ('wilcox','Discard before ranking','排秩前剔除'),('pratt','Pratt · include in ranking','Pratt · 参与排秩'),
              ('zsplit','Split ranks equally','零差秩均分')]),
              ('digits','Round differences to decimals','差值保留小数位数','6',[(str(i),str(i),str(i))for i in range(13)])])
def signed(x,zh,o):
    t=_t(zh)
    _cols(x,zh,2,2,5)
    a=np.round(x[:,1]-x[:,0],int(o['digits']))
    _need(np.count_nonzero(a)>=3,zh,'At least three differences must be nonzero.','至少需要 3 个非零差值。')
    exact=not np.any(a==0) and len(np.unique(abs(a)))==len(a) and len(a)<=50
    r=stats.wilcoxon(a,alternative=o['side'],zero_method=o['zero'],method='exact' if exact else 'asymptotic')
    return (t('After − before. ','后测减前测。')+(t('Exact signed-rank distribution.','精确符号秩分布。') if exact else
             t('Normal approximation with tie handling.','使用考虑并列秩的正态近似。')),
            t(['Pairs','Zeros','Median change','W','p'],['配对数','零差值','变化中位数','W','p 值']),
            _rows([[str(len(a)),str(np.sum(a==0)),np.median(a),r.statistic,r.pvalue]]),
            t('Assume symmetric paired differences. With few nonzero differences, approximate p-values can be unstable.',
              '假定差值分布对称。非零差值较少时，近似 p 值可能不稳定。'))


@register('stat_normal',1,'Normality assessment','正态性检验',
          'Check distribution shape before choosing a model for continuous data.', '结合偏度和峰度检查连续数据的分布形态。',
          'One value or model residual per line. Use 3–5,000 values, or ≥20 for the omnibus test.',
          '每行一个测量值或模型残差，共 3 至 5000 个。综合检验至少 20 个。',S+'\n'+S,'Shapiro Wilk DAgostino skew kurtosis 偏度 峰度',
          options=[('test','Test','检验方法','sw',[('sw','Shapiro–Wilk','Shapiro–Wilk'),
                                               ('dp','D’Agostino–Pearson','D’Agostino–Pearson')])])
def normal(x,zh,o):
    t=_t(zh)
    sw=o['test']=='sw'
    _cols(x,zh,1,1,3 if sw else 20)
    _need(len(x)<=5000,zh,'At most 5,000 values.','最多 5000 个观测值。')
    a=x[:,0]
    _vary(a,zh)
    a=(a-a.min())/np.ptp(a)
    if sw:
        statistic,p=stats.shapiro(a)
    else:
        # At exactly zero skewness the skew transformation is zero by continuity.
        # SciPy 1.17.1 substitutes a nonzero term at this point.
        skew_z=0. if abs(stats.skew(a))<=1e-14 else stats.skewtest(a).statistic
        statistic=skew_z**2+stats.kurtosistest(a).statistic**2
        p=stats.chi2.sf(statistic,2)
    return (t('Shape diagnostics with bias-corrected skewness and excess kurtosis.',
              '分布形态诊断，报告偏度和超额峰度的偏差校正估计。'),
            t(['n','Skew','Excess kurtosis'],['例数','偏度','超额峰度'])+['W' if sw else 'K²','p'],
            _rows([[str(len(a)),stats.skew(a,bias=False),stats.kurtosis(a,bias=False) if len(a)>3 else '—',statistic,p]]),
            t('A large p-value does not establish normality. Inspect tails and outliers. Corrected kurtosis requires four values.',
              '较大的 p 值不能证明正态性，请检查尾部与异常值。校正峰度至少需要四个观测。'))


@register('stat_corr',1,'Correlation and concordance','相关性与秩相关',
          'Measure linear or monotonic association in paired variables.', '比较两个数值变量的线性或单调相关。',
          'X, Y. One independent pair per row. Use at least five pairs and avoid constant variables.',
          '变量 X、变量 Y。每行一对，至少 5 对，各列均应有变异。',P,'Pearson Spearman Kendall tau b 相关系数',
          options=[('method','Coefficient','相关系数','pearson',[
              ('pearson','Pearson r','Pearson 相关'),('spearman','Spearman ρ','Spearman 秩相关'),
              ('kendall','Kendall τ-b','Kendall τ-b')]),SIDE])
def corr(x,zh,o):
    t=_t(zh)
    _cols(x,zh,2,2,5)
    _vary(x,zh)
    fn={'pearson':stats.pearsonr,'spearman':stats.spearmanr,'kendall':stats.kendalltau}[o['method']]
    values=_unit_columns(x) if o['method']=='pearson' else x
    r=fn(*values.T,alternative=o['side'])
    return (t('Pairwise association against zero. Rank tests account for ties.',
              '以相关系数为零作为原假设。秩相关方法处理并列值。'),
            t(['Pairs','Coefficient','p'],['配对数','相关系数','p 值']),
            _rows([[str(len(x)),r.statistic,r.pvalue]]),
            t('Check nonlinearity and clustering. The Spearman p-value is approximate, especially in small samples.',
              '请核对非线性与聚类情况。Spearman 的 p 值为近似结果，小样本尤其需谨慎。'))


@register('stat_partial',3,'Partial correlation','偏相关分析',
          'Assess residual association after accounting for specified covariates.', '控制预先指定的协变量后，估计两个指标间的剩余相关。',
          'X, Y, then 1–12 numeric covariates. Use independent rows with more people than columns plus one.',
          '前两列为 X、Y，其后填 1 至 12 个数值协变量。独立观测数须大于列数加一。',R,
          'residual adjustment partial spearman 协变量 残差',options=[CORR,SIDE])
def partial(x,zh,o):
    t=_t(zh)
    _cols(x,zh,3,14,x.shape[1]+2)
    _vary(x,zh)
    z=stats.rankdata(x,axis=0) if o['scale']=='rank' else _unit_columns(x)
    z=(z-z.mean(axis=0))/z.std(axis=0)
    _need(np.linalg.cond(z)<1e8,zh,'Remove redundant or collinear columns.','请去除冗余或共线的变量。')
    a=z[:,2:]
    u=z[:,:2]-a@np.linalg.lstsq(a,z[:,:2],rcond=None)[0]
    r=float(np.corrcoef(u.T)[0,1])
    df=len(z)-z.shape[1]
    _positive(1-r*r,zh)
    s=r*math.sqrt(df/(1-r*r))
    p={'two-sided':2*stats.t.sf(abs(s),df),'greater':stats.t.sf(s,df),'less':stats.t.cdf(s,df)}[o['side']]
    return (t('Residual correlation after regressing both measures on the remaining columns and an intercept.',
              '分别将前两列对其余协变量及截距进行回归，再计算残差相关。'),
            t(['Partial r','t','df','p'],['偏相关系数','t','自由度','p 值']),_rows([[r,s,str(df),p]]),
            t('The t reference assumes multivariate normal observations and is approximate for ranks. Adjustment alone cannot establish causality.',
              't 参考分布假定多元正态，秩变换后的结果为近似值。调整协变量本身不能确立因果关系。'))


VARIANCE=('variance','Variance assumption','方差假设','unequal',[
    ('unequal','Allow unequal variances','允许方差不齐'),('equal','Assume equal variances','假定方差齐性')])
ALPHA=('alpha','Significance level','显著性水平',.05,(.001,.20))


def _groups(x,zh,maximum=12):
    _cols(x,zh,2,2,6)
    labels,counts=np.unique(x[:,0],return_counts=True)
    _need(2<=len(labels)<=maximum and min(counts)>=3,zh,
          f'Use 2–{maximum} groups with at least three observations each.',
          f'请使用 2 至 {maximum} 组，每组至少 3 个观测。')
    return [x[x[:,0]==k,1] for k in labels]


@register('stat_anova',2,'One-way ANOVA','单因素方差分析',
          'Test equality of group means using classical or Welch inference.', '比较多组均值，按方差假设切换经典法与 Welch 法。',
          *GROUP,G,'方差分析 组间均值 Welch ANOVA',options=[VARIANCE])
def anova(x,zh,o):
    t=_t(zh)
    a=_groups(x,zh)
    equal=o['variance']=='equal'
    k=len(a)
    shifted=[v-v[0] for v in a]
    variances=np.array([np.var(v,ddof=1) for v in shifted])
    _positive(variances.sum() if equal else variances.min(),zh)
    n=np.array(list(map(len,a)))
    means=np.array([(v[0]-a[0][0])+u.mean() for v,u in zip(a,shifted)])
    df2=len(x)-k
    if equal:
        # Computing within-group SS directly avoids subtracting nearly equal totals.
        between=np.dot(n,(means-np.average(means,weights=n))**2)
        within=np.dot(n-1,variances)
        f=(between/(k-1))/(within/df2)
    else:
        w=n/variances
        term=np.sum((1-w/w.sum())**2/(n-1))/(k*k-1)
        df2=1/(3*term)
        numerator=np.dot(w,(means-np.average(means,weights=w))**2)/(k-1)
        f=numerator/(1+2*(k-2)*term)
    _need(np.isfinite(f),zh,'Rescale the measurements and check within-group variation.',
          '请调整测量单位并检查组内变异。')
    return (t('Classical pooled-variance ANOVA.','经典合并方差分析。') if equal else
            t('Welch test with approximate denominator degrees of freedom.','Welch 检验，使用近似分母自由度。'),
            t(['Groups','F','df 1','df 2','p'],['组数','F','分子自由度','分母自由度','p 值']),
            _rows([[str(k),f,str(k-1),df2,stats.f.sf(f,k-1,df2)]]),
            t('A global result does not identify which groups differ. For pairs, match the variance assumption in the post hoc analysis.',
              '总体检验不能确定哪些组有差异。进行两两比较时，应沿用相同的方差假设。'))


@register('stat_variance',1,'Equality of variances','方差齐性检验',
          'Compare within-group spread around the mean, median or trimmed mean.', '以均值、中位数或截尾均值为中心，比较各组离散程度。',
          *GROUP,V,'Levene Brown Forsythe 方差齐性',options=[
              ('centre','Group centre','各组中心','median',[('median','Brown–Forsythe · median','Brown–Forsythe 中位数'),
               ('mean','Levene · mean','Levene 均值'),('trimmed','10% trimmed mean','双端各截尾 10% 的均值')])])
def variance(x,zh,o):
    t=_t(zh);a=_groups(x,zh)
    trim=o['centre']=='trimmed'
    if trim:
        _need(min(map(len,a))>=10,zh,'Use ≥10 per group for trimming.','截尾时每组至少需要 10 个观测。')
    with np.errstate(divide='ignore',invalid='ignore'):
        r=stats.levene(*(v-v[0] for v in a),center=o['centre'],proportiontocut=.1)
    _need(np.isfinite(r.statistic) and np.isfinite(r.pvalue),zh,
          'Absolute deviations need within-group variation. Check the observations and chosen centre.',
          '绝对偏差须有组内变异。请检查观测值和所选中心。')
    # SciPy 1.17.1 trims the centre only. Every observation supplies a deviation.
    n=len(x)
    method=t('Analysis of absolute deviations from each group centre.','比较各组观测到本组中心的绝对偏差。')
    if trim:
        method+=t(' Trim 10% per tail for the centre and retain all deviations.',
                  '各端截尾 10% 计算中心，全部观测均参与绝对偏差分析。')
    return (method,
            t(['F','df 1','df 2','p'],['F','分子自由度','分母自由度','p 值']),
            _rows([[r.statistic,str(len(a)-1),str(n-len(a)),r.pvalue]]),
            t('A median centre reduces sensitivity to extreme values. Consider the size of variance differences alongside p.',
              '采用中位数可降低极端值影响。请同时检查方差差异的大小。'))


@register('stat_posthoc',2,'Pairwise mean comparisons','多组均值的事后比较',
          'Compare every pair with family-wise intervals and adjusted p-values.', '对所有组对估计同时置信区间与校正 p 值。',
          'Group code, measurement. Use 2–6 groups, ≥3 independent rows per group. Group numbers follow ascending code order.',
          '组别编号、测量值。2 至 6 组，每组至少 3 个独立观测。组序按原编号由小到大排列。',
          G,'Tukey Kramer Games Howell post hoc 多重比较',options=[VARIANCE,CI])
def posthoc(x,zh,o):
    t=_t(zh);a=_groups(x,zh,6)
    a=[v-a[0][0] for v in a]
    _positive(min(np.var(v)for v in a),zh)
    equal=o['variance']=='equal'
    r=stats.tukey_hsd(*a,equal_var=equal)
    ci=r.confidence_interval(o['confidence'])
    rows=[[str(i+1),str(j+1),r.statistic[i,j],ci.low[i,j],ci.high[i,j],r.pvalue[i,j]]
          for i in range(len(a)) for j in range(i+1,len(a))]
    return (t('Tukey–Kramer simultaneous comparisons.','Tukey–Kramer 同时比较。') if equal else
            t('Games–Howell simultaneous comparisons.','Games–Howell 同时比较。'),
            t(['Group i','Group j','Mean i − j','Lower','Upper','Adjusted p'],['组序 i','组序 j','均值 i − j','下限','上限','校正 p 值']),
            _rows(rows),t('Groups are numbered by ascending numeric code. Intervals address the family of all pairwise differences.',
                          '按数字编码升序从 1 编号。区间针对本次全部组间两两均值差。'))


@register('stat_kw',2,'Kruskal–Wallis test','Kruskal–Wallis 多组秩检验',
          'Compare independent groups using ranks and a rank effect size.', '以秩比较多组独立样本并估计秩效应量。',
          *GROUP,G,'nonparametric independent ranks 非参数 多组',options=[
              ('effect','Effect measure','效应量','epsilon',[('epsilon','H / (n − 1)','H / (n − 1)'),
                                                          ('eta','(H − k + 1) / (n − k)','(H − k + 1) / (n − k)')])])
def kw(x,zh,o):
    t=_t(zh);a=_groups(x,zh)
    _vary(x[:,1],zh)
    h,p=stats.kruskal(*a); k=len(a);n=len(x)
    effect=h/(n-1) if o['effect']=='epsilon' else (h-k+1)/(n-k)
    return (t('Tie-corrected Kruskal–Wallis H. The selected effect is reported without truncation.',
              '使用并列秩校正的 H 统计量，所选效应量不截断。'),
            t(['H','df','Approx. p','Rank effect'],['H','自由度','近似 p 值','秩效应量']),
            _rows([[h,str(k-1),p,effect]]),t('For groups below five the approximation can be poor. A median contrast needs similarly shaped distributions.',
                                              '每组少于 5 人时近似可能较差。解释为中位数差异要求各组分布形状相似。'))


@register('stat_contingency',2,'Contingency table residuals','列联表残差诊断',
          'Locate departures from independence in a multi-category table.', '在多分类列联表中找出偏离独立性假设的单元格。',
          'Enter a 2–12 by 2–12 table of mutually exclusive cell counts. Exclude margins. Each person contributes one count.',
          '输入 2 至 12 行、2 至 12 列互斥单元格的计数。不含行列合计，每人只计一次。',
          '15,8,11\n6,17,13\n10,14,28','chi square independence Pearson G test 卡方 独立性',options=[
              ('metric','Test statistic','检验统计量','pearson',[('pearson','Pearson χ²','Pearson 卡方'),('log-likelihood','Likelihood ratio G²','似然比 G²')])])
def contingency(x,zh,o):
    t=_t(zh)
    _cols(x,zh,2,12,2)
    _counts(x,zh)
    _need(len(x)<=12 and min(x.sum(0))>0 and min(x.sum(1))>0,zh,
          'At most 12 rows. Every margin must be positive.','最多 12 行，行列边际合计均须为正。')
    value,p,df,expected=stats.chi2_contingency(x,correction=False,lambda_=o['metric'])
    res=(x-expected)/np.sqrt(expected*(1-x.sum(0)/x.sum())*(1-x.sum(1)[:,None]/x.sum()))
    cells=[[str(i+1),str(j+1),str(int(x[i,j])),expected[i,j],res[i,j]]for i,j in np.ndindex(x.shape)]
    return (t('Independence test without continuity correction. ','独立性检验，不作连续性校正。')+
            f'T = {fmt(value)}, df = {df}, p = {fmt(p)}.',
            t(['Row','Column','Observed','Expected','Adjusted residual'],['行','列','观察数','期望数','调整残差']),
            _rows(cells),t(f'{(expected<5).sum()} expected counts below five. Sparse tables can distort the approximation. Residuals are exploratory.',
                           f'有 {(expected<5).sum()} 个期望数低于 5。稀疏表可能影响近似，残差仅供探索。'))


@register('stat_gof',1,'Goodness of fit','分类分布拟合优度',
          'Check observed counts against a prespecified distribution.', '比较观察计数与预先设定的分类分布。',
          'Observed count, positive target weight. Use 2–100 categories. Weights are normalized. Do not fit them to the data.',
          '观察数、正的目标权重。2 至 100 类，权重自动归一化。目标分布须事先指定。','16,1\n8,1\n20,2',
          'goodness of fit chi-square 拟合优度',options=[
              ('metric','Discrepancy','偏离统计量','pearson',[('pearson','Pearson χ²','Pearson 卡方'),
                                                         ('log-likelihood','Likelihood ratio','似然比')])])
def gof(x,zh,o):
    t=_t(zh)
    _cols(x,zh,2,2,2)
    _counts(x[:,0],zh)
    n=x[:,0].sum()
    _need(len(x)<=100 and n>0 and x[:,1].min()>0,zh,'Use positive weights and nonzero total counts for up to 100 categories.',
          '最多 100 类，权重和计数总和均须为正。')
    expected=n*(x[:,1]/x[:,1].sum())
    r=stats.power_divergence(x[:,0],expected,lambda_=o['metric'])
    return (t('Fixed target distribution. ','给定目标分布。')+f'T = {fmt(r.statistic)}, df = {len(x)-1}, p = {fmt(r.pvalue)}.',
            t(['Category','Count','Expected','Pearson residual'],['类别序号','观察数','期望数','Pearson 残差']),
            _rows([[str(i+1),str(int(a)),e,(a-e)/math.sqrt(e)]for i,(a,e)in enumerate(zip(x[:,0],expected))]),
            t('Use mutually exclusive outcomes. Check small expected counts before interpreting asymptotic inference.',
              '各类应互斥，请检查低期望数对渐近检验的影响。'))


@register('stat_friedman',2,'Friedman repeated ranks','Friedman 重复测量秩检验',
          'Compare conditions within the same people using rank concordance.', '利用个体内秩次比较多个配对条件。',*REPEAT,R,
          'Kendall W 非参数 重复测量',options=[ALPHA])
def friedman(x,zh,o):
    t=_t(zh)
    _cols(x,zh,3,20,5)
    _positive(np.max(np.ptp(x,axis=1)),zh)
    r=stats.friedmanchisquare(*x.T)
    n,k=x.shape
    return (t('Friedman statistic with tie correction and Kendall W.','并列秩校正的 Friedman 统计量及 Kendall 协调系数。'),
            t(['χ²','df','Approx. p','Critical χ²','W'],['χ²','自由度','近似 p 值','临界 χ²','协调系数 W']),
            _rows([[r.statistic,str(k-1),r.pvalue,stats.chi2.isf(o['alpha'],k-1),r.statistic/(n*(k-1))]]),
            t('The chi-square approximation is coarse with few subjects or few conditions. Require independent participants.',
              '参加者人数或条件数较少时，卡方近似可能不精确。各参加者之间应相互独立。'))


@register('stat_cochran',2,'Cochran Q for paired proportions','Cochran Q 多组配对率检验',
          'Test marginal equality of repeated binary outcomes.', '比较多个时间点或配对条件下的二分类结局比例。',
          'Use 0 or 1. '+REPEAT[0],'用 0 或 1 编码。'+REPEAT[1],
          '0,1,1\n1,0,1\n0,0,1\n1,1,1\n0,0,1\n0,1,1\n1,1,0\n0,0,1\n0,1,0\n0,0,0','配对二分类 Q test',options=[ALPHA])
def paired_q(x,zh,o):
    t=_t(zh)
    _cols(x,zh,3,20,5)
    _need(np.isin(x,[0,1]).all(),zh,'Only 0 and 1 are permitted.','只能输入 0 或 1。')
    k=x.shape[1]
    a,b=x.sum(0),x.sum(1)
    den=b@(k-b)
    _positive(den,zh)
    q=(k-1)*(k*(a@a)-a.sum()**2)/den
    return (t('Cochran Q with the asymptotic chi-square reference distribution.','Cochran Q 统计量，以渐近卡方分布为参照。'),
            t(['Informative rows','Q','df','Approx. p','Critical Q'],['有变化的行数','Q','自由度','近似 p 值','临界 Q']),
            _rows([[str(np.sum((b>0)&(b<k))),q,str(k-1),stats.chi2.sf(q,k-1),stats.chi2.isf(o['alpha'],k-1)]]),
            t('Only rows with both outcomes inform the test. Few changing rows make this approximation unreliable.',
              '同一行中同时有两种结局才为检验提供信息。有变化的行数很少时，近似可能不可靠。'))

@register('stat_repeated',3,'Repeated-measures ANOVA','单因素重复测量方差分析',
          'Compare means across matched occasions and adjust for sphericity.', '比较配对时点间的均值，选择是否校正球形性。',*REPEAT,R,
          'within subjects Greenhouse Geisser 球形校正',options=[
              ('sphericity','Degrees of freedom','自由度校正','gg',[
                  ('gg','Greenhouse–Geisser','Greenhouse–Geisser 校正'),('raw','Assume sphericity','假定满足球形性')])])
def repeated(x,zh,o):
    t=_t(zh)
    _cols(x,zh,3,20,5)
    n,k=x.shape
    z=x-x[:,[0]]
    # Identical contrasts for every person give zero residual degrees of variation.
    shifted=z-z[0]
    _need(np.max(abs(shifted)) > 8*np.finfo(float).eps*np.max(abs(z)),zh,
          'Within-person differences are constant. Residual variance is required.',
          '个体内差值恒定，分析需要残差变异。')
    means=z[0]+shifted.mean(axis=0)
    means-=means.mean()
    residual=shifted-shifted.mean(axis=0)
    residual-=residual.mean(axis=1,keepdims=True)
    v=residual.T@residual/(n-1)
    ss=np.trace(v)
    _positive(ss,zh)
    a=k-1
    norm=v/ss
    eps=np.clip(1/(a*np.sum(norm*norm)),1/a,1)
    adj=eps if o['sphericity']=='gg' else 1
    f=n*(means@means)/ss
    d1,d2=a*adj,a*(n-1)*adj
    return (t('One within-person factor. Epsilon is estimated even when using unadjusted degrees of freedom.',
              '一个个体内因素。即使不校正自由度，也报告估计的 ε。'),
            t(['F','GG ε','df 1','df 2','p','Partial η²'],['F','GG ε','分子自由度','分母自由度','p 值','偏 η²']),
            _rows([[f,eps,d1,d2,stats.f.sf(f,d1,d2),f/(f+n-1)]]),
            t('Use a balanced complete design. The correction changes degrees of freedom, leaving the F statistic unchanged.',
              '适合平衡且完整的设计。校正改变自由度，不改变 F 统计量。'))


@register('stat_pca',3,'Principal component analysis','主成分分析',
          'Summarize covariance structure with component weights and variance shares.', '提取主成分，报告特征向量权重和方差贡献率。',
          'One independent record per row. Use 2–15 variable columns and more rows than columns.',
          '每行一条独立记录，2 至 15 个变量，行数须多于列数。',R,'PCA eigenvalues loadings 降维 特征值',
          options=[('basis','Basis','分析基础','corr',[('corr','Correlation matrix','相关矩阵'),('cov','Covariance matrix','协方差矩阵')])])
def pca(x,zh,o):
    t=_t(zh)
    _cols(x,zh,2,15,x.shape[1]+1)
    _vary(x,zh)
    y=_unit_columns(x) if o['basis']=='corr' else x-x[0]
    y=y-y.mean(axis=0)
    if o['basis']=='corr':
        y/=np.std(y,axis=0,ddof=1)
    _,s,v=np.linalg.svd(y,full_matrices=False)
    var=s**2/(len(y)-1)
    _positive(var.sum(),zh)
    prop=var/var.sum()
    # Eigenvectors are unique only up to sign. Anchor to the largest weight.
    for row in v:
        if row[np.argmax(abs(row))]<0:row*=-1
    return (t('Singular value decomposition of centered data. Each component has unit-length weights.',
              '对中心化后的数据作奇异值分解。各主成分的权重向量长度为一。'),
            t(['Component','Eigenvalue','Share','Cumulative'],['主成分','特征值','贡献率','累计贡献率'])+
            [t('Weight ','权重 ')+str(i+1)for i in range(len(v))],
            _rows([[str(i+1),a,b,c,*v[i]]for i,(a,b,c)in enumerate(zip(var,prop,prop.cumsum()))]),
            t('Use correlation for different units. Tied eigenvalues leave axes ambiguous. These weights do not define clinical scales.',
              '量纲不同时可使用相关矩阵。特征值相同的轴方向不唯一。权重不能直接用作临床量表。'))


@register('stat_kmo',3,'Factorability diagnostics','因子分析适用性诊断',
          'Assess shared variation with KMO and Bartlett’s sphericity test.', '估计 KMO 指标，检验相关矩阵是否为单位阵。',
          'Use 3–20 nonredundant continuous columns. Enter more complete records than columns plus two.',
          '输入 3 至 20 列不冗余的连续变量。完整观测数须大于列数加二。',R,'KMO Bartlett MSA adequacy 巴特利特 因子分析',options=[CORR])
def kmo(x,zh,o):
    t=_t(zh)
    _cols(x,zh,3,20,x.shape[1]+3)
    _vary(x,zh)
    n,k=x.shape
    ranks=o['scale']=='rank'
    r=np.corrcoef(stats.rankdata(x,axis=0) if ranks else _unit_columns(x),rowvar=False)
    _need(np.linalg.cond(r)<1e10,zh,'Remove collinear or redundant variables.','请去除共线或冗余变量。')
    w=np.linalg.inv(r)
    z=w/np.sqrt(np.outer(w.diagonal(),w.diagonal()))
    stat=-(n-1-(2*k+5)/6)*np.linalg.slogdet(r)[1]
    df=k*(k-1)//2
    np.fill_diagonal(r,0)
    np.fill_diagonal(z,0)
    a,b=(r*r).sum(0),(z*z).sum(0)
    _positive((a+b).min(),zh)
    method=t('Overall KMO and variable-specific measures of sampling adequacy.','报告总体 KMO 和各变量的取样适切性。')
    if not ranks:method+=f' Bartlett χ² = {fmt(stat)}, df = {df}, p = {fmt(stats.chi2.sf(stat,df))}.'
    return (method,t(['Measure','Value'],['指标','数值']),
            _rows([['KMO',a.sum()/(a+b).sum()]]+[[t('Variable ','变量 ')+str(i+1),v] for i,v in enumerate(a/(a+b))]),
            t('Bartlett inference requires approximate multivariate normality and is omitted for ranks. Check the construct separately.',
              'Bartlett 检验假定近似多元正态，在秩相关模式下不报告。仍须单独评估构念。'))


@register('stat_quantile',2,'Quantile interval','分位数的次序统计量区间',
          'Estimate a percentile and its distribution-free confidence interval.', '估计目标分位数及不依赖特定分布的区间。',
          'One continuous value per row. Use enough observations to bracket the selected quantile on both sides.',
          '每行输入一个连续变量的观测值，样本量应足以覆盖所选分位数的两侧。',S+'\n'+S,'median percentile 分位点 中位数',
          options=[('probability','Quantile (fraction)','分位点（小数）',.5,(.001,.999)),CI])
def quantile(x,zh,o):
    t=_t(zh)
    _cols(x,zh,1,1,3)
    a=np.sort(x[:,0]);n=len(a);p=o['probability'];alpha=(1-o['confidence'])/2
    lo=int(stats.binom.ppf(alpha,n,p))
    hi=int(stats.binom.isf(alpha,n,p))+1
    # Inclusive tails allow the next order statistic when the mass is exactly α/2.
    # Use a few ulps to allow for the subtraction in (1-confidence)/2.
    slack=4*math.ulp(o['confidence'])
    if stats.binom.cdf(lo,n,p)<=alpha+slack:
        lo+=1
    if stats.binom.sf(hi-2,n,p)<=alpha+slack:
        hi-=1
    _need(lo>0 and hi<=n,zh,'No finite two-sided interval. Increase n or choose a less extreme quantile or confidence level.',
          '无法构造有限双侧区间。请增加样本量，或选择较接近中位数的分位点、降低置信水平。')
    coverage=stats.binom.cdf(hi-1,n,p)-stats.binom.cdf(lo-1,n,p)
    return (t('Central order-statistic interval from binomial tails. Point estimate uses linear interpolation.',
              '按二项分布两端概率确定次序统计量区间，点估计采用线性插值。'),
            t(['Quantile estimate','Lower rank','Upper rank','Lower','Upper','Coverage'],
              ['分位数估计','下限秩','上限秩','下限','上限','覆盖概率']),
            _rows([[np.quantile(a,p),str(lo),str(hi),a[lo-1],a[hi-1],coverage]]),
            t('Coverage assumes independent observations from a continuous distribution. Ranks start at one.',
              '覆盖概率基于独立连续分布的假设，次序从 1 开始。'))


@register('stat_deming',3,'Deming measurement regression','Deming 测量误差回归',
          'Fit a straight line with measurement error in both variables.', '考虑两种测量方法的误差，估计线性关系。',
          'Method X, method Y. Enter ≥5 independent pairs. Specify the ratio of error variances from external precision data.',
          '方法 X、方法 Y。至少 5 对独立观测。用外部精度资料指定测量误差方差比。',P,'errors in variables orthogonal 正交回归',
          options=[('ratio','Error variance Y / X','误差方差比 Y / X',1,(.000001,1e6))])
def deming(x,zh,o):
    t=_t(zh)
    _cols(x,zh,2,2,5)
    _vary(x,zh)
    a,b=x.T
    z=np.cov(a-a[0],b-b[0])
    _need(abs(z[0,1])>1e-12*math.sqrt(z[0,0]*z[1,1]),zh,'Near-zero covariance. Check the linear relation.',
          '协方差接近零，请检查两列之间的线性关系。')
    lam=o['ratio']
    d=z[1,1]-lam*z[0,0]
    q=math.hypot(d,2*math.sqrt(lam)*z[0,1])
    slope=(d+q)/(2*z[0,1]) if d>=0 else 2*lam*z[0,1]/(q-d)
    off=b.mean()-slope*a.mean()
    return (t('Deming fit for Y as a function of X with a specified measurement error variance ratio.',
              '预设误差方差比，以 X 解释 Y 的 Deming 回归。'),
            t(['Pairs','Intercept','Slope','Mean Y − X'],['配对数','截距','斜率','平均差 Y − X']),
            _rows([[str(len(a)),off,slope,(b-a).mean()]]),
            t('Assume independent measurement errors with constant variances. A slope near one alone does not establish agreement.',
              '假定测量误差彼此独立且方差恒定。单凭斜率接近 1 不能判断测量一致性。'))
