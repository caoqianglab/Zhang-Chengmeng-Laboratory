# General statistics

[All calculators](README.md)

Synthetic inputs · default settings · first three output rows at most.

<a name="stat_summary"></a>

## Distribution summary

Before comparing referral centres, examine waiting days, travel minutes and out-of-pocket costs separately. Preserve the measurement unit for each column.

**Input order**　One numeric column per measure. Use 2 or more rows and up to 24 columns in common units per column.

**Choosing the method**　Linear interpolation estimates the value between adjacent observations. Choose the inverse empirical CDF for an observed value, or the median-unbiased convention for small samples. Keep the convention fixed across groups.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Quartile rule | Linear interpolation | Linear interpolation · Median unbiased · Empirical inverse CDF |

**Synthetic input · omit headings**

Variable 1 · Variable 2 · Variable 3

```text
2,4,6
4,7,5
8,7,6
3,5,4
6,9,8
1,5,4
5,11,7
7,8,6
10,8,12
9,12,10
```

**Worked result**

Column summaries with sample SD and unscaled median absolute deviation.  Quartile rule = Linear interpolation

| Column | n | Mean | SD | Min | Q1 | Median | Q3 | Max | IQR | MAD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | 5.5 | 3.0277 | 1 | 3.25 | 5.5 | 7.75 | 10 | 4.5 | 2.5 |
| 2 | 10 | 7.6 | 2.5906 | 4 | 5.5 | 7.5 | 8.75 | 12 | 3.25 | 2 |
| 3 | 10 | 6.8 | 2.5734 | 4 | 5.25 | 6 | 7.75 | 12 | 2.5 | 1.5 |

**Interpretation**　Keep the quantile convention consistent across sites. A large gap between the mean and median suggests inspecting unusually long waits or recording errors.

Inspect the range and skew before choosing a location summary.

[Back to the catalogue](README.md)

<a name="stat_binomial"></a>

## Single proportion

Estimate the fraction completing a voluntary referral within 30 days. Define who was eligible and observed for the full window.

**Input order**　Events, total. One row per independent sample. Up to 60 rows. No weights.

**Choosing the method**　Enter 0.20 for a benchmark of 20%. Wilson gives a score interval. Continuity correction widens it. Choose exact binomial limits if conservative coverage matters, particularly with few events.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (fraction) | 0.95 | 0.8 – 0.999 |
| Null probability | 0.5 | 0 – 1 |
| Interval method | Wilson score | Wilson score · Clopper–Pearson · Continuity-corrected Wilson |

**Synthetic input · omit headings**

Events · Total

```text
0,25
12,50
20,40
```

**Worked result**

Two-sided exact binomial test with a separate two-sided interval.  Confidence level (fraction) = 0.95 · Null probability = 0.5 · Interval method = Wilson score

| Events | Total | Proportion | Lower | Upper | Exact p |
| --- | --- | --- | --- | --- | --- |
| 0 | 25 | 0 | 0 | 0.13319 | 5.9605e-08 |
| 12 | 50 | 0.24 | 0.14297 | 0.37413 | 0.00030586 |
| 20 | 40 | 0.5 | 0.352 | 0.648 | 1 |

**Interpretation**　Set the benchmark independently of observed completion. For small samples check interval width, especially if every eligible person completed the referral.

Treat each row separately. Intervals are pointwise and tests are unadjusted.

[Back to the catalogue](README.md)

<a name="stat_one_t"></a>

## One-sample t test

Compare a service’s mean response time against a published target. Use one observation per independently sampled request and retain the target’s time unit.

**Input order**　Enter one continuous measurement per independent unit, at least three rows.

**Choosing the method**　Enter the benchmark in the original units. Use a two-sided alternative unless the research plan specifies a direction. The confidence level controls the interval width.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Reference value | 0 | -1000000000000.0 – 1000000000000.0 |
| Alternative | Two-sided | Two-sided · Lower · Higher |
| Confidence level (fraction) | 0.95 | 0.8 – 0.999 |

