"""Simplified Chinese presentation of statistical results.

Only application-generated labels, narratives and validation messages are
translated. Numeric results and data-source labels are never reformatted.
"""
import re

_LABELS = {
    'Two-group exact comparison': '两组精确比较',
    'Measure': '指标',
    'Estimate': '估计值',
    '95% low': '95% 下限',
    '95% high': '95% 上限',
    'Two-sided p': '双侧 p 值',
    'Risk A (%)': '风险 A（%）',
    'Risk B (%)': '风险 B（%）',
    'Difference (pp)': '差值（百分点）',
    'Conditional OR A / B': '条件比值比 A / B',
    'Fisher exact': 'Fisher 精确检验',
    'Pearson χ² (1 df)': 'Pearson χ²（自由度 1）',
    'Undefined': '未定义',
    'Above range': '超出范围',
    'Stratified odds comparison': '分层比值比比较',
    'Common OR A / B': '共同比值比 A / B',
    'SE of log OR': '对数比值比的标准误',
    'CMH χ² (1 df)': 'CMH χ²（自由度 1）',
    'Score': '得分',
    'Score variance': '得分方差',
    'Overall': '总体',
    'Stratum': '分层',
    'A share %': 'A 组构成比（%）',
    'B share %': 'B 组构成比（%）',
    'A rate %': 'A 组率（%）',
    'B rate %': 'B 组率（%）',
    'Within (pp)': '层内效应（百分点）',
    'Mix (pp)': '构成效应（百分点）',
    'Gap (pp)': '差距（百分点）',
    'Eligible': '符合条件',
    'Service reach by step': '各阶段服务覆盖情况',
    'Step': '阶段',
    'Reached': '达到该阶段的人数',
    'Loss (n)': '流失人数',
    'Loss %': '流失率（%）',
    'Retained %': '留存率（%）',
    'Step 95% CI': '阶段 95% 置信区间',
    'Cumulative %': '累计比例（%）',
    'Cumulative 95% CI': '累计 95% 置信区间',
    'Respondents': '应答者',
    'Lower bound': '下界',
    'Upper bound': '上界',
    'No additional events': '无新增事件',
    'All additional events': '全部新增事件',
    'Unattainable': '无法达到',
    'Scenario': '情景',
    'Added A': 'A 组新增',
    'Added B': 'B 组新增',
    'A %': 'A 组（%）',
    'B %': 'B 组（%）',
    'Ordering': '大小关系',
    'Modified Poisson regression': '修正 Poisson 回归',
    'Prevalence ratio': '患病率比',
    'Binary logistic regression': '二元 Logistic 回归',
    'Odds ratio': '比值比',
    'Predictor': '预测变量',
    'Coefficient': '回归系数',
    'HC0 SE': 'HC0 标准误',
    'SE': '标准误',
    'Wald p': 'Wald 检验 p 值',
    'Welch difference and Hedges g': 'Welch 均值差与 Hedges g',
    'Mean difference': '均值差',
    'Hedges g': 'Hedges g',
    'Cohen d': 'Cohen d',
    'Correction J': '校正因子 J',
    'Pooled SD': '合并标准差',
    'Quantity': '统计量',
    'Value': '数值',
    'Mann–Whitney U for A': 'A 组的 Mann–Whitney U',
    'Rank-biserial correlation': '秩二列相关系数',
    'Tied cross-group pairs (%)': '组间并列配对占比（%）',
    'Observed mix': '实际构成',
    'Common target': '共同目标构成',
    'Target minus observed': '目标值减实际值',
    'Direct standardization': '直接标化',
    'Weights': '权重',
    'Pooled estimate': '合并估计值',
    'Pooled standard error': '合并标准误',
    '95% lower limit': '95% 下限',
    '95% upper limit': '95% 上限',
    'Within-imputation variance W': '插补内方差 W',
    'Between-imputation variance B': '插补间方差 B',
    'Added variance (1 + 1/m) B': '附加方差 (1 + 1/m) B',
    'Total variance T': '总方差 T',
    'Relative variance increase': '方差相对增量',
    'Added variance share (%)': '附加方差占比（%）',
    'Rubin degrees of freedom': 'Rubin 自由度',
    '∞ (normal limit)': '∞（正态极限）',
    'Rubin pooling': 'Rubin 合并',
    'No discordance': '无不一致配对',
    'Paired binary change': '配对二分类变化',
    'Complete pairs': '完整配对数',
    'Initial yes (%)': '初始回答“是”（%）',
    'Follow-up yes (%)': '随访回答“是”（%）',
    'Follow-up minus initial (pp)': '随访减初始（百分点）',
    'No to yes': '否转是',
    'Yes to no': '是转否',
    'Discordance (%)': '不一致率（%）',
    'No to yes among discordant (%)': '不一致配对中否转是（%）',
    'Directional 95% lower (%)': '方向比例 95% 下限（%）',
    'Directional 95% upper (%)': '方向比例 95% 上限（%）',
    'Exact two-sided p': '精确双侧 p 值',
    'Unstable': '不稳定',
    'Linear': '线性',
    'Quadratic': '二次',
    'Observed disagreement': '观察不一致度',
    'Expected disagreement': '期望不一致度',
    'Metric': '指标',
    'Nominal': '名义尺度',
    'Conflict': '冲突',
    'Unique': '唯一',
    'Multiple': '多个',
    'Reported denominator check': '报告分母核查',
    'Row': '行',
    'Count': '计数',
    'Reported %': '报告比例（%）',
    'Maximum n': '人数上限',
    'Matches': '匹配数',
    'Min n': '最小 n',
    'Max n': '最大 n',
    'Status': '状态',
    'Unmet / all answers': '需求未满足 / 全部回答',
    'Unmet / wanted': '需求未满足 / 有意愿',
    'Received / wanted': '已获得 / 有意愿',
    'Received / did not want': '已获得 / 无意愿',
    'Wanted / all answers': '有意愿 / 全部回答',
    'Service preference and receipt': '服务意愿与获得情况',
    'Base': '分母',
    'Proportion': '比例',
    'Lower 95%': '95% 下限',
    'Upper 95%': '95% 上限',
    'Independent group proportions': '独立组比例比较',
    'Group': '组别',
    'Events': '事件数',
    'Total': '总数',
    'Expected': '期望值',
    'Adjusted z': '调整后 z 值',
    'Holm p': 'Holm 校正 p 值',
    'Records screened': '已筛选记录',
    'Both reviewers decided': '两名评审者均已作出判断',
    'Observed agreement': '观察一致率',
    '{} of {} records': '共 {1} 条记录，其中 {0} 条',
    'Positive agreement': '纳入一致率',
    '{} of {} include decisions': '共 {1} 次纳入判断，其中 {0} 次',
    'Negative agreement': '排除一致率',
    '{} of {} exclude decisions': '共 {1} 次排除判断，其中 {0} 次',
    'Cohen’s κ': 'Cohen κ',
    'Separate reviewer margins': '分别采用两名评审者的边际分布',
    'Gwet’s AC1': 'Gwet AC1',
    'Pooled binary margins': '合并二分类边际分布',
    'Records to reconcile': '待协调记录数',
    'Fraction to reconcile': '待协调比例',
    'Reviewer A inclusion': '评审者 A 纳入率',
    'Reviewer B inclusion': '评审者 B 纳入率',
    'Chance term for κ': 'κ 的随机一致项',
    'Chance term for AC1': 'AC1 的随机一致项',
    'Screening agreement': '筛选一致性',
    'Basis': '计算依据',
    'Observed union': '观察并集',
    'Database A': '数据库 A',
    'A alone plus shared records': 'A 独有记录与共同记录之和',
    'Database B': '数据库 B',
    'B alone plus shared records': 'B 独有记录与共同记录之和',
    'Shared records': '共同记录',
    'One match per distinct record': '每条去重记录匹配一次',
    'Jaccard similarity': 'Jaccard 相似系数',
    '{} shared / {} distinct': '{} 条共同记录 / {} 条去重记录',
    'Records added by A': 'A 新增的记录',
    'A alone after searching B': '检索 B 后由 A 补充的独有记录',
    'Records added by B': 'B 新增的记录',
    'B alone after searching A': '检索 A 后由 B 补充的独有记录',
    'A contribution': 'A 的贡献率',
    '{} A-only / {} distinct': 'A 独有 {} 条 / 去重后 {} 条',
    'B contribution': 'B 的贡献率',
    '{} B-only / {} distinct': 'B 独有 {} 条 / 去重后 {} 条',
    'Growth from A to union': '从 A 扩展至并集的增长率',
    '{} added by B / {} from A': 'B 新增 {} 条 / A 原有 {} 条',
    'Growth from B to union': '从 B 扩展至并集的增长率',
    '{} added by A / {} from B': 'A 新增 {} 条 / B 原有 {} 条',
    'Redundant fraction': '冗余比例',
    'Two-database overlap': '双数据库重叠情况',
    'Minimum': '最小',
    'Larger': '较大',
    'Smaller': '较小',
    'Design': '设计',
    'Power': '检验效能',
    'Survey precision': '调查精度',
    'Completed': '完成人数',
    'Invite': '邀请人数',
    'Multiple comparisons': '多重比较',
    'Test': '检验',
    'Raw p': '原始 p 值',
    'Missing outcome bounds': '结局缺失时的范围',
    'Complete cases': '完整个案',
    'Missing fraction': '缺失比例',
    'Two-group effects': '两组效应',
    'Risk difference A − B': '风险差 A − B',
    'Risk ratio A / B': '风险比 A / B',
    'Scale reliability': '量表信度',
    'Item': '条目',
    'Mean': '均值',
    'Corrected item–total r': '校正条目与总分相关系数 r',
    'α if dropped': '删除后 α',
    'Contrast': '对比',
    'Change': '变化',
    'Policy area': '政策实施地区',
    'Comparison': '对照地区',
    'Difference in differences': '双重差分',
    'Weight sensitivity': '权重敏感性',
    'Effective n': '有效样本量',
    'Equal': '等权',
    'Supplied': '给定权重',
    'Capped': '截尾权重',
    'Measurement agreement': '测量一致性',
    'Mean bias': '平均偏倚',
    'Lower LoA': '一致性下限',
    'Upper LoA': '一致性上限',
    'Equivalence test': '等效性检验',
    '90% low': '90% 下限',
    '90% high': '90% 上限',
    'Lower p': '下侧 p 值',
    'Upper p': '上侧 p 值',
    'TOST p': 'TOST p 值',
    'Withheld': '已隐藏',
    'Grouping': '分组方式',
    'Distinct cells': '不同单元格数',
    'Small cell fraction': '小单元格比例',
    'Rows in small cells': '小单元格中的行数',
    'Field A': '字段 A',
    'Field B': '字段 B',
    'Joint': '联合分组',
    'Barrier among paired answers': '配对回答中报告障碍的比例',
    'Contact among paired answers': '配对回答中接触服务的比例',
    'Both among paired answers': '配对回答中同时报告两者的比例',
    'Contact among barrier reports': '报告障碍者中接触服务的比例',
    'Unweighted counts': '未加权计数',
    'Term': '模型项',
    'HC3 SE': 'HC3 标准误',
    'Intercept': '截距',
    'All rows': '全部行',
    'Sample': '样本',
    'Valid n': '有效 n',
    'Missing': '缺失',
    'SD': '标准差',
    'Q1': '第一四分位数',
    'Median': '中位数',
    'Q3': '第三四分位数',
    'Reference': '参照组',
    'Difference': '差值',
    'Paired change': '配对变化',
    'Event proportion': '事件比例',
    'Mean change': '平均变化',
    'Random effects': '随机效应',
    'Common effect': '共同效应',
    'Ratio': '比值',
    'Study': '研究',
    'Weight (%)': '权重（%）',
    'Pooled': '合并结果',
    'Omitted': '剔除的研究',
    'Shift': '偏移量',
    'Effect at mean moderator': '调节变量取均值时的效应',
    'Moderator slope': '调节变量斜率',
    'Random-effects meta-regression': '随机效应元回归',
    'Studies': '研究数',
    'Mean low': '均值下限',
    'Mean high': '均值上限',
    'PI low': '预测区间下限',
    'PI high': '预测区间上限',
    'Equivalence supported': '支持等效',
    'Equivalence not established': '未证实等效',
    'Paired equivalence test': '配对等效性检验',
    'Lower 90%': '90% 下限',
    'Upper 90%': '90% 上限',
    'Lower test p': '下侧检验 p 值',
    'Upper test p': '上侧检验 p 值',
    'After − before': '之后 − 之前',
    'Two-way intraclass correlation': '双向组内相关',
    'Form': '类型',
    'ICC': '组内相关系数',
    'Valid draws': '有效抽样次数',
    'TPR at FPR ≤ {}%': 'FPR ≤ {}% 时的 TPR',
    'ROC discrimination': 'ROC 判别能力',
    'Clusters': '整群数',
    'Robust SE': '稳健标准误',
    'Design effect': '设计效应',
    'Baseline': '基线',
    'Follow-up': '随访',
    'Change in proportion': '比例变化',
    'Within-pair φ': '配对内 φ',
    'Cochran–Armitage trend': 'Cochran–Armitage 趋势检验',
    'Trend z': '趋势 z 值',
    'Trend χ² (1 df)': '趋势 χ²（自由度 1）',
    'Change per step (pp)': '每级变化（百分点）',
    'At rank 0': '秩为 0 时',
    'At rank 1': '秩为 1 时',
    'SII (pp)': '斜率不平等指数（百分点）',
    'RII': '相对不平等指数',
    'Margin': '等效界值',
    'Low > −margin': '下限 > −界值',
    'High < margin': '上限 < 界值',
    'Equivalent': '等效',
    'Yes': '是',
    'No': '否',
    'Not established': '未证实',
    'A above B, half credit for ties': 'A 大于 B 的概率（并列计半）',
    'Monte Carlo SE of pooled estimate': '合并估计值的蒙特卡洛标准误',
    '{} included by A alone, {} by B alone': '仅 A 纳入 {} 条，仅 B 纳入 {} 条',
    'Product of margins for each decision, summed': '各判断类别的边际比例乘积之和',
    'Twice the product of pooled decision proportions': '合并判断比例乘积的两倍',
    'Distinct records in either database': '两个数据库中至少一个收录的去重记录',
    '{} excess copies / {} retrieved': '{} 条多余副本 / {} 条检索记录',
    'Conservative completed at p = 0.5': 'p = 0.5 时的保守完成人数',
    'Barrier without contact among paired answers': '配对回答中报告障碍但未接触服务的比例',
    'Barrier among those reporting either event': '报告至少一项事件者中报告障碍的比例',
    'Barrier without contact among those reporting either event':
        '报告至少一项事件者中报告障碍但未接触服务的比例',
    'Both among those reporting either event': '报告至少一项事件者中同时报告两者的比例',
    'HPS person weights, with 80 SDR replicates': 'HPS 个人权重，含 80 组 SDR 重复权重',
    'Linear model': '线性模型',
    'Event counts': '事件计数',
    'Study power · paired': '研究检验效能 · 配对设计',
    'Study power · two groups': '研究检验效能 · 独立两组',
    'Complete per group': '每组完成人数',
    'Recruit per group': '每组招募人数',
    'Recruit pairs': '招募配对数',
    'First A > B': '首次 A > B',
    'First B > A': '首次 B > A',
    'unstable': '不稳定',
    'ratio': '比值',
    'difference': '差值',
}

