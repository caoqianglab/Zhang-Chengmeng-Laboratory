# Meta-analysis

[All calculators](README.md)

Synthetic inputs · default settings · first three output rows at most.

<a name="meta_ratio_se"></a>

## Ratio interval to log SE

Extract adjusted risk ratios for a shared endpoint across reports. Check whether each interval was constructed symmetrically on the log scale.

**Input order**　One ratio, lower limit, upper limit per row. All must be positive.

**Choosing the method**　Select the confidence level printed beside the source interval, e.g. 90 for a 90% interval. Enter the ratio and both limits on their original positive scale and check any large log midpoint offset against the paper.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Ratio · Lower · Upper

```text
1.2,0.9,1.6
0.8,0.64,1
```

**Worked result**

Log-scale normal limits. Offset is the log estimate minus the midpoint.  Confidence level (%) = 95.0

| Row | Log ratio | Log SE | Log midpoint offset |
| --- | --- | --- | --- |
| 1 | 0.18232 | 0.14678 | 0 |
| 2 | -0.22314 | 0.11385 | 0 |

**Interpretation**　Match the confidence level to each source, splitting mixed levels into separate runs. Investigate asymmetry before reusing the recovered precision.

Check asymmetric intervals against the original analysis before pooling.

[Back to the catalogue](README.md)

<a name="meta_combine_arms"></a>

## Combine study arms

When two eligible navigation programmes share one control group, decide whether combining their arms answers the planned review question.

**Input order**　Use 2–200 disjoint arms from one study. Enter n, mean, sample SD in the same units.

**Choosing the method**　Choose the confidence level for the combined mean. Pool disjoint arms at the same visit with compatible units and sample SDs, keeping a shared comparator separate.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

n · Mean · SD

```text
28,14,3
27,12,4
32,16,2
```

**Worked result**

Reconstruction using within-arm and between-arm sums of squares. A t interval describes the mean.  Confidence level (%) = 95.0

| Arms | Combined n | Mean | Sample SD | Mean low | Mean high |
| --- | --- | --- | --- | --- | --- |
| 3 | 87 | 14.115 | 3.4403 | 13.382 | 14.848 |

**Interpretation**　The combined spread reflects differences both within and across arms. Carry the single combined arm forward and include the shared comparator once.

Combine only comparable arms measured at the same time point.

[Back to the catalogue](README.md)

<a name="meta_change_sd"></a>

## Recover change-score SD

For paired quality-of-life measurements, look for a baseline to follow-up correlation from a comparable instrument, follow-up window and participant group.

**Input order**　Per scenario enter paired n, baseline SD, follow-up SD and within-person correlation (−1 to 1).

**Choosing the method**　Use an observed baseline to follow-up correlation if available, or enter a row for each plausible value. Confidence changes the t half-width for the mean change, while the correlation controls its SD and SE.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Pairs · Baseline SD · Follow-up SD · Correlation

```text
48,5,6,0.3
48,5,6,0.6
48,5,6,0.9
```

**Worked result**

Paired change variance combines both variances and subtracts twice the covariance.  Confidence level (%) = 95.0

| Row | Correlation | SD of change | SE of mean change | t half-width |
| --- | --- | --- | --- | --- |
| 1 | 0.3 | 6.5574 | 0.94648 | 1.9041 |
| 2 | 0.6 | 5 | 0.72169 | 1.4518 |
| 3 | 0.9 | 2.6458 | 0.38188 | 0.76825 |

**Interpretation**　Enter several plausible correlations. Check how the resulting spread of change scores alters study precision and its contribution to the synthesis.

Vary assumed correlations in sensitivity analyses. Review any zero SD before weighting.

[Back to the catalogue](README.md)

<a name="meta_hedges"></a>

## Hedges’ g

Use standardized contrasts when studies assess the same aspect of wellbeing with different scales. Align score direction across instruments first.