**Synthetic input · omit headings**

Value

```text
3
5
4
6
8
3
7
9
4
6
10
8
```

**Worked result**

One-sample t inference. The interval always covers the mean difference on both sides.  Reference value = 0.0 · Alternative = Two-sided · Confidence level (fraction) = 0.95

| n | Mean | Difference | Lower | Upper | t | df | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 12 | 6.0833 | 6.0833 | 4.5881 | 7.5785 | 8.9549 | 11 | 2.2017e-06 |

**Interpretation**　Choose a one-sided test only for a direction agreed in advance. Read the estimated difference in hours alongside its interval.

Assume independent units and approximate normality of the sample mean. Set the direction before analysis.

[Back to the catalogue](README.md)

<a name="stat_signed"></a>

## Wilcoxon signed ranks

For paired patient-reported scores before and after service changes, preserve respondent matching and check whether the distribution of changes is roughly symmetric.

**Input order**　Before, after. Enter at least five complete pairs with a common measurement precision.

**Choosing the method**　Round after-minus-before changes to instrument precision. Wilcox drops zero changes, Pratt includes zeros in ranking, and split divides their ranks equally between signs. Report the rule when many pairs tie.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Alternative | Two-sided | Two-sided · Lower · Higher |
| Zero differences | Discard before ranking | Discard before ranking · Pratt · include in ranking · Split ranks equally |
| Round differences to decimals | 6 | 0 · 1 · 2 · 3 · 4 · 5 · 6 · 7 · 8 · 9 · 10 · 11 · 12 |

**Synthetic input · omit headings**

Before · After

```text
2,4
4,6
8,7
3,5
6,9
1,5
5,11
7,8
10,8
9,12
```

**Worked result**

After − before. Normal approximation with tie handling.  Alternative = Two-sided · Zero differences = Discard before ranking · Round differences to decimals = 6

| Pairs | Zeros | Median change | W | p |
| --- | --- | --- | --- | --- |
| 10 | 0 | 2 | 6 | 0.027191 |

**Interpretation**　Match rounding to the instrument’s precision and record how unchanged scores are handled. Many zero changes can affect rank totals appreciably.

Assume symmetric paired differences. With few nonzero differences, approximate p-values can be unstable.

[Back to the catalogue](README.md)

<a name="stat_normal"></a>

## Normality assessment

When checking assumptions for a model of appointment delays, examine residuals on the scale used for inference and inspect their distribution visually.

**Input order**　One value or model residual per line. Use 3–5,000 values, or ≥20 for the omnibus test.

**Choosing the method**　Shapiro–Wilk supports small samples. The omnibus test combines skewness and kurtosis and needs at least 20 values here. For a regression check the residuals on the fitted scale.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Test | Shapiro–Wilk | Shapiro–Wilk · D’Agostino–Pearson |

**Synthetic input · omit headings**

Value

```text
3
5
4
6
8
3
7
9
4
6
10
8
3
5
4
6
8
3
7
9
4
6
10
8
```

**Worked result**

Shape diagnostics with bias-corrected skewness and excess kurtosis.  Test = Shapiro–Wilk

| n | Skew | Excess kurtosis | W | p |
| --- | --- | --- | --- | --- |
| 24 | 0.16934 | -1.2005 | 0.92644 | 0.081179 |

**Interpretation**　Compare the selected test with the shape of the tails. Large samples may reveal slight departures with little impact on the target estimate.

A large p-value does not establish normality. Inspect tails and outliers. Corrected kurtosis requires four values.

[Back to the catalogue](README.md)

<a name="stat_corr"></a>

## Correlation and concordance

Explore the relationship between travel burden and satisfaction. Plot the paired values first to distinguish linear patterns from other monotonic trends.

**Input order**　X, Y. One independent pair per row. Use at least five pairs and avoid constant variables.

**Choosing the method**　Choose Pearson for a linear relation, Spearman for a monotonic trend or Kendall for pairwise ordering with ties. Choose the direction before inspecting the sign.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Coefficient | Pearson r | Pearson r · Spearman ρ · Kendall τ-b |
| Alternative | Two-sided | Two-sided · Lower · Higher |

