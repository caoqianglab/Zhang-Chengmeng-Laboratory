# Clinical studies

[All calculators](README.md)

Synthetic inputs · default settings · first three output rows at most.

<a name="clin_km"></a>

## Kaplan–Meier survival

To study time from referral to a first appointment, use a common starting event and document when observation ended for each participant.

**Input order**　Time ≥ 0, status (1 event, 0 censored). One row per person. Use 1–200 distinct event times.

**Choosing the method**　For a 95% pointwise interval, enter 95 and choose log–log limits to keep bounds within the probability scale. Use the clipped normal option for comparison with analyses based on symmetric Greenwood errors.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95 | 80 – 99.9 |
| Greenwood interval | Log–log | Log–log · Clipped normal |

**Synthetic input · omit headings**

Time · Event

```text
2,1
3,0
4,1
4,0
5,0
7,1
8,1
9,0
```

**Worked result**

Product limit with Greenwood log–log intervals. Events precede tied censorings.  Confidence level (%) = 95.0 · Greenwood interval = Log–log

| Time | At risk | Events | Survival | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| 2 | 8 | 1 | 0.875 | 0.387 | 0.98139 |
| 4 | 6 | 1 | 0.72917 | 0.27639 | 0.92535 |
| 7 | 3 | 1 | 0.48611 | 0.076994 | 0.81634 |

**Interpretation**　Here the curve represents people still waiting. Check the number at risk before interpreting late estimates, particularly where censoring has been frequent.

Assumes independent censoring. Intervals are undefined at zero survival.

[Back to the catalogue](README.md)

<a name="clin_followup"></a>

## Reverse Kaplan–Meier follow-up

Before reporting long-term service retention, determine how long participants could have been observed given recruitment dates and the study closing date.

**Input order**　Time ≥ 0, original status (1 endpoint, 0 censored). One row per person, at least two rows.

**Choosing the method**　Enter original event codes and keep follow-up in one unit, such as months. The additional quantile 0.90 requests the 90th percentile alongside the quartiles and may remain unreached if observations end early.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Additional quantile | 0.9 | 0.01 – 0.99 |

**Synthetic input · omit headings**

Time · Event

```text
2,1
3,0
4,1
4,0
5,0
7,1
8,1
9,0
```

**Worked result**

Reverse status. Original censorings count as events before tied endpoints.  Additional quantile = 0.9

| Quantile | Follow-up | At risk | Original censorings |
| --- | --- | --- | --- |
| 0.25 | 4 | 6 | 1 |
| 0.5 | 9 | 1 | 1 |
| 0.75 | 9 | 1 | 1 |

**Interpretation**　Select a quantile relevant to the reporting horizon. If it remains unreached, describe the observed follow-up support without extrapolating beyond study closure.

First crossing of each quantile. Interpret under independent censoring.

[Back to the catalogue](README.md)

<a name="clin_logrank"></a>

## Log-rank test

Compare time to first contact under two referral pathways. Establish a common origin and use the same rules for censoring in each group.

**Input order**　Time ≥ 0, event (1) or censoring (0), group (0 or 1). At least two independent records per group.

**Choosing the method**　Use equal weights for a conventional log-rank comparison. When an early difference is the prespecified focus, Gehan–Breslow weights by the risk set size and Tarone–Ware by its square root for a milder emphasis.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Test weights | Log-rank | Log-rank · Gehan–Breslow · Tarone–Ware |

**Synthetic input · omit headings**

Time · Event · Group

```text
1,1,0
2,1,0
3,0,0
4,1,0
5,0,0
1,1,1
2,0,1
3,1,1
4,0,1
6,1,1
```

**Worked result**

Log-rank two-sided test with hypergeometric tie variance and 1 degree of freedom.  Test weights = Log-rank

| Weighted O (1) | Weighted E (1) | Variance | χ² | p |
| --- | --- | --- | --- | --- |
| 3 | 3.5 | 1.1944 | 0.2093 | 0.64731 |

**Interpretation**　Select weights before viewing curves. Schemes favouring larger risk sets emphasize earlier differences, which may matter when rapid access is the priority.

Assumes independent censoring within groups. Crossing curves can mask differences.

