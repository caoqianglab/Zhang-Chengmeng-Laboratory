"""Parameter choices for clinical research methods."""
CHOICES = {
    'clin_km': (
        "For a 95% pointwise interval, enter 95 and choose log–log limits to keep bounds within the probability scale. Use the clipped normal option for comparison with analyses based on symmetric Greenwood errors.",
        "逐点置信水平设为 95% 时填 95。双对数变换可让界限保留在概率范围内，复核采用 Greenwood 对称误差的结果时可选截断正态近似。"),
    'clin_followup': (
        "Enter original event codes and keep follow-up in one unit, such as months. The additional quantile 0.90 requests the 90th percentile alongside the quartiles and may remain unreached if observations end early.",
        "保留原始事件编码，随访时间统一用月或其他相同单位。额外分位数填 0.90，可在四分位数之外查看第 90 百分位数，观察期较短时可能尚未达到。"),
    'clin_logrank': (
        "Use equal weights for a conventional log-rank comparison. When an early difference is the prespecified focus, Gehan–Breslow weights by the risk set size and Tarone–Ware by its square root for a milder emphasis.",
        "常规对数秩比较选等权。若研究方案预先关注早期差异，Gehan–Breslow 按风险集人数加权，Tarone–Ware 按其平方根加权，对早期的侧重较温和。"),
    'clin_rmst': (
        "Set τ in the recorded time units at a meaningful horizon with adequate follow-up in both groups. Enter 95 for a 95% interval and interpret the group 1 minus group 0 difference in the same units.",
        "按记录所用的时间单位填写 τ，选取对研究有意义且两组随访均充足的截断时点。置信水平填 95 表示 95%，组 1 减组 0 的差值沿用原时间单位。"),
    'clin_competing': (
        "Choose proportions or percentages for cumulative incidence and event-free survival. Select the endpoint for the additional cause-specific cumulative hazard H, which remains on its original scale even in percentage mode.",
        "累积发生率和无事件生存率可按比例或百分比显示。另选需要计算原因别累积风险 H 的事件类型，即使使用百分比显示，H 也保留原始尺度。"),
    'clin_cox': (
        "Use the comparison group as reference so the hazard ratio expresses the other group relative to it. Enter the confidence level as a percentage and consider a fixed-horizon mean difference if hazards vary disproportionately over time.",
        "通常将对照组设为参照，风险比表示另一组相对该组的瞬时风险之比。置信水平以百分数填写，若两组风险不成比例，可考虑比较指定时限内的平均无事件时间。"),
    'clin_accuracy': (
        "Choose Wilson intervals for routine estimates or Clopper–Pearson limits for conservative coverage with small counts. Enter 95 for 95% confidence and examine the denominator specific to each performance measure.",
        "常规估计可用 Wilson 区间，计数较少且希望覆盖率偏保守时可选 Clopper–Pearson 精确区间。置信水平填 95 表示 95%，请逐项核对各指标的分母。"),
    'clin_transport': (
        "Enter sensitivity, specificity and each plausible target prevalence as fractions, such as 0.90 for 90%. Set population size to a whole count like 1,000 to compare expected test yields at a common scale.",
        "灵敏度、特异度及各场景患病率均用小数填写，例如 90% 填 0.90。目标人群规模可设为 1000 等整数，便于在同一基数下比较各类预期检测结果。"),
    'clin_diag_size': (
        "For separate 95% intervals within five percentage points, set confidence to 95 and absolute half-width to 0.05. Choose loss as the fraction expected to lack evaluable paired test and reference results.",
        "若要求灵敏度和特异度各自的 95% 区间半宽不超过五个百分点，置信水平填 95，绝对半宽填 0.05。预期脱落比例按无法获得有效检测和参考标准配对结果的人数占比填写。"),
    'clin_delong': (
        "Choose one event direction for both scores and reverse one score beforehand if the two instruments run in opposite directions. The confidence percentage applies to the paired AUC difference A minus B.",
        "两套评分共用一个事件方向，若量表方向相反，请预先将其中一套反向计分。置信水平以百分数填写，区间针对配对的 AUC 差值，即 A 减 B。"),
    'clin_calibration': (
        "Fix the slope at one to estimate an overall shift in predicted log odds, or estimate both terms to assess prediction spread. Use independent probabilities strictly between 0 and 1 and enter confidence in percent.",
        "考察预测对数优势的整体偏移时，将斜率固定为 1。若还需评估预测值是否过于分散或集中，可同时估计截距和斜率，输入严格介于 0 与 1 之间的独立验证概率，置信水平以百分数填写。"),
    'clin_reliability': (
        "Start with three or five equal-width bands when events are scarce and use finer bands when each retains enough observations. The selected confidence percentage controls the Wilson interval for the observed event rate in each populated band.",
        "事件少时可从三段或五段等宽分组开始，各段样本充足时再细分。置信水平以百分数填写，用于各个非空分段实际事件率的 Wilson 区间。"),
    'clin_scores': (
        "Set the constant benchmark to a defensible baseline event probability, such as 0.15 from a prior cohort. Use the same benchmark across models so their Brier skill scores share a reference.",
        "基准概率应采用有依据的固定事件概率，例如既往队列事件率 15% 对应 0.15。各模型使用相同的基准概率，才能在统一参照下比较布里尔技能评分。"),
    'clin_netbenefit': (
        "Select a prespecified threshold range reflecting the relative costs of false positives and missed events, with 0.10 representing 10%. Choose the number of equally spaced thresholds to include both endpoints and capture relevant decisions.",
        "依据误报和漏报的相对代价预先选定阈值范围，10% 填 0.10。阈值数量包括起止两端，按等间距排列，请确保关心的决策阈值落在所选网格中。"),
    'clin_pr': (
        "Choose higher scores for events predicted by increasing values, or lower scores for a reverse-scored instrument. Preserve ties and evaluate models on the same observations because average precision depends on event frequency.",
        "评分越高越倾向于事件发生时选较高分值，反向量表选较低分值。保留同分记录，尽量在同一批观测上比较模型，因为平均精确率受事件频率影响。"),
    'clin_schoenfeld': (
        "For 80% power and a two-sided 5% level, enter 80 and 0.05 respectively, with 0.50 for equal allocation. Base the observable event fraction on planned enrolment, follow-up and expected censoring.",
        "把握度 80% 填 80，双侧检验水准 5% 填 0.05，等比例分组时组 1 分配比例填 0.50。请结合入组进度、随访时长及预期删失估算可观察事件比例。"),
    'clin_binary_size': (
        "Enter the two expected event probabilities as fractions and use the smallest meaningful difference for planning equal groups. For 90% power, two-sided α of 5% and 10% attrition, use 90, 0.05 and 0.10.",
        "两组预期事件概率用小数填写，按有实际意义的最小差异规划等比例分组。若把握度为 90%、双侧检验水准为 5%、预计脱落 10%，三个参数依次填 90、0.05、0.10。"),
    'clin_noninferiority': (
        "Select more events for a desirable outcome and fewer events for an adverse one. Prespecify the maximum acceptable absolute loss as a positive fraction, such as 0.05 for five percentage points, and use the protocol’s one-sided α.",
        "有利结局选事件率较高，不利结局选事件率较低。预先确定可接受的最大绝对损失，用正小数填写，例如五个百分点填 0.05，并按研究方案设定单侧检验水准。"),
    'clin_tipping': (
        "Set the A minus B target to zero for parity or 0.05 for an advantage of five percentage points. Increase the scenario count to examine more possible event totals among participants with missing outcomes in B.",
        "若关注两组持平，将 A 减 B 的目标率差设为 0，若要求 A 高出五个百分点则填 0.05。增加情境数可更细致地考察 B 组结局缺失者中各种可能的事件人数。"),
    'clin_fragility': (
        "Match the two-sided α to the original Fisher comparison, entering 0.05 for 5%. Use equally sized groups and retain the original event definition because the procedure adds events in the group with fewer observed events.",
        "双侧检验水准沿用原 Fisher 检验的设定，5% 填 0.05。两组须等大并保留原事件定义，因为此法会在观察到事件较少的组中逐次增加事件数。"),
}