**Synthetic input · omit headings**

X · Y

```text
2,4
4,6
8,7
3,5
6,9
1,5
5,11
7,8
10,8
9,12
```

**Worked result**

Pairwise association against zero. Rank tests account for ties.  Coefficient = Pearson r · Alternative = Two-sided

| Pairs | Coefficient | p |
| --- | --- | --- |
| 10 | 0.67542 | 0.032084 |

**Interpretation**　Use rank methods for ordered ratings when appropriate. A negative coefficient means higher values of one measure tend to accompany lower values of the other.

Check nonlinearity and clustering. The Spearman p-value is approximate, especially in small samples.

[Back to the catalogue](README.md)

<a name="stat_partial"></a>

## Partial correlation

Check the association between waiting time and satisfaction after accounting for prespecified factors such as travel time and baseline expectations.

**Input order**　X, Y, then 1–12 numeric covariates. Use independent rows with more people than columns plus one.

**Choosing the method**　Raw values target a linear association after adjustment. Rank transformation applies to both variables and every control. Include a sufficient adjustment set chosen from the study design.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Association scale | Pearson · values | Pearson · values · Spearman · ranks |
| Alternative | Two-sided | Two-sided · Lower · Higher |

**Synthetic input · omit headings**

X · Y · Covariate 1

```text
2,4,6
4,7,5
8,7,6
3,5,4
6,9,8
1,5,4
5,11,7
7,8,6
10,8,12
9,12,10
```

**Worked result**

Residual correlation after regressing both measures on the remaining columns and an intercept.  Association scale = Pearson · values · Alternative = Two-sided

| Partial r | t | df | p |
| --- | --- | --- | --- |
| 0.35411 | 1.0018 | 7 | 0.34981 |

**Interpretation**　Use the same scale for crude and adjusted comparisons. Changes in direction warrant examining covariate relationships and the records included in both analyses.

The t reference assumes multivariate normal observations and is approximate for ranks. Adjustment alone cannot establish causality.

[Back to the catalogue](README.md)

<a name="stat_anova"></a>

## One-way ANOVA

Compare average accessibility ratings across independently sampled service settings. Check whether the score has a meaningful numeric scale and comparable interpretation.

**Input order**　Group code, measurement. Independent rows, 2–12 numeric groups and ≥3 values per group.

**Choosing the method**　Welch allows group variances to differ and is useful with unbalanced group sizes. Use pooled variance if a shared within-group variance is justified by the design.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Variance assumption | Allow unequal variances | Allow unequal variances · Assume equal variances |

**Synthetic input · omit headings**

Group · Value

```text
1,7
1,6
1,9
1,4
1,10
2,12
2,9
2,11
2,8
2,13
3,5
3,4
3,7
3,8
3,3
```

**Worked result**

Welch test with approximate denominator degrees of freedom.  Variance assumption = Allow unequal variances

| Groups | F | df 1 | df 2 | p |
| --- | --- | --- | --- | --- |
| 3 | 7.4417 | 2 | 7.9683 | 0.015033 |

**Interpretation**　Allow unequal variances when group spreads differ. An overall difference invites planned comparisons to identify which settings account for the pattern.

A global result does not identify which groups differ. For pairs, match the variance assumption in the post hoc analysis.

[Back to the catalogue](README.md)

<a name="stat_variance"></a>

## Equality of variances

Services with similar average waits may differ in consistency. Examine variation by service type so that long and unpredictable delays remain visible.

**Input order**　Group code, measurement. Independent rows, 2–12 numeric groups and ≥3 values per group.

**Choosing the method**　Median centring reduces sensitivity to skewness. Mean centring matches the original Levene test. For a trimmed centre, omit both tails when computing the mean and use all observations for deviations.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Group centre | Brown–Forsythe · median | Brown–Forsythe · median · Levene · mean · 10% trimmed mean |

**Synthetic input · omit headings**

