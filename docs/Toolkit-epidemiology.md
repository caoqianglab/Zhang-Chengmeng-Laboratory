# Epidemiology and equity · 流行病学与健康公平

Record the outcome definition, time window, source population and settings alongside the results. The built-in examples are synthetic. Use de-identified numeric data, combining or withholding small cells when sharing results. In studies of transgender health, frame modifiable exposures around conditions such as travel barriers and access to affirming care. Respect each participant’s self-described identity.

记录结局定义、观察期、来源人群和参数设置。内置示例均为合成数据。分析使用去标识化的数值资料，对外分享时合并或隐藏可能泄露身份的小样本单元。跨性别健康研究可围绕交通障碍、获得性别肯定照护的条件等可改变因素开展，尊重参与者的自我认同。

## Person-time · 人时

| Calculator | Estimation | 估计方法 |
|---|---|---|
| `epi_rate` | Sum counts and person-years separately. Garwood limits support zero events. | 事件数与人年分别求和。零事件可选 Garwood 精确区间。 |
| `epi_irr` | Condition on the total count. Transform exact binomial limits to rate ratios using the two exposure times. | 给定总事件数，利用两组人时将精确二项区间换算为发生率比区间。 |
| `epi_dsr` | Standardize to common, normalized population weights. Use the [Fay–Feuer gamma interval](https://pubmed.ncbi.nlm.nih.gov/9131766/). | 以共同的标准人口权重归一化后直接标化，采用 Fay–Feuer 伽马区间。 |
| `epi_smr` | Divide total observations by expected events under fixed reference rates per 1,000 person-years. | 用固定的参考率计算各层期望事件数，观察总数除以期望总数。参考率以每千人年计。 |
| `epi_mh_rate` | Combine stratum counts using [Mantel–Haenszel person-time weighting](https://pubmed.ncbi.nlm.nih.gov/4005387/) under a common rate ratio. | 假定各层率比相同，使用 Mantel–Haenszel 人时加权。 |

## Scenarios and bias · 情景与偏倚

Projected counts can be fractional. Risk estimates, classification parameters and inclusion probabilities are treated as fixed. Report their sources and compare plausible alternatives.

推算的事件数可能含小数。风险估计、分类性能与纳入概率均视为固定。建议注明来源并比较不同的合理设定。

| Calculator | Estimation | 估计方法 |
|---|---|---|
| `epi_paf` | Average 1 − reference RR / category RR over cases. | 按病例构成加权平均各类的 1 − 参照风险比 / 类别风险比。 |
| `epi_pif` | Scale the relative reduction in population mean risk by the proposed uptake fraction. | 按改变实现比例调整人群平均风险的相对降幅。 |
| `epi_interaction` | Compute the absolute interaction, RERI and ratio of risk ratios using four independent binomial risks. | 从四组独立二项风险计算绝对交互、相对超额风险与风险比之比。 |
| `epi_evalue` | Compute the [E-value](https://pubmed.ncbi.nlm.nih.gov/28693043/) for the point and the nearest interval value to a target. | 分别计算点估计和区间中最接近目标值处的 E 值。 |
| `epi_confounder` | Standardize over a binary factor with a shared outcome risk ratio across exposure groups. | 假设各暴露组中二元混杂因素与结局的风险比相同，据此校正。 |
| `epi_misclass` | Invert the sensitivity and specificity model for each outcome proportion. Reject infeasible solutions. | 根据灵敏度和特异度反推各组结局比例，超出可行范围时提示修改假设。 |
| `epi_selection` | Divide the odds ratio by the inclusion probability cross-product ratio. | 以纳入概率的交叉乘积比校正比值比。 |

## Design, weighting and equity · 抽样设计、加权与公平性

| Calculator | Estimation | 估计方法 |
|---|---|---|
| `epi_strata` | Use independent simple random samples within strata and optional finite population corrections. | 各层内独立简单随机抽样，可选择有限总体校正。 |
| `epi_brr` | Apply [balanced repeated replication](https://www2.census.gov/programs-surveys/sipp/2023/2023_SIPP_PAA_Workshop_SEP23.pdf#page=119) with design-specified Fay coefficient. | 以均衡重复法估算方差，Fay 系数须与调查设计一致。 |
| `epi_rake` | Alternate two margin updates until both meet tolerance. Monitor effective sample size. | 交替校准两个边际分布，直至同时满足误差要求。留意有效样本量变化。 |
| `epi_ipw` | Normalize weights within groups. HC0 uncertainty is conditional on supplied scores. | 组内归一化权重，HC0 不确定性以输入的倾向评分为给定值。 |
| `epi_balance` | Compare standardized differences before and after weighting with a fixed unweighted denominator. | 使用固定的未加权标准差分母，对照加权前后标准化差异。 |
| `epi_concentration` | Compute population midranks and apply the Erreygers or Wagstaff binary outcome correction. | 计算人口分布中点秩，对二分类结局用 Erreygers 或 Wagstaff 校正。 |
| `epi_theil` | [Decompose Theil T](https://documents1.worldbank.org/curated/en/775871468331250546/pdf/902880WP0Box380okPovertyAnalysisEng.pdf#page=64) for subregion means by parent region. | 按上级区域分解子区均值之间的泰尔 T 指数。 |
| `epi_capture` | Use the [Chapman estimator](https://cran.stat.auckland.ac.nz/web/packages/recapr/recapr.pdf#page=14) with aggregate counts from two independent lists of a closed population. | 在总体封闭、来源独立的假设下，使用两个清单的汇总数进行 Chapman 估计。 |

Run `python -B tests/test_toolkit_epi.py` from the repository root with the application dependencies installed. The checks cover numeric reference cases, sample column labels, bilingual guidance, option changes and invalid input.

安装应用依赖后，在项目根目录运行上述命令，可核对数值参照算例、示例表头、双语指引、参数切换和异常输入。