[Back to the catalogue](README.md)

<a name="clin_rmst"></a>

## Restricted mean survival

Compare average days spent waiting within the first three months after referral, provided both groups have adequate observation over that period.

**Input order**　Time ≥ 0, event (1) or censoring (0), group (0 or 1). At least two independent records per group. Set a horizon covered in both groups.

**Choosing the method**　Set τ in the recorded time units at a meaningful horizon with adequate follow-up in both groups. Enter 95 for a 95% interval and interpret the group 1 minus group 0 difference in the same units.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Horizon τ | 5 | 1e-09 – 1000000000000.0 |
| Confidence level (%) | 95 | 80 – 99.9 |

**Synthetic input · omit headings**

Time · Event · Group

```text
1,1,0
2,1,0
3,0,0
4,1,0
5,0,0
1,1,1
2,0,1
3,1,1
4,0,1
6,1,1
```

**Worked result**

Area under each Kaplan–Meier curve from zero to τ. Independent Greenwood variances and normal limits.  Horizon τ = 5.0 · Confidence level (%) = 95.0

| τ | Group 0 | Group 1 | 1 − 0 | SE | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 3.3 | 3.6667 | 0.36667 | 1.0209 | -1.6342 | 2.3675 |

**Interpretation**　Specify the horizon in the data’s time units. If the event is first contact, more event-free time means longer waiting.

Prespecify τ. Censoring must be independent. Zero estimated variance gives no interval.

[Back to the catalogue](README.md)

<a name="clin_competing"></a>

## Competing risks

For referrals that can end in either local intake or transfer elsewhere, record the first resolution and preserve the distinction between pathways.

**Input order**　Time ≥ 0, status (0 censoring, 1 or 2 first event type). One row per person. Up to 200 event times.

**Choosing the method**　Choose proportions or percentages for cumulative incidence and event-free survival. Select the endpoint for the additional cause-specific cumulative hazard H, which remains on its original scale even in percentage mode.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Report probabilities as | Proportions | Proportions · Percentages |
| Cause-specific cumulative hazard | Endpoint 1 | Endpoint 1 · Endpoint 2 |

**Synthetic input · omit headings**

Time · Event type

```text
1,2
2,1
2,0
3,1
3,2
4,0
```

**Worked result**

Aalen–Johansen cumulative incidence from a common initial state. H is the unscaled Nelson–Aalen cause-specific cumulative hazard.  Report probabilities as = Proportions · Cause-specific cumulative hazard = Endpoint 1

| Time | At risk | Events 1 | Events 2 | CIF 1 | CIF 2 | Event-free | H 1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 6 | 0 | 1 | 0 | 0.16667 | 0.83333 | 0 |
| 2 | 5 | 1 | 0 | 0.16667 | 0.16667 | 0.66667 | 0.2 |
| 3 | 3 | 1 | 1 | 0.38889 | 0.38889 | 0.22222 | 0.53333 |

**Interpretation**　Select the endpoint of interest. Read its cumulative probability together with the competing probability and the fraction still awaiting resolution.

Independent censoring. Tied events share the risk set just before the event time.

[Back to the catalogue](README.md)

<a name="clin_cox"></a>

## Cox proportional hazards

Assess time to completion of intake in two groups with a shared origin. Inspect survival curves for major changes in relative event rates.

**Input order**　Time ≥ 0, event (1) or censoring (0), group (0 or 1). At least two independent records per group.

**Choosing the method**　Use the comparison group as reference so the hazard ratio expresses the other group relative to it. Enter the confidence level as a percentage and consider a fixed-horizon mean difference if hazards vary disproportionately over time.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95 | 80 – 99.9 |
| Reference group | Group 0 | Group 0 · Group 1 |

**Synthetic input · omit headings**

Time · Event · Group

```text
1,1,0
2,1,0
3,0,0
4,1,0
5,0,0
1,1,1
2,0,1
3,1,1
4,0,1
6,1,1
```

**Worked result**

Binary predictor, group 0 reference. Breslow partial likelihood for tied events. Wald inference.  Confidence level (%) = 95.0 · Reference group = Group 0