_NARRATIVE = {
    'Independent groups. Observed event rates {}. Risk difference A − B is {} percentage points. Wilson 95% intervals for risks and a conditional maximum-likelihood odds ratio with a central exact 95% interval.':
        '独立组。观察到的事件率关系为 {}。风险差 A − B 为 {} 个百分点。风险采用 Wilson 95% 置信区间，比值比采用条件最大似然估计和等尾精确 95% 置信区间。',
    'An expected cell count is below five. Prioritize the exact test.':
        '至少有一个单元格的期望频数小于 5，优先采用精确检验。',
    'Fisher’s test sums tables at least as unlikely under fixed margins. Pearson’s test uses no continuity correction. The interval inverts equal tails, so its endpoints need not coincide with the probability-ordered test. Review small cells before release.':
        'Fisher 检验在边际合计固定时，累加概率不超过观察表概率的所有列联表的概率。Pearson 检验未作连续性校正。区间通过反演等尾检验得到，端点可能与按概率排序的检验结果不同。发布前请核查小样本单元格。',
    '{} of {} strata contribute information. Mantel–Haenszel common event odds ratio A / B. Robins–Breslow–Greenland log-scale variance. Cochran–Mantel–Haenszel score test with one degree of freedom and no continuity correction.':
        '共 {1} 层，其中 {0} 层提供有效信息。采用 Mantel–Haenszel 法估计 A / B 的共同事件比值比，以 Robins–Breslow–Greenland 法计算对数尺度方差。Cochran–Mantel–Haenszel 得分检验的自由度为 1，未作连续性校正。',
    'One pooled cross-product is zero. A finite log interval is undefined.':
        '一个合并交叉乘积为零，无法定义有限的对数区间。',
    'Use independent observations and disjoint strata. Check for differing directions across strata before interpreting a common odds ratio. Strata with constant outcomes provide no information. The test and interval are asymptotic.':
        '观测值应相互独立，分层应互斥。解释共同比值比前请核对各层效应方向。结局无变异的层不提供有效信息。检验和区间均采用渐近法。',
    'Rate and composition differences': '率差与构成差异',
    'Symmetric Kitagawa decomposition of the observed A − B gap over {} shared strata. Each row gives the stratum’s contribution in percentage points. The overall row gives the group rates and total contributions.':
        '采用 Kitagawa 对称分解，将观察到的 A − B 差距分解至 {} 个共同分层。每行列出该层的贡献，单位为百分点。总体行列出各组的率与各项总贡献。',
    'The within component weights rate differences by average stratum shares. The mix component weights share differences by average rates. Use mutually exclusive and exhaustive strata defined with participants. These descriptive components carry no causal interpretation. Check for disclosive cells before sharing stratum results.':
        '层内效应以平均分层构成比加权各层率差，构成效应以平均率加权各层构成比之差。请与参与者共同确定互斥且完备的分层。这些分量用于描述，不具有因果含义。分享分层结果前请检查单元格是否可能泄露身份。',
    'Nested counts in a single eligible cohort. Retention and loss use the preceding step as denominator. Cumulative reach uses everyone eligible. Both 95% intervals use Wilson scores.':
        '同一符合条件的队列内逐级嵌套计数。各步的留存率和流失率以上一步人数为分母，累计覆盖率以所有符合条件者为分母。两类 95% 置信区间均采用 Wilson 得分法。',
    'Count each person once per step within the same observation window. A missed contact can reflect service barriers or personal choice. Intervals are pointwise and assume independent people. A zero denominator leaves the transition undefined. Review linked releases as well as small cells.':
        '同一观察期内，每人每个阶段计数一次。未接触服务可能与服务障碍或个人选择有关。各区间为逐点区间，假定个体相互独立。分母为零时无法计算该步转化率。请同时核查小样本单元格与可关联的已发布资料。',
    'Two-group nonresponse sensitivity': '两组无应答敏感性分析',
    'Missing outcomes in A = {} and B = {}. Sharp bounds for the full eligible A − B difference are {} to {} percentage points. Added events refer to hypothetical positive outcomes among people without an observed outcome.':
        'A 组缺失 {} 个结局，B 组缺失 {} 个结局。在全部符合条件者中，A − B 差值的最紧界为 {} 至 {} 个百分点。新增事件指假定在缺失结局者中出现的阳性结局。',
    'Rows marked ‘First’ give the minimum additional events for the named strict ordering. The comparison group adds events for zero, half rounded down or all of its missing outcomes. Unattainable means the required count exceeds available missing outcomes.':
        '标为“首次”的行显示达到指定严格大小关系所需的最少新增事件数。对照组新增事件数分别取零、缺失结局数的一半（向下取整）或全部缺失结局数。“无法达到”表示所需事件数超过可用缺失结局数。',
    'All eligible outcomes were observed.': '所有符合条件者的结局均已观察到。',
    'These bounds describe uncertainty about missing binary outcomes. They are not confidence intervals. Preserve responses as supplied and never impute an identity.':
        '这些界限描述二分类结局缺失带来的不确定性，不能视为置信区间。请保留原始回答，不推填任何人的身份。',
    'Log link with an independent-row HC0 sandwich covariance.':
        '采用对数链接函数，假定各行独立，使用 HC0 三明治协方差估计。',
    'Ratios compare adjusted prevalences for a one-unit increase at fixed values of the remaining predictors.':
        '其余预测变量取值固定时，比值表示该预测变量每增加一个单位时调整后患病率之比。',
    'At least one fitted mean exceeds one. Review the log-linear specification before interpreting these ratios.':
        '至少一个拟合均值大于 1。解释比值前请核查对数线性模型的设定。',
    'Logit link with inverse-information standard errors.':
        '采用 Logit 链接函数，标准误由信息矩阵的逆矩阵计算。',
    'Ratios compare adjusted odds for a one-unit increase at fixed values of the remaining predictors.':
        '其余预测变量取值固定时，比值表示该预测变量每增加一个单位时调整后优势之比。',
    '{} independent observations, {} events and {} predictor. Converged in {} iterations. Maximum leverage {}. Predictor order follows the input. The model includes an intercept. The table reports slopes, two-sided Wald p-values and 95% intervals for exponentiated slopes.':
        '共 {} 个独立观测值、{} 个事件和 {} 个预测变量。经过 {} 次迭代收敛。最大杠杆值为 {}。预测变量按输入顺序排列。模型包含截距。表中给出斜率、双侧 Wald 检验 p 值和斜率取指数后的 95% 置信区间。',
    'Review outcome coding, overlap and the meaning of each unit. For a binary contrast use 0 and 1. Account for clustered observations separately.':
        '请核对结局编码、组间重叠及各单位的含义。二分类对比请使用 0 和 1。聚类观测需另行处理。',
    'A (n = {}) minus B (n = {}). Welch t = {}, Satterthwaite df = {}. The raw difference uses a two-sided 95% t interval. The small-sample correction uses {} pooled degrees of freedom.':
        'A 组（n = {}）减 B 组（n = {}）。Welch t = {}，Satterthwaite 自由度 = {}。原始差值采用双侧 95% t 置信区间。小样本校正使用 {} 个合并自由度。',
    'Use independent groups and the same outcome units. Welch inference allows unequal variances. Hedges g uses the pooled within-group SD and an exact gamma-ratio correction. Its usual bias correction assumes a common population SD. Review small groups before sharing.':
        '两组应相互独立，结局单位应一致。Welch 推断允许方差不等。Hedges g 采用合并组内标准差和精确 Gamma 函数比校正，常规偏倚校正假设总体标准差相同。分享前请核查小样本组。',
    'Exact two-sided allocation test over {} assignments, including ties. Extremeness uses absolute distance from the null mean.':
        '遍历 {} 种分配进行双侧精确检验，含并列值。以距零假设均值的绝对距离衡量极端程度。',
    'Two-sided normal approximation with tie and continuity corrections.':
        '采用双侧正态近似，并对并列值和连续性进行校正。',
    'Independent rank-sum comparison': '独立样本秩和比较',
    'The probability compares one draw from each group. A positive rank-biserial correlation favors higher values in A. The test assumes independent observations and exchangeable labels under the null. A median-shift interpretation additionally needs similarly shaped distributions.':
        '该概率比较从两组各抽取一个观测值的结果。秩二列相关系数为正，表示 A 组取值倾向于更高。检验假设观测值独立，且零假设下组别标签可交换。如要解释为中位数偏移，还需两组分布形状相近。',
    '{} independent strata. Group A has {} observations and B has {}. Observed percentages use each group’s own mix. Standardized percentages use one normalized target. Differences, standard errors and normal 95% limits are in percentage points.':
        '共 {} 个独立分层。A 组有 {} 个观测值，B 组有 {} 个。观察百分比采用各组自身的构成，标化百分比采用同一组归一化目标权重。差值、标准误及正态 95% 置信限均以百分点计。',
    'The final row measures the change under reweighting. Its variance accounts for the reuse of the same observations. Inference conditions on fixed stratum totals and target weights. Check overlap and the relevance of the chosen target.':
        '最后一行衡量重新加权后的变化，方差已考虑同一观测值的重复使用。推断以各层总数和目标权重固定为条件。请检查组间重叠及所选目标的适用性。',
    '{} completed datasets. Scalar estimate {} with a 95% interval from {} to {}. Rubin’s large-sample degrees of freedom determine the t critical value. Zero added variance gives the normal limit.':
        '共 {} 个插补完成的数据集。标量估计值为 {}，95% 置信区间为 {} 至 {}。t 临界值由 Rubin 大样本自由度确定。附加方差为零时采用正态极限。',
    'Supply the same estimand on the same scale from each proper imputation. The Monte Carlo SE reflects finite imputation draws. For small complete-data samples, use a finite-sample degrees-of-freedom correction in the analysis software.':
        '各次适当插补应在同一尺度上估计同一目标量。蒙特卡洛标准误反映插补次数有限带来的误差。完整数据样本量较小时，请在分析软件中进行有限样本自由度校正。',
    'Exact two-sided McNemar test on {} discordant pairs out of {} complete pairs. The null assigns probability 0.5 to each discordant direction.':
        '共 {1} 对完整配对，对其中 {0} 对不一致配对进行双侧精确 McNemar 检验。零假设下两种不一致方向的概率各为 0.5。',
    'The Clopper–Pearson interval describes the no-to-yes share among discordant pairs. With no discordant pairs the shift is zero, the directional share is undefined and p is set to one. Review small counts before sharing. Use one independent pair per person.':
        'Clopper–Pearson 区间描述不一致配对中“否转是”的比例。没有不一致配对时，变化为零，方向比例无定义，p 值设为 1。分享前请核查较小的计数。每人提供一对独立观测值。',
    'Item bootstrap, seed {}. {}/{} valid draws. Percentile 95% intervals resample whole items and keep raters fixed.':
        '按条目进行自助抽样，随机种子为 {}，有效抽样次数为 {}/{}。百分位法 95% 置信区间通过重抽完整条目计算，评分者保持不变。',
    'Draws with zero expected disagreement are undefined.':
        '期望不一致度为零的抽样结果无定义。',
    'Fewer than 90% valid draws. Interval withheld.': '有效抽样比例低于 90%，不显示区间。',
    'Use common ordered instrument scores with equally spaced steps. Never rank identity labels. Independent items are required. Disagreements use the score gap divided by the scale span or its square.':
        '请使用等距、有序且一致的量表分值。请勿对身份标签排序。条目须相互独立。不一致度按评分差距与量表跨度之比或该比值的平方计算。',
    'At least one rater used a constant score. Inspect variation before interpretation.':
        '至少一名评分者始终给出同一分数。解释前请检查评分变异。',
    'Ordinal agreement · weighted Cohen’s κ': '有序评分一致性 · 加权 Cohen κ',
    '{} paired items on {} to {}. Exact agreement {}.':
        '共 {} 个配对条目，评分范围为 {} 至 {}。完全一致率为 {}。',
    'One nominal judgment per coder per item. Blanks indicate missing ratings. Only ratings with a partner enter either disagreement calculation. Assess independent sampling of items and patterns of coder availability.':
        '每名编码者对每个条目给出一个名义分类判断，空白表示评分缺失。两种不一致度计算均仅纳入可配对的评分。请评估条目抽样的独立性及各编码者参与评分的分布。',
    'Some groups of coders have no overlapping items. Examine the coding design.':
        '部分编码者群组之间没有共同条目。请检查编码设计。',
    'Some coder columns have no pairable ratings.': '部分编码者列没有可配对的评分。',
    'Multi-rater agreement · nominal Krippendorff’s α':
        '多名评分者一致性 · 名义尺度 Krippendorff α',
    '{} items with at least two ratings. Omitted {} singleton rows. {} contributing coders across {} columns. {} pairable ratings.':
        '共 {} 个条目有至少两项评分，已排除 {} 个仅有一项评分的行。{} 名编码者提供有效评分，共 {} 列。可配对评分共 {} 项。',
    'Compatible integer denominators for unweighted percentages rounded half up. The last decimal place, including a trailing zero, fixes the tolerance.':
        '计算与未加权百分比按四舍五入规则相符的整数分母。最后一位小数决定容差，包括末尾的零。',
    'A match describes arithmetic compatibility. Check weighting, suppression, changing item eligibility and the original table before using any candidate denominator.':
        '匹配表示算术上相符。采用任何候选分母前，请核查加权方式、数值隐藏、各题作答资格的变化及原始表格。',
    'One service and one recall window. The same four response counts contribute to different denominators. Proportions use Wilson 95% intervals.':
        '同一服务、同一回忆时段。相同的四类回答计数用于构成不同的分母。比例采用 Wilson 95% 置信区间。',
    'Keep undecided, skipped and unasked responses separate. Receiving a service that was not wanted does not establish coercion. These estimates overlap and must not be pooled.':
        '请分别记录未决定、跳过及未被询问的回答。获得未曾希望获得的服务本身不能证明存在强迫。这些估计值相互重叠，不能合并。',
    'Pearson χ² = {}, df = {}, p = {}. Cramér’s V = {}. {} observations. No continuity correction.':
        'Pearson χ² = {}，自由度 = {}，p = {}。Cramér V = {}。共 {} 个观测值。未作连续性校正。',
    'Each row is an independent group. Adjusted Pearson residuals compare the observed count to the common-rate expectation. Two-sided normal tails use Holm adjustment across groups. These are not pairwise tests. Do not interpret a group label as a cause.':
        '每行代表一个独立组。调整后 Pearson 残差比较实际计数与各组率相同时的期望计数。双侧正态检验在各组间采用 Holm 校正。这些检验不作两两比较。请勿将组别标签解释为原因。',
    'Use independent, pre-consensus decisions at one review stage. Agreement describes consistency between reviewers. Accuracy requires a reference decision. Resolve discordant records individually.':
        '请使用同一筛选阶段、达成共识前的独立判断。一致性描述评审者之间的相符程度，评估准确性需要参照判断。请逐条协调不一致的记录。',
    'Undefined marks a zero denominator. A unanimous single category leaves κ undefined.':
        '“未定义”表示分母为零。双方始终一致且仅使用一个类别时，κ 无定义。',
    '{} paired binary decisions. Both reviewers included {} and excluded {}. Rates are proportions. Coefficients use different chance terms.':
        '共 {} 对二分类判断。两人共同纳入 {} 条，共同排除 {} 条。各率均以比例表示。各系数采用不同的随机一致项。',
    'Deduplicate each source first. Count the same unit in both lists, such as a report or a study. Growth is relative to the starting list and can exceed 1. These counts describe the retrieved records. Unseen publications and overall recall remain unknown.':
        '请先对各来源分别去重。两份清单应采用相同计数单位，例如报告或研究。增长率以初始清单为基准，可超过 1。这些计数描述检索到的记录，未检出文献数量和总体召回率仍未知。',
    'Growth from an empty list is undefined.': '初始清单为空时，增长率无定义。',
    '{} records across the two lists before cross-database matching. Removing {} duplicate copies leaves {} distinct records. Rates are proportions.':
        '跨库匹配前两份清单共 {} 条记录。移除 {} 条重复副本后，剩余 {} 条不同记录。各率均以比例表示。',
    'Two-sided noncentral t. Standardized difference {}, α = {}, target power {}, anticipated loss {}.':
        '双侧非中心 t 检验。标准化差值为 {}，α = {}，目标检验效能为 {}，预计流失比例为 {}。',
    'For paired data use the SD of the differences. For independent groups use a common SD and equal group sizes. Select the smallest meaningful effect with community partners.':
        '配对数据使用差值的标准差。独立组使用共同标准差，两组样本量相同。请与社群伙伴共同选定有实际意义的最小效应。',
    'Normal approximation at 95% confidence. Expected proportion {}, half-width {}, design effect {}, nonresponse {}.':
        '95% 置信水平下的正态近似。预期比例为 {}，半宽为 {}，设计效应为 {}，无应答比例为 {}。',
    'A planning approximation. Allow extra observations for rare responses, subgroup analyses and non-probability designs.':
        '此近似值用于研究规划。罕见回答、亚组分析和非概率设计应额外预留样本量。',
    '{} hypotheses in one family. Benjamini–Hochberg and Holm adjustments, in input order.':
        '同一假设族中有 {} 个假设。采用 Benjamini–Hochberg 和 Holm 校正，按输入顺序列出。',
    'Define the hypothesis family before looking at results. BH controls the false discovery rate under independence or suitable positive dependence. Holm controls family-wise error.':
        '请在查看结果前确定假设族。BH 在独立或满足适当正相关条件时控制错误发现率。Holm 控制族错误率。',
    '{} events in {} responses among {} eligible observations. Missing outcomes vary from all negative to all positive.':
        '在 {2} 个符合条件的观测中，{1} 份回答报告了 {0} 个事件。缺失结局的假设范围从全部阴性至全部阳性。',
    'These are identification bounds for a binary outcome. Never assign identities to nonrespondents. Keep declined answers distinct from missing fields.':
        '这些是二分类结局的识别界限。请勿为无应答者推定身份。明确拒答与字段缺失应分开记录。',
    'Independent groups A ({}/{}) and B ({}/{}). Newcombe difference with Wilson limits. Log-scale ratio intervals. Correction for ratios = {} per cell.':
        '独立组 A（{}/{}）与 B（{}/{}）。差值采用基于 Wilson 置信限的 Newcombe 法，比值区间在对数尺度上计算。计算比值时每个单元格的校正量为 {}。',
    'Use independent observations and a common outcome definition. Check sparse cells before sharing.':
        '请使用独立观测值和统一的结局定义。分享前请检查稀疏单元格。',
    'Cronbach α = {}. Percentile 95% interval {}. {} complete observations, {} items, {}/500 valid bootstrap draws, seed 7129.':
        'Cronbach α = {}。百分位法 95% 置信区间为 {}。共 {} 个完整观测值、{} 个条目，{}/500 次自助抽样有效，随机种子为 7129。',
    'Align item directions first. Internal consistency does not establish construct validity or measurement equivalence across languages or communities.':
        '请先统一各条目计分方向。内部一致性不能证明构念效度，也不能证明不同语言或社群间的测量等效性。',
    'Policy difference in differences': '政策效应的双重差分',
    'Two populations, two periods, independent repeated cross-sections. Unpooled binomial variance. All changes are in percentage points.':
        '两个群体、两个时段，采用相互独立的重复横断面调查。二项方差不合并。所有变化均以百分点计。',
    'This comparison is descriptive. Assess parallel trends, implementation dates, compositional shifts, serial correlation and clustering with additional data.':
        '本比较用于描述。请结合其他数据评估平行趋势、实施日期、构成变化、序列相关和聚类情况。',
    '{} independent observations. Ratio mean, Kish effective n and linearized standard error. Weights capped at the sample 95th percentile for sensitivity.':
        '共 {} 个独立观测值。计算比率均值、Kish 有效样本量和线性化标准误。敏感性分析将权重上限设为样本第 95 百分位数。',
    'This diagnostic assumes independent rows. Use survey-design software for stratified, clustered or replicate-weight inference.':
        '此诊断假定各行相互独立。涉及分层、整群抽样或重复权重的推断，请使用复杂调查设计分析软件。',
    '{} complete pairs. Bland–Altman differences B − A, t interval for the mean difference and approximate normal limits of agreement.':
        '共 {} 对完整配对。Bland–Altman 差值为 B − A，均值差采用 t 区间，一致性界限采用正态近似。',
    'Assess proportional bias, normality and changing variance before interpreting the limits. Each person should contribute one pair.':
        '解释一致性界限前请评估比例偏倚、正态性和异方差。每人应提供一对观测值。',
    'Two one-sided t tests, α = 0.05 each. Estimate {}, SE {}, df {}, symmetric margin ±{}.':
        '双单侧 t 检验，每侧 α = 0.05。估计值为 {}，标准误为 {}，自由度为 {}，对称等效界值为 ±{}。',
    'Define meaningful bounds with the community before examining estimates. A small conventional difference test p-value answers a different question.':
        '查看估计值前请与社群共同确定有实际意义的界值。常规差异检验中的小 p 值回答的是另一个问题。',
    'Intersectional disclosure review': '交叉分组信息披露风险核查',
    'Explicit user-supplied categories. Cells below {} observations are flagged. No category labels are returned.':
        '按用户明确提供的类别分组。少于 {} 个观测值的单元格将被标记。结果中不返回类别标签。',
    'This is a private planning diagnostic. Rare combinations and linked releases can identify individuals. Review aggregation with partners and avoid deriving identity from other attributes.':
        '此诊断供内部规划使用。罕见的特征组合及可关联的发布资料可能使个人被识别。请与伙伴共同审查汇总方式，避免根据其他属性推断身份。',
    '{} complete rows · R² {} · adjusted R² {} · {} incomplete':
        '{} 行完整数据 · R² {} · 调整后 R² {} · {} 行不完整数据',
    'Ordinary least squares for {} with an intercept, HC3 standard errors and two-sided 95% t intervals ({} residual degrees of freedom). Each row is treated as independent. Interpret coefficients as conditional associations. Maximum leverage {}.':
        '对 {} 进行含截距的普通最小二乘回归，采用 HC3 标准误和双侧 95% t 置信区间（残差自由度为 {}）。假定各行相互独立。回归系数表示条件关联。最大杠杆值为 {}。',
    'Wilson 95% intervals from event counts and denominators. Each row represents a disjoint sample under the same event definition.':
        '根据事件数和分母计算 Wilson 95% 置信区间。各行样本互不重叠，事件定义相同。',
    'The overall proportion divides the sum of events by the sum of totals.':
        '总体比例为各行事件数之和除以各行总数之和。',
    '{} of {} groups shown · cell minimum {}': '显示 {} 组，共 {} 组 · 单元格最小计数 {}',
    '· {}/{} = {} (95% CI {} to {})': ' · {}/{} = {}（95% 置信区间 {} 至 {}）',
    'Groups below the minimum are omitted, including their labels.':
        '低于最小计数的组及其标签均已省略。',
    'Both event and non-event counts must reach the minimum.':
        '事件和非事件计数都必须达到最小计数。',
    '{} observations · {} (95% CI {} to {})': '{} 个观测值 · {}（95% 置信区间 {} 至 {}）',
    '{} of {} strata shown · cell minimum {}': '显示 {} 层，共 {} 层 · 单元格最小计数 {}',
    '· difference {} (95% CI {} to {})': ' · 差值 {}（95% 置信区间 {} 至 {}）',
    '· {} rows without complete grouping fields': ' · {} 行分组字段不完整',
    'Wilson 95% score intervals for the proportion of observed responses.':
        '对已观察到的回答比例计算 Wilson 95% 得分区间。',
    'Two-sided 95% Student t intervals for the mean. Quartiles use linear interpolation.':
        '均值采用双侧 95% Student t 置信区间。四分位数采用线性插值。',
    'Follow-up minus baseline within each complete pair.': '每对完整数据用随访值减去基线值。',
    'Newcombe score intervals for independent proportion differences.':
        '独立组比例差采用 Newcombe 得分区间。',
    'Welch t intervals for independent mean differences.':
        '独立组均值差采用 Welch t 区间。',
    'Each comparison subtracts the reference within the same stratum. Intervals are unadjusted for multiplicity.':
        '各对比均减去同一层内的参照值。区间未经多重比较校正。',
    'A zero-width interval indicates no observed variation. Treat that estimate as descriptive.':
        '区间宽度为零表示未观察到变异。此估计值供描述使用。',
    'High-precision locations are given in the table. Center the outcome on a shared baseline to plot these narrow intervals.':
        '表中列出高精度位置估计值。如需绘制这些窄区间，请按共同基线对结局进行中心化。',
    'Small or incomplete strata are omitted from every output.':
        '所有输出均已省略样本量过小或数据不完整的层。',
    'No eligible within-stratum comparison with the selected reference.':
        '没有可与所选参照组进行比较的合格层内数据。',
    '{} studies · {} {} (95% CI {} to {}) · I² {}%':
        '{} 项研究 · {} {}（95% 置信区间 {} 至 {}）· I² {}%',
    'the natural log scale, back-transformed to ratios.': '自然对数尺度，结果反变换为比值。',
    'Paule–Mandel τ² and a modified Knapp–Hartung interval with variance multiplier bounded below by one.':
        '采用 Paule–Mandel 法估计 τ²，并使用修正的 Knapp–Hartung 区间，方差乘数的下限为一。',
    'Approximate 95% prediction limits use t with k − 2 degrees of freedom. Interpret cautiously with few studies.':
        '近似 95% 预测界限采用自由度为 k − 2 的 t 分布。研究较少时请谨慎解释。',
    'A normal interval assumes one underlying effect.': '正态区间假设各研究具有同一真实效应。',
    'Study intervals use the normal approximation. Each omission refits the selected model.':
        '各研究区间采用正态近似。每剔除一项研究均重新拟合所选模型。',
    'Study intervals use the normal approximation.': '各研究区间采用正态近似。',
    'Ratios use natural log estimates and standard errors.':
        '比值采用自然对数尺度的估计值和标准误。',
    'The 95% prediction interval spans {} to {}.': '95% 预测区间为 {} 至 {}。',
    '{} studies. REML residual τ² = {}. Moderator mean = {}. Modified Knapp–Hartung factor = {}, t with {} df. Residual Q at τ² = 0 is {} (p = {}).':
        '共 {} 项研究。REML 残差 τ² = {}。调节变量均值为 {}。修正的 Knapp–Hartung 因子为 {}，t 分布自由度为 {}。τ² = 0 时的残差 Q 为 {}（p = {}）。',
    'Each row represents one independent study on a common effect scale. The slope describes a one-unit contrast across studies. Study-level associations cannot identify individual effects. Check influential studies and overlapping samples.':
        '每行代表一项独立研究，效应尺度一致。斜率描述研究之间相差一个单位时的效应对比。研究层面的关联无法识别个体效应。请检查影响较大的研究及重叠样本。',
    'Prediction intervals for ratios': '比值的预测区间',
    'Pooled natural log ratios and standard errors transformed back to ratios. The mean uses t with k − 1 df. The predicted true effect uses t with k − 2 df and √(SE² + τ²).':
        '在自然对数尺度上合并比值和标准误，再反变换至比值尺度。均值采用自由度为 k − 1 的 t 分布。预测真实效应时使用自由度为 k − 2 的 t 分布和 √(SE² + τ²)。',
    'Both intervals are 95%. Enter τ as a log-scale standard deviation. The prediction interval concerns a comparable new setting. It excludes the sampling error of a new estimate. With few studies, treat the interval as a sensitivity calculation.':
        '两个区间的水平均为 95%。请输入对数尺度的标准差 τ。预测区间针对可比的新情境，不含新估计值的抽样误差。研究较少时，请将该区间用于敏感性分析。',
    '{} complete pairs. SD of change = {}. Limits ±{}. {} by two one-sided t tests at α = 0.05.':
        '共 {} 对完整配对。变化量的标准差为 {}，界值为 ±{}。在 α = 0.05 下进行双单侧 t 检验，结果为“{}”。',
    'Use means, sample SDs and correlation from the same people. Prespecify the acceptable change in original units. Both one-sided tests must pass. Inspect the distribution of paired differences before relying on the t approximation.':
        '均值、样本标准差和相关系数应来自同一批受试者。请按原始单位预先指定可接受的变化范围。两项单侧检验均须通过。采用 t 近似前请检查配对差值的分布。',
    '{} targets rated by the same {} raters. A denotes absolute agreement and C consistency. 1 denotes a single rating and k the mean across raters. Intervals use 2,000 whole-row bootstrap draws.':
        '共 {} 个对象，由同样的 {} 名评分者评分。A 表示绝对一致，C 表示相对一致。1 表示单次评分，k 表示所有评分者评分的均值。区间采用 2,000 次整行自助抽样计算。',
    'Rater columns stay fixed during resampling. Report the intended rater population and whether decisions use one rating or their mean. Negative estimates are retained. A dash indicates an undefined estimate or fewer than 1,800 valid draws.':
        '重抽样时评分者列固定。请报告目标评分者总体及判断依据是单次评分还是均值。保留负估计值。横线表示估计值无定义或有效抽样次数少于 1,800。',
    '{} events and {} non-events. Higher scores indicate the event. Pairwise ranking gives half credit for ties. DeLong variance with a normal interval clipped to [0, 1].':
        '共 {} 个事件和 {} 个非事件。得分越高越倾向于发生事件。两两排序时并列计半。采用 DeLong 方差，正态区间截取至 [0, 1]。',
    'Each ROC row gives the largest observed true-positive rate under the false-positive rate cap, without splitting ties. ROC points are descriptive. A zero estimated variance leaves the interval undefined. Use independent observations and held-out scores. Do not predict personal identities or infer clinical decisions from this summary.':
        'ROC 各行给出指定假阳性率上限下观察到的最高真阳性率，并列值不拆分。ROC 点用于描述。估计方差为零时区间无定义。请使用独立观测值及留出样本的评分。请勿预测个人身份或据此摘要作出临床判断。',
    'The design effect compares the variance with an independent binomial sample of the same size.':
        '设计效应比较当前方差与相同样本量下独立二项抽样的方差。',
    'Every cluster has the same observed rate. Between-cluster variation is zero and the interval is withheld.':
        '所有整群的观察率相同。群间变异为零，不显示区间。',
    'Cluster-adjusted event proportion': '经整群校正的事件比例',
    'Ratio of total events to total people. The cluster sandwich variance uses a G/(G − 1) correction. The 95% limits use a logit transformation and Student t with G − 1 degrees of freedom.':
        '事件总数与总人数之比。整群三明治方差采用 G/(G − 1) 校正。95% 置信限采用 Logit 变换和自由度为 G − 1 的 Student t 分布。',
    'Use independent clusters with equal selection probabilities. Few clusters or dominant cluster sizes make the approximation fragile.':
        '请使用相互独立且入选概率相同的整群。群数少或部分群规模过大都会使近似结果不稳定。',
    'Paired binary change and correlation': '配对二分类变化与相关性',
    '{} independent complete pairs. Baseline and follow-up proportions have Wilson limits. The change interval uses the paired score difference and Student t. The correlation interval uses a multinomial delta variance on the Fisher z scale.':
        '共 {} 对相互独立的完整配对。基线及随访比例采用 Wilson 置信限。变化区间采用配对得分差和 Student t 分布。相关系数区间采用 Fisher z 尺度上的多项分布 Delta 法方差。',
    'Change is follow-up minus baseline. Use the same event definition at both times. The correlation quantifies association within a pair, not agreement or stability of group membership.':
        '变化量为随访值减去基线值。两个时间点应使用相同的事件定义。相关系数衡量配对内的关联，不能表示一致程度或群体归属的稳定性。',
    '{} ordered groups and {} observations. Scores run from 1 to {} in input order. The two-sided test uses a fixed-margin variance without continuity correction.':
        '共 {} 个有序组、{} 个观测值。按输入顺序从 1 至 {} 赋分。双侧检验采用固定边际合计下的方差，未作连续性校正。',
    'The descriptive slope uses group-size weights and independent group variances. A trend test can miss a non-monotone pattern. Use a justified order such as increasing travel time. Never rank identities.':
        '描述性斜率以组大小为权重，采用各组独立方差。趋势检验可能无法识别非单调模式。请采用有依据的顺序，例如出行时间递增。请勿对身份排序。',
    'Slope and relative indices of inequality': '斜率不平等指数与相对不平等指数',
    "{} groups, {} observations. A grouped binomial logit model uses each group's midpoint in the cumulative sample distribution. Intervals condition on group sizes.":
        '共 {} 组、{} 个观测值。分组二项 Logit 模型采用各组在样本累积分布中的中点。区间以各组样本量固定为条件。',
    'Rank 1 follows the final row. SII is the fitted high-minus-low difference in percentage points. RII divides the two fitted probabilities. Both boundaries are extrapolated. Use ordered contextual factors only. Never rank identities.':
        '秩 1 位于最后一行之后。SII 为高端与低端拟合概率之差，以百分点计。RII 为两端拟合概率之比。两个边界均由外推得到。请仅使用有序的情境因素，勿对身份排序。',
    'Equivalence of independent proportions': '独立组比例等效性',
    'A minus B. The Newcombe hybrid Wilson interval has 90% two-sided coverage. Each bound is a one-sided 95% limit. Equivalence requires both strict comparisons.':
        'A 减 B。Newcombe 混合 Wilson 区间的双侧覆盖率为 90%。每个端点均为单侧 95% 置信限。等效性要求两个严格不等式同时成立。',
    'All values are fractions. Choose the margin before seeing results. Failure to establish equivalence does not demonstrate a difference.':
        '所有数值均以比例表示。请在查看结果前选定等效界值。未证实等效不代表已证实存在差异。',
    'A (n = {}) and B (n = {}).': 'A 组（n = {}）与 B 组（n = {}）。',
    'Inverse-variance pooling on': '采用逆方差法合并，所用尺度为',
    'the supplied additive scale.': '给定的加性尺度。',
    'Cochran Q = {} (df {}, p {}).': 'Cochran Q = {}（自由度 {}，p {}）。',
    'Estimated τ² = {}.': '估计的 τ² = {}。',
    '{} independent observations, {} events and {} predictors. Converged in {} iterations. Maximum leverage {}. Predictor order follows the input. The model includes an intercept. The table reports slopes, two-sided Wald p-values and 95% intervals for exponentiated slopes.':
        '共 {} 个独立观测值、{} 个事件和 {} 个预测变量。经过 {} 次迭代收敛。最大杠杆值为 {}。预测变量按输入顺序排列。模型包含截距。表中给出斜率、双侧 Wald 检验 p 值和斜率取指数后的 95% 置信区间。',
}