**Input order**　Each row gives n, mean, sample SD for arm A, then n, mean, sample SD for independent arm B.

**Choosing the method**　Choose A relative to B for A minus B in pooled SD units, and reverse the contrast if the study labels run the other way. Align scale directions before comparison and use the review’s confidence level.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A relative to B | A relative to B · B relative to A |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

n A · Mean A · SD A · n B · Mean B · SD B

```text
38,13,4,42,11,5
56,12,3,58,10,4
```

**Worked result**

Exact gamma correction J and conventional large-sample sampling variance.  Contrast = A relative to B · Confidence level (%) = 95.0

| Row | Cohen d | J | Hedges g | SE of g | Low | High |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.43926 | 0.99035 | 0.43502 | 0.22651 | -0.008936 | 0.87898 |
| 2 | 0.56428 | 0.99329 | 0.56049 | 0.19099 | 0.18616 | 0.93482 |

**Interpretation**　Choose the reference arm consistently. A positive contrast denotes a higher mean in the comparison arm, whose meaning depends on score direction.

Align scale direction first. Pool studies measuring the same construct.

[Back to the catalogue](README.md)

<a name="meta_rom"></a>

## Ratio of means

Travel time has a meaningful zero and may vary substantially across settings. A proportional comparison can make study estimates easier to interpret.

**Input order**　Each row gives n, mean, sample SD for arm A, then n, mean, sample SD for independent arm B. Both means must be positive.

**Choosing the method**　Put the reference group in the denominator. On a scale with a meaningful zero, A relative to B gives mean A divided by mean B with log-scale limits at the selected confidence level.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A relative to B | A relative to B · B relative to A |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

n A · Mean A · SD A · n B · Mean B · SD B

```text
38,13,4,42,11,5
56,12,3,58,10,4
```

**Worked result**

The delta method estimates the log-ratio SE.  Contrast = A relative to B · Confidence level (%) = 95.0

| Row | Mean ratio | Low | High | Log ratio | Log SE |
| --- | --- | --- | --- | --- | --- |
| 1 | 1.1818 | 0.99833 | 1.399 | 0.16705 | 0.086086 |
| 2 | 1.2 | 1.0622 | 1.3557 | 0.18232 | 0.062247 |

**Interpretation**　Place usual access in the denominator. A ratio of 0.8 corresponds to a one-fifth lower mean, regardless of the original time unit.

Use a meaningful zero and compatible measurement scales. Means near zero can make this unstable.

[Back to the catalogue](README.md)

<a name="meta_peto"></a>

## Peto odds ratio

For uncommon events in trials with similarly sized arms, inspect allocation ratios and the plausible size of the effect before pooling.

**Input order**　One independent trial per row. Enter events A, total A, events B, total B.

**Choosing the method**　Set the numerator to the same group in every trial and select the confidence level for the odds ratio. Peto weighting is best suited to rare events, balanced allocation and effects near one.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A relative to B | A relative to B · B relative to A |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Events A · Total A · Events B · Total B

```text
1,100,4,100
0,90,2,95
3,160,5,155
```

**Worked result**

One-step common log odds ratio using the conditional score and variance.  Contrast = A relative to B · Confidence level (%) = 95.0

| Informative | Zero variance | OR | Low | High | Log OR | Log SE |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 0 | 0.38218 | 0.13752 | 1.0622 | -0.96185 | 0.52152 |

**Interpretation**　When effects are modest, compare the common odds ratio with another sparse-event approach. Check how many trials contribute informative events.

Best suited to rare outcomes, balanced allocations and modest effects. Zero-variance trials carry no weight.

[Back to the catalogue](README.md)

<a name="meta_mh_rr"></a>

## Mantel–Haenszel risk ratio

Combine trials reporting completion of a referral within the same interval. Keep randomized groups intact and distinguish incomplete observations from noncompletion.

**Input order**　One independent trial per row. Enter events A, total A, events B, total B.

