# Study design, measurement, equity and inference

[All calculators](README.md)

Synthetic inputs · default settings · first three output rows at most.

<a name="meta_regression"></a>

## Random-effects meta-regression

Examine how a study characteristic relates to reported effects across independent studies. Enter estimates, sampling standard errors and a numeric moderator, using the log scale for ratios and their errors.

**Input order**　Enter effect, standard error and numeric moderator per independent study. At least ten studies. Use log ratios for ratio measures.

**Synthetic input · omit headings**

Effect · SE · Moderator

```text
0,0.2,0
0.2,0.2,1
0.2,0.2,2
0.4,0.2,3
0.4,0.2,4
0.6,0.2,5
0.6,0.2,6
0.7999999999999999,0.2,7
0.8,0.2,8
1,0.2,9
```

**Worked result**

10 studies. REML residual τ² = 0. Moderator mean = 4.5. Modified Knapp–Hartung factor = 1, t with 8 df. Residual Q at τ² = 0 is 0.60606 (p = 0.99972).

| Term | Estimate | SE | Lower 95% | Upper 95% | Two-sided p |
| --- | --- | --- | --- | --- | --- |
| Effect at mean moderator | 0.5 | 0.063246 | 0.35416 | 0.64584 | 4.7555e-05 |
| Moderator slope | 0.10303 | 0.022019 | 0.052254 | 0.15381 | 0.0015837 |

**Interpretation**　A slope per extra month of recall describes differences across surveys of care access. Inspect residual heterogeneity and influential studies. Individual participants may show a different relationship within each survey.

Each row represents one independent study on a common effect scale. The slope describes a one-unit contrast across studies. Study-level associations cannot identify individual effects. Check influential studies and overlapping samples.

[Back to the catalogue](README.md)

<a name="prediction_interval"></a>

## Prediction intervals for ratios

Compare uncertainty about a pooled ratio with variation expected in a comparable new setting. Supply the pooled log ratio, its standard error, between-study SD and independent study count.

**Input order**　Enter pooled log ratio, standard error, between-study SD (tau) and number of studies per scenario. Use at least three studies.

**Choosing the method**　Use Student t to reflect the study count, especially for small syntheses, and compare with the normal approximation at the same confidence level. Enter τ as a log-scale SD and report the prediction limits for a comparable new setting.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80.0 – 99.9 |
| Reference distribution | Student t | Student t · Normal |

**Synthetic input · omit headings**

Log ratio · SE · τ · Studies

```text
0.2,0.1,0.15,12
0.2,0.1,0.3,12
```

**Worked result**

Pooled natural log ratios and standard errors transformed back to ratios. The mean uses t with k − 1 df. The predicted true effect uses t with k − 2 df and √(SE² + τ²).

| Scenario | Studies | τ | Ratio | Mean low | Mean high | PI low | PI high |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 12 | 0.15 | 1.2214 | 0.9801 | 1.5221 | 0.81735 | 1.8252 |
| 2 | 12 | 0.3 | 1.2214 | 0.9801 | 1.5221 | 0.60375 | 2.4709 |

**Interpretation**　A pooled access ratio above one may accompany a prediction interval spanning one. Check that tau is an SD, select the reference distribution deliberately and interpret few-study predictions cautiously.

Both intervals are 95%. Enter τ as a log-scale standard deviation. The prediction interval concerns a comparable new setting. It excludes the sampling error of a new estimate. With few studies, treat the interval as a sensitivity calculation.

[Back to the catalogue](README.md)

<a name="paired_tost"></a>

## Paired equivalence

Assess whether the mean change within people falls inside a meaningful symmetric margin. Use means, sample SDs and correlation from the same complete pairs and express the margin in original units.

**Input order**　One row. Enter complete pairs, baseline mean, baseline SD, follow-up mean, follow-up SD, correlation and positive margin in outcome units.

**Synthetic input · omit headings**

Pairs · Mean 1 · SD 1 · Mean 2 · SD 2 · r · Margin

```text
30,10,2,10.2,2,0.7,1
```

**Worked result**

30 complete pairs. SD of change = 1.5492. Limits ±1. Equivalence supported by two one-sided t tests at α = 0.05.

| Contrast | Change | SE | Lower 90% | Upper 90% | Lower test p | Upper test p |
| --- | --- | --- | --- | --- | --- | --- |
| After − before | 0.2 | 0.28284 | -0.28059 | 0.68059 | 0.00010314 | 0.0041985 |

**Interpretation**　For two administrations of a wellbeing scale, a 90% interval strictly inside the margins supports equivalent means. Large individual changes can still cancel, so inspect the distribution of paired differences.

Use means, sample SDs and correlation from the same people. Prespecify the acceptable change in original units. Both one-sided tests must pass. Inspect the distribution of paired differences before relying on the t approximation.

[Back to the catalogue](README.md)

<a name="reliability_icc"></a>

## Interrater reliability · ICC

Estimate reliability when the same raters score every item numerically. Decide whether the intended use relies on one score or a panel average and whether systematic rater shifts matter.

**Input order**　One person or item per row. Use the same 2–12 raters in column order. At least ten complete rows.

**Synthetic input · omit headings**

Rater 1 · Rater 2 · Rater 3

```text
0,0,0
1,2,0
2,2,0
3,4,3
4,4,3
5,6,3
6,6,6
7,8,6
8,8,6
9,10,9
```

**Worked result**

10 targets rated by the same 3 raters. A denotes absolute agreement and C consistency. 1 denotes a single rating and k the mean across raters. Intervals use 2,000 whole-row bootstrap draws.

| Form | ICC | Lower 95% | Upper 95% | Valid draws |
| --- | --- | --- | --- | --- |
| ICC(A,1) | 0.92047 | 0.7791 | 0.96483 | 2000 |
| ICC(C,1) | 0.96562 | 0.91086 | 0.98364 | 2000 |
| ICC(A,k) | 0.97201 | 0.91365 | 0.988 | 2000 |

**Interpretation**　Reviewers may order clinic accessibility consistently yet disagree on absolute scores. Compare agreement with consistency for the intended rating unit. Bootstrap intervals reflect variation across items with this rater panel fixed.

Rater columns stay fixed during resampling. Report the intended rater population and whether decisions use one rating or their mean. Negative estimates are retained. A dash indicates an undefined estimate or fewer than 1,800 valid draws.

[Back to the catalogue](README.md)

<a name="auc"></a>

## ROC discrimination · AUC

Measure how well a score ranks observations with and without a measured event on independent evaluation data. Specify which score direction denotes the event and retain tied values.

**Input order**　Enter event (0 or 1), score. Higher scores indicate the event. Include at least five in each outcome group. Use an independently measured outcome. Do not predict identity.

**Choosing the method**　Use higher scores when larger measurements indicate the event and lower scores when smaller measurements indicate it. Establish the direction from the score definition before assessing discrimination.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Event direction | Higher scores | Higher scores · Lower scores |

**Synthetic input · omit headings**

Event · Score

```text
0,1
0,2
0,3
0,4
0,5
1,3
1,4
1,6
1,7
1,8
```

**Worked result**