| Events | log HR | SE | HR | 95% low | 95% high | p |
| --- | --- | --- | --- | --- | --- | --- |
| 6 | -0.40547 | 0.91287 | 0.66667 | 0.1114 | 3.9898 | 0.65692 |

**Interpretation**　Identify the reference group explicitly. A hazard ratio above one indicates a higher instantaneous completion rate among those still awaiting intake.

Assess proportional hazards and independent censoring. Sparse events can make Wald limits unreliable.

[Back to the catalogue](README.md)

<a name="clin_accuracy"></a>

## Diagnostic accuracy

Validate a service-record flag for missed referrals against independent record review. Apply both classifications to the same eligible requests.

**Input order**　One row of four whole counts. True positives, false positives, false negatives, true negatives.

**Choosing the method**　Choose Wilson intervals for routine estimates or Clopper–Pearson limits for conservative coverage with small counts. Enter 95 for 95% confidence and examine the denominator specific to each performance measure.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95 | 80 – 99.9 |
| Interval method | Wilson | Wilson · Clopper–Pearson |

**Synthetic input · omit headings**

TP · FP · FN · TN

```text
82,12,18,88
```

**Worked result**

Binary index test against a reference standard. Wilson intervals.  Confidence level (%) = 95.0 · Interval method = Wilson

| Measure | Count | Base | Estimate | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| Sensitivity | 82 | 100 | 0.82 | 0.73333 | 0.883 |
| Specificity | 88 | 100 | 0.88 | 0.80188 | 0.93001 |
| PPV | 82 | 94 | 0.87234 | 0.79 | 0.92544 |

**Interpretation**　Read sensitivity alongside missed cases and specificity alongside false alerts. Interval width depends on the number in each reference category.

Predictive values require representative prevalence. Dashes indicate an empty denominator.

[Back to the catalogue](README.md)

<a name="clin_transport"></a>

## Predictive values across settings

Project the workload of reviewing automated alerts across services with different frequencies of incomplete referrals. Use locally relevant scenarios.

**Input order**　One target prevalence per row, strictly between 0 and 1. Up to 100 settings.

**Choosing the method**　Enter sensitivity, specificity and each plausible target prevalence as fractions, such as 0.90 for 90%. Set population size to a whole count like 1,000 to compare expected test yields at a common scale.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Sensitivity | 0.9 | 0 – 1 |
| Specificity | 0.95 | 0 – 1 |
| Target population size | 1000 | 1 – 1000000000 |

**Synthetic input · omit headings**

Prevalence

```text
0.01
0.05
0.10
0.25
```

**Worked result**

Bayes projections for 1000 people at sensitivity / specificity 0.9 / 0.95.  Sensitivity = 0.9 · Specificity = 0.95 · Target population size = 1000.0

| Prevalence | PPV | NPV | True + | False + | False − | True − |
| --- | --- | --- | --- | --- | --- | --- |
| 0.01 | 0.15385 | 0.99894 | 9 | 49.5 | 1 | 940.5 |
| 0.05 | 0.48649 | 0.99449 | 45 | 47.5 | 5 | 902.5 |
| 0.1 | 0.66667 | 0.98844 | 90 | 45 | 10 | 855 |

**Interpretation**　Hold accuracy constant first and compare expected false alerts at the same population size. Then vary accuracy to explore transfer between settings.

Assumes stable sensitivity and specificity. Counts are expectations. An absent test category has no predictive value.

[Back to the catalogue](README.md)

<a name="clin_diag_size"></a>

## Diagnostic study size

Plan a validation study for a referral tracking rule. Estimate the frequency of true missed referrals using an independent audit.

**Input order**　One row of expected sensitivity, specificity and prevalence. Each must be strictly between 0 and 1.

**Choosing the method**　For separate 95% intervals within five percentage points, set confidence to 95 and absolute half-width to 0.05. Choose loss as the fraction expected to lack evaluable paired test and reference results.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95 | 80 – 99.9 |
| Absolute half-width | 0.05 | 0.0001 – 0.49 |
| Loss fraction | 0.1 | 0 – 0.8 |

**Synthetic input · omit headings**

Sensitivity · Specificity · Prevalence