_FIELD_NAMES = {
    'the eligible survey group': '符合条件的调查人群',
    'the source period': '资料来源时段',
    'the survey, table and page': '调查、表格及页码',
    'the basis of the percentages': '百分比的计算依据',
    'a service label': '服务名称',
    'each receipt percentage': '各项服务的获得比例',
    'the unmet percentage': '需求未满足的比例',
    'who is included': '纳入人群',
    'the reference period': '参照时段',
    'the barrier item': '障碍问题',
    'the contact item': '服务接触问题',
    'the source and table location': '资料来源及表格位置',
    'the published weighting basis': '已发表的加权依据',
    'a group label': '组别名称',
    'the independently printed total': '单独列出的总数',
    'Neither': '双方均排除的记录数',
    'A only': '仅 A 纳入的记录数',
    'B only': '仅 B 纳入的记录数',
    'Both': '双方均纳入的记录数',
    'Unique a': 'A 独有的记录数',
    'Unique b': 'B 独有的记录数',
    'Shared': '共同记录数',
    'Effect': '效应量',
    'Alpha': '显著性水平 α',
    'Power': '检验效能',
    'Loss': '预计流失比例',
    'Proportion': '比例',
    'Margin': '界值',
    'Design effect': '设计效应',
    'Events': '事件数',
    'Observed': '观察数',
    'Eligible': '符合条件数',
    'Events a': 'A 组事件数',
    'Events b': 'B 组事件数',
    'Total a': 'A 组总数',
    'Total b': 'B 组总数',
    'Estimate': '估计值',
    'Se': '标准误',
    'Df': '自由度',
    'Minimum': '最小计数',
    'outcome': '结局',
    'total': '总数',
    'group': '分组',
    'second': '第二分组',
    'baseline': '基线',
    'study': '研究',
    'estimate': '估计值',
    'se': '标准误',
    'cohort': '队列',
}