Group · Value

```text
1,7
1,6
1,9
1,4
1,10
2,12
2,9
2,11
2,8
2,13
3,5
3,4
3,7
3,8
3,3
1,8
1,9
1,16
1,5
1,8
2,7
2,15
2,14
2,7
2,8
3,6
3,4
3,5
3,7
3,9
```

**Worked result**

Analysis of absolute deviations from each group centre.  Group centre = Brown–Forsythe · median

| F | df 1 | df 2 | p |
| --- | --- | --- | --- |
| 0.91322 | 2 | 27 | 0.41327 |

**Interpretation**　Choose the median for robustness to isolated long waits. Review the spread within each group to establish where variability is greatest.

A median centre reduces sensitivity to extreme values. Consider the size of variance differences alongside p.

[Back to the catalogue](README.md)

<a name="stat_posthoc"></a>

## Pairwise mean comparisons

After comparing multiple intake formats, estimate each pairwise difference in the original rating units. Include all groups belonging to the planned comparison family.

**Input order**　Group code, measurement. Use 2–6 groups, ≥3 independent rows per group. Group numbers follow ascending code order.

**Choosing the method**　Match the variance setting to the overall analysis. Choose Games–Howell for unequal variances or Tukey–Kramer for common variance. The confidence level is for the whole family of pairs.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Variance assumption | Allow unequal variances | Allow unequal variances · Assume equal variances |
| Confidence level (fraction) | 0.95 | 0.8 – 0.999 |

**Synthetic input · omit headings**

Group · Value

```text
1,7
1,6
1,9
1,4
1,10
2,12
2,9
2,11
2,8
2,13
3,5
3,4
3,7
3,8
3,3
```

**Worked result**

Games–Howell simultaneous comparisons.  Variance assumption = Allow unequal variances · Confidence level (fraction) = 0.95

| Group i | Group j | Mean i − j | Lower | Upper | Adjusted p |
| --- | --- | --- | --- | --- | --- |
| 1 | 2 | -3.4 | -7.4577 | 0.6577 | 0.098414 |
| 1 | 3 | 1.8 | -2.2577 | 5.8577 | 0.44834 |
| 2 | 3 | 5.2 | 1.4525 | 8.9475 | 0.010276 |

**Interpretation**　Match the variance choice to the study design. Use simultaneous intervals to judge whether plausible differences reach a meaningful change in ratings.

Groups are numbered by ascending numeric code. Intervals address the family of all pairwise differences.

[Back to the catalogue](README.md)

<a name="stat_kw"></a>

## Kruskal–Wallis test

Compare ordered experience ratings across independent clinics. Keep the same response categories and coding direction at each site.

**Input order**　Group code, measurement. Independent rows, 2–12 numeric groups and ≥3 values per group.

**Choosing the method**　Choose and name a rank effect size before comparing studies. Epsilon squared and eta squared use different finite-sample corrections. Retain the same convention for every endpoint.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Effect measure | H / (n − 1) | H / (n − 1) · (H − k + 1) / (n − k) |

**Synthetic input · omit headings**

Group · Value

```text
1,7
1,6
1,9
1,4
1,10
2,12
2,9
2,11
2,8
2,13
3,5
3,4
3,7
3,8
3,3
```

**Worked result**

Tie-corrected Kruskal–Wallis H. The selected effect is reported without truncation.  Effect measure = H / (n − 1)

| H | df | Approx. p | Rank effect |
| --- | --- | --- | --- |
| 7.6496 | 2 | 0.021822 | 0.5464 |

**Interpretation**　Document the effect convention used. If distribution shapes vary, interpret rank differences broadly because unequal spreads can also affect the comparison.

For groups below five the approximation can be poor. A median contrast needs similarly shaped distributions.

[Back to the catalogue](README.md)

<a name="stat_contingency"></a>

## Contingency table residuals

Cross-tabulate preferred appointment channel against service region. Keep each response in one cell and handle multiple selections separately.