**Choosing the method**　For exposed risk divided by reference risk choose A relative to B when A is exposed. Use the same observation window in all strata and select confidence for the common risk ratio.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A relative to B | A relative to B · B relative to A |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Events A · Total A · Events B · Total B

```text
1,100,4,100
0,90,2,95
3,160,5,155
```

**Worked result**

Common risk ratio with a Mantel–Haenszel log-scale variance.  Contrast = A relative to B · Confidence level (%) = 95.0

| Studies with events | RR | Low | High | Log RR | Log SE |
| --- | --- | --- | --- | --- | --- |
| 3 | 0.35848 | 0.11472 | 1.1202 | -1.0259 | 0.58132 |

**Interpretation**　Check whether completion or noncompletion was counted. Reversing the comparison groups reciprocates the risk ratio, while changing the event changes the question.

No continuity correction. Studies with zero events in both arms contribute zero weight.

[Back to the catalogue](README.md)

<a name="meta_prevalence"></a>

## Prevalence synthesis

For surveys of unmet service needs among transgender adults, align eligibility, the screening question and recall period before combining estimates.

**Input order**　One independent sample per row. Enter event count and total.

**Choosing the method**　Use a common effect for a shared underlying proportion or random effects for variation across comparable settings. For a sample with all or no events, either review it before analysis or add 0.5 to both cells and assess sensitivity.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Pooling model | Random effects · PM | Random effects · PM · Common effect |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Zero-cell correction | Add 0.5 to both cells in boundary studies | Add 0.5 to both cells in boundary studies · Require interior proportions |

**Synthetic input · omit headings**

Events · Total

```text
23,100
38,120
16,95
32,143
24,90
```

**Worked result**

Logit inverse-variance synthesis. Paule–Mandel variance and modified Knapp–Hartung t interval.  Pooling model = Random effects · PM · Confidence level (%) = 95.0 · Zero-cell correction = Add 0.5 to both cells in boundary studies

| Studies | Corrected | Proportion | Low | High | τ² (logit) |
| --- | --- | --- | --- | --- | --- |
| 5 | 0 | 0.24269 | 0.18098 | 0.3173 | 0.038066 |

**Interpretation**　Review boundary studies under the chosen correction. The back-transformed mean log odds may differ from a population-weighted survey estimate.

Assumes binomial sampling within studies. Sparse counts can be sensitive to correction.

[Back to the catalogue](README.md)

<a name="meta_fisher_z"></a>

## Correlation synthesis

Combine correlations between perceived support and wellbeing when both scales measure comparable constructs. Check that participants appear in a single estimate.

**Input order**　One row per study. Enter Pearson r strictly between −1 and 1, sample size ≥4.

**Choosing the method**　Choose a common effect if all studies estimate one correlation or random effects for varying correlations. Enter Pearson r and the number of complete pairs to obtain confidence limits converted back to r.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Pooling model | Random effects · PM | Random effects · PM · Common effect |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Pearson r · n

```text
0.29,75
0.41,91
0.32,110
0.19,85
```

**Worked result**

Fisher z with sampling variance 1/(n − 3). Paule–Mandel variance and modified Knapp–Hartung t interval.  Pooling model = Random effects · PM · Confidence level (%) = 95.0

| Studies | Pooled r | Low | High | Fisher z | τ² (z) |
| --- | --- | --- | --- | --- | --- |
| 4 | 0.30797 | 0.14688 | 0.45315 | 0.31831 | 0 |

**Interpretation**　Read the back-transformed correlation in the original direction. If effects vary across services, compare the summary with individual study patterns.

Use unadjusted Pearson coefficients with comparable constructs and direction.

[Back to the catalogue](README.md)

<a name="meta_cumulative"></a>

## Cumulative synthesis

Arrange independent reports by publication date to reconstruct how evidence about access changed as new service settings entered the literature.

**Input order**　One independent study per row. Enter an effect and its positive SE on the same additive or log scale. Enter 2–100 studies in the intended order.

