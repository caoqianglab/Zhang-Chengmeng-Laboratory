# Methods toolkit

Choose the estimand, unit, threshold and acceptable uncertainty with research partners before examining results. Use approved, de-identified observations. All tools operate locally. Requests send inputs to the process running on the same computer. Output is temporary unless downloaded or pinned. Review disclosure risk before sharing even an aggregate. Reports and spreadsheet exports are unencrypted.

## Working with the catalogue · 使用方法工具箱

1. Identify the unit represented by one row. Open the calculator and read **When to use it** and **Reading the estimates**. The numbered labels use the example width. The input instructions specify when additional columns are possible.
2. Choose **Load example** to inspect a synthetic table or use **Edit cells** to enter your own. **Clear inputs** restores the initial settings and removes the example marker. The grid edits up to 250 rows, 64 columns and 1,200 cells. For larger datasets paste text or load a UTF-8 file.
3. In **Select or reorder columns**, enter one-based positions such as `3,1`. A blank field uses all columns. The same order applies to every row. An invalid order stops computation. Check missingness before projection. Tables are limited to 50,000 rows and each method imposes its own conditions.
4. Read the units on every setting. A fraction of 0.95 is equivalent to 95 on a percent scale. **Restore defaults** affects the additional settings. **Keep for comparison** temporarily preserves one result until you leave this calculator. Change a single prespecified assumption and calculate again.
5. **Export settings** saves a JSON record of the method, additional settings, projection and a fingerprint for the input and options. Keep a secure copy of the original input separately. The settings file does not reconstruct observations. Add findings and export tables independently.

1. 先明确每行代表一个人、一个组还是一项研究，阅读“适用场景与研究设计”和“结果解读与注意事项”。编号标签对应示例列数，允许增加列的情况见输入框上方说明。
2. “载入示例”用于练习。“清空输入”还原初始设置并移除示例标记。可以在“逐格录入”中填写最多 250 行、64 列、合计 1200 格。大表请直接粘贴或导入 UTF-8 文件。
3. 选列从 1 起计，填 `3,1` 会对每行依次取原表第三列和第一列。留空则使用全部列。选列前请检查缺失值。表格最多 5 万行，各分析还要求满足具体的数据条件。
4. 注意参数单位，小数 0.95 对应百分数 95。“恢复默认参数”还原附加分析选项。“保留作对照”暂存一次计算，离开该工具时清除。每次调整一个事先规定的假设并重算，可检查结论的稳定性。
5. “导出参数”将方法、附加参数、选列顺序及数据与参数指纹存为 JSON。复算时还需单独妥善保存输入数据。研究发现和完整表格分别保存。

[Population measures and survey design](Toolkit-epidemiology.md) · [Evidence synthesis](Toolkit-meta.md)

## Related methods

The searchable toolkit has 120 calculators and six links to dedicated workspaces. Input tables use commas or tabs, one line per observation with no header. Use a decimal point for numbers. See the accompanying short examples for [direct standardization, pooling multiply imputed estimates and exact McNemar tests](Composition.md), [weighted Cohen’s κ and nominal Krippendorff’s α](Concordance.md) and [study selection agreement and search overlap](Diagnostics.md). The [response audit](Response-audit.md) addresses overlapping answer categories. The [quantitative guide](Quantitative.md) covers the regression, synthesis and plotting workspaces.

For a UTF-8 file up to 3 MB, select **Skip the first line as a header** before choosing **Load CSV or TSV** if a header is present. Review the loaded text, variable order and row count. A failed load retains the previous input. New results replace the preview. **Add finding** retains up to 40 result rows. Use the direct CSV export for the complete table.

- [Meta-regression, prediction intervals for ratios, paired equivalence, ICC and ROC/AUC](Research-methods.md)
- [Clustered survey rates, paired prevalence, trends, inequality and two-group proportion equivalence](Survey-methods.md)
- [Service preference and receipt, reported denominator check and independent group proportions](Denominators.md)
- [Exact two-group comparison, stratified odds, gap decomposition, service pathways and nonresponse](Advanced-access.md)
- [Logistic regression, modified Poisson, Welch difference and rank comparison](Advanced-models.md)

## Planning

**Power and sample size** solves the two-sided noncentral t power equation by integer bisection. Define d as the planned mean difference divided by a common SD for two equal independent groups or the mean change divided by the SD of paired differences. With n completed observations per group, degrees of freedom are 2n − 2 and the noncentrality is d√(n/2). For n pairs they are n − 1 and d√n. The implementation evaluates both tails as the upper tail of a noncentral F distribution with one numerator degree of freedom, the same denominator degrees of freedom and the squared noncentrality. Recruitment rounds n divided by the retained fraction up to the next integer. The smaller and larger designs vary completed n by approximately 20%. Select a meaningful difference before studying achieved estimates.