**Input order**　Enter a 2–12 by 2–12 table of mutually exclusive cell counts. Exclude margins. Each person contributes one count.

**Choosing the method**　Pearson measures squared deviations from expected counts. The likelihood ratio compares log likelihoods. Both use large-sample approximations. For a sparse 2 × 2 table use Fisher with events and totals.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Test statistic | Pearson χ² | Pearson χ² · Likelihood ratio G² |

**Synthetic input · omit headings**

Category 1 · Category 2 · Category 3

```text
15,8,11
6,17,13
10,14,28
```

**Worked result**

Independence test without continuity correction. T = 13.075, df = 4, p = 0.010913.  Test statistic = Pearson χ²

| Row | Column | Observed | Expected | Adjusted residual |
| --- | --- | --- | --- | --- |
| 1 | 1 | 15 | 8.6393 | 2.9503 |
| 1 | 2 | 8 | 10.869 | -1.2422 |
| 1 | 3 | 11 | 14.492 | -1.4258 |

**Interpretation**　Check expected counts and residual signs together. Large positive residuals point to combinations observed more often than expected under independence.

0 expected counts below five. Sparse tables can distort the approximation. Residuals are exploratory.

[Back to the catalogue](README.md)

<a name="stat_gof"></a>

## Goodness of fit

Check recruitment across regions against a planned sampling allocation. Use target weights from the design and retain categories with zero observed recruits.

**Input order**　Observed count, positive target weight. Use 2–100 categories. Weights are normalized. Do not fit them to the data.

**Choosing the method**　For a uniform target set every weight to 1. For an external reference use its relative frequencies. Pearson and the likelihood ratio both require a prespecified distribution with adequate expected counts.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Discrepancy | Pearson χ² | Pearson χ² · Likelihood ratio |

**Synthetic input · omit headings**

Observed · Target weight

```text
16,1
8,1
20,2
```

**Worked result**

Fixed target distribution. T = 3.2727, df = 2, p = 0.19469.  Discrepancy = Pearson χ²

| Category | Count | Expected | Pearson residual |
| --- | --- | --- | --- |
| 1 | 16 | 11 | 1.5076 |
| 2 | 8 | 11 | -0.90453 |
| 3 | 20 | 22 | -0.4264 |

**Interpretation**　Inspect the largest observed versus expected discrepancies. Investigate outreach coverage and eligibility rules before interpreting differences as evidence of recruitment barriers.

Use mutually exclusive outcomes. Check small expected counts before interpreting asymptotic inference.

[Back to the catalogue](README.md)

<a name="stat_friedman"></a>

## Friedman repeated ranks

Ask the same reviewers to rate several consent form layouts. Match each reviewer across versions and record presentation order separately.

**Input order**　One complete row per person. Use 3–20 matched conditions in a consistent order and at least five people.

**Choosing the method**　Choose the overall test level before comparing conditions. Enter 0.05 for 5%. A follow-up comparison of specific visits requires its own multiplicity plan.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Significance level | 0.05 | 0.001 – 0.2 |

**Synthetic input · omit headings**

Condition 1 · Condition 2 · Condition 3

```text
2,4,6
4,7,5
8,7,6
3,5,4
6,9,8
1,5,4
5,11,7
7,8,6
10,8,12
9,12,10
```

**Worked result**

Friedman statistic with tie correction and Kendall W.  Significance level = 0.05

| χ² | df | Approx. p | Critical χ² | W |
| --- | --- | --- | --- | --- |
| 7.2 | 2 | 0.027324 | 5.9915 | 0.36 |

**Interpretation**　Set the decision level before analysis. Inspect agreement in rankings alongside the overall test, especially when many layouts receive identical ratings.

The chi-square approximation is coarse with few subjects or few conditions. Require independent participants.

[Back to the catalogue](README.md)

<a name="stat_cochran"></a>

## Cochran Q for paired proportions

Compare whether each reviewer can find privacy settings in several interface versions. Apply the same success criterion at every presentation.

**Input order**　Use 0 or 1. One complete row per person. Use 3–20 matched conditions in a consistent order and at least five people.