5 events and 5 non-events. Higher scores indicate the event. Pairwise ranking gives half credit for ties. DeLong variance with a normal interval clipped to [0, 1].

| Measure | Estimate | SE | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- |
| AUC | 0.84 | 0.13115 | 0.58295 | 1 |
| TPR at FPR ≤ 0% | 0.6 | — | — | — |
| TPR at FPR ≤ 5% | 0.6 | — | — | — |

**Interpretation**　For a service-level barrier score, AUC gives the probability of ranking an affected site ahead of an unaffected one, counting ties by halves. Evaluate calibration separately and never use scores to infer identity.

Each ROC row gives the largest observed true-positive rate under the false-positive rate cap, without splitting ties. ROC points are descriptive. A zero estimated variance leaves the interval undefined. Use independent observations and held-out scores. Do not predict personal identities or infer clinical decisions from this summary.

[Back to the catalogue](README.md)

<a name="clustered"></a>

## Clustered survey proportion

Estimate an overall proportion when respondents are grouped within independently sampled sites. Provide event counts and totals per site under a single-stage equal-probability cluster design with each person counted once.

**Input order**　One independent cluster per row. Enter events, total. Include at least five clusters. Use mutually exclusive, unweighted counts.

**Synthetic input · omit headings**

Events · Total

```text
5,20
8,20
12,20
9,20
6,20
```

**Worked result**

Ratio of total events to total people. The cluster sandwich variance uses a G/(G − 1) correction. The 95% limits use a logit transformation and Student t with G − 1 degrees of freedom.

| Clusters | Total | Events | Proportion | Robust SE | 95% low | 95% high | Design effect |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | 100 | 40 | 0.4 | 0.061237 | 0.24715 | 0.57517 | 1.5625 |

**Interpretation**　For access delays, larger clinics contribute more people to the proportion. The design effect compares variance with independent sampling. Examine cluster counts and size imbalance before interpreting precision.

The design effect compares the variance with an independent binomial sample of the same size. Use independent clusters with equal selection probabilities. Few clusters or dominant cluster sizes make the approximation fragile.

[Back to the catalogue](README.md)

<a name="paired_rates"></a>

## Paired prevalence change

Estimate a change in prevalence and within-person association from two binary measurements on the same people. Enter all four paired counts and select the time direction for the difference.

**Input order**　One row in this order. Neither visit, follow-up only, baseline only, both. Use complete pairs and at least five per cell.

**Choosing the method**　Choose follow-up minus baseline for a positive change when the event becomes more common. To express a reduction as positive, choose baseline minus follow-up while keeping the original input order.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Time contrast | Follow-up − baseline | Follow-up − baseline · Baseline − follow-up |

**Synthetic input · omit headings**

0 → 0 · 0 → 1 · 1 → 0 · 1 → 1

```text
50,20,10,40
```

**Worked result**

120 independent complete pairs. Baseline and follow-up proportions have Wilson limits. The change interval uses the paired score difference and Student t. The correlation interval uses a multinomial delta variance on the Fisher z scale.

| Measure | Estimate | 95% low | 95% high |
| --- | --- | --- | --- |
| Baseline | 0.41667 | 0.33238 | 0.50612 |
| Follow-up | 0.5 | 0.41194 | 0.58806 |
| Change in proportion | 0.083333 | -0.006155 | 0.17282 |

**Interpretation**　For reported discrimination, the difference measures net prevalence change while phi describes association across visits. Opposing transitions may offset. Check who contributed complete pairs and how follow-up losses affect interpretation.

Change is follow-up minus baseline. Use the same event definition at both times. The correlation quantifies association within a pair, not agreement or stability of group membership.

[Back to the catalogue](README.md)

<a name="trend"></a>

## Ordered trend test

Test a linear trend in event proportions across independent groups ordered by a contextual measure. Rows receive equally spaced scores, so specify their order and any one-sided hypothesis in advance.

**Input order**　Enter events, total per independent group in ascending order. Use at least three groups. Do not rank gender identities.

**Choosing the method**　Order strata by the measured exposure or resource gradient and use a two-sided test unless direction was specified in advance. Increasing means event probability rises with row order, which should never be based on identity categories.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Alternative hypothesis | Two-sided | Two-sided · Increasing · Decreasing |

**Synthetic input · omit headings**

Events · Total

```text
10,50
20,50
30,50
```

**Worked result**

3 ordered groups and 150 observations. Scores run from 1 to 3 in input order. The two-sided test uses a fixed-margin variance without continuity correction.

| Measure | Estimate | 95% low | 95% high | Two-sided p |
| --- | --- | --- | --- | --- |
| Trend z | 4.0689 | — | — | 4.7245e-05 |
| Trend χ² (1 df) | 16.556 | — | — | — |
| Change per step (pp) | 20 | 11.146 | 28.854 | — |

**Interpretation**　Across travel-time bands, the slope gives percentage points per category step. Inspect each rate for reversals that the trend may miss. Apply ordering to contextual exposures and never rank gender identities.

The descriptive slope uses group-size weights and independent group variances. A trend test can miss a non-monotone pattern. Use a justified order such as increasing travel time. Never rank identities.

[Back to the catalogue](README.md)

<a name="equity_index"></a>

## Slope & relative inequality

Estimate absolute and relative inequality across an ordered distribution of social resources. Enter independent groups from lowest to highest resources and define whether the event represents a benefit or barrier.

**Input order**　Enter events, total per independent group from the lowest to the highest exposure or resource level. At least three rows. Record direction explicitly. Never rank identities.

**Synthetic input · omit headings**

Events · Total

```text
10,50
20,50
30,50
```

**Worked result**

3 groups, 150 observations. A grouped binomial logit model uses each group's midpoint in the cumulative sample distribution. Intervals condition on group sizes.

| Measure | Estimate | 95% low | 95% high |
| --- | --- | --- | --- |
| At rank 0 | 0.14278 | 0.070015 | 0.26927 |
| At rank 1 | 0.70609 | 0.54342 | 0.82903 |
| SII (pp) | 56.331 | 34.706 | 77.955 |

**Interpretation**　For local service availability, SII compares fitted endpoint probabilities in percentage points and RII gives their ratio. Check observed rates because the endpoints extend beyond group midpoints. Keep identity categories unranked.

Rank 1 follows the final row. SII is the fitted high-minus-low difference in percentage points. RII divides the two fitted probabilities. Both boundaries are extrapolated. Use ordered contextual factors only. Never rank identities.

[Back to the catalogue](README.md)

<a name="agreement_limits"></a>

## Proportion equivalence

Assess equivalence of two independent event proportions against an absolute margin agreed before analysis. Use comparable eligibility criteria and time windows, entering the margin as a fraction.

**Input order**　One row. Enter events A, total A, events B, total B and a positive margin as a fraction. Use independent groups.

**Synthetic input · omit headings**

Events A · Total A · Events B · Total B · Margin

```text
45,100,43,100,0.15
```

**Worked result**

A minus B. The Newcombe hybrid Wilson interval has 90% two-sided coverage. Each bound is a one-sided 95% limit. Equivalence requires both strict comparisons.