```text
0.90,0.85,0.15
```

**Worked result**

Normal planning approximation for separate 95% intervals. Round each stratum up first.  Confidence level (%) = 95.0 · Absolute half-width = 0.05 · Loss fraction = 0.1

| Reference + | Reference − | Evaluable total | Recruit |
| --- | --- | --- | --- |
| 139 | 196 | 927 | 1030 |

**Interpretation**　Specify the desired half-width and allowance for unusable records. Check whether the less common reference class drives the required sample.

Check the expected counts and recruitment mix. Very few errors favour exact planning.

[Back to the catalogue](README.md)

<a name="clin_delong"></a>

## Paired ROC comparison

Compare two scores for predicting unresolved requests using predictions from the same held-out participants. Confirm that both scores share the same direction.

**Input order**　Outcome (0 or 1), score A, score B. One row per person. At least two people per outcome.

**Choosing the method**　Choose one event direction for both scores and reverse one score beforehand if the two instruments run in opposite directions. The confidence percentage applies to the paired AUC difference A minus B.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Positive score direction | Higher | Higher · Lower |
| Confidence level (%) | 95 | 80 – 99.9 |

**Synthetic input · omit headings**

Outcome · Score A · Score B

```text
1,.9,.8
1,.5,.6
1,.7,.3
1,.65,.55
0,.1,.2
0,.5,.7
0,.3,.4
0,.6,.3
```

**Worked result**

Paired DeLong covariance from within-class placement differences. Ties receive half credit.  Positive score direction = Higher · Confidence level (%) = 95.0

| AUC A | AUC B | A − B | SE | 95% low | 95% high | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0.90625 | 0.71875 | 0.1875 | 0.23385 | -0.27084 | 0.64584 | 0.42268 |

**Interpretation**　Set the direction before comparison. Read the paired area difference with its interval and assess probability calibration separately for each score.

Use independent validation observations. Zero placement variance precludes normal inference.

[Back to the catalogue](README.md)

<a name="clin_calibration"></a>

## Logistic recalibration

Check a model of referral completion in a new service using predictions recorded before completion status became known.

**Input order**　Outcome (0 or 1), probability strictly between 0 and 1. Use at least two per outcome.

**Choosing the method**　Fix the slope at one to estimate an overall shift in predicted log odds, or estimate both terms to assess prediction spread. Use independent probabilities strictly between 0 and 1 and enter confidence in percent.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95 | 80 – 99.9 |
| Slope | Estimate | Estimate · Fixed at 1 |

**Synthetic input · omit headings**

Outcome · Probability

```text
0,.08
0,.14
1,.2
0,.25
0,.4
1,.47
0,.51
1,.58
1,.69
0,.78
1,.85
1,.9
```

**Worked result**

Logistic fit on predicted log odds with a free slope.  Confidence level (%) = 95.0 · Slope = Estimate

| Term | Estimate | SE | 95% low | 95% high |
| --- | --- | --- | --- | --- |
| Intercept | 0.061209 | 0.66193 | -1.2362 | 1.3586 |
| Slope | 0.85478 | 0.56126 | -0.24526 | 1.9548 |

**Interpretation**　Fix the slope at one to examine a general shift. With an estimated slope below one, predictions may be too extreme.

Use out-of-sample predictions. Ideal intercept 0 and slope 1. Wald limits require adequate information.

[Back to the catalogue](README.md)

<a name="clin_reliability"></a>

## Calibration by risk band

Review predicted and observed request resolution in an independent sample. Match the outcome horizon exactly to the one used during prediction.

**Input order**　Outcome (0 or 1), predicted probability (0–1). One independent row per person, both outcomes present.

**Choosing the method**　Start with three or five equal-width bands when events are scarce and use finer bands when each retains enough observations. The selected confidence percentage controls the Wilson interval for the observed event rate in each populated band.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Equal-width bands | 5 | 3 · 5 · 10 · 20 |
| Confidence level (%) | 95 | 80 – 99.9 |

**Synthetic input · omit headings**

Outcome · Probability

```text
0,.08
0,.14
1,.2
0,.25
0,.4
1,.47
0,.51
1,.58
1,.69
0,.78
1,.85
1,.9
```