_ERRORS = {
    'Use exactly two rows, group A followed by group B.':
        '请仅输入两行，先 A 组，后 B 组。',
    'Use whole counts between zero and one billion.': '请使用 0 到 10 亿之间的整数计数。',
    'Each group needs a positive total and at most that many events.':
        '每组总数必须为正，事件数不能超过该组总数。',
    'Exact inference needs at most 250,001 possible fixed-margin tables. For larger margins use Two-group effects.':
        '精确推断最多可处理 250,001 个边际合计固定的列联表。若边际合计更大，请使用“两组效应”。',
    'A comparison needs both an event and a non-event across the two groups.':
        '两组合计需至少包含一个事件和一个非事件。',
    'At least one stratum needs both an event and a non-event across the two groups.':
        '至少有一个分层的两组合计需同时包含事件和非事件。',
    'Start with a positive eligible population.': '起始符合条件人数必须为正。',
    'Counts must be non-increasing. Each step must be a subset of the previous step.':
        '每步人数不得增加，且每步均应为上一步的子集。',
    'Pathway withheld. Every positive step count and loss must be at least five. Adjacent totals could reveal smaller counts.':
        '已隐藏路径。每步人数和流失人数若不为零，则均须至少为 5。相邻总数之差可能暴露较小计数。',
    'Each group needs events ≤ respondents ≤ eligible and a positive eligible total.':
        '每组均须满足事件数 ≤ 应答人数 ≤ 符合条件人数，且符合条件人数为正。',
    'Provide a table of counts.': '请提供计数表。',
    'Unknown analysis.': '未知的分析类型。',
    'The probability could not be calculated reliably. Check the inputs.':
        '无法可靠计算概率，请核查输入。',
    'Use one outcome followed by 1–12 numeric predictors. The intercept is automatic.':
        '请先输入一个结局变量，再输入 1–12 个数值型预测变量。截距自动添加。',
    'Code the first column as 0 or 1. Remove headers and incomplete rows.':
        '请将首列编码为 0 或 1，并删除表头和不完整行。',
    'This tool requires at least ten events and ten non-events per predictor.':
        '每个预测变量至少需要 10 个事件和 10 个非事件。',
    'X{} is constant. Remove it and any manually entered intercept.':
        'X{} 为常量。请将其及手动输入的截距删除。',
    'X{} has a sparse binary cell. At each level require at least five rows for each outcome.':
        'X{} 存在稀疏的二分类单元格。各水平下的每种结局均须至少有 5 行。',
    'Rescale predictors with very small numeric ranges.': '请调整取值范围极小的预测变量的尺度。',
    'Predictors are redundant or nearly collinear. Remove redundant columns and check indicator coding.':
        '预测变量冗余或近似共线。请删除冗余列，并核查指示变量编码。',
    'The separation check could not be completed. Inspect predictor scales and sparsity.':
        '未能完成分离检查。请核查预测变量的尺度和稀疏性。',
    'The Poisson score has a separation direction. A finite fit is unavailable.':
        'Poisson 得分存在分离方向，无法得到有限的拟合结果。',
    'Complete or quasi-complete separation detected. Review overlap or use a penalized method.':
        '检测到完全或准完全分离。请核查组间重叠或使用惩罚方法。',
    'Unstable information matrix. Inspect separation, sparse levels and redundant predictors.':
        '信息矩阵不稳定。请检查分离、稀疏水平及冗余预测变量。',
    'Could not find a stable model update. Check overlap and predictor coding.':
        '未能找到稳定的模型更新步骤。请核查组间重叠和预测变量编码。',
    'The model did not converge after 80 iterations. Check for sparse predictor combinations.':
        '模型迭代 80 次后仍未收敛。请检查预测变量组合是否稀疏。',
    'An observation has unit leverage. Reconsider sparse or redundant predictors.':
        '某个观测值的杠杆值为 1。请重新评估稀疏或冗余的预测变量。',
    'The coefficient variance could not be estimated. Check variation within predictor levels.':
        '无法估计回归系数的方差。请核查预测变量各水平内的变异。',
    'Rescale X{} to obtain a representable ratio interval. Check near-separation.':
        '请调整 X{} 的尺度，使比值区间在可表示范围内，并检查有无近似分离。',
    'Supply two rows in order, A and B, each containing mean, sample SD and sample size.':
        '请按 A、B 的顺序输入两行，每行依次填写均值、样本标准差和样本量。',
    'Each group needs at least two independent observations.':
        '每组至少需要两个独立观测值。',
    'Use positive sample standard deviations. Rescale very small values.':
        '样本标准差必须为正。请调整极小值的尺度。',
    'Use means with magnitude at most 10¹².': '均值的绝对值不得超过 10¹²。',
    'Use group A or B in column one and the numeric response in column two.':
        '第一列请填写组别 A 或 B，第二列填写数值型回答。',
    'Use values with magnitude at most 10¹².': '数值的绝对值不得超过 10¹²。',
    'Use two independent samples with at least five observations per group.':
        '请使用两个独立样本，每组至少 5 个观测值。',
    'All responses are equal. No rank variation is available.': '所有回答相同，无秩变异。',
    'Provide a header-free data table.': '请提供不含表头的数据表。',
    'The model is numerically unstable. Review predictor scales, sparse cells and overlap.':
        '模型数值不稳定。请核查预测变量尺度、稀疏单元格及组间重叠。',
    'Events cannot exceed the corresponding group total.': '事件数不能超过对应组的总数。',
    'Results withheld. Each group in every stratum needs at least five events and five non-events. Review the stratification plan.':
        '已隐藏结果。每一层的每一组均需至少 5 个事件和 5 个非事件。请核查分层方案。',
    'Use positive target weights. Rescale very small weights.':
        '目标权重必须为正。请调整极小权重的尺度。',
    'Use a positive standard error in every row. Rescale values smaller than 10⁻¹⁰⁰.':
        '每行的标准误必须为正。请调整小于 10⁻¹⁰⁰ 的数值的尺度。',
    'Use estimates with magnitude at most 10¹².': '估计值的绝对值不得超过 10¹²。',
    'Rescale the imputed estimates to preserve their between-imputation variance.':
        '请调整插补估计值的尺度，以保留插补间方差。',
    'Enter one row containing the four paired counts.': '请在一行中输入四个配对计数。',
    'At least one complete pair is required.': '至少需要一个完整配对。',
    'Provide a data table.': '请提供数据表。',
    'Use ascending endpoints spanning 1 to 100 steps.':
        '请按递增顺序输入端点，跨度为 1 至 100 级。',
    'One shared constant score. Expected disagreement is zero and κ is undefined.':
        '评分均为同一常量。期望不一致度为零，κ 无定义。',
    'Use 2 to 60 coder columns and at most 500,000 cells.':
        '请使用 2 至 60 个编码者列，最多 500,000 个单元格。',
    'Provide five or more items each rated by at least two coders. Leave missing ratings blank.':
        '请提供至少 5 个条目，每个条目至少由两名编码者评分。缺失的评分请留空。',
    'One category across pairable ratings. Expected disagreement is zero and α is undefined.':
        '所有可配对评分均为同一类别。期望不一致度为零，α 无定义。',
    'Provide a table of ratings.': '请提供评分表。',
    'Unknown agreement analysis.': '未知的一致性分析类型。',
    'An inequality must allow a percentage between 0 and 100.':
        '不等式必须允许 0 至 100 之间的百分比。',
    'Check the percentage limits.': '请核查百分比界限。',
    'No table fits these categories and total. Check the item base, rounding and origin of the total.':
        '没有与这些类别和总数相符的表格。请核查题目分母、舍入方式及总数来源。',
    'Confirm that receipt excludes membership in the reported unmet category.':
        '请确认已获得服务的人未被计入所报告的需求未满足类别。',
    'Use only aggregate values cleared for this comparison.':
        '请仅使用已获准用于本次比较的汇总值。',
    'Select the precision of the printed percentages.': '请选择已发表百分比的精度。',
    'Choose the available independent information.': '请选择可用的独立信息。',
    'Enter one or two items.': '请输入一或两个题目。',
    'Confirm the eligibility rules, reference periods and weighting match for both items.':
        '请确认两个题目的纳入条件、参照时段及加权方式一致。',
    'Check the service entries.': '请核查服务条目。',
    'Use distinct labels for the two survey items.': '两个调查题目请使用不同的名称。',
    'Use one combined receipt percentage or two exclusive receipt categories.':
        '请使用一个合并的服务获得百分比，或两个互斥的服务获得类别。',
    'Include receipt information only when using the component percentages.':
        '仅在使用分项百分比时填写服务获得信息。',
    'Leave out totals that were obtained by adding the displayed components.':
        '由所列分项相加得到的总数请留空。',
    'Check at most 500 rows per run.': '每次最多核查 500 行。',
    'Enter counts and maximum sample sizes in whole digits.': '计数和最大样本量请填写整数。',
    'The eligible sample must be positive and at least the count.':
        '符合条件的样本量必须为正，且不得小于计数。',
    'Use percentages on the 0 to 100 scale, retaining the published decimal places.':
        '请使用 0 至 100 的百分比，并保留原文所列小数位数。',
    'Check the percentage field.': '请核查百分比字段。',
    'Use a percentage from 0 to 100 with up to six decimal places.':
        '请使用 0 至 100 的百分比，最多保留 6 位小数。',
    'Use whole counts from zero to one billion.': '请使用 0 至 10 亿之间的整数计数。',
    'Supply one row containing the four mutually exclusive responses.':
        '请在一行中输入四类互斥的回答。',
    'Each of the four counts must reach five to report linked margins.':
        '报告关联边际值时，四项计数均须至少为 5。',
    'Unknown summary operation.': '未知的汇总操作。',
    'Use up to 100 independent groups.': '最多支持 100 个独立组。',
    'Each group needs at least five events and five non-events.':
        '每组至少需要 5 个事件和 5 个非事件。',
    'An expected count is below five. Revisit sparse strata or use an appropriate exact procedure.':
        '至少一个期望频数小于 5。请重新评估稀疏分层，或使用适当的精确方法。',
    'Provide all count fields.': '请填写所有计数字段。',
    '{} must be a whole number from 0 to 10¹².': '{}必须为 0 至 10¹² 之间的整数。',
    'Enter counts for at least one record.': '请至少输入一条记录的计数。',
    'Unknown literature diagnostic.': '未知的文献诊断类型。',
    'Use a finite decimal number for each value.': '请为每个值输入有限十进制数。',
    'Use finite decimal numbers without separators.': '请使用不含分隔符的有限十进制数。',
    'Use a valid numeric value.': '请使用有效的数值。',
    'Use finite numeric values.': '请使用有限数值。',
    'Rescale magnitudes smaller than 10⁻³⁰⁰ before analysis.':
        '分析前请调整绝对值小于 10⁻³⁰⁰ 的数值的尺度。',
    'Paste up to 3 MB of data.': '最多可粘贴 3 MB 的数据。',
    'Check delimiters and quotes.': '请检查分隔符和引号。',
    'Use {} to 50,000 rows with the expected number of columns. Omit headers.':
        '请使用 {} 至 50,000 行，并按要求填写指定列数。请勿包含表头。',
    'Remove separators inside numeric entries.': '请删除数值内部的分隔符。',
    'Counts must be whole numbers.': '计数必须为整数。',
    'All entries must be numeric. Remove headers and incomplete rows.':
        '所有条目必须为数值。请删除表头和不完整行。',
    'Use finite values with magnitude below 10¹².': '请使用绝对值小于 10¹² 的有限数值。',
    'Provide all required fields.': '请填写所有必填字段。',
    'Choose a paired or independent design.': '请选择配对设计或独立组设计。',
    'The noncentral probability did not converge. Check the effect and power.':
        '非中心概率计算未收敛。请核查效应和检验效能。',
    'The design exceeds the sample-size search range.': '该设计超出样本量搜索范围。',
    'p-values must lie between 0 and 1.': 'p 值必须在 0 至 1 之间。',
    'Require events ≤ observed ≤ eligible.': '须满足事件数 ≤ 观察数 ≤ 符合条件数。',
    'Event counts must not exceed group sizes.': '事件数不能超过组大小。',
    'Constant responses across both groups. Ratios are uninformative.':
        '两组回答均为同一常量，比值不提供有效信息。',
    'Use 2–60 items and at most 500,000 values.':
        '请使用 2–60 个条目，数值总数不超过 500,000。',
    'Remove constant items before calculating reliability.':
        '计算信度前请删除取值恒定的条目。',
    'The total score has no variability.': '总分无变异。',
    'Use four valid rows of event count and total.': '请提供四行有效的事件数和总数。',
    'The normal interval needs non-boundary proportions.':
        '正态区间要求比例不能为 0 或 1。',
    'Weights must be positive.': '权重必须为正。',
    'Use measurements with magnitude at most 10¹².': '测量值的绝对值不得超过 10¹²。',
    'Use explicit categories for skipped and missing responses.':
        '请为跳过和缺失的回答设置明确类别。',
    'Use valid lower and upper limits on a common base.': '请使用基于同一分母的有效下限和上限。',
    'The two margins and overlap cannot come from the same table. Check the base and printed precision.':
        '两个边际值和重叠值不可能来自同一张表。请核查分母和公布精度。',
    'Check the supplied percentage ranges.': '请核查所提供的百分比范围。',
    'Enter {} in a single line of up to {} characters.':
        '请输入{}，限一行，最多 {} 个字符。',
    'Enter unsigned percentages on the 0 to 100 scale, up to 14 decimals.':
        '请输入 0 至 100 之间不带正负号的百分比，最多 14 位小数。',
    'Each percentage must be between 0 and 100.': '各百分比必须在 0 至 100 之间。',
    'The number of decimals exceeds the selected reporting precision.':
        '小数位数超出所选报告精度。',
    'Enter whole nonnegative counts with up to ten digits.':
        '请输入不超过 10 位的非负整数计数。',
    'Check the three denominators. The common base must be positive and cannot exceed either item base.':
        '请核查三个分母。共同分母必须为正，且不得超过任一题目的分母。',
    'The valid-answer sets differ. Recalculate both margins on the common records before comparing them.':
        '有效应答者集合不同。请先在共同记录上重新计算两个边际值，再进行比较。',
    'Use a positive retained weight floor, at most 100 percent, for each item.':
        '各题目的保留权重下限必须为正，且不超过 100%。',
    'Choose the common reporting precision.': '请选择共同的报告精度。',
    'Check the reporting precision of the margins.': '请核查边际值的报告精度。',
    'Check the group entries.': '请核查组别条目。',
    'Use separate item percentages without a joint percentage when bases differ.':
        '分母不同时请分别提供各题目的百分比，不提供联合百分比。',
    'A margin cannot exceed the number of paired answers.': '边际计数不能超过配对回答数。',
    'This count summary requires at least five reports on each side of each margin.':
        '该计数汇总要求每个边际的两类回答均至少有 5 份报告。',
    'Check the counts. A joint summary requires at least five in each of its four cells.':
        '请核查计数。联合汇总要求四个单元格的计数均至少为 5。',
    'Supply one summary CSV with 81 data rows.': '请提供一份包含 81 行数据的汇总 CSV。',
    'Check CSV quoting.': '请核查 CSV 引号。',
    'Supply the displayed header and exactly 81 records, numbered 0 through 80.':
        '请按所示表头提供恰好 81 条记录，编号为 0 至 80。',
    'Include each replicate in order, with 0 first. Check every column.':
        '请从 0 开始依次纳入各次重复数据，并核查每一列。',
    'Supply a pair of items.': '请提供一对题目。',
    'Confirm shared survey weights, period and verified lower limits on retained weight.':
        '请确认调查权重和时段相同，并已核实保留权重下限。',
    'Confirm both questions used the same valid respondents, reference period and weights within each group.':
        '请确认每组内两个问题的有效应答者、参照时段和权重相同。',
    'Check that the aggregate inputs and their combinations are cleared for analysis.':
        '请确认汇总输入及其组合均已获准用于分析。',
    'Select a table type.': '请选择表格类型。',
    'Use one or two groups.': '请使用一或两个组。',
    'Use distinct group labels, in the respondents’ own terms where available.':
        '请为各组使用不同的名称，尽可能采用应答者自述的用语。',
    'For the difference, confirm the groups do not overlap. Otherwise run the groups separately.':
        '计算差值前请确认各组互不重叠。若有重叠，请分组单独分析。',
    'Specify a joint tabulation or supply the three eligibility counts.':
        '请选择联合交叉表，或提供三项纳入条件计数。',
    'The paired total must agree with the eligibility check.':
        '配对总数必须与纳入条件核查结果一致。',
    'Indicate the reporting precision for all percentages.': '请注明所有百分比的报告精度。',
    'Use up to 100,000 rows, 300 columns and 1.5 million cells.':
        '最多允许 100,000 行、300 列及 150 万个单元格。',
    'The sheet has formulas or error cells. Export a copy with values only.':
        '工作表中有公式或错误单元格。请导出仅含数值的副本。',
    'A cell is unusually long or contains a control character. Check the table encoding.':
        '某单元格过长或含有控制字符。请检查表格编码。',
    'Use unique, non-empty column names up to 128 characters.':
        '列名必须唯一、非空，且不超过 128 个字符。',
    'Record {} has {} columns. The header has {}. Check quotes and separator.':
        '第 {} 条记录含 {} 列，表头含 {} 列。请检查引号和分隔符。',
    'Please include a header and at least one populated data row.':
        '请提供表头和至少一行非空数据。',
    'More than one separator fits this table. Choose the text separator explicitly.':
        '多种分隔符均适用于此表。请手动选择文本分隔符。',
    'Could not read that file. Try importing it again.': '无法读取该文件，请重新导入。',
    'Choose a table or paste data first.': '请先选择表格或粘贴数据。',
    'Files can be up to 16 MB.': '文件大小上限为 16 MB。',
    'Expanded workbook exceeds the safety limit. Export a smaller sheet as CSV.':
        '工作簿解压后超出安全上限。请将较小的工作表导出为 CSV。',
    'Workbook contains unsupported XML. Export this sheet as CSV.':
        '工作簿包含不支持的 XML。请将该工作表导出为 CSV。',
    'No visible worksheet was found.': '找不到可见工作表。',
    'Select a visible worksheet.': '请选择一个可见工作表。',
    'Trim unused rows and columns, or export a smaller table.':
        '请删除未使用的行列，或导出较小的表格。',
    'Could not read the workbook. Save an unencrypted XLSX or UTF-8 CSV.':
        '无法读取工作簿。请另存为未加密的 XLSX 或 UTF-8 CSV。',
    'Use UTF-8 CSV, UTF-8 or UTF-16 TSV, or XLSX.':
        '请使用 UTF-8 CSV、UTF-8 或 UTF-16 TSV，或 XLSX。',
    'Choose comma, tab or semicolon as the separator.': '请选择逗号、制表符或分号作为分隔符。',
    'Malformed text table. Inspect quote marks and line breaks.':
        '文本表格格式有误。请检查引号和换行符。',
    'Select a valid {} column.': '请选择有效的{}列。',
    'Expected a number in {} at data row {}. Check decimal points and missing codes.':
        '数据第 {1} 行的“{0}”列应为数值。请检查小数点和缺失值编码。',
    'Select 1–12 numeric predictors.': '请选择 1–12 个数值型预测变量。',
    'Use distinct variables for the outcome and predictors.':
        '结局变量和各预测变量应互不相同。',
    'Too few complete observations for this model. Check missing values and predictor count.':
        '完整观测值不足以拟合此模型。请检查缺失值和预测变量个数。',
    'Remove constant predictors or choose an outcome that varies.':
        '请删除取值恒定的预测变量，或选择有变异的结局。',
    'A variable with few response levels has a small category. Check the coding and sample size.':
        '某个水平数较少的变量含有样本量过小的类别。请核查编码和样本量。',
    'This model is ill-conditioned. Center or rescale predictors and remove redundant fields.':
        '该模型存在病态条件。请对预测变量进行中心化或调整尺度，并删除冗余字段。',
    'An observation has unit leverage. Remove sparse or redundant predictors.':
        '某个观测值的杠杆值为 1。请删除稀疏或冗余的预测变量。',
    'The fit is numerically exact. Check for derived outcomes or duplicated predictors.':
        '拟合达到数值精确。请检查结局是否由其他变量推导，或是否存在重复预测变量。',
    'Choose distinct event, total and group columns.': '事件数、总数和组别请分别选择不同列。',
    'Use complete summary counts with at most one group label and no reference.':
        '请使用完整的汇总计数，最多指定一个组别标签，且不设置参照组。',
    'Use up to 200 independent groups.': '最多支持 200 个独立组。',
    'Use a unique, nonblank group label up to 130 characters for every row.':
        '请为每行设置唯一、非空且不超过 130 个字符的组别标签。',
    'Use nonnegative whole counts up to 10¹² in data row {}. Do not enter percentages or missing values.':
        '数据第 {} 行请使用不超过 10¹² 的非负整数计数，不要输入百分比或缺失值。',
    'Use a positive total at least as large as the event count in data row {}.':
        '数据第 {} 行的总数必须为正，且不小于事件数。',
    'An input row falls below the cell minimum. Review the source strata before calculating a combined estimate.':
        '某行输入低于单元格最小计数。请核查原始分层后再计算合并估计值。',
    'Combined counts exceed exact whole-number precision. Use separate groups.':
        '合并计数超出整数精确表示范围。请分组分析。',
    'No reportable groups. Both event and non-event counts must reach {}.':
        '没有可报告的组。事件和非事件计数均须至少为 {}。',
    'Choose a supported analysis.': '请选择支持的分析方法。',
    'Set the minimum cell size between 3 and 500.': '请将单元格最小计数设为 3 至 500。',
    'Enter missing codes as comma-separated text.': '请用逗号分隔的文本输入缺失值编码。',
    'Select the first grouping variable.': '请选择第一个分组变量。',
    'Choose a different column for each role.': '每个用途请选择不同列。',
    'Select the event in a two-level field. Define any non-response codes separately.':
        '请在二分类字段中选择事件值，并单独定义无应答编码。',
    'Group values are too long. Use short, reviewed labels.':
        '组别取值过长。请使用经核查的简短标签。',
    'Over 200 strata detected. Avoid identifiers and use reviewed grouping fields.':
        '检测到超过 200 个分层。请避免使用标识符，选择经核查的分组字段。',
    'Rescale very small within-pair differences before analysis.':
        '请在分析前调整极小配对差值的尺度。',
    'No rows have complete values for the selected grouping fields.':
        '所选分组字段没有取值完整的行。',
    'Rescale differences that exceed numerical precision.': '请调整超出数值精度的差值尺度。',
    'No reportable cells at the current minimum of {}. Check complete cases or remove a grouping field.':
        '当前最小计数为 {}，没有可报告的单元格。请核查完整个案或移除一个分组字段。',
    'The reference level is unavailable after missing-value handling.':
        '处理缺失值后，参照水平不可用。',
    'Pool between 2 and 250 independent estimates.': '请合并 2 至 250 个独立估计值。',
    'Use separate columns for each role.': '每个用途请使用不同列。',
    'Each {} must have a non-empty label up to 150 characters.':
        '每个{}均须提供非空且不超过 150 个字符的标签。',
    'Repeated {} detected. Use one independent estimate per cohort.':
        '检测到重复的{}。每个队列请仅提供一个独立估计值。',
    'Pooled is reserved for the summary row. Use the independent study identifier.':
        '“Pooled”为合并汇总行的保留名称。请使用独立研究标识符。',
    'Check the scale and model.': '请核查尺度和模型。',
    'Standard errors must be positive and between 10⁻¹⁰ and 10⁹. Rescale if needed.':
        '标准误须为正，并介于 10⁻¹⁰ 与 10⁹ 之间。必要时请调整尺度。',
    'Ratio estimates must be positive. Choose log ratio for values already transformed.':
        '比值估计必须为正。若数值已经变换，请选择对数比值。',
    'Rescale extreme estimates before pooling.': '合并前请调整极端估计值的尺度。',
    'A log estimate or limit is outside the display range. Check the scale and log SE.':
        '对数估计值或界限超出显示范围。请核查尺度和对数标准误。',
    'Choose a supported quantitative request.': '请选择支持的定量分析操作。',
    'Set up the analysis fields first.': '请先设置分析字段。',
    'Choose valid field labels.': '请选择有效的字段标签。',
    'Numerical instability. Check the selected columns and units.':
        '数值不稳定。请核查所选列和单位。',
    'Rescale measurements smaller than 10⁻⁹⁰ before analysis.':
        '分析前请调整小于 10⁻⁹⁰ 的测量值的尺度。',
    'Use at most {} rows for this method.': '此方法最多支持 {} 行。',
    'Rescale small differences before analysis.': '分析前请调整较小差值的尺度。',
    'Each study needs a positive sampling standard error.': '每项研究的抽样标准误必须为正。',
    'The moderator needs at least two distinct values.': '调节变量至少需要两个不同取值。',
    'The sampling errors differ too much from the effect scale for stable fitting.':
        '抽样误差与效应尺度相差过大，无法稳定拟合。',
    'Use at most 500 scenarios.': '最多支持 500 个情景。',
    'Use a positive log-scale SE, nonnegative τ and at least three independent studies.':
        '对数尺度的标准误须为正，τ 须非负，且至少需要三项独立研究。',
    'The interval exceeds the ratio scale. Check the natural log, SE, τ and study count.':
        '区间超出比值尺度。请核查自然对数、标准误、τ 和研究数。',
    'Use one row of summary statistics for a single paired sample.':
        '单个配对样本请提供一行汇总统计量。',
    'Use at least five pairs, positive SDs and margin, and a correlation from −1 to 1.':
        '请提供至少 5 对观测值，标准差与界值均为正，相关系数在 −1 至 1 之间。',
    'The paired difference has zero or negligible variation. Check the SDs and correlation.':
        '配对差值的变异为零或极小。请核查标准差和相关系数。',
    'Supply 10–5,000 independent rows and 2–12 numeric rater columns.':
        '请提供 10–5,000 个独立数据行和 2–12 个数值型评分者列。',
    'Every target has the same ratings. Between-target variation is required.':
        '所有对象的评分相同。对象之间须有变异。',
    'Rescale the within-rater differences before comparing targets.':
        '比较对象前请调整评分者内差值的尺度。',
    'Code the event as 0 or 1. Use a continuous measurement as the second column.':
        '事件请编码为 0 或 1。第二列请使用连续测量值。',
    'Include at least five events and five non-events.':
        '请至少纳入 5 个事件和 5 个非事件。',
    'The score is constant. Use a measurement with at least two distinct values.':
        '分数为常量。请使用至少有两个不同取值的测量指标。',
    'Choose a supported method and supply a data table.': '请选择支持的方法并提供数据表。',
    'Enter one row for this calculation.': '此计算请仅输入一行。',
    'Each row needs at least five events and five non-events.':
        '每行至少需要 5 个事件和 5 个非事件。',
    'Require five or more complete pairs in each response cell.':
        '每个回答单元格至少需要 5 个完整配对。',
    'An expected cell is below five. Check the strata before using a normal trend test.':
        '至少一个单元格的期望频数低于 5。使用正态趋势检验前请核查分层。',
    'The rank gradient is poorly identified. Check the stratum sizes.':
        '秩梯度难以识别。请核查各层样本量。',
    'The rank model could not find a stable step.': '秩模型未能找到稳定的迭代步长。',
    'The rank model did not converge.': '秩模型未收敛。',
    'Extreme extrapolation at the rank boundaries. Check the grouping and sample sizes.':
        '秩边界处的外推过于极端。请核查分组及样本量。',
    'The relative gradient interval exceeds the reportable range.':
        '相对梯度区间超出可报告范围。',
    'Specify an absolute equivalence margin strictly between 0 and 1.':
        '请指定大于 0 且小于 1 的绝对等效界值。',
    'Supply a table.': '请提供表格。',
    'Unknown survey procedure.': '未知的调查分析方法。',
    'Use at most 100 prespecified groups.': '最多支持 100 个预先指定的组。',
    'Set two integer scale endpoints between −10,000 and 10,000.':
        '请在 −10,000 至 10,000 之间设置两个整数作为量表端点。',
    'Use two complete integer ratings per item within the declared scale. Omit headers.':
        '每个条目请提供两个完整的整数评分，均需在指定量表范围内。请勿包含表头。',
    '{} must be an integer between {} and {}.': '{}必须为 {} 至 {} 之间的整数。',
    '{} must be between {} and {}.': '{}必须在 {} 至 {} 之间。',
    'No reportable cells at the current minimum of {}. Check complete cases or remove a grouping field. Both event and non-event counts must reach the minimum.':
        '当前最小计数为 {}，没有可报告的单元格。请核查完整个案或移除一个分组字段。事件和非事件计数都必须达到最小计数。',
}