**Choosing the method**　Select the significance level for the overall null of equal paired rates. For exactly two visits use the McNemar calculator with four transition counts.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Significance level | 0.05 | 0.001 – 0.2 |

**Synthetic input · omit headings**

Condition 1 · Condition 2 · Condition 3

```text
0,1,1
1,0,1
0,0,1
1,1,1
0,0,1
0,1,1
1,1,0
0,0,1
0,1,0
0,0,0
```

**Worked result**

Cochran Q with the asymptotic chi-square reference distribution.  Significance level = 0.05

| Informative rows | Q | df | Approx. p | Critical Q |
| --- | --- | --- | --- | --- |
| 8 | 3 | 2 | 0.22313 | 5.9915 |

**Interpretation**　Choose the decision level in advance. Compare completion fractions by version and inspect how many reviewers actually changed outcomes across versions.

Only rows with both outcomes inform the test. Few changing rows make this approximation unreliable.

[Back to the catalogue](README.md)

<a name="stat_repeated"></a>

## Repeated-measures ANOVA

Track a continuous quality-of-life score at several planned visits. Verify the ordering of visits and review how complete cases differ from other respondents.

**Input order**　One complete row per person. Use 3–20 matched conditions in a consistent order and at least five people.

**Choosing the method**　Greenhouse–Geisser adjusts degrees of freedom for unequal variability of within-person differences. Use uncorrected degrees of freedom when sphericity is justified independently.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Degrees of freedom | Greenhouse–Geisser | Greenhouse–Geisser · Assume sphericity |

**Synthetic input · omit headings**

Condition 1 · Condition 2 · Condition 3

```text
2,4,6
4,7,5
8,7,6
3,5,4
6,9,8
1,5,4
5,11,7
7,8,6
10,8,12
9,12,10
```

**Worked result**

One within-person factor. Epsilon is estimated even when using unadjusted degrees of freedom.  Degrees of freedom = Greenhouse–Geisser

| F | GG ε | df 1 | df 2 | p | Partial η² |
| --- | --- | --- | --- | --- | --- |
| 4.9478 | 0.90928 | 1.8186 | 16.367 | 0.023244 | 0.35474 |

**Interpretation**　Use the correction when variances of pairwise changes may differ. Review the occasion means to understand the trajectory behind an overall difference.

Use a balanced complete design. The correction changes degrees of freedom, leaving the F statistic unchanged.

[Back to the catalogue](README.md)

<a name="stat_pca"></a>

## Principal component analysis

Explore shared patterns among travel time, costs and waiting days. Decide whether measurement units should influence which dimensions explain the most variation.

**Input order**　One independent record per row. Use 2–15 variable columns and more rows than columns.

**Choosing the method**　Choose correlation to put all variables on a shared standardized scale. Choose covariance when the measurement units are comparable and absolute variation is scientifically meaningful.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Basis | Correlation matrix | Correlation matrix · Covariance matrix |

**Synthetic input · omit headings**

Variable 1 · Variable 2 · Variable 3

```text
2,4,6
4,7,5
8,7,6
3,5,4
6,9,8
1,5,4
5,11,7
7,8,6
10,8,12
9,12,10
```

**Worked result**

Singular value decomposition of centered data. Each component has unit-length weights.  Basis = Correlation matrix

| Component | Eigenvalue | Share | Cumulative | Weight 1 | Weight 2 | Weight 3 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2.4025 | 0.80083 | 0.80083 | 0.59888 | 0.54409 | 0.58763 |
| 2 | 0.41377 | 0.13792 | 0.93876 | -0.29845 | 0.83255 | -0.46669 |
| 3 | 0.18373 | 0.061242 | 1 | 0.74315 | -0.10411 | -0.66098 |

**Interpretation**　Use correlations to give each measure equal initial variance. Interpret component weights together, since reversing every sign leaves the underlying dimension unchanged.

Use correlation for different units. Tied eigenvalues leave axes ambiguous. These weights do not define clinical scales.