**Choosing the method**　Order rows by the planned sequence, such as publication date, and use the same pooling model throughout. Choose random effects for genuine variation across studies and interpret each confidence interval as a separate look at overlapping evidence.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Pooling model | Random effects · PM | Random effects · PM · Common effect |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Effect · SE

```text
0.16,0.08
0.29,0.15
0.12,0.09
0.45,0.14
-0.04,0.10
0.33,0.12
```

**Worked result**

Each row includes the first k studies. Paule–Mandel variance and modified Knapp–Hartung t interval.  Pooling model = Random effects · PM · Confidence level (%) = 95.0

| k | Effect | Low | High | τ² |
| --- | --- | --- | --- | --- |
| 2 | 0.18879 | -0.70812 | 1.0857 | 0 |
| 3 | 0.16259 | -0.076391 | 0.40157 | 0 |
| 4 | 0.22064 | -0.0016529 | 0.44292 | 0.0076121 |

**Interpretation**　Keep the pooling model fixed across updates. Trace changes in effect size and precision, recognizing that consecutive summaries share earlier studies.

Successive intervals share data. Repeated looks require a separate sequential design for stopping decisions.

[Back to the catalogue](README.md)

<a name="meta_subgroups"></a>

## Subgroup heterogeneity

Group studies by a prespecified service feature such as remote versus in-person intake. Check for differences in population and assessment timing.

**Input order**　Effect, positive SE and integer subgroup code. Use 2–30 groups with ≥2 studies each.

**Choosing the method**　Assign a distinct integer to each prespecified subgroup and choose the confidence level for each pooled effect. Use the between-group Q test to compare subgroups, since overlapping intervals alone cannot settle the comparison.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Effect · SE · Subgroup

```text
0.1,0.1,1
0.2,0.15,1
0.5,0.12,2
0.46,0.18,2
```

**Worked result**

Common effect within each subgroup. Between-group Q tests equality of subgroup means.  Confidence level (%) = 95.0

| Group | Studies | Effect | Low | High | Q | df | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | 0.13077 | -0.03231 | 0.29385 | 0.30769 | 1 | 0.5791 |
| 2 | 2 | 0.48769 | 0.292 | 0.68339 | 0.034188 | 1 | 0.85331 |
| Between | 4 | — | — | — | 7.5415 | 1 | 0.0060292 |

**Interpretation**　Read the between-group test alongside subgroup estimates. Separate significance tests within each subgroup cannot establish that the two settings differ.

Prespecify subgroups. Within-study subgroup effects can be correlated and require different weights.

[Back to the catalogue](README.md)

<a name="meta_q_profile"></a>

## Q-profile interval for τ²

Use this interval when a review spans settings with different care pathways and the extent of underlying variation matters for interpretation.

**Input order**　One independent study per row. Enter an effect and its positive SE on the same additive or log scale.

**Choosing the method**　Use 95 for a conventional two-sided Q-profile interval, or match a different level specified in the review. Interpret τ on the effect scale and τ² in squared units.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Effect · SE

```text
0.16,0.08
0.29,0.15
0.12,0.09
0.45,0.14
-0.04,0.10
0.33,0.12
```

**Worked result**

Generalized Q inversion with a Paule–Mandel point estimate.  Confidence level (%) = 95.0

| Q(0) | df | τ² | τ² low | τ² high | τ low | τ high |
| --- | --- | --- | --- | --- | --- | --- |
| 11.145 | 5 | 0.016426 | 0 | 0.1678 | 0 | 0.40964 |

**Interpretation**　Read the upper limit even when the variance estimate is zero. Its square root expresses plausible heterogeneity in the effect’s original units.

Uses independent normal estimates with known sampling variances. The lower limit is bounded at zero.

[Back to the catalogue](README.md)

<a name="meta_tau_sensitivity"></a>

## Heterogeneity estimator sensitivity

In a small review, check how much the pooled result depends on estimating between-study variation from a few service settings.