| Difference | 90% low | 90% high | Margin | Low &gt; −margin | High &lt; margin | Equivalent |
| --- | --- | --- | --- | --- | --- | --- |
| 0.02 | -0.094325758727460912 | 0.13359141692727600 | 0.15 | Yes | Yes | Yes |

**Interpretation**　For two survey formats, a margin of 0.05 allows five percentage points in either direction. Equivalence requires the whole 90% Newcombe interval strictly within those bounds. A wide interval leaves uncertainty.

All values are fractions. Choose the margin before seeing results. Failure to establish equivalence does not demonstrate a difference.

[Back to the catalogue](README.md)

<a name="logistic"></a>

## Logistic regression

Estimate adjusted odds ratios for a binary outcome measured once per person. Code the event as one, define meaningful predictor units and use indicator columns with a documented reference for unordered categories.

**Input order**　Enter a binary outcome (0 or 1) and 1–12 numeric predictors. One independent observation per row. Use at least ten events and ten non-events per predictor, and five per cell for binary predictors.

**Synthetic input · omit headings**

Outcome · Predictor 1

```text
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
1,0
1,0
1,0
1,0
1,0
1,0
1,0
1,0
0,1
0,1
0,1
0,1
0,1
0,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
```

**Worked result**

Logit link with inverse-information standard errors. 40 independent observations, 22 events and 1 predictor. Converged in 5 iterations. Maximum leverage 0.05. Predictor order follows the input. The model includes an intercept. The table reports slopes, two-sided Wald p-values and 95% intervals for exponentiated slopes.

| Predictor | Coefficient | SE | Odds ratio | 95% low | 95% high | Wald p |
| --- | --- | --- | --- | --- | --- | --- |
| X1 | 1.2528 | 0.66815 | 3.5 | 0.94479 | 12.966 | 0.060798 |

**Interpretation**　For delayed appointments, a ratio above one means higher odds per predictor unit with other variables fixed. Check overlap and leverage, particularly when interpreting common outcomes whose odds differ substantially from risks.

Ratios compare adjusted odds for a one-unit increase at fixed values of the remaining predictors. Review outcome coding, overlap and the meaning of each unit. For a binary contrast use 0 and 1. Account for clustered observations separately.

[Back to the catalogue](README.md)

<a name="modified_poisson"></a>

## Modified Poisson

Estimate adjusted prevalence ratios for a binary cross-sectional outcome using a log link and robust standard errors. Enter independent observations and specify predictor units and reference categories before fitting.

**Input order**　One independent row per person. Enter outcome (0 or 1) then 1–12 numeric predictors. Use at least ten events and ten non-events per predictor, and five per cell for binary predictors.

**Synthetic input · omit headings**

Outcome · Predictor 1

```text
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
0,0
1,0
1,0
1,0
1,0
1,0
1,0
1,0
1,0
0,1
0,1
0,1
0,1
0,1
0,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
1,1
```

**Worked result**

Log link with an independent-row HC0 sandwich covariance. 40 independent observations, 22 events and 1 predictor. Converged in 5 iterations. Maximum leverage 0.05. Predictor order follows the input. The model includes an intercept. The table reports slopes, two-sided Wald p-values and 95% intervals for exponentiated slopes.

| Predictor | Coefficient | HC0 SE | Prevalence ratio | 95% low | 95% high | Wald p |
| --- | --- | --- | --- | --- | --- | --- |
| X1 | 0.55962 | 0.31053 | 1.75 | 0.95217 | 3.2163 | 0.071524 |

**Interpretation**　For reported care barriers, a ratio of 1.2 represents a 20% higher adjusted prevalence. Check warnings about fitted means above one and address repeated observations using methods suited to their dependence.

Ratios compare adjusted prevalences for a one-unit increase at fixed values of the remaining predictors. Review outcome coding, overlap and the meaning of each unit. For a binary contrast use 0 and 1. Account for clustered observations separately.

[Back to the catalogue](README.md)

<a name="welch"></a>

## Welch mean difference

Compare means on a common scale between two independent groups. Supply each mean, sample SD and sample size. Choose Welch inference for unequal variances or justify a common variance model.

**Input order**　Enter two rows, A then B. Supply mean, sample standard deviation and sample size. Use independent groups with a common instrument and scale.

**Choosing the method**　Use Welch when the group variances may differ, especially with unequal sample sizes. Choose a common SD only when the design supports equal population variances and set confidence for the A minus B mean difference.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Variance model | Welch | Welch · Common SD |
| Confidence level (%) | 95.0 | 80.0 – 99.9 |

**Synthetic input · omit headings**

Mean · SD · n

```text
20,5,30
15,4,25
```

**Worked result**

A (n = 30) minus B (n = 25). Welch t = 4.1193, Satterthwaite df = 52.927. The raw difference uses a two-sided 95% t interval. The small-sample correction uses 53 pooled degrees of freedom.

| Measure | Estimate | SE | 95% low | 95% high | Two-sided p |
| --- | --- | --- | --- | --- | --- |
| Mean difference | 5 | 1.2138 | 2.5653 | 7.4347 | 0.00013411 |
| Hedges g | 1.0775 |  |  |  |  |
| Cohen d | 1.0931 |  |  |  |  |

**Interpretation**　For waiting time, read the difference and interval in days. Hedges’ g expresses the gap in pooled SD units. Review skew and outliers before relying on small-sample mean comparisons.

Use independent groups and the same outcome units. Welch inference allows unequal variances. Hedges g uses the pooled within-group SD and an exact gamma-ratio correction. Its usual bias correction assumes a common population SD. Review small groups before sharing.

[Back to the catalogue](README.md)

<a name="rank_sum"></a>

## Rank sum comparison

Compare the ordering of two independent outcome distributions when ranks offer a meaningful summary. Enter each group label and observed value, then choose the direction for the comparison.

**Input order**　One observation per row. Enter group (A or B) followed by a numeric score. Include at least five independent observations per group.

**Choosing the method**　A relative to B reports the probability that a value drawn from A exceeds one from B with half credit for ties. Reverse the contrast if smaller values represent improvement and B is the reference.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A vs B | A vs B · B vs A |

**Synthetic input · omit headings**

Group · Value

```text
A,3
A,5
A,7
A,8
A,10
B,1
B,2
B,4
B,6
B,9
```

**Worked result**

A (n = 5) and B (n = 5). Exact two-sided allocation test over 252 assignments, including ties. Extremeness uses absolute distance from the null mean.

| Quantity | Value |
| --- | --- |
| Mann–Whitney U for A | 18 |
| Two-sided p | 0.30952 |
| A above B, half credit for ties | 0.72 |

**Interpretation**　For travel times, a superiority probability of 0.70 means the first group tends to travel longer, with half credit for ties. A median shift interpretation requires similarly shaped distributions.

The probability compares one draw from each group. A positive rank-biserial correlation favors higher values in A. The test assumes independent observations and exchangeable labels under the null. A median-shift interpretation additionally needs similarly shaped distributions.

[Back to the catalogue](README.md)

<a name="fisher"></a>

## Fisher exact test

Compare two independent event proportions when sparse counts make large-sample tests unreliable. Enter events and totals for each group and select a one-sided direction only when justified in advance.