**Survey precision** uses the 95% normal critical value and rounds z²p(1−p)D / m² upward. D is a user-chosen design effect, m the absolute half-width. The comparison with p = 0.5 shows the maximum variance at the same m. The approach requires adequate expected cell counts. It cannot address selection bias.

**Protocol history** records one copy of the declared plan, study question, context of the decision and local UTC time for each amendment. A SHA-256 fingerprint covers the version fields and the previous fingerprint. The comparison view highlights differences against a chosen version. Keep a dated copy with an independent custodian for external registration or verification.

**Inclusive instruments** supports optional write-in responses and separate sensitive-item rationales. See [Community](Community.md).

## Measurement

**Scale reliability** expects complete numeric observations with all items oriented consistently. With k items, raw-score alpha is k/(k−1) times one minus the ratio of summed item variances to total-score variance. Corrected item correlations exclude the corresponding item. The percentile interval resamples complete rows 500 times with seed 7129 and uses finite estimates if at least 450 are available. Alpha after dropping an item is undefined for a two-item scale. Evaluate construct interpretation and cultural adaptation separately.

**Bland–Altman agreement** calculates B − A within pairs, the t interval around the mean bias and limits at the mean ±1.96 sample SDs. Limits describe dispersion of differences. They require independent pairs and roughly constant variance. Pair the calculation with a visual inspection against the mean of the two measurements.

**Coding agreement** counts paired coding decisions at the excerpt level. See [Community](Community.md) for observed agreement, chance correction, disagreement resolution and scope of quotations.

## Inference

**Two-group effects** uses independent binary observations. Newcombe intervals combine opposite Wilson deviations in quadrature. Log risk and log odds ratios have large-sample normal intervals. For a boundary cell, the ratio calculations add 0.5 to each cell, while the risk difference keeps the observed fractions. Repeated observations need a matched analysis.

**Multiplicity control** uses all entered p-values as one family. It applies reverse cumulative minima to the Benjamini–Hochberg adjustment and forward cumulative maxima to Holm, caps each adjusted value at one and restores the input order. The Bonferroni column is min(mp, 1).

**Equivalence testing** uses two one-sided t tests of a specified estimate against symmetric margins at α = 0.05. The larger p-value governs the joint decision. Equivalence requires the 90% interval strictly inside the prespecified bounds. Failure to reject an ordinary difference test does not establish equivalence.

**Regression and contrasts** and **Evidence synthesis** are full workspaces. See [Quantitative methods](Quantitative.md) for HC3, paired change, independent group contrasts, between-study variance, interval conventions and influence diagnostics.

## Equity and policy

**Response audit** treats choices as non-exclusive. It distinguishes people from selections. See [Response audit](Response-audit.md) for denominators, overlap and reporting controls.

**Intersectional privacy** compares the number of observed categories and proportions of small cells and affected rows for two fields separately and jointly. It returns no row labels. Do not publish a diagnostic if its margins could expose individuals. Review planned outputs jointly across analyses.

**Missing outcome bounds** assumes a binary endpoint with y events among n observed and N eligible. The identification interval is [y/N, (y+N−n)/N]. It assesses missing outcomes. It provides no rationale for assigning a participant an identity.

**Survey weights** compares equal, supplied and 95th-percentile capped weights. With normalized weights p and n independent observations, effective n is 1/Σp² and the variance approximation is n/(n−1) times Σp²(y−ȳw)². This diagnostic does not handle strata, primary sampling units or replicate weights.

**Policy comparison** expects four independent repeated cross-sections, each an event count and total. Enter exposed before and after, then comparison before and after. The difference in differences subtracts the comparison change from the exposed change. The standard error is the square root of the sum of four binomial variances p(1−p)/n. The display scales changes to percentage points. Assess shared shocks, clustering, policy implementation, population composition and pre-trends before interpreting any difference.

## Further reading

- [Two-sample t power and its parameters](https://www.statsmodels.org/stable/generated/statsmodels.stats.power.TTestIndPower.solve_power.html)
- [Multiple-comparison procedures](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html)
- [Cochrane Handbook, Chapter 10](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-10)
- [Measuring Sex, Gender Identity, and Sexual Orientation, National Academies](https://doi.org/10.17226/26424)