_NUMBER = r"[-+−\d,.eE<>%∞]+"
_INTERVAL = re.compile(fr"({_NUMBER}) to ({_NUMBER})")
_TOKEN = (
    fr"(?:{_NUMBER} to {_NUMBER}|{_NUMBER}|A [<=>] B|ratio|difference|"
    r"Equivalence supported|Equivalence not established|Undefined|unstable)"
)


def _pattern(source, token):
    """Turn generated {} slots into captures without interpreting punctuation."""
    pattern = f"({token})".join(re.escape(x) for x in source.split("{}"))
    return re.compile(pattern)


# A few result fields combine multiple whole sentences. Match them in order
# without replacing words inside user-supplied names, even if these read like
# the name of a method or one of our table headers.
_PARTS = [
    (_pattern(source, _TOKEN), target)
    for source, target in sorted(_NARRATIVE.items(), key=lambda item: -len(item[0]))
    if not source.startswith("Ordinary least squares for ")
]
_CELLS = [
    (_pattern(source, _NUMBER), target)
    for source, target in _LABELS.items() if "{}" in source
]
_WARNINGS = [
    (_pattern(source, r".+?"), target)
    for source, target in _ERRORS.items() if "{}" in source
]


def _value(text):
    pair = _INTERVAL.fullmatch(text)
    if pair:
        return " 至 ".join(pair.groups())
    return _LABELS.get(text, text)