**Worked result**

Equal-width bands. Wilson limits for observed event fractions.  Equal-width bands = 5 · Confidence level (%) = 95.0

| From | To | n | Events | Predicted | Observed | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.2 | 2 | 0 | 0.11 | 0 | 0 | 0.65762 |
| 0.2 | 0.4 | 2 | 1 | 0.225 | 0.5 | 0.094531 | 0.90547 |
| 0.4 | 0.6 | 4 | 2 | 0.49 | 0.5 | 0.15004 | 0.84996 |

**Interpretation**　Start with fewer bands if data are sparse. Compare observed proportions with average predictions in populated bands and inspect the interval widths.

Left endpoint included. Last band includes 1. Empty bands omitted. Small bands can be unstable.

[Back to the catalogue](README.md)

<a name="clin_scores"></a>

## Probability scoring

Assess whether individual forecasts of follow-up attendance improve on a single probability derived from historical attendance at comparable services.

**Input order**　Outcome (0 or 1), predicted probability (0–1). One independent row per person, both outcomes present.

**Choosing the method**　Set the constant benchmark to a defensible baseline event probability, such as 0.15 from a prior cohort. Use the same benchmark across models so their Brier skill scores share a reference.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Benchmark probability | 0.5 | 1e-06 – 0.999999 |

**Synthetic input · omit headings**

Outcome · Probability

```text
0,.08
0,.14
1,.2
0,.25
0,.4
1,.47
0,.51
1,.58
1,.69
0,.78
1,.85
1,.9
```

**Worked result**

Mean squared probability error and negative natural log score. Benchmark 0.5.  Benchmark probability = 0.5

| Prediction | Brier | Brier skill | Log loss |
| --- | --- | --- | --- |
| Model | 0.19524 | 0.21903 | 0.56736 |
| Benchmark | 0.25 | 0 | 0.69315 |

**Interpretation**　Choose the benchmark before evaluation. Lower losses indicate better forecasts, with logarithmic loss particularly sensitive to confident predictions that prove wrong.

Lower Brier and log loss are better. A wrong prediction with certainty gives infinite loss.

[Back to the catalogue](README.md)

<a name="clin_netbenefit"></a>

## Decision curve analysis

Evaluate a voluntary offer of navigation support. Agree with community partners on plausible thresholds reflecting the burden of unnecessary outreach and missed opportunities.

**Input order**　Outcome (0 or 1), predicted probability (0–1). One independent row per person, both outcomes present.

**Choosing the method**　Select a prespecified threshold range reflecting the relative costs of false positives and missed events, with 0.10 representing 10%. Choose the number of equally spaced thresholds to include both endpoints and capture relevant decisions.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| First threshold | 0.05 | 0.0001 – 0.9999 |
| Last threshold | 0.5 | 0.0001 – 0.9999 |
| Number of thresholds | 10 | 2 · 5 · 10 · 20 · 50 |

**Synthetic input · omit headings**

Outcome · Probability

```text
0,.08
0,.14
1,.2
0,.25
0,.4
1,.47
0,.51
1,.58
1,.69
0,.78
1,.85
1,.9
```

**Worked result**

Positive at or above threshold t. Net benefit = (TP − FP × t/(1−t)) / n.  First threshold = 0.05 · Last threshold = 0.5 · Number of thresholds = 10

| Threshold | TP | FP | Model | All | None | Gain vs best default |
| --- | --- | --- | --- | --- | --- | --- |
| 0.05 | 6 | 6 | 0.47368 | 0.47368 | 0 | 0 |
| 0.1 | 6 | 5 | 0.4537 | 0.44444 | 0 | 0.0092593 |
| 0.15 | 6 | 4 | 0.44118 | 0.41176 | 0 | 0.029412 |

**Interpretation**　Compare the model with offering support to everyone or nobody at each threshold. Look for ranges with consistently higher net benefit.

For research comparisons, use prespecified thresholds and validation data with representative event rates.

[Back to the catalogue](README.md)

<a name="clin_pr"></a>

## Precision–recall analysis

For infrequent unresolved referrals, examine the trade-off between finding more missed cases and increasing the number of alerts requiring review.

