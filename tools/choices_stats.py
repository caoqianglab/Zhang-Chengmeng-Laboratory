"""Method-specific decisions for the general statistics catalogue."""
CHOICES = {
    'stat_summary': (
        'Linear interpolation estimates the value between adjacent observations. Choose the inverse empirical CDF for an observed value, or the median-unbiased convention for small samples. Keep the convention fixed across groups.',
        '线性插值允许结果落在两次观测之间。需要报告实际观测值时选择经验分布反函数，小样本可考虑中位数无偏法。比较各组时请统一算法。'),
    'stat_binomial': (
        'Enter 0.20 for a benchmark of 20%. Wilson gives a score interval. Continuity correction widens it. Choose exact binomial limits if conservative coverage matters, particularly with few events.',
        '参照率为 20% 时原假设概率填 0.20。Wilson 得分区间适用于一般比较，连续性校正会加宽区间。事件很少且希望覆盖率偏保守时可选精确二项区间。'),
    'stat_one_t': (
        'Enter the benchmark in the original units. Use a two-sided alternative unless the research plan specifies a direction. The confidence level controls the interval width.',
        '参考值的单位应与观测值一致。研究方案预先规定方向才选单侧检验，否则选双侧。更高的置信水平对应更宽的区间。'),
    'stat_signed': (
        'Round after-minus-before changes to instrument precision. Wilcox drops zero changes, Pratt includes zeros in ranking, and split divides their ranks equally between signs. Report the rule when many pairs tie.',
        '按量表实际精度对“后测减前测”取舍小数。Wilcox 先删除零差值，Pratt 让零差值参与排秩，平分法把零秩和均分给两种符号。相同值较多时请报告处理规则。'),
    'stat_normal': (
        'Shapiro–Wilk supports small samples. The omnibus test combines skewness and kurtosis and needs at least 20 values here. For a regression check the residuals on the fitted scale.',
        '小样本可用 Shapiro–Wilk。偏度与峰度联合检验在这里至少需要 20 个观测。检查回归假设时，应输入拟合尺度下的残差。'),
    'stat_corr': (
        'Choose Pearson for a linear relation, Spearman for a monotonic trend or Kendall for pairwise ordering with ties. Choose the direction before inspecting the sign.',
        '线性关系选 Pearson，单调趋势可选 Spearman，关心配对排序且存在并列时可选 Kendall。请在查看相关符号前指定检验方向。'),
    'stat_partial': (
        'Raw values target a linear association after adjustment. Rank transformation applies to both variables and every control. Include a sufficient adjustment set chosen from the study design.',
        '原值法估计调整后的线性关联，秩变换同时作用于两个主变量及所有协变量。依据研究设计预先确定需要调整的变量。'),
    'stat_anova': (
        'Welch allows group variances to differ and is useful with unbalanced group sizes. Use pooled variance if a shared within-group variance is justified by the design.',
        '组间方差可能不同或各组样本量不平衡时可采用 Welch 法。只有设计支持共同组内方差时，才选择等方差模型。'),
    'stat_variance': (
        'Median centring reduces sensitivity to skewness. Mean centring matches the original Levene test. For a trimmed centre, omit both tails when computing the mean and use all observations for deviations.',
        '中位数中心对偏态更稳健，均值中心对应原始 Levene 检验。截尾法计算均值时去掉两端观测，计算绝对偏差时使用全部观测。'),
    'stat_posthoc': (
        'Match the variance setting to the overall analysis. Choose Games–Howell for unequal variances or Tukey–Kramer for common variance. The confidence level is for the whole family of pairs.',
        '方差假设应与总体分析一致。异方差选 Games–Howell，共同方差选 Tukey–Kramer。置信水平针对整组两两比较。'),
    'stat_kw': (
        'Choose and name a rank effect size before comparing studies. Epsilon squared and eta squared use different finite-sample corrections. Retain the same convention for every endpoint.',
        '跨研究比较前请明确秩效应量。ε² 与 η² 的有限样本校正不同，多个终点应使用同一口径。'),
    'stat_contingency': (
        'Pearson measures squared deviations from expected counts. The likelihood ratio compares log likelihoods. Both use large-sample approximations. For a sparse 2 × 2 table use Fisher with events and totals.',
        'Pearson 指标比较观察与期望频数的标准化平方偏差，似然比比较对数似然。两者都用大样本近似。稀疏四格表可改用 Fisher 检验并输入事件数和总数。'),
    'stat_gof': (
        'For a uniform target set every weight to 1. For an external reference use its relative frequencies. Pearson and the likelihood ratio both require a prespecified distribution with adequate expected counts.',
        '各类别等概率时权重都填 1，外部参照则填各类别相对频数。Pearson 与似然比都需要预先指定参照分布并保证期望频数足够大。'),
    'stat_friedman': (
        'Choose the overall test level before comparing conditions. Enter 0.05 for 5%. A follow-up comparison of specific visits requires its own multiplicity plan.',
        '比较各条件前先确定总体检验水准，5% 填 0.05。若后续要逐对比较随访时间点，请另行规定多重性校正方案。'),
    'stat_cochran': (
        'Select the significance level for the overall null of equal paired rates. For exactly two visits use the McNemar calculator with four transition counts.',
        '显著性水平用于检验各时点的配对率是否相等。只有两个时点时可改用 McNemar 检验，输入四种转变情况的人数。'),
    'stat_repeated': (
        'Greenhouse–Geisser adjusts degrees of freedom for unequal variability of within-person differences. Use uncorrected degrees of freedom when sphericity is justified independently.',
        '各对时点的个体内差值方差可能不同时，用 Greenhouse–Geisser 校正自由度。已有独立依据支持球形性时可用未校正结果。'),
    'stat_pca': (
        'Choose correlation to put all variables on a shared standardized scale. Choose covariance when the measurement units are comparable and absolute variation is scientifically meaningful.',
        '量纲不同时选择相关矩阵，将各指标标准化。各指标单位可比、绝对变异幅度具有研究意义时可选协方差矩阵。'),
    'stat_kmo': (
        'Use raw correlations for approximately linear relationships. Rank correlations describe monotonic associations. Read the rank-based diagnostics as exploratory and check the weakest individual item.',
        '近似线性关联选原值相关，单调关系可选秩相关。秩相关所得诊断用于探索，请同时查看单项指标最弱的条目。'),
    'stat_quantile': (
        'Enter 0.50 for the median or 0.90 for the 90th percentile. Tail quantiles and high confidence levels need more observations to produce two finite bounds.',
        '中位数填 0.50，第 90 百分位数填 0.90。估计尾部分位数或提高置信水平时，需要更多观测才能确定两个有限界限。'),
    'stat_deming': (
        'Set the error variance ratio to (SD of repeat errors in Y / SD of repeat errors in X)². If Y errors have twice the SD, enter 4. A ratio of 1 assumes equal error variances.',
        '误差方差比等于两种方法重复测量误差标准差之比的平方，方向为 Y 除以 X。例如 Y 的误差标准差是 X 的两倍，请填 4。填 1 表示两者误差方差相同。'),
}