def _cell(value):
    if not isinstance(value, str):
        return value
    if value in _LABELS:
        return _LABELS[value]
    if " " in value:
        for pattern, translation in _CELLS:
            matched = pattern.fullmatch(value)
            if matched:
                return translation.format(*matched.groups())
        return _value(value)
    return value


def _text(text):
    if text in _NARRATIVE:
        return _NARRATIVE[text]
    if text in _LABELS:
        return _LABELS[text]
    # The outcome is supplied verbatim by the researcher. It may contain
    # spaces, punctuation or even a string that is itself a translated term.
    if text.startswith("Ordinary least squares for "):
        for source, target in _NARRATIVE.items():
            if source.startswith("Ordinary least squares for "):
                match = _pattern(source, r".+?").fullmatch(text)
                return target.format(*match.groups()) if match else text
    remaining = text.strip()
    translated = []
    while remaining:
        for pattern, target in _PARTS:
            match = pattern.match(remaining)
            if match:
                translated.append(target.format(*map(_value, match.groups())))
                remaining = remaining[match.end():].lstrip()
                break
        else:
            # A new or unknown template must not silently drop information.
            return text
    return "".join(translated)


def error(message):
    """Translate a backend validation message, preserving all field values."""
    message = str(message)
    if message in _ERRORS:
        return _ERRORS[message]
    # The demand tool prefixes invalid percentages with a user-defined
    # service label, which may itself contain dashes or translated words.
    label, separator, reason = message.rpartition(" — ")
    if separator and reason in _ERRORS:
        return label + separator + _ERRORS[reason]
    for pattern, target in _WARNINGS:
        match = pattern.fullmatch(message)
        if match:
            args = match.groups()
            # The first slot here is a literal column name, not a role.
            if not message.startswith("Expected a number in "):
                args = tuple(_FIELD_NAMES.get(x, x) for x in args)
            return target.format(*args)
    if re.search(r"[\u4e00-\u9fff]", message):
        return message
    fallback = "操作未能完成，请检查输入和设置。"
    return fallback + ("原始提示：" + message if message.strip() else "")