[Back to the catalogue](README.md)

<a name="stat_kmo"></a>

## Factorability diagnostics

Before exploring a new access questionnaire, check item coding and remove redundant copies. Consider ranks when the response ordering carries most information.

**Input order**　Use 3–20 nonredundant continuous columns. Enter more complete records than columns plus two.

**Choosing the method**　Use raw correlations for approximately linear relationships. Rank correlations describe monotonic associations. Read the rank-based diagnostics as exploratory and check the weakest individual item.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Association scale | Pearson · values | Pearson · values · Spearman · ranks |

**Synthetic input · omit headings**

Variable 1 · Variable 2 · Variable 3

```text
2,4,6
4,7,5
8,7,6
3,5,4
6,9,8
1,5,4
5,11,7
7,8,6
10,8,12
9,12,10
```

**Worked result**

Overall KMO and variable-specific measures of sampling adequacy. Bartlett χ² = 12.185, df = 3, p = 0.0067754.  Association scale = Pearson · values

| Measure | Value |
| --- | --- |
| KMO | 0.70418 |
| Variable 1 | 0.65079 |
| Variable 2 | 0.83949 |

**Interpretation**　Use the shared-variation assessment to guide further factor analysis. Evaluate item relevance and community feedback separately when deciding what to retain.

Bartlett inference requires approximate multivariate normality and is omitted for ranks. Check the construct separately.

[Back to the catalogue](README.md)

<a name="stat_quantile"></a>

## Quantile interval

To describe unusually long waits, select a high percentile in advance and count each independently sampled wait once.

**Input order**　One continuous value per row. Use enough observations to bracket the selected quantile on both sides.

**Choosing the method**　Enter 0.50 for the median or 0.90 for the 90th percentile. Tail quantiles and high confidence levels need more observations to produce two finite bounds.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Quantile (fraction) | 0.5 | 0.001 – 0.999 |
| Confidence level (fraction) | 0.95 | 0.8 – 0.999 |

**Synthetic input · omit headings**

Value

```text
3
5
4
6
8
3
7
9
4
6
10
8
3
5
4
6
8
3
7
9
4
6
10
8
```

**Worked result**

Central order-statistic interval from binomial tails. Point estimate uses linear interpolation.  Quantile (fraction) = 0.5 · Confidence level (fraction) = 0.95

| Quantile estimate | Lower rank | Upper rank | Lower | Upper | Coverage |
| --- | --- | --- | --- | --- | --- |
| 6 | 7 | 18 | 4 | 8 | 0.97734 |

**Interpretation**　A probability of 0.9 targets the ninetieth percentile. A wide interval signals limited resolution near the upper tail of the sample.

Coverage assumes independent observations from a continuous distribution. Ranks start at one.

[Back to the catalogue](README.md)

<a name="stat_deming"></a>

## Deming measurement regression

Compare travel times recorded by two measurement methods on the same journeys. Estimate their error variances using repeated measurements when available.

**Input order**　Method X, method Y. Enter ≥5 independent pairs. Specify the ratio of error variances from external precision data.

**Choosing the method**　Set the error variance ratio to (SD of repeat errors in Y / SD of repeat errors in X)². If Y errors have twice the SD, enter 4. A ratio of 1 assumes equal error variances.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Error variance Y / X | 1 | 1e-06 – 1000000.0 |

**Synthetic input · omit headings**

X · Y

```text
2,4
4,6
8,7
3,5
6,9
1,5
5,11
7,8
10,8
9,12
```

**Worked result**

Deming fit for Y as a function of X with a specified measurement error variance ratio.  Error variance Y / X = 1.0

| Pairs | Intercept | Slope | Mean Y − X |
| --- | --- | --- | --- |
| 10 | 3.0183 | 0.81485 | 2 |

**Interpretation**　Check the error variance ratio and repeat over plausible values. On a common scale, compare the intercept with zero and slope with one.

Assume independent measurement errors with constant variances. A slope near one alone does not establish agreement.

[Back to the catalogue](README.md)