**Input order**　One independent study per row. Enter an effect and its positive SE on the same additive or log scale.

**Choosing the method**　Use modified Knapp–Hartung to retain a t reference and a variance floor, especially with few studies. The normal option shows how conclusions depend on the interval method when the confidence level and study set stay fixed.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Interval method | Modified Knapp–Hartung | Modified Knapp–Hartung · Normal approximation |

**Synthetic input · omit headings**

Effect · SE

```text
0.16,0.08
0.29,0.15
0.12,0.09
0.45,0.14
-0.04,0.10
0.33,0.12
```

**Worked result**

DerSimonian–Laird (DL), Hedges (HE) and Paule–Mandel (PM) random-effects estimates.  Confidence level (%) = 95.0 · Interval method = Modified Knapp–Hartung

| Estimator | τ² | Effect | SE | Low | High |
| --- | --- | --- | --- | --- | --- |
| DL | 0.014088 | 0.19527 | 0.069042 | 0.017786 | 0.37274 |
| HE | 0.016717 | 0.19718 | 0.069647 | 0.018151 | 0.37622 |
| PM | 0.016426 | 0.19699 | 0.069286 | 0.018883 | 0.37509 |

**Interpretation**　Keep the interval method fixed while comparing estimators, then switch interval methods. This separates changes in weighting from changes in uncertainty.

Each method uses the same studies. Specify the primary estimator before examining the results.

[Back to the catalogue](README.md)

<a name="meta_egger"></a>

## Egger regression test

Investigate whether smaller evaluations of a support programme report systematically different effects. Inspect study recruitment and outcome definitions by study size.

**Input order**　One independent study per row. Enter an effect and its positive SE on the same additive or log scale. Use 10–200 studies with varying precision.

**Choosing the method**　Choose the confidence level for the intercept before inspecting asymmetry and use at least ten studies with different SEs. An intercept away from zero also warrants checking differences in design and measurement.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Effect · SE

```text
0.16,0.08
0.29,0.15
0.12,0.09
0.45,0.14
-0.04,0.10
0.33,0.12
0.06,0.06
0.11,0.07
0.25,0.13
0.03,0.05
0.48,0.18
0.14,0.11
```

**Worked result**

Standard normal deviate regressed on precision. Two-sided t tests use k − 2 degrees of freedom.  Confidence level (%) = 95.0

| Term | Estimate | SE | Low | High | p |
| --- | --- | --- | --- | --- | --- |
| Intercept | 3.0159 | 0.69028 | 1.4778 | 4.5539 | 0.0014012 |
| Slope | -0.12651 | 0.059796 | -0.25974 | 0.0067231 | 0.060459 |

**Interpretation**　Read the intercept and its interval together. A relationship with precision may reflect reporting patterns or genuine differences in smaller programmes.

An intercept away from zero may also reflect heterogeneity or dependence of an effect on its SE.

[Back to the catalogue](README.md)

<a name="meta_begg"></a>

## Begg–Mazumdar rank test

Use ranks to examine whether less precise studies tend to report larger standardized deviations. Check for identical estimates caused by rounding.

**Input order**　One independent study per row. Enter an effect and its positive SE on the same additive or log scale. Use 10–200 independent studies.

**Choosing the method**　Automatic selection accounts for ties and study count. Exact Kendall inference requires untied ranks of both residuals and variances, while the normal approximation accommodates ties in larger sets.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Kendall p-value | Automatic | Automatic · Exact, no ties · Normal approximation |

**Synthetic input · omit headings**

Effect · SE

```text
0.16,0.08
0.29,0.15
0.12,0.09
0.45,0.14
-0.04,0.10
0.33,0.12
0.06,0.06
0.11,0.07
0.25,0.13
0.03,0.05
0.48,0.18
0.14,0.11
```

**Worked result**

Kendall τ-b of adjusted standardized residuals and sampling variance. Two-sided test.  Kendall p-value = Automatic

