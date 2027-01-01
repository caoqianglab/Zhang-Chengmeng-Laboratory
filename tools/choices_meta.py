"""Bilingual advice for choosing settings before inspecting estimates."""
CHOICES = {
    "meta_ratio_se": (
        "Select the confidence level printed beside the source interval, e.g. 90 for a 90% interval. Enter the ratio and both limits on their original positive scale and check any large log midpoint offset against the paper.",
        "选择原文区间注明的置信水平，例如 90% 区间填 90。比值及上下限均输入原始正数，对数中点偏移较大时请回查原文。"),
    "meta_combine_arms": (
        "Choose the confidence level for the combined mean. Pool disjoint arms at the same visit with compatible units and sample SDs, keeping a shared comparator separate.",
        "为合并均值选择置信水平。只合并同一时点、单位一致且人员互不重叠的组，输入样本标准差，共用对照组应单独保留。"),
    "meta_change_sd": (
        "Use an observed baseline to follow-up correlation if available, or enter a row for each plausible value. Confidence changes the t half-width for the mean change, while the correlation controls its SD and SE.",
        "优先使用同一批人基线与随访之间的实测相关系数，未知时可将几个合理取值分行输入。置信水平决定均值变化的 t 区间半宽，相关系数影响变化值的标准差和标准误。"),
    "meta_hedges": (
        "Choose A relative to B for A minus B in pooled SD units, and reverse the contrast if the study labels run the other way. Align scale directions before comparison and use the review’s confidence level.",
        "选 A 相对 B 时，以合并标准差为单位计算 A 减 B，研究组别相反时可切换方向。比较前先统一量表高低分的含义，置信水平沿用综述方案。"),
    "meta_rom": (
        "Put the reference group in the denominator. On a scale with a meaningful zero, A relative to B gives mean A divided by mean B with log-scale limits at the selected confidence level.",
        "将参照组放在分母，选 A 相对 B 得到 A 组均值除以 B 组均值。量尺应有实质零点，区间按所选置信水平在对数尺度上计算。"),
    "meta_peto": (
        "Set the numerator to the same group in every trial and select the confidence level for the odds ratio. Peto weighting is best suited to rare events, balanced allocation and effects near one.",
        "各项试验统一分子组别，按方案选择比值比的置信水平。Peto 法较适合事件稀少、两组分配接近均衡且比值比接近 1 的情形。"),
    "meta_mh_rr": (
        "For exposed risk divided by reference risk choose A relative to B when A is exposed. Use the same observation window in all strata and select confidence for the common risk ratio.",
        "若 A 为暴露组，选 A 相对 B 可得到暴露组风险除以参照组风险。各层应采用相同观察窗口，置信水平用于共同风险比区间。"),
    "meta_prevalence": (
        "Use a common effect for a shared underlying proportion or random effects for variation across comparable settings. For a sample with all or no events, either review it before analysis or add 0.5 to both cells and assess sensitivity.",
        "各研究估计同一总体比例时选共同效应，可比场景之间存在真实差异时选随机效应。如果样本全有或全无事件，可选择暂停核查，或两格各加 0.5 并评估校正的影响。"),
    "meta_fisher_z": (
        "Choose a common effect if all studies estimate one correlation or random effects for varying correlations. Enter Pearson r and the number of complete pairs to obtain confidence limits converted back to r.",
        "各研究估计同一个相关系数时选共同效应，允许相关系数随场景变化时选随机效应。输入皮尔逊 r 和有效配对人数，所选置信区间将转换回 r 尺度。"),
    "meta_cumulative": (
        "Order rows by the planned sequence, such as publication date, and use the same pooling model throughout. Choose random effects for genuine variation across studies and interpret each confidence interval as a separate look at overlapping evidence.",
        "按预定顺序排列各行，例如按发表时间排序，全程保持同一合并模型。研究间存在真实差异时宜选随机效应，相邻步骤的置信区间会共用前面研究的数据。"),
    "meta_subgroups": (
        "Assign a distinct integer to each prespecified subgroup and choose the confidence level for each pooled effect. Use the between-group Q test to compare subgroups, since overlapping intervals alone cannot settle the comparison.",
        "为每个预设亚组指定独立整数编码，选择各组合并效应的置信水平。比较亚组应看组间 Q 检验，单凭区间是否重叠难以判定组间差异。"),
    "meta_q_profile": (
        "Use 95 for a conventional two-sided Q-profile interval, or match a different level specified in the review. Interpret τ on the effect scale and τ² in squared units.",
        "常规双侧 Q 剖面区间可填 95，若综述已另定置信水平则按方案填写。τ 与效应量单位相同，τ² 的单位为效应量单位的平方。"),
    "meta_tau_sensitivity": (
        "Use modified Knapp–Hartung to retain a t reference and a variance floor, especially with few studies. The normal option shows how conclusions depend on the interval method when the confidence level and study set stay fixed.",
        "修正 Knapp–Hartung 法采用 t 分布并设置方差下限，研究数较少时尤其值得考虑。保持研究集合和置信水平不变，切换正态近似可评估区间方法对结果的影响。"),
    "meta_egger": (
        "Choose the confidence level for the intercept before inspecting asymmetry and use at least ten studies with different SEs. An intercept away from zero also warrants checking differences in design and measurement.",
        "查看不对称性之前先选定截距的置信水平，并纳入至少十项标准误有差异的研究。截距偏离零时也应检查研究设计和测量方法是否有差异。"),
    "meta_begg": (
        "Automatic selection accounts for ties and study count. Exact Kendall inference requires untied ranks of both residuals and variances, while the normal approximation accommodates ties in larger sets.",
        "自动模式会根据并列秩和研究数量选择算法。精确 Kendall 检验要求残差和方差的秩均无并列，较大样本存在并列秩时可用正态近似。"),
    "meta_pet_peese": (
        "Use a common confidence level to compare both intercepts at zero sampling error. PET uses SE and PEESE uses its square, so supply unsquared study SEs and examine sensitivity to extrapolation.",
        "选择同一置信水平，比较抽样误差为零时两种外推截距。PET 使用标准误，PEESE 使用其平方，输入时请填标准误原值，并比较两种外推的差异。"),
    "meta_combine_p": (
        "Choose Fisher to combine independent p-values with no weights. Choose weighted Stouffer when weights were specified in advance and use aligned one-sided p-values if the hypothesis is directional.",
        "合并相互独立且不加权的 p 值时选 Fisher 法。有预先设定的权重时可选加权 Stouffer 法，若假设有方向，应统一单侧 p 值的方向。"),
    "meta_bucher": (
        "Use the log setting for natural log ratios and log SEs, or the additive setting for differences and their SEs. Choose A relative to B for the A-versus-C estimate minus the B-versus-C estimate, with C defined identically in both comparisons.",
        "比值类数据选对数尺度，输入自然对数比值和对应标准误，均差类数据选相加尺度。选 A 相对 B 时计算 A 对 C 减去 B 对 C，两项比较中的共同参照 C 应定义一致。"),
    "meta_correlated": (
        "Use a within-study correlation supported by repeated measures or overlap data and rerun with plausible alternatives. A study contributing m estimates requires ρ above −1/(m − 1) for a positive definite covariance matrix.",
        "根据重复测量或样本重叠资料设定研究内相关系数，并用其他合理取值复算。若单项研究有 m 个估计，ρ 需高于 −1/(m − 1)，才能保证协方差矩阵正定。"),
    "meta_bayes": (
        "Use external information for the prior mean, prior SD and fixed between-study SD τ, all on the input effect scale. For log ratios, threshold 0 corresponds to ratio 1, and credible mass is a percentage.",
        "用外部信息指定先验均值、先验标准差和固定的研究间标准差 τ，均与输入效应同尺度。对数比值的阈值 0 对应原始比值 1，可信区间概率按百分数填写，并建议比较几组合理的先验。"),
    "precision": (
        "For a planned 95% interval with ±3 percentage points, enter 95 for confidence and 0.03 for margin. Use 0.5 for the proportion if planning conservatively.",
        "置信水平应与最终报告的比例区间一致。若希望 95% 区间半宽为 3 个百分点，置信水平填 95，半宽填 0.03，缺乏先验资料时预计比例可取 0.5。"),
    "weights": (
        "Set the lower and upper percentiles to 0 and 100 to retain all supplied weights, or try 1 and 99 to examine the influence of both tails. Compare effective sample size and the mean at the same confidence level.",
        "下限和上限分别填 0 和 100 可保留原始权重，也可将下限设为 1、上限设为 99，评估两端极端权重的影响。固定置信水平后比较有效样本量与均值。"),
    "agreement": (
        "Choose B − A when B is the new measurement and positive bias means it reads higher. Coverage sets the expected spread of individual differences, while confidence applies to the mean bias.",
        "若 B 是新测量方法，选 B 减 A 后正偏差表示新方法读数较高。覆盖率决定个体差值的一致性界限，置信水平用于平均偏差区间。"),
    "equivalence": (
        "A one-sided α of 0.05 yields a 90% two-sided equivalence interval. Express the symmetric margin in the same units as the estimate and choose it before examining results.",
        "单侧 α 按小数填写，取 0.05 时对应 90% 双侧等效性区间。对称等效界值应在查看结果前确定，单位与估计值一致。"),
    "adjust": (
        "Choose BH for false discovery rate control under independence or suitable positive dependence and BY for arbitrary dependence. Holm protects the family-wise error rate under arbitrary dependence, while Hochberg requires independence or suitable positive dependence.",
        "控制错误发现率时，检验独立或符合适当正依赖条件可选 BH，任意依赖结构可用 BY。控制族错误率时 Holm 适用于任意依赖结构，Hochberg 要求独立或符合适当正依赖条件。"),
    "fisher": (
        "Use a two-sided test unless a directional hypothesis was specified in advance. Choose A > B for a higher event probability in the first row, or A < B for a lower one.",
        "未预先设定方向时选双侧检验。假设首行 A 组的事件概率高于第二行 B 组时选 A 大于 B，假设较低时选 A 小于 B。"),
    "mcnemar": (
        "Use the exact two-sided option for few discordant pairs and select increase or decrease only for a prespecified direction. With at least ten discordant pairs, compare the asymptotic test with and without continuity correction.",
        "不一致配对较少时宜用精确双侧检验，预先指定方向时可选单侧增加或减少。至少有十对不一致配对时，可比较渐近检验经连续性校正前后的结果。"),
    "prediction_interval": (
        "Use Student t to reflect the study count, especially for small syntheses, and compare with the normal approximation at the same confidence level. Enter τ as a log-scale SD and report the prediction limits for a comparable new setting.",
        "研究数较少时宜选 Student t 分布，另可在相同置信水平下比较正态近似。τ 填对数尺度上的标准差，预测界限对应一个可比的新场景。"),
    "binary": (
        "Place the reference group second and choose the addition applied to all four cells for ratio estimates if a cell is zero. Compare plausible corrections at a fixed confidence level while the risk difference retains its original counts.",
        "将参照组放在对比方向的后面。出现零格时，比值估计会对四格同时加上所设校正量，可固定置信水平比较不同校正量，风险差仍采用原始计数。"),
    "welch": (
        "Use Welch when the group variances may differ, especially with unequal sample sizes. Choose a common SD only when the design supports equal population variances and set confidence for the A minus B mean difference.",
        "两组方差可能不同时宜选 Welch 法，样本量不平衡时尤应注意。研究设计支持总体方差相等时可选合并标准差，置信水平用于 A 减 B 的均差区间。"),
    "selection": (
        "Choose the group whose eligible outcome risk you want to examine first. A relative to B reports A minus B in percentage points, so its lower bound assigns the fewest additional events to A and the most to B.",
        "将关注的组放在前面，选 A 相对 B 时，结果为所有符合条件者中 A 减 B 的风险差，单位为百分点。下界对应 A 组新增事件最少、B 组最多的情景。"),
    "composition_gap": (
        "Choose the direction to match the observed gap in your report. Reversing A and B changes the signs of the within-stratum and composition components, both expressed in percentage points.",
        "对比方向应与报告中的实际差距一致。对调 A 和 B 会同时改变层内效应与构成效应的正负号，两部分均以百分点表示。"),
    "mh": (
        "Use A relative to B when the reference group occupies the last two columns in each stratum. Reversing the comparison gives the reciprocal common odds ratio and preserves the two-sided association test.",
        "每层最后两列为参照组时，选 A 相对 B。反向比较得到共同优势比的倒数，双侧关联检验结果保持不变。"),
    "rank_sum": (
        "A relative to B reports the probability that a value drawn from A exceeds one from B with half credit for ties. Reverse the contrast if smaller values represent improvement and B is the reference.",
        "选 A 相对 B 时，报告从 A 组随机抽取的数值大于 B 组的概率，并列值计半。若较小数值代表改善且 B 为参照，可反向比较以表示 A 更小的概率。"),
    "standardize": (
        "Use supplied weights for an external standard or choose an original group or the combined sample as a fixed target. Set contrast direction separately so changing the comparison preserves the selected population.",
        "采用外部标准人群时选输入权重，也可指定原始某组或两组合并样本作为固定标准。比较方向与标准人群分别设置，反向比较时仍可保持同一标准。"),
    "paired_rates": (
        "Choose follow-up minus baseline for a positive change when the event becomes more common. To express a reduction as positive, choose baseline minus follow-up while keeping the original input order.",
        "希望事件增加显示为正值时选随访减基线，希望事件减少显示为正值时选基线减随访。输入的四格计数顺序保持不变。"),
    "auc": (
        "Use higher scores when larger measurements indicate the event and lower scores when smaller measurements indicate it. Establish the direction from the score definition before assessing discrimination.",
        "较大测量值表示更可能发生事件时选较高分值，反之选较低分值。评估区分度前应按评分定义确定方向。"),
    "trend": (
        "Order strata by the measured exposure or resource gradient and use a two-sided test unless direction was specified in advance. Increasing means event probability rises with row order, which should never be based on identity categories.",
        "按实测暴露或资源水平排列各层，未预先指定方向时选双侧检验。递增表示假设事件概率随行序升高，身份类别不应人为排序。"),
}