**Input order**　Binary outcome (0 or 1), score. Include both classes, with at most 199 distinct scores.

**Choosing the method**　Choose higher scores for events predicted by increasing values, or lower scores for a reverse-scored instrument. Preserve ties and evaluate models on the same observations because average precision depends on event frequency.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Positive score direction | Higher | Higher · Lower |

**Synthetic input · omit headings**

Outcome · Score

```text
0,.08
0,.14
1,.2
0,.25
0,.4
1,.47
0,.51
1,.58
1,.69
0,.78
1,.85
1,.9
```

**Worked result**

Average precision 0.81071. Positive when score ≥ threshold. Event fraction 0.5.  Positive score direction = Higher

| Threshold | Predicted positives | Precision | Recall | F1 |
| --- | --- | --- | --- | --- |
| 0.9 | 1 | 1 | 0.16667 | 0.28571 |
| 0.85 | 2 | 1 | 0.33333 | 0.5 |
| 0.78 | 3 | 0.66667 | 0.33333 | 0.44444 |

**Interpretation**　Choose which score direction signals an unresolved referral. Compare precision with the baseline frequency and examine recall at realistic review workloads.

Average precision weights precision by increases in recall. It is sensitive to event frequency.

[Back to the catalogue](README.md)

<a name="clin_schoenfeld"></a>

## Survival trial event target

Plan a two-group study of time to first contact. Estimate the proportion likely to reach that endpoint during available follow-up.

**Input order**　One row. Target hazard ratio (> 0 and ≠ 1), expected fraction with an observed event (0 to 1, excluding 0).

**Choosing the method**　For 80% power and a two-sided 5% level, enter 80 and 0.05 respectively, with 0.50 for equal allocation. Base the observable event fraction on planned enrolment, follow-up and expected censoring.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Power (%) | 80 | 51 – 99.9 |
| Two-sided α | 0.05 | 0.001 – 0.2 |
| Group 1 fraction | 0.5 | 0.01 – 0.99 |

**Synthetic input · omit headings**

Hazard ratio · Event fraction

```text
0.75,0.60
```

**Worked result**

Schoenfeld approximation, two-sided α = 0.05, power 80%.  Power (%) = 80.0 · Two-sided α = 0.05 · Group 1 fraction = 0.5

| Target HR | Group 1 fraction | Events | Observed event fraction | Recruit |
| --- | --- | --- | --- | --- |
| 0.75 | 0.5 | 380 | 0.6 | 634 |

**Interpretation**　Vary the allocation fraction and expected event yield independently. The event target and recruitment target answer different planning questions.

Assumes proportional hazards. Include accrual, censoring and loss in the event fraction. Check small designs by simulation.

[Back to the catalogue](README.md)

<a name="clin_binary_size"></a>

## Binary superiority trial size

For a randomized comparison of appointment reminders, choose a meaningful improvement in attendance and estimate usual attendance from comparable sites.

**Input order**　One row of two distinct anticipated event probabilities, each between 0 and 1, excluding endpoints.

**Choosing the method**　Enter the two expected event probabilities as fractions and use the smallest meaningful difference for planning equal groups. For 90% power, two-sided α of 5% and 10% attrition, use 90, 0.05 and 0.10.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Power (%) | 80 | 51 – 99.9 |
| Two-sided α | 0.05 | 0.001 – 0.2 |
| Loss fraction | 0.1 | 0 – 0.8 |

**Synthetic input · omit headings**

Risk A · Risk B

```text
0.35,0.25
```

**Worked result**

Equal allocation, two-sided α = 0.05, power 80%. Normal approximation.  Power (%) = 80.0 · Two-sided α = 0.05 · Loss fraction = 0.1

| Risk difference A − B | Evaluable per arm | Recruit per arm | Total recruitment |
| --- | --- | --- | --- |
| 0.1 | 329 | 366 | 732 |

**Interpretation**　Review recruitment needs over plausible baseline rates and losses. Confirm whether a participant with missing follow-up can contribute to the planned analysis.

Pooled null and unpooled alternative variances. Check rare events and small samples with an exact design.

[Back to the catalogue](README.md)