| Studies | Distinct variances | τ-b | p |
| --- | --- | --- | --- |
| 12 | 12 | 0.69697 | 0.00097448 |

**Interpretation**　Choose the automatic method when ties occur. Compare the direction of association with the study pattern before discussing possible reporting mechanisms.

An association with study precision has several possible causes. Inspect heterogeneity and design differences.

[Back to the catalogue](README.md)

<a name="meta_pet_peese"></a>

## PET and PEESE extrapolation

Explore the influence of smaller studies when programmes range from local pilots to large evaluations and study precision varies appreciably.

**Input order**　One independent study per row. Enter an effect and its positive SE on the same additive or log scale. Use 10–200 studies with a spread of SEs.

**Choosing the method**　Use a common confidence level to compare both intercepts at zero sampling error. PET uses SE and PEESE uses its square, so supply unsquared study SEs and examine sensitivity to extrapolation.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Effect · SE

```text
0.16,0.08
0.29,0.15
0.12,0.09
0.45,0.14
-0.04,0.10
0.33,0.12
0.06,0.06
0.11,0.07
0.25,0.13
0.03,0.05
0.48,0.18
0.14,0.11
```

**Worked result**

Weighted regression of effects on SE (PET) or variance (PEESE). Both use inverse-variance weights.  Confidence level (%) = 95.0

| Model | Intercept | SE | Low | High | p |
| --- | --- | --- | --- | --- | --- |
| PET | -0.12651 | 0.059796 | -0.25974 | 0.0067231 | 0.060459 |
| PEESE | 0.0010497 | 0.032327 | -0.07098 | 0.073079 | 0.97474 |

**Interpretation**　Compare the two extrapolated intercepts and the observed precision range. Strong disagreement signals sensitivity to the assumed relationship near zero error.

Treat both intercepts as sensitivity analyses. Extrapolation depends on the chosen functional form.

[Back to the catalogue](README.md)

<a name="meta_combine_p"></a>

## Combine independent p-values

When independent evaluations address the same null hypothesis using different outcome scales, verify the test directions and independence of samples.

**Input order**　Two to 200 independent p-values strictly between 0 and 1. Weighted Stouffer requires a second column of positive weights.

**Choosing the method**　Choose Fisher to combine independent p-values with no weights. Choose weighted Stouffer when weights were specified in advance and use aligned one-sided p-values if the hypothesis is directional.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Combination method | Weighted Stouffer | Weighted Stouffer · Fisher, first column only |

**Synthetic input · omit headings**

p · Stouffer weight

```text
0.043,1
0.36,1.5
0.08,2
0.12,1.2
```

**Worked result**

Combination of continuous p-values under independent null tests.  Combination method = Weighted Stouffer

| Tests | Statistic | Value | Combined p |
| --- | --- | --- | --- |
| 4 | Z | 2.1964 | 0.014032 |

**Interpretation**　Use prespecified weights for Stouffer’s method. The combined probability summarizes evidence against the shared null and leaves effect magnitude to study-level estimates.

For directional Stouffer analyses use one-sided p-values with aligned directions and prespecified weights.

[Back to the catalogue](README.md)

<a name="meta_bucher"></a>

## Anchored indirect comparison

Compare two service models linked by a common comparator. Verify that usual care and important effect modifiers are comparable across both contrasts.

**Input order**　Per row enter effect A vs C, SE, effect B vs C, SE. For ratios use natural logs and log SEs.

**Choosing the method**　Use the log setting for natural log ratios and log SEs, or the additive setting for differences and their SEs. Choose A relative to B for the A-versus-C estimate minus the B-versus-C estimate, with C defined identically in both comparisons.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Contrast | A relative to B | A relative to B · B relative to A |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Input scale | Natural log ratios | Natural log ratios · Differences |

**Synthetic input · omit headings**

A vs C · SE of A vs C · B vs C · SE of B vs C