**Input order**　Two independent groups, A then B. Enter event count and total for each group. Do not enter a percentage or the non-event count.

**Choosing the method**　Use a two-sided test unless a directional hypothesis was specified in advance. Choose A > B for a higher event probability in the first row, or A < B for a lower one.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Alternative hypothesis | Two-sided | Two-sided · A &gt; B · A &lt; B |

**Synthetic input · omit headings**

Events · Total

```text
1,10
11,14
```

**Worked result**

Independent groups. Observed event rates A < B. Risk difference A − B is -68.571 percentage points. Wilson 95% intervals for risks and a conditional maximum-likelihood odds ratio with a central exact 95% interval.

| Measure | Estimate | 95% low | 95% high | Two-sided p |
| --- | --- | --- | --- | --- |
| Risk A (%) | 10 | 1.7876 | 40.415 | — |
| Risk B (%) | 78.571 | 52.411 | 92.429 | — |
| Difference (pp) | -68.571 | — | — | — |

**Interpretation**　With few reported referral delays, the conditional odds ratio may have a wide interval. Read the two observed proportions alongside the exact p-value and review disclosure risks before publishing small counts.

Fisher’s test sums tables at least as unlikely under fixed margins. Pearson’s test uses no continuity correction. The interval inverts equal tails, so its endpoints need not coincide with the probability-ordered test. Review small cells before release.

[Back to the catalogue](README.md)

<a name="mh"></a>

## Stratified odds ratio

Estimate a common odds ratio across independent strata when a shared conditional association is plausible. Enter event counts and totals for both groups in each stratum and specify the contrast direction.

**Input order**　At least two independent strata. Enter events A, total A, events B, total B in each row. Check for effect variation across strata first.

**Choosing the method**　Use A relative to B when the reference group occupies the last two columns in each stratum. Reversing the comparison gives the reciprocal common odds ratio and preserves the two-sided association test.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A vs B | A vs B · B vs A |

**Synthetic input · omit headings**

Events A · Total A · Events B · Total B

```text
12,40,6,35
8,30,7,45
```

**Worked result**

2 of 2 strata contribute information. Mantel–Haenszel common event odds ratio A / B. Robins–Breslow–Greenland log-scale variance. Cochran–Mantel–Haenszel score test with one degree of freedom and no continuity correction.

| Measure | Estimate | 95% low | 95% high | Two-sided p |
| --- | --- | --- | --- | --- |
| Common OR A / B | 2.0248 | 0.91386 | 4.4864 | — |
| SE of log OR | 0.40591 | — | — | — |
| CMH χ² (1 df) | 3.0394 | — | — | 0.081267 |

**Interpretation**　Compare referral completion across service models within regions first. A pooled odds ratio near one could conceal opposite regional patterns. Inspect stratum estimates and the information contributed by sparse strata.

Use independent observations and disjoint strata. Check for differing directions across strata before interpreting a common odds ratio. Strata with constant outcomes provide no information. The test and interval are asymptotic.

[Back to the catalogue](README.md)

<a name="composition_gap"></a>

## Composition of a gap

Separate an overall difference into contributions from population composition and rates within strata. Choose mutually exclusive strata represented in both groups and use the same outcome definition and follow-up window.

**Input order**　One row per shared stratum. Enter events A, total A, events B, total B. Each person must belong to one stratum.

**Choosing the method**　Choose the direction to match the observed gap in your report. Reversing A and B changes the signs of the within-stratum and composition components, both expressed in percentage points.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A vs B | A vs B · B vs A |

**Synthetic input · omit headings**

Events A · Total A · Events B · Total B

```text
15,20,18,30
8,40,6,20
```

**Worked result**

Symmetric Kitagawa decomposition of the observed A − B gap over 2 shared strata. Each row gives the stratum’s contribution in percentage points. The overall row gives the group rates and total contributions.

