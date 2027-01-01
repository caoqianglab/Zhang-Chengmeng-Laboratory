# Evidence synthesis in the Methods toolbox

## Before combining studies

Record the outcome, eligible population, observation period, effect direction and unit of analysis for each estimate. A survey proportion among people who sought care has a different denominator from the same outcome measured among everyone in a survey. Preserve self-described identities, verify that categories have comparable meanings, and check whether reports reuse a cohort. Analyze incompatible estimands separately.

Paste numerical values without headings. The grid uses one study per row for most pooling methods. Use the same scale for each estimate and its standard error. For ratios, use the natural logarithm and the log-scale standard error unless a method explicitly requests raw ratios. Confidence controls are percentages. Correlation inputs are fractions.

## Choosing a tool

| Purpose | Calculation | Conditions |
| --- | --- | --- |
| Recover a log SE | Log interval width divided by twice the normal quantile. The offset checks centring. | Use the confidence level of the published interval. Check asymmetric profiles against the source. |
| Combine arms | Sum within-arm and between-arm sums of squares. | Combine mutually exclusive eligible arms measured in the same units before reusing a shared comparator. |
| Recover a change SD | Subtract twice the covariance from the sum of baseline and follow-up variances. | Use complete pairs. Vary any assumed within-person correlation. |
| Standardize a difference | Hedges’ g uses the gamma-function correction to Cohen’s d and a large-sample variance. | Align the direction of two independent groups measuring a common construct. |
| Compare positive means | Ratio of means with a delta-method log SE. | Use a meaningful zero. Very small means can yield unstable ratios. |
| Pool rare events | Peto log OR uses the sum of observed minus expected events divided by the sum of hypergeometric variances. | Prefer sparse outcomes, balanced allocation and modest effects. |
| Pool risk ratios | Mantel–Haenszel RR from stratified arm totals. | Check the assumption of a common risk ratio. Studies with zero events in both arms receive zero weight. |
| Pool proportions | Logit inverse-variance analysis with back-transformation. | An optional 0.5 correction applies to both cells of boundary samples. Binomial sampling is assumed. |
| Pool correlations | Fisher z with variance 1/(n − 3), transformed back to Pearson r. | Use independent samples and compatible measurements. |
| Examine accumulation | Recompute the synthesis for each prefix of the supplied study order. | Choose the order before examining results. Successive estimates share studies. |
| Contrast subgroups | Compare common-effect means with the between-group Q statistic. | Use prespecified, mutually exclusive groups. Allow at least two independent studies per group. |
| Interval for τ² | Invert the generalized Q test with chi-square critical values. | A separate message flags an empty inverted set when the zero-variance Q is already too small. |
| Compare estimators | Compare DerSimonian–Laird, Hedges and Paule–Mandel τ² estimates. | Use the same studies throughout. Choose a primary estimator in advance. |
| Egger regression | Regress standardized effects on precision and test the intercept. | Examine variation in precision and design across at least ten studies. |
| Begg–Mazumdar rank test | Kendall τ-b for variance and standardized residuals adjusted for estimation of the mean. | Exact inference requires untied rankings. Check dependence of the effect measure on its SE. |
| PET and PEESE | Extrapolate weighted regressions against SE and variance to zero sampling error. | These are model-sensitive diagnostics. Heterogeneity can also produce asymmetry. |
| Combine p-values | Fisher uses the first column. Weighted Stouffer uses the second column for prespecified weights. | Independent, continuous null p-values are required. Align directional hypotheses before using one-sided values. |
| Indirect contrast | Bucher difference of A versus C and B versus C effects with independent sampling errors. | Check transitivity, common comparator, follow-up and effect modifiers. |
| Correlated estimates | Common-effect generalized least squares with exchangeable within-study correlations. | Assign the same integer ID to estimates from one study. Vary the assumed correlation and review negative weights. |
| Bayesian synthesis | Normal prior and normal likelihood with fixed between-study SD. | Specify prior mean, SD, heterogeneity, threshold and credible mass on the effect scale. Compare plausible priors. |

The random-effects option estimates τ² by Paule–Mandel. Inverse-variance weights are 1/(SE² + τ²). The modified Knapp–Hartung interval uses a Student t quantile with k − 1 degrees of freedom and a variance multiplier of max(1, Q/(k − 1)). The common-effect option sets τ² to zero and uses a normal interval.

## Two reproducible checks

1. In **Recover change-score SD**, enter `48,5,6,0.6`. The change variance is 25 + 36 − 36 = 25. The SD is 5, and the SE of mean change is 5/√48 ≈ 0.72169.
2. In **Ratio interval to log SE**, enter `1.2,0.9,1.6` with 95% confidence. The geometric midpoint is 1.2. The log estimate is 0.18232, the log SE is 0.14678, and the midpoint offset is zero.

The [numerical tests](../tests/test_toolkit_meta.py) check the examples, both language variants, invalid inputs, distribution-based calculations and independent matrix formulations.

## 中文使用说明

先逐项核实结局、目标人群、分母、观察窗口、效应方向和分析单位。例如，在曾经寻求服务的受访者中计算的比例，与在全体受访者中计算的比例回答不同的问题。请保留参与者自述的身份类别，核实不同研究中类别的含义，并检查是否重复使用同一队列。估计目标不同的研究宜分别分析。

多数合并工具每行输入一项研究，不含表头。效应与标准误必须采用同一尺度。除明确要求输入原始比值的工具外，比值类效应采用自然对数及相应标准误。置信水平按百分数填写，相关系数按小数填写。

- **整理数据**　先从比值区间反推对数标准误，或按研究设计合并互斥的试验组、重建变化值标准差。两独立组测量同一概念时可用 Hedges g，具有实质零点的正均值可考虑均值比。
- **合并研究**　根据效应定义选择 Peto 比值比、Mantel–Haenszel 风险比、比例合并或 Fisher z 相关系数合并。选择随机效应时使用 Paule–Mandel 方差估计和修正 Knapp–Hartung 区间。共同效应模型采用正态区间。
- **审查异质性**　按预定顺序开展累积分析，对预先划分的独立亚组进行组间 Q 检验。用 Q 剖面评估研究间方差的不确定性，再比较三种方差估计方法。
- **审查小样本效应**　至少十项独立研究时，可使用 Egger 回归、Begg–Mazumdar 秩检验和 PET、PEESE 外推。结合效应与标准误的关系、研究设计及异质性共同解释。使用 Fisher 或加权 Stouffer 法合并 p 值时，需先确认检验相互独立。
- **扩展分析**　进行 Bucher 间接比较时核实共同对照和可传递性。单项研究有多项估计时，可按研究编码指定相关性并比较不同假设。贝叶斯合并要求预设先验参数和研究间标准差，建议比较多个合理情景。

在“重建变化值标准差”输入 `48,5,6,0.6`，应得到标准差 5、均值变化的标准误约 0.72169。在“从比值区间反推标准误”输入 `1.2,0.9,1.6` 并选择 95% 置信水平，应得到对数比值 0.18232、对数标准误 0.14678、中点偏移量 0。

## Method references

The Cochrane Handbook covers [preparing effect measures](https://training.cochrane.org/handbook/current/chapter-06) and [choosing synthesis methods](https://training.cochrane.org/handbook/current/chapter-10). The metafor documentation describes [effect sizes and sampling variances](https://wviechtb.github.io/metafor/reference/escalc.html) and the [rank correlation test for funnel-plot asymmetry](https://wviechtb.github.io/metafor/reference/ranktest.html).