def _distinct(label, names):
    # Source columns can already be called 均值, 合并结果, etc. Keep those
    # names untouched and disambiguate only the generated Chinese label.
    if label not in names:
        return label
    candidate = label + "（统计量）"
    index = 2
    while candidate in names:
        candidate = f"{label}（统计量 {index}）"
        index += 1
    return candidate


def _quantitative(path, result):
    spec = result["spec"]
    pooled = path == "quant/pool"
    regression = spec.get("kind") == "ols"
    group_count = sum(bool(spec.get(key)) for key in ("group", "second"))
    first, separator, suffix = result["title"].partition(" · ")
    if pooled and not spec.get("label"):
        suffix = _cell(suffix)
    localized = dict(result, title=_cell(first) + separator + suffix,
                     summary=_text(result["summary"]), methods=_text(result["methods"]))
    # Retain the internal axis identifier and all analysis specifications.
    for key in ("table", "contrast", "sensitivity"):
        rows = result.get(key)
        if not rows:
            continue
        skip = 0 if pooled or regression or key == "sensitivity" else group_count
        header = rows[0][:skip]
        for name in rows[0][skip:]:
            header.append(_distinct(_cell(name), header))
        localized[key] = [header] + [list(row) for row in rows[1:]]
    table = localized["table"]
    if pooled or regression or not group_count:
        # All other row/point names identify participants' own categories,
        # measurement columns, studies or cohorts and must remain unchanged.
        i = len(table) - 1 if pooled else 1
        translated = _distinct(_cell(table[i][0]), {r[0] for r in table[1:] if r is not table[i]})
        table[i][0] = translated
        if result.get("points"):
            points = [list(row) for row in result["points"]]
            points[i - 1][0] = translated
            localized["points"] = points
    return localized


def localize(path, result):
    """Return a Chinese presentation of a supported result without mutating it."""
    if not isinstance(result, dict):
        return result
    if path.startswith("methods/"):
        localized = dict(result)
        for key in ("title", "method", "note"):
            if key in result:
                localized[key] = _text(result[key])
        if "table" in result:
            localized["table"] = [[_cell(value) for value in row] for row in result["table"]]
        return localized
    if path == "paired":
        context = dict(result["context"])
        if result["mode"] in ("counts", "sdr"):
            context["weighting"] = _cell(context["weighting"])
        metrics = {key: _cell(value) for key, value in result["metrics"].items()}
        return dict(result, context=context, metrics=metrics)
    if path == "quant/profile" and result.get("issue"):
        return dict(result, issue=error(result["issue"]))
    if path in ("quant/analyze", "quant/pool"):
        return _quantitative(path, result)
    # The demand endpoint contains codes, input metadata and numbers only.
    return result