| Stratum | A share % | B share % | A rate % | B rate % | Within (pp) | Mix (pp) | Gap (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Overall | 100 | 100 | 38.333 | 48 | 1.6667 | -11.333 | -9.6667 |
| 1 | 33.333 | 60 | 75 | 60 | 7 | -18 | -11 |
| 2 | 66.667 | 40 | 20 | 30 | -5.3333 | 6.6667 | 1.3333 |

**Interpretation**　Access gaps across regions can reflect both different age distributions and different rates at the same ages. Opposing contributions may cancel, so inspect each component before interpreting the total gap.

The within component weights rate differences by average stratum shares. The mix component weights share differences by average rates. Use mutually exclusive and exhaustive strata defined with participants. These descriptive components carry no causal interpretation. Check for disclosive cells before sharing stratum results.

[Back to the catalogue](README.md)

<a name="cascade"></a>

## Service pathway

Track successive steps in one service pathway. Start with the eligible cohort, count each person once per step and ensure that everyone reaching a later step also completed the preceding steps.

**Input order**　Enter nested cumulative counts. Start with the eligible population and use one count per line. Steps must be nested within the same cohort, even when follow-up is incomplete.

**Synthetic input · omit headings**

Count

```text
100
75
55
40
```

**Worked result**

Nested counts in a single eligible cohort. Retention and loss use the preceding step as denominator. Cumulative reach uses everyone eligible. Both 95% intervals use Wilson scores.

| Step | Reached | Loss (n) | Loss % | Retained % | Step 95% CI | Cumulative % | Cumulative 95% CI |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Eligible | 100 | — | — | — | — | 100 | — |
| 1 | 75 | 25 | 25 | 75 | 65.696 to 82.455 | 75 | 65.696 to 82.455 |
| 2 | 55 | 20 | 26.667 | 73.333 | 62.369 to 82.024 | 55 | 45.245 to 64.385 |

**Interpretation**　A high appointment completion rate among booked participants may coexist with low reach among everyone eligible. Compare successive retention with cumulative reach and investigate voluntary pauses, barriers and incomplete follow-up separately.

Count each person once per step within the same observation window. A missed contact can reflect service barriers or personal choice. Intervals are pointwise and assume independent people. A zero denominator leaves the transition undefined. Review linked releases as well as small cells.

[Back to the catalogue](README.md)

<a name="selection"></a>

## Nonresponse sensitivity

Assess how missing binary outcomes might change a difference between two populations. Enter observed events, respondents with known outcomes and everyone eligible for each group, then specify the comparison direction.

**Input order**　Two rows, A then B. Enter observed events, respondents and eligible count per group. Include all eligible participants in the last count.

**Choosing the method**　Choose the group whose eligible outcome risk you want to examine first. A relative to B reports A minus B in percentage points, so its lower bound assigns the fewest additional events to A and the most to B.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A vs B | A vs B · B vs A |

**Synthetic input · omit headings**

Events · Responses · Eligible

```text
30,60,80
20,50,75
```

**Worked result**

Missing outcomes in A = 20 and B = 25. Sharp bounds for the full eligible A − B difference are -22.5 to 35.833 percentage points. Added events refer to hypothetical positive outcomes among people without an observed outcome.

| Scenario | Added A | Added B | A % | B % | Gap (pp) | Ordering |
| --- | --- | --- | --- | --- | --- | --- |
| Respondents | — | — | 50 | 40 | 10 | A &gt; B |
| Lower bound | 0 | 25 | 37.5 | 60 | -22.5 | A &lt; B |
| Upper bound | 20 | 0 | 62.5 | 26.667 | 35.833 | A &gt; B |

**Interpretation**　For unmet care, inspect whether the possible gap crosses zero and how many additional events would reverse the ordering. These scenarios explore sensitivity without assigning outcomes to individual nonrespondents.

Rows marked ‘First’ give the minimum additional events for the named strict ordering. The comparison group adds events for zero, half rounded down or all of its missing outcomes. Unattainable means the required count exceeds available missing outcomes. These bounds describe uncertainty about missing binary outcomes. They are not confidence intervals. Preserve responses as supplied and never impute an identity.

[Back to the catalogue](README.md)

<a name="care"></a>

## Service preference & receipt

Distinguish service preference from receipt within a common recall period. Enter four mutually exclusive counts for the same service and retain uncertain, skipped and ineligible responses separately.

**Input order**　One row of four counts for the same service. Wanted and received, wanted but unmet, did not want but received, did not want or receive. Each cell needs five. Exclude other responses explicitly.

**Synthetic input · omit headings**

Both · Wanted only · Received only · Neither

```text
45,20,5,25
```

**Worked result**

One service and one recall window. The same four response counts contribute to different denominators. Proportions use Wilson 95% intervals.

| Measure | Count | Base | Proportion | Lower 95% | Upper 95% |
| --- | --- | --- | --- | --- | --- |
| Unmet / all answers | 20 | 95 | 0.21053 | 0.14062 | 0.30293 |
| Unmet / wanted | 20 | 65 | 0.30769 | 0.20887 | 0.42798 |
| Received / wanted | 45 | 65 | 0.69231 | 0.57202 | 0.79113 |

**Interpretation**　For counselling access, unmet need among everyone answering describes population burden within the sample. Restricting the denominator to people who wanted counselling describes the shortfall among those expressing a preference.

Keep undecided, skipped and unasked responses separate. Receiving a service that was not wanted does not establish coercion. These estimates overlap and must not be pooled.

[Back to the catalogue](README.md)

<a name="rounding"></a>

## Reported denominator check

Check a published percentage against a reported count and the largest plausible denominator. Preserve trailing zeros because printed decimal precision determines which integer denominators can reproduce the percentage.

**Input order**　Enter the event count, reported percentage from 0 to 100 and maximum eligible count per row. Retain the exact decimal places. Use unweighted counts.

**Synthetic input · omit headings**

Events · Reported % · Upper bound

```text
30,50.0,110
5,12.1,20
```

**Worked result**

Compatible integer denominators for unweighted percentages rounded half up. The last decimal place, including a trailing zero, fixes the tolerance.

| Row | Count | Reported % | Maximum n | Matches | Min n | Max n | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 30 | 50.0 | 110 | 1 | 60 | 60 | Unique |
| 2 | 5 | 12.1 | 20 | 0 | — | — | Conflict |

**Interpretation**　In a survey table about counselling, several denominators may fit one rounded percentage. Check response totals, survey weights and multiple selections against the original table before choosing a denominator.

A match describes arithmetic compatibility. Check weighting, suppression, changing item eligibility and the original table before using any candidate denominator.

[Back to the catalogue](README.md)

<a name="omnibus"></a>

## Independent group proportions

Check whether several independent groups share a common event proportion. Use one row per disjoint group with consistent eligibility, counting rules and time windows, and retain the original row order.

**Input order**　One row per disjoint group. Enter events, total. Each group must have at least five events and five non-events. The reported group numbers follow input order.

**Synthetic input · omit headings**

Events · Total

```text
10,20
28,40
33,60
```

**Worked result**

Pearson χ² = 3.0698, df = 2, p = 0.21547. Cramér’s V = 0.15994. 120 observations. No continuity correction.

| Group | Events | Total | Proportion | Expected | Adjusted z | Holm p |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 10 | 20 | 0.5 | 11.833 | -0.91363 | 0.70618 |
| 2 | 28 | 40 | 0.7 | 23.667 | 1.7072 | 0.26334 |
| 3 | 33 | 60 | 0.55 | 35.5 | -0.92861 | 0.70618 |

**Interpretation**　Across clinics, Cramér’s V summarizes overall association and adjusted residuals highlight departures from the common rate. Use the Holm-adjusted results to locate unusual clinics. Direct clinic comparisons require separate contrasts.

Each row is an independent group. Adjusted Pearson residuals compare the observed count to the common-rate expectation. Two-sided normal tails use Holm adjustment across groups. These are not pairwise tests. Do not interpret a group label as a cause.

[Back to the catalogue](README.md)

<a name="power"></a>

## Power & sample size

Plan a study comparing two independent means or measuring change within people. Define the smallest meaningful standardized difference, target power, two-sided error rate and anticipated loss before recruitment.

| Field | Example |
| --- | --- |
| Comparison | independent |
| Standardized difference | 0.5 |
| Target power | 0.8 |
| Two-sided α | 0.05 |
| Expected loss fraction | 0 |

**Worked result**

Two-sided noncentral t. Standardized difference 0.5, α = 0.05, target power 0.8, anticipated loss 0.0%.

| Design | Complete per group | Recruit per group | Power |
| --- | --- | --- | --- |
| Smaller | 51 | 51 | 0.70561 |
| Minimum | 64 | 64 | 0.80146 |
| Larger | 77 | 77 | 0.86924 |

**Interpretation**　For a peer support survey, paired planning uses the SD of individual changes. Read the recruitment target as people per independent group or people providing pairs, as appropriate.

For paired data use the SD of the differences. For independent groups use a common SD and equal group sizes. Select the smallest meaningful effect with community partners.

[Back to the catalogue](README.md)

<a name="precision"></a>

## Survey precision

Estimate how many responses a prevalence survey needs for a chosen absolute margin of error. Enter the expected proportion, design effect, anticipated nonresponse and desired confidence level.

| Field | Example |
| --- | --- |
| Expected proportion | 0.5 |
| Absolute margin | 0.05 |
| Design effect | 1 |
| Nonresponse fraction | 0 |

**Choosing the method**　For a planned 95% interval with ±3 percentage points, enter 95 for confidence and 0.03 for margin. Use 0.5 for the proportion if planning conservatively.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80.0 – 99.9 |

**Worked result**

Normal approximation at 95% confidence. Expected proportion 0.5, half-width 0.05, design effect 1.0, nonresponse 0.0%.

| Completed | Invite | Conservative completed at p = 0.5 |
| --- | --- | --- |
| 385 | 385 | 385 |

**Interpretation**　For a survey of unmet counselling needs, a margin of 0.04 means four percentage points on either side. Additional invitations address response volume while selection bias needs separate assessment.

A planning approximation. Allow extra observations for rare responses, subgroup analyses and non-probability designs.

[Back to the catalogue](README.md)

<a name="intersection"></a>

## Intersectional privacy

Review a proposed cross-tabulation before release. Supply two categorical fields per person, preserve declined responses as distinct labels and choose a minimum cell size appropriate to the disclosure context.

**Input order**　Two explicit categorical fields per row. Use one row per person and a distinct label for a declined question. Names and identifiers are unnecessary.

| Field | Example |
| --- | --- |
| Small-cell threshold | 5 |

**Synthetic input · omit headings**

Field 1 · Field 2

```text
a,x
a,x
a,x
a,x
a,x
a,x
a,y
a,y
a,y
a,y
a,y
b,x
b,x
b,x
b,x
b,x
b,x
```

**Worked result**

Explicit user-supplied categories. Cells below 5 observations are flagged. No category labels are returned.

| Grouping | Distinct cells | Small cell fraction | Rows in small cells |
| --- | --- | --- | --- |
| Field A | 2 | 0 | 0 |
| Field B | 2 | 0 | 0 |
| Joint | 3 | 0 | 0 |

**Interpretation**　Age band and region may each look safe while their combination isolates a few respondents. Compare the proportion of affected people with the share of small cells and inspect related releases.

This is a private planning diagnostic. Rare combinations and linked releases can identify individuals. Review aggregation with partners and avoid deriving identity from other attributes.

[Back to the catalogue](README.md)

<a name="scale"></a>

## Scale reliability

Assess internal consistency when several items contribute to one score. Align item directions, use complete responses and inspect corrected item–total correlations, raw Cronbach’s alpha and its bootstrap interval.

**Input order**　One person per row and 2–60 numeric items per person. Reverse-score items first. Supply complete observations only.

**Synthetic input · omit headings**

Variable 1 · Variable 2 · Variable 3

```text
1,2,1
2,1,3
2,3,3
3,2,5
4,5,4
5,4,5
```

**Worked result**

Cronbach α = 0.85249. Percentile 95% interval 0.32244 to 0.96385. 6 complete observations, 3 items, 500/500 valid bootstrap draws, seed 7129.

| Item | Mean | Corrected item–total r | α if dropped |
| --- | --- | --- | --- |
| 1 | 2.8333 | 0.9408 | 0.57447 |
| 2 | 2.8333 | 0.58284 | 0.91935 |
| 3 | 3.5 | 0.67566 | 0.83929 |

**Interpretation**　If removing a question about respectful name use raises alpha, review its wording and unique contribution with participants. A narrower scale may omit an important experience even as consistency increases.

Align item directions first. Internal consistency does not establish construct validity or measurement equivalence across languages or communities.

[Back to the catalogue](README.md)

<a name="agreement"></a>

## Bland–Altman agreement

Evaluate two measurements taken on the same people in common units. Choose the subtraction order, coverage of individual differences and confidence level for the mean bias before inspecting paired values.

**Input order**　Measurement A, measurement B. One row per person with at least five complete pairs.

**Choosing the method**　Choose B − A when B is the new measurement and positive bias means it reads higher. Coverage sets the expected spread of individual differences, while confidence applies to the mean bias.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Agreement coverage (%) | 95.0 | 80.0 – 99.9 |
| Difference | B − A | B − A · A − B |
| Confidence level (%) | 95.0 | 80.0 – 99.9 |

**Synthetic input · omit headings**

A · B

```text
1,2
2,1
2,3
3,2
4,5
5,4
```

**Worked result**

6 complete pairs. Bland–Altman differences B − A, t interval for the mean difference and approximate normal limits of agreement.

| Mean bias | 95% low | 95% high | Lower LoA | Upper LoA |
| --- | --- | --- | --- | --- |
| 0 | -1.1496 | 1.1496 | -2.147 | 2.147 |

**Interpretation**　A small average difference between recorded and recalled waiting times can coexist with wide limits for individuals. Compare those limits with acceptable discrepancies and examine whether variability rises with waiting time.

Assess proportional bias, normality and changing variance before interpreting the limits. Each person should contribute one pair.

[Back to the catalogue](README.md)

<a name="missing"></a>

## Missing outcome bounds

Bound a binary outcome across everyone eligible when some responses are missing. Enter the number of observed events, the number with known outcomes and the full eligible population.

| Field | Example |
| --- | --- |
| Observed events | 10 |
| Observed outcomes | 60 |
| Total eligible | 80 |

**Worked result**

10 events in 60 responses among 80 eligible observations. Missing outcomes vary from all negative to all positive.

| Complete cases | Lower bound | Upper bound | Missing fraction |
| --- | --- | --- | --- |
| 0.16667 | 0.125 | 0.375 | 0.25 |

**Interpretation**　For delayed care, the endpoints assign every missing outcome first to no delay and then to delay. The width reflects uncertainty about missing responses, separate from sampling uncertainty.

These are identification bounds for a binary outcome. Never assign identities to nonrespondents. Keep declined answers distinct from missing fields.

[Back to the catalogue](README.md)

<a name="weights"></a>

## Survey weights

Check how strongly survey weights influence a mean or binary proportion. Supply an outcome and a positive weight per independent observation, then select percentile limits for a sensitivity analysis.

**Input order**　Outcome, positive weight. One row per independent observation. Include at least five rows.

**Choosing the method**　Set the lower and upper percentiles to 0 and 100 to retain all supplied weights, or try 1 and 99 to examine the influence of both tails. Compare effective sample size and the mean at the same confidence level.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Upper percentile | 95.0 | 50.0 – 100.0 |
| Lower percentile | 0.0 | 0.0 – 49.0 |
| Confidence level (%) | 95.0 | 80.0 – 99.9 |

**Synthetic input · omit headings**

Outcome · Weight

```text
1,1
2,1
3,1
4,1
5,2
```

**Worked result**

5 independent observations. Ratio mean, Kish effective n and linearized standard error. Weights capped at the sample 95th percentile for sensitivity.

| Weights | Mean | Effective n | SE | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| Equal | 3 | 5 | 0.70711 | 1.6141 | 4.3859 |
| Supplied | 3.3333 | 4.5 | 0.80985 | 1.746 | 4.9206 |
| Capped | 3.2759 | 4.6464 | 0.79571 | 1.7163 | 4.8354 |

**Interpretation**　If estimates of travel burden shift after capping, identify which respondents the largest weights represent. Kish effective sample size measures weight concentration and leaves clustering and stratification to a design-based analysis.

This diagnostic assumes independent rows. Use survey-design software for stratified, clustered or replicate-weight inference.

[Back to the catalogue](README.md)

<a name="policy"></a>

## Policy comparison

Compare changes across two settings using independent cross-sectional samples. Enter counts before and after implementation in the policy area, followed by the same periods in the comparison area.

**Input order**　Four rows of events, total. In order, use policy area before, policy area after, comparison area before and comparison area after.

**Synthetic input · omit headings**

Events · Total

```text
20,100
30,100
15,100
18,100
```

**Worked result**

Two populations, two periods, independent repeated cross-sections. Unpooled binomial variance. All changes are in percentage points.

| Contrast | Change | 95% low | 95% high |
| --- | --- | --- | --- |
| Policy area | 10 | -1.922 | 21.922 |
| Comparison | 3 | -7.28 | 13.28 |
| Difference in differences | 7 | -8.7421 | 22.742 |

**Interpretation**　If coverage rises in both areas, the difference in differences measures the additional rise in the policy area. Examine earlier trends, population shifts and concurrent reforms before attributing change to policy.

This comparison is descriptive. Assess parallel trends, implementation dates, compositional shifts, serial correlation and clustering with additional data.

[Back to the catalogue](README.md)

<a name="binary"></a>

## Two-group effects

Compare a binary outcome in two independent populations with the same eligibility criteria and observation window. Define the event, contrast direction, confidence level and correction for any zero cells.

| Field | Example |
| --- | --- |
| Events in A | 19 |
| Total A | 50 |
| Events in B | 10 |
| Total B | 50 |

**Choosing the method**　Place the reference group second and choose the addition applied to all four cells for ratio estimates if a cell is zero. Compare plausible corrections at a fixed confidence level while the risk difference retains its original counts.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A vs B | A vs B · B vs A |
| Addition per cell if any zero | 0.5 | 0.1 – 2.0 |
| Confidence level (%) | 95.0 | 80.0 – 99.9 |

**Worked result**

Independent groups A (19/50) and B (10/50). Newcombe difference with Wilson limits. Log-scale ratio intervals. Correction for ratios = 0 per cell.

| Measure | Estimate | 95% low | 95% high |
| --- | --- | --- | --- |
| Risk difference A − B | 0.18 | 0.001877 | 0.34385 |
| Risk ratio A / B | 1.9 | 0.9842 | 3.6679 |
| Odds ratio | 2.4516 | 0.99881 | 6.0175 |

**Interpretation**　For care delays, the risk difference describes the absolute gap and the risk ratio describes relative frequency. A zero-cell correction changes the ratio calculations while the difference retains observed proportions.

Use independent observations and a common outcome definition. Check sparse cells before sharing.

[Back to the catalogue](README.md)

<a name="adjust"></a>

## Multiplicity control

Control multiple testing across a prespecified family of related hypotheses. Enter every raw p-value once and choose procedures that match the error criterion and dependence structure of the tests.

**Input order**　Enter a single family of at least two p-values. One value per line.

**Choosing the method**　Choose BH for false discovery rate control under independence or suitable positive dependence and BY for arbitrary dependence. Holm protects the family-wise error rate under arbitrary dependence, while Hochberg requires independence or suitable positive dependence.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Adjustment set | BH, Holm and Bonferroni | BH, Holm and Bonferroni · BY, Hochberg and Holm |

**Synthetic input · omit headings**

p

```text
.03
.5
.01
.1
```

**Worked result**

4 hypotheses in one family. Benjamini–Hochberg and Holm adjustments, in input order.

| Test | Raw p | BH | Holm | Bonferroni |
| --- | --- | --- | --- | --- |
| 1 | 0.03 | 0.06 | 0.09 | 0.12 |
| 2 | 0.5 | 0.5 | 0.5 | 1 |
| 3 | 0.01 | 0.04 | 0.04 | 0.04 |

**Interpretation**　Across several access outcomes, Holm controls the chance of any false rejection. Benjamini–Hochberg targets the expected false discovery proportion under suitable dependence. Keep each adjusted value paired with its original outcome.

Define the hypothesis family before looking at results. BH controls the false discovery rate under independence or suitable positive dependence. Holm controls family-wise error.

[Back to the catalogue](README.md)

<a name="equivalence"></a>

## Equivalence testing

Use two one-sided tests when differences inside a prespecified symmetric margin would be practically negligible. Enter an effect estimate, its standard error, degrees of freedom and the margin in matching units.

| Field | Example |
| --- | --- |
| Effect estimate | 0 |
| Standard error | 1 |
| Degrees of freedom | 30 |
| Equivalence margin | 2 |

**Choosing the method**　A one-sided α of 0.05 yields a 90% two-sided equivalence interval. Express the symmetric margin in the same units as the estimate and choose it before examining results.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| One-sided α | 0.05 | 1e-05 – 0.2 |

**Worked result**

Two one-sided t tests, α = 0.05 each. Estimate 0.0, SE 1.0, df 30.0, symmetric margin ±2.0.

| 90% low | 90% high | Lower p | Upper p | TOST p |
| --- | --- | --- | --- | --- |
| -1.6973 | 1.6973 | 0.027313 | 0.027313 | 0.027313 |

**Interpretation**　For two questionnaire formats, equivalence requires the full interval at the selected test level to lie inside both margins. An imprecise difference near zero can leave equivalence unresolved.

Define meaningful bounds with the community before examining estimates. A small conventional difference test p-value answers a different question.

[Back to the catalogue](README.md)

<a name="standardize"></a>

## Direct standardization

Compare two populations under a common mix of mutually exclusive strata. Enter stratum counts and target weights, then select the reference population that matches the intended public health comparison.

**Input order**　One row per stratum. Enter events A, total A, events B, total B, target weight. Use at least two independent strata and at least five events and five non-events per group in every stratum. Positive target weights are normalized.

**Choosing the method**　Use supplied weights for an external standard or choose an original group or the combined sample as a fixed target. Set contrast direction separately so changing the comparison preserves the selected population.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A vs B | A vs B · B vs A |
| Standard population | Supplied weights | Supplied weights · Original group A · Original group B · Combined sample |

**Synthetic input · omit headings**

Events A · Total A · Events B · Total B · Weight

```text
20,100,5,50,1
45,50,80,100,1
```

**Worked result**

2 independent strata. Group A has 150 observations and B has 150. Observed percentages use each group’s own mix. Standardized percentages use one normalized target. Differences, standard errors and normal 95% limits are in percentage points.

| Weights | A | B | A − B | SE | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- | --- |
| Observed mix | 43.333 | 56.667 | -13.333 | 4.2687 | -21.7 | -4.9667 |
| Common target | 55 | 45 | 10 | 4.1231 | 1.9189 | 18.081 |
| Target minus observed | 11.667 | -11.667 | 23.333 | 1.3744 | 20.64 | 26.027 |

**Interpretation**　If an access gap reverses after applying a common age distribution, show both estimates and identify the target population. Check whether each age group is adequately represented in both samples.

The final row measures the change under reweighting. Its variance accounts for the reuse of the same observations. Inference conditions on fixed stratum totals and target weights. Check overlap and the relevance of the chosen target.

[Back to the catalogue](README.md)

<a name="rubin"></a>

## Multiple imputation pooling

Pool one estimate and standard error from each properly imputed dataset. Fit the same model, coding and contrast throughout, using natural logarithms for ratios and corresponding log-scale standard errors.

**Input order**　One row per imputed dataset. Enter the scalar estimate and its standard error. Use at least two completed datasets and a common estimation scale.

**Synthetic input · omit headings**

Estimate · SE

```text
.3,.1
.5,.2
.4,.1
```

**Worked result**

3 completed datasets. Scalar estimate 0.4 with a 95% interval from 0.0039626 to 0.79604. Rubin’s large-sample degrees of freedom determine the t critical value. Zero added variance gives the normal limit.

| Quantity | Value |
| --- | --- |
| Pooled estimate | 0.4 |
| Pooled standard error | 0.18257 |
| 95% lower limit | 0.0039626 |

**Interpretation**　For a service access coefficient, large between-imputation variance signals sensitivity to missing values. Inspect Monte Carlo error to judge whether additional imputations could stabilize the pooled estimate.

Supply the same estimand on the same scale from each proper imputation. The Monte Carlo SE reflects finite imputation draws. For small complete-data samples, use a finite-sample degrees-of-freedom correction in the analysis software.

[Back to the catalogue](README.md)

<a name="mcnemar"></a>

## Paired binary change

Evaluate directional change in a binary response measured twice per person. Supply the four transition counts from complete pairs and choose the test direction before examining discordant responses.

**Input order**　One row of counts in this order. No to no, no to yes, yes to no, yes to yes. Use one complete pair per person.

**Choosing the method**　Use the exact two-sided option for few discordant pairs and select increase or decrease only for a prespecified direction. With at least ten discordant pairs, compare the asymptotic test with and without continuity correction.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Test for discordance | Exact, two-sided | Exact, two-sided · Exact, increase · Exact, decrease · Asymptotic χ² · Continuity-corrected χ² |

**Synthetic input · omit headings**

0 → 0 · 0 → 1 · 1 → 0 · 1 → 1

```text
45,17,8,30
```

**Worked result**

Exact two-sided McNemar test on 25 discordant pairs out of 100 complete pairs. The null assigns probability 0.5 to each discordant direction.

| Quantity | Value |
| --- | --- |
| Complete pairs | 100 |
| Initial yes (%) | 38 |
| Follow-up yes (%) | 47 |

**Interpretation**　When access improves for some and worsens for others, the test compares these two transition counts. Overall percentage-point change uses every complete pair. Preserve unanswered items separately from negative responses.

The Clopper–Pearson interval describes the no-to-yes share among discordant pairs. With no discordant pairs the shift is zero, the directional share is undefined and p is set to one. Review small counts before sharing. Use one independent pair per person.

[Back to the catalogue](README.md)

<a name="ordinal"></a>

## Ordinal agreement

Assess agreement between two raters using the same ordered instrument. Specify its full integer score range, including unused levels, and compare linear and quadratic weights for disagreement severity.

**Input order**　Two ordered ratings per item. Enter at least five complete pairs on the same integer scale. Use ordered instrument scores only. Never rank identities.

| Field | Example |
| --- | --- |
| Lowest possible score | 1 |
| Highest possible score | 5 |

**Synthetic input · omit headings**

A · B

```text
1,1
2,3
4,5
3,2
2,2
4,4
1,2
5,4
3,3
5,5
```

**Worked result**

10 paired items on 1 to 5. Exact agreement 50.0%. Item bootstrap, seed 28413. 1000/1000 valid draws. Percentile 95% intervals resample whole items and keep raters fixed.

| Weights | κ | 95% low | 95% high | Observed disagreement | Expected disagreement |
| --- | --- | --- | --- | --- | --- |
| Linear | 0.67532 | 0.375 | 0.87184 | 0.125 | 0.385 |
| Quadratic | 0.86486 | 0.66657 | 0.949 | 0.03125 | 0.23125 |

**Interpretation**　For ratings of barrier severity, a higher quadratic kappa can reflect many adjacent disagreements. Inspect exact matches and large gaps together. Use the scale for ordered experiences and keep identity categories unranked.

Use common ordered instrument scores with equally spaced steps. Never rank identity labels. Independent items are required. Disagreements use the score gap divided by the scale span or its square.

[Back to the catalogue](README.md)

<a name="multi_rater"></a>

## Multiple coders

Quantify agreement when several coders assign one nominal category to each excerpt. Keep a consistent column per coder and leave unavailable decisions blank so incomplete panels remain interpretable.

**Input order**　One item per row. Use 2–60 coder columns, with empty cells for missing decisions. Include at least five items with two or more ratings.

**Synthetic input · omit headings**

Rater 1 · Rater 2 · Rater 3

```text
a,a,a
b,b,a
a,a,b
b,b,b
b,b,
a,,a
a,b,a
b,b,b
b,a,a
a,a,a
```

**Worked result**

10 items with at least two ratings. Omitted 0 singleton rows. 3 contributing coders across 3 columns. 28 pairable ratings. Item bootstrap, seed 28413. 1000/1000 valid draws. Percentile 95% intervals resample whole items and keep raters fixed.

| Metric | α | 95% low | 95% high | Observed disagreement | Expected disagreement |
| --- | --- | --- | --- | --- | --- |
| Nominal | 0.44615 | -0.066667 | 0.84426 | 0.28571 | 0.51587 |

**Interpretation**　When coding accounts of respectful care, only excerpts with at least two decisions contribute to alpha. Review omitted excerpts and ambiguous code definitions before interpreting agreement across the collection.

One nominal judgment per coder per item. Blanks indicate missing ratings. Only ratings with a partner enter either disagreement calculation. Assess independent sampling of items and patterns of coder availability.

[Back to the catalogue](README.md)

<a name="screening"></a>

## Screening agreement

Review two independent screening decisions per record before reconciliation. Use one screening stage, set aside pending records and count all four combinations of inclusion and exclusion under a shared rule.

| Field | Example |
| --- | --- |
| Both excluded | 78 |
| Only A included | 8 |
| Only B included | 2 |
| Both included | 12 |

**Worked result**

100 paired binary decisions. Both reviewers included 12 and excluded 78. Rates are proportions. Coefficients use different chance terms.

| Measure | Value | Basis |
| --- | --- | --- |
| Records screened | 100 | Both reviewers decided |
| Observed agreement | 0.9 | 90 of 100 records |
| Positive agreement | 0.70588 | 24 of 34 include decisions |

**Interpretation**　A review of gender-affirming care may exclude most abstracts. Compare positive and negative agreement with kappa and AC1, then use the discordant count to plan reconciliation work.

Use independent, pre-consensus decisions at one review stage. Agreement describes consistency between reviewers. Accuracy requires a reference decision. Resolve discordant records individually.

[Back to the catalogue](README.md)

<a name="overlap"></a>

## Search overlap

Assess the additional yield of a second literature source after deduplication. Match the search period, distinguish publications from studies and count records unique to each source or shared by both.

| Field | Example |
| --- | --- |
| Unique to source A | 40 |
| Unique to source B | 20 |
| Shared by A and B | 40 |

**Worked result**

140 records across the two lists before cross-database matching. Removing 40 duplicate copies leaves 100 distinct records. Rates are proportions.

| Measure | Value | Basis |
| --- | --- | --- |
| Observed union | 100 | Distinct records in either database |
| Database A | 80 | A alone plus shared records |
| Database B | 60 | B alone plus shared records |

**Interpretation**　For a review of peer support, a small overlap may reflect complementary indexing or missed citation matches. Check translated titles and identifiers before interpreting the gain. Unretrieved studies remain uncounted.

Deduplicate each source first. Count the same unit in both lists, such as a report or a study. Growth is relative to the starting list and can exceed 1. These counts describe the retrieved records. Unseen publications and overall recall remain unknown.

[Back to the catalogue](README.md)