<a name="clin_noninferiority"></a>

## Noninferiority by risk difference

When evaluating a more convenient intake process, agree on the largest acceptable absolute reduction in successful completion before reviewing results.

**Input order**　One row. Events A, total A, events B, total B. Use whole counts and independent groups. A is the study arm and B the comparator.

**Choosing the method**　Select more events for a desirable outcome and fewer events for an adverse one. Prespecify the maximum acceptable absolute loss as a positive fraction, such as 0.05 for five percentage points, and use the protocol’s one-sided α.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Absolute margin | 0.1 | 1e-06 – 0.999999 |
| One-sided α | 0.025 | 0.001 – 0.2 |
| Favourable event direction | More events | More events · Fewer events |

**Synthetic input · omit headings**

Events A · Total A · Events B · Total B

```text
87,100,85,100
```

**Worked result**

One-sided Newcombe lower bound at α = 0.025. Positive differences favour A.  Absolute margin = 0.1 · One-sided α = 0.025 · Favourable event direction = More events

| Favourable A | Favourable B | A − B | Lower bound | −Margin | Comparison |
| --- | --- | --- | --- | --- | --- |
| 0.87 | 0.85 | 0.02 | -0.078035 | -0.1 | Above margin |

**Interpretation**　Mark whether more events are desirable. Compare the relevant one-sided bound with the agreed margin and report both values on the same scale.

Noninferiority requires a justified margin, appropriate comparator and sensitivity analyses by analysis set.

[Back to the catalogue](README.md)

<a name="clin_tipping"></a>

## Missing outcome tipping point

When trial participants miss outcome assessment, retain original allocation totals and count completed assessments separately in each group.

**Input order**　One row. Observed events, observed total, randomized total for A, then the same three for B.

**Choosing the method**　Set the A minus B target to zero for parity or 0.05 for an advantage of five percentage points. Increase the scenario count to examine more possible event totals among participants with missing outcomes in B.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Risk difference target A − B | 0 | -1 – 1 |
| Maximum scenarios | 11 | 5 · 11 · 21 · 51 |

**Synthetic input · omit headings**

Events A · Observed A · Randomized A · Events B · Observed B · Randomized B

```text
70,90,100,64,80,100
```

**Worked result**

Minimum additional A events for A − B ≥ 0 at each assumed missing-event count in B.  Risk difference target A − B = 0.0 · Maximum scenarios = 11

| B added events | A missing | A events needed | Min difference | Max difference |
| --- | --- | --- | --- | --- |
| 0 | 10 | 0 | 0.06 | 0.16 |
| 2 | 10 | 0 | 0.04 | 0.14 |
| 4 | 10 | 0 | 0.02 | 0.12 |

**Interpretation**　Set the target difference before changing grid resolution. Compare the scenarios that cross the target with plausible outcomes among participants lost to follow-up.

Scenario grid for the point difference using randomized denominators. It does not test significance.

[Back to the catalogue](README.md)

<a name="clin_fragility"></a>

## Fragility index

For an equal-allocation trial with a binary endpoint, assess sensitivity to changes in event classification using the chosen significance threshold.

**Input order**　One row. Events A, total A, events B, total B. Use whole counts and independent groups. Equal arm sizes up to 500 each.

**Choosing the method**　Match the two-sided α to the original Fisher comparison, entering 0.05 for 5%. Use equally sized groups and retain the original event definition because the procedure adds events in the group with fewer observed events.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Two-sided α | 0.05 | 0.001 – 0.2 |

**Synthetic input · omit headings**

Events A · Total A · Events B · Total B

```text
7,80,22,80
```

**Worked result**

Switch non-events to events in the arm with fewer events until two-sided Fisher p ≥ 0.05.  Two-sided α = 0.05

| Arm | Original p | Index | Index / total n | New p |
| --- | --- | --- | --- | --- |
| A | 0.0035309 | 5 | 0.03125 | 0.081026 |

**Interpretation**　Compare the switch count with the number of uncertain outcomes. Interpret the count alongside the original effect estimate and its interval.

For parallel, equally randomized groups with a binary outcome. Retain the original effects and intervals.

[Back to the catalogue](README.md)