```text
-0.31,0.13,-0.12,0.11
-0.23,0.09,-0.05,0.08
```

**Worked result**

Bucher contrast with independent sources. Sampling variances add.  Contrast = A relative to B · Confidence level (%) = 95.0 · Input scale = Natural log ratios

| Row | Ratio | Low | High | Log SE |
| --- | --- | --- | --- | --- |
| 1 | 0.82696 | 0.59228 | 1.1546 | 0.17029 |
| 2 | 0.83527 | 0.65967 | 1.0576 | 0.12042 |

**Interpretation**　Select differences or log ratios consistently. Confirm that each direct estimate uses the same reference before interpreting the indirect comparison’s direction.

Requires comparable effect modifiers and a common comparator. Shared study arms invalidate independence.

[Back to the catalogue](README.md)

<a name="meta_correlated"></a>

## Correlated effects within studies

When one cohort contributes several measures of the same construct, assign them a common study code and align their measurement scales.

**Input order**　Enter effect, positive SE and integer study code. Use 2–200 estimates, with at most 30 per study.

**Choosing the method**　Use a within-study correlation supported by repeated measures or overlap data and rerun with plausible alternatives. A study contributing m estimates requires ρ above −1/(m − 1) for a positive definite covariance matrix.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Within-study correlation | 0.5 | -0.99 – 0.99 |

**Synthetic input · omit headings**

Effect · SE · Study ID

```text
0.2,0.1,1
0.15,0.11,1
0.14,0.12,2
0.32,0.17,3
0.28,0.19,3
```

**Worked result**

Common-effect generalized least squares with equal pairwise correlations inside each study.  Confidence level (%) = 95.0 · Within-study correlation = 0.5

| Studies | Estimates | Effect | SE | Low | High | Negative weights |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 5 | 0.19023 | 0.065435 | 0.061975 | 0.31848 | 0 |

**Interpretation**　Vary the assumed within-study correlation. Check how much extra precision survives once shared participants are accounted for in each cohort.

Vary the correlation assumption. Unequal precision and high correlation can give negative weights.

[Back to the catalogue](README.md)

<a name="meta_bayes"></a>

## Bayesian synthesis with known τ

Translate a meaningful change in access into the effect scale and specify prior uncertainty using information independent of the included studies.

**Input order**　One independent study per row. Enter an effect and its positive SE on the same additive or log scale. Specify the prior and a fixed between-study SD on the effect scale.

**Choosing the method**　Use external information for the prior mean, prior SD and fixed between-study SD τ, all on the input effect scale. For log ratios, threshold 0 corresponds to ratio 1, and credible mass is a percentage.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Prior mean | 0.0 | -1000000.0 – 1000000.0 |
| Prior SD | 0.5 | 1e-06 – 1000000.0 |
| Between-study SD τ | 0.1 | 0.0 – 1000000.0 |
| Effect threshold | 0.0 | -1000000.0 – 1000000.0 |
| Credible mass (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Effect · SE

```text
0.16,0.08
0.29,0.15
0.12,0.09
0.45,0.14
-0.04,0.10
0.33,0.12
```

**Worked result**

Conjugate normal posterior for the mean effect with fixed heterogeneity and equal-tail limits.  Prior mean = 0.0 · Prior SD = 0.5 · Between-study SD τ = 0.1 · Effect threshold = 0.0 · Credible mass (%) = 95.0

| Posterior mean | Posterior SD | Low | High | Prior weight | Pr(mean &gt; threshold) |
| --- | --- | --- | --- | --- | --- |
| 0.1887 | 0.060219 | 0.070674 | 0.30673 | 0.014505 | 0.99914 |

**Interpretation**　Read the probability of exceeding the chosen threshold. Repeat with wider priors and alternative fixed heterogeneity values to assess dependence on assumptions.

Use a prior independent of these observations. Vary the prior and τ to examine sensitivity.

[Back to the catalogue](README.md)
