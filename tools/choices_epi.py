"""Practical configuration notes for epidemiology and equity methods."""
CHOICES = {
    'epi_rate': (
        'Convert observation time to years before pooling. Choose 1,000 person-years for routine reporting or 100,000 for rare events, and use exact Poisson limits for sparse or zero counts at the planned confidence level.',
        '先将观察时间统一换算为年。常规报告可选每千人年，罕见事件可选每十万人年。计数较少或为零时，按预定置信水平使用泊松精确区间。'),
    'epi_irr': (
        'Choose A relative to B to make B the reference, or reverse the direction to report B relative to A. The time multiplier rescales the two rates while the confidence setting determines the ratio interval.',
        '选择甲相对于乙时以乙组为参照，也可反向报告乙相对于甲。人年倍数改变两组发生率的显示单位，置信水平决定率比区间的宽度。'),
    'epi_dsr': (
        'Enter reference counts or shares for identical age bands in each analysis. Choose a common reporting unit and confidence level so the crude rates, standardized rates and gamma intervals remain comparable.',
        '每次分析采用相同年龄分组，标准权重可填参考人口数或构成比。统一报告单位和置信水平，便于比较粗率、标化率与伽马区间。'),
    'epi_smr': (
        'Convert rates reported per 100,000 person-years to the required per-1,000 unit by dividing by 100. Use exact limits when counts are small and reserve the log approximation for positive, sufficiently large observed totals.',
        '若参考率按每十万人年报告，除以 100 即可换成要求的每千人年。计数较少时选精确区间，观察总事件数为正且较大时可采用对数近似。'),
    'epi_mh_rate': (
        'Put the reference service in the denominator in every stratum and choose the same confidence level as for the crude comparison. If strata show large differences in direction, inspect separate rate ratios before interpreting a common ratio.',
        '每层都将参照服务放在分母，置信水平与粗率比分析保持一致。若各层差异方向明显不一，先分别检查各层率比，再判断共同率比的含义。'),
    'epi_paf': (
        'Use reference RR 1 to project the reference exposure category, or enter another category’s RR on that same scale. Set the target burden to the observed event total for the population and period under study.',
        '将参照风险比设为 1 表示以原参照暴露类别为目标，也可填同一尺度上其他类别的风险比。目标负担填研究人群在指定时期内的事件总数。'),
    'epi_pif': (
        'Enter 0.5 to model half the planned shift or 1 for the complete shift. Set the burden to the baseline event count and hold it fixed when comparing uptake scenarios.',
        '分布改变的实现比例填 0.5 表示完成计划变化的一半，填 1 表示全部实现。负担填基线事件总数，在不同实现情景间保持一致。'),
    'epi_interaction': (
        'Choose non-event to analyse the complementary outcome without recoding counts. Prespecify the confidence level and use zero as the null for absolute interaction and RERI, or one for the ratio of risk ratios.',
        '选择非事件即可分析相反的结局，无需手动改写计数。预先确定置信水平，绝对交互与相对超额风险以零为无交互值，风险比之比以一为无交互值。'),
    'epi_evalue': (
        'Set reference RR to 1 to assess attenuation to no association. For a decision threshold such as RR 1.2, enter 1.2 and keep the exposure direction consistent with the reported ratio and both limits.',
        '若要评估将关联减弱至无关联所需的混杂强度，参照风险比填 1。若关注风险比 1.2 这一阈值，则填 1.2，并保持暴露方向与原始风险比及上下限一致。'),
    'epi_confounder': (
        'Enter the outcome risk ratio comparing presence with absence of the confounder, common to both groups. Start at 1 as a check, then assess plausible protective values below 1 and adverse values above 1 for an adverse endpoint.',
        '输入混杂因素存在相对于不存在时的结局风险比，两组共用这一参数。可先填 1 核对原估计，再针对不良结局考察小于 1 的保护性取值和大于 1 的危险性取值。'),
    'epi_misclass': (
        'Choose group-specific parameters when recording systems differ, or use A for both if one validation study applies to both groups. A relative to B reports the risk difference A minus B.',
        '记录系统不同时选分组设定，若甲组的验证参数可推广到两组，选两组均用甲组参数。甲相对于乙表示报告甲组风险减去乙组风险。'),
    'epi_selection': (
        'Use no continuity correction with positive cells. If a count is zero, choose 0.5 for all four cells and repeat at alternative inclusion probabilities because the selected confidence interval treats those probabilities as fixed.',
        '所有单元格均为正数时无需连续性校正。有零格时可选择四格均加 0.5，再改变纳入概率重复估计，因为所选置信区间将纳入概率视为固定值。'),
    'epi_strata': (
        'Apply the finite correction when sampling without replacement from a fixed population. Omit it for a wider target population, retaining stratum sizes for weighting and the confidence level specified in the survey plan.',
        '从固定总体中不放回抽样时选有限总体校正。推断至更广泛总体时可不作该校正，仍需保留层别人口数以计算权重，并采用调查方案规定的置信水平。'),
    'epi_brr': (
        'Enter 0 for ordinary BRR or the published Fay coefficient for a modified design. Choose the mean for binary proportions and total for population counts when the weights expand to the population.',
        '普通 BRR 的 Fay 系数填 0，修正设计按数据说明填入实际系数。二分类比例选均值，若权重可推算至总体且需估计人数则选总量。'),
    'epi_rake': (
        'Tolerance measures absolute error in proportions, so 0.001 allows 0.1 percentage point. Increase the iteration cap if convergence is slow and check category coverage and target consistency before loosening tolerance.',
        '误差限按比例的绝对差衡量，0.001 对应 0.1 个百分点。收敛缓慢时可增加最大迭代次数，在放宽误差限前先核查类别覆盖与目标比例是否一致。'),
    'epi_ipw': (
        'Use ATE for the full population, ATT for exposed participants or ATO for participants with overlapping exposure probabilities. A trim threshold of 0.05 retains scores from 0.05 to 0.95 and changes the target population.',
        '关注全体人群选 ATE，关注暴露组选 ATT，关注两组倾向评分重叠的人群选 ATO。剔除阈值设为 0.05 时保留 0.05 至 0.95 的评分，目标人群随之改变。'),
    'epi_balance': (
        'Use the root mean variance as a symmetric reference or the exposed group’s SD for an exposed-population target. An absolute threshold of 0.1 flags differences of at least one tenth of the reference SD for review.',
        '对两组同等看待时可用两组方差均值的平方根，目标为暴露人群时可用暴露组标准差。绝对阈值设为 0.1 时，差异达到参照标准差十分之一的协变量将提示复核。'),
    'epi_concentration': (
        'For an event proportion p and conventional concentration index C, Erreygers reports 4pC and Wagstaff reports C/(1−p). Selecting the complementary outcome reverses the sign of either corrected index with the resource ordering fixed.',
        '若事件比例为 p、常规集中指数为 C，Erreygers 校正得到 4pC，Wagstaff 校正得到 C/(1−p)。保持资源顺序不变，切换至相反结局会使两种校正指数的符号反转。'),
    'epi_theil': (
        'Choose people to give more weight to larger populations or equal subregions to compare local service systems on equal terms. Enter resources per resident in a common unit and keep region boundaries consistent across periods.',
        '选择按人口加权时，人口较多的地区权重较大。希望同等比较各地服务系统时选子区等权。各地人均资源采用共同单位，跨期比较时保持分区边界一致。'),
    'epi_capture': (
        'Choose a minimum overlap before examining results, using the reliability of the source counts to guide the choice. The threshold controls whether an approximate interval appears, while confidence determines its width when available.',
        '查看结果前根据来源计数的可靠性确定最小重叠数。阈值决定是否显示近似区间，满足显示条件后，置信水平决定区间宽度。'),
}
