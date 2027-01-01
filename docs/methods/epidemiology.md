# Epidemiology

[All calculators](README.md)

Synthetic inputs · default settings · first three output rows at most.

<a name="epi_rate"></a>

## Person-time incidence

To describe gaps in follow-up among transgender patients, count new interruptions and accrue time only while each participant remains at risk.

**Input order**　One row per period. Events, person-years at risk. Use disjoint periods.

**Choosing the method**　Convert observation time to years before pooling. Choose 1,000 person-years for routine reporting or 100,000 for rare events, and use exact Poisson limits for sparse or zero counts at the planned confidence level.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Person-years per rate | 1000 | 1 · 100 · 1000 · 10000 · 100000 |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Interval method | Exact Poisson | Exact Poisson · Log-normal approximation |

**Synthetic input · omit headings**

Events · Person-years

```text
4,620
9,815
6,700
```

**Worked result**

Pooled rate. Exact Poisson interval.  Person-years per rate = 1000 · Confidence level (%) = 95.0 · Interval method = Exact Poisson

| Events | Person-years | Per 1,000 | 95% low | 95% high |
| --- | --- | --- | --- | --- |
| 19 | 2135 | 8.8993 | 5.358 | 13.897 |

**Interpretation**　Select a familiar person-year unit. For sparse events, use the exact interval and report the upper bound even when no interruptions occurred.

Independent increments and a common rate are assumed. Count time at risk only.

[Back to the catalogue](README.md)

<a name="epi_irr"></a>

## Exact incidence rate ratio

Compare two outreach programmes using the same rule for a missed visit. Assign each participant’s person-time to one independent group.

**Input order**　One row. Events A, person-years A, events B, person-years B. At least one event overall.

**Choosing the method**　Choose A relative to B to make B the reference, or reverse the direction to report B relative to A. The time multiplier rescales the two rates while the confidence setting determines the ratio interval.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Person-years per rate | 1000 | 1 · 100 · 1000 · 10000 · 100000 |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Comparison | A relative to B | A relative to B · B relative to A |

**Synthetic input · omit headings**

Events A · Person-years A · Events B · Person-years B

```text
8,540,14,710
```

**Worked result**

Poisson rates per 1,000 person-years. Conditional binomial test.  Person-years per rate = 1000 · Confidence level (%) = 95.0 · Comparison = A relative to B

| Rate A | Rate B | Ratio A/B | 95% low | 95% high | Two-sided p |
| --- | --- | --- | --- | --- | --- |
| 14.815 | 19.718 | 0.75132 | 0.27309 | 1.9191 | 0.66797 |

**Interpretation**　Place the usual service in the denominator. A ratio above one then indicates more missed visits per person-year under the alternative programme.

The interval uses equal tails. The exact test uses probability ordering. Compare independent groups.

[Back to the catalogue](README.md)

<a name="epi_dsr"></a>

## Age-standardized incidence

When clinics serve different age distributions, agree on common age bands and a single reference population before comparing rates of interrupted care.

**Input order**　At least two age bands. Events, person-years, standard population weight. All weights positive.

**Choosing the method**　Enter reference counts or shares for identical age bands in each analysis. Choose a common reporting unit and confidence level so the crude rates, standardized rates and gamma intervals remain comparable.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Person-years per rate | 1000 | 1 · 100 · 1000 · 10000 · 100000 |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Events · Person-years · Standard weight

```text
3,500,20
14,650,50
16,210,30
```

**Worked result**

Direct standardization per 1,000 person-years with the Fay–Feuer gamma interval.  Person-years per rate = 1000 · Confidence level (%) = 95.0

| Crude | Standardized | SE | 95% low | 95% high |
| --- | --- | --- | --- | --- |
| 24.265 | 34.826 | 6.4356 | 23.374 | 50.271 |

**Interpretation**　Apply the same unit and reference weights to every clinic. Large changes from crude rates indicate that the age composition matters.

Weights are normalized. Use independent Poisson counts and identical age bands across populations.

[Back to the catalogue](README.md)

<a name="epi_smr"></a>

## Indirect standardization

A small service may have few events per age band. Borrow stable age-specific rates from a larger network with equivalent ascertainment.

**Input order**　One row per stratum. Observed events, person-years, reference rate per 1,000 person-years.

**Choosing the method**　Convert rates reported per 100,000 person-years to the required per-1,000 unit by dividing by 100. Use exact limits when counts are small and reserve the log approximation for positive, sufficiently large observed totals.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Interval method | Exact Poisson | Exact Poisson · Log-normal approximation |

**Synthetic input · omit headings**

Observed · Person-years · Ref. rate per 1000 PY

```text
9,300,20
13,500,24
```

**Worked result**

Observed over expected. Exact Poisson interval.  Confidence level (%) = 95.0 · Interval method = Exact Poisson

| Observed | Expected | Ratio | 95% low | 95% high | Excess events |
| --- | --- | --- | --- | --- | --- |
| 22 | 18 | 1.2222 | 0.76596 | 1.8505 | 4 |

**Interpretation**　Check the expected count first. Ratios above one indicate excess observed events relative to the network, conditional on its reference rates.

A ratio of one denotes the reference level. Reference rates are treated as fixed.

[Back to the catalogue](README.md)

<a name="epi_mh_rate"></a>

## Stratified incidence ratio

To compare referral pathways across sites, retain sites with both pathways and express all follow-up in the same time unit.

**Input order**　At least two strata. Events A, person-years A, events B, person-years B. Both groups need events overall.

**Choosing the method**　Put the reference service in the denominator in every stratum and choose the same confidence level as for the crude comparison. If strata show large differences in direction, inspect separate rate ratios before interpreting a common ratio.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Comparison | A relative to B | A relative to B · B relative to A |

**Synthetic input · omit headings**

Events A · Person-years A · Events B · Person-years B

```text
11,600,8,820
25,800,18,900
12,200,19,550
```

**Worked result**

Mantel–Haenszel rate ratio with a log-scale interval, A/B.  Confidence level (%) = 95.0 · Comparison = A relative to B

| Strata | Crude ratio | Adjusted ratio | Log SE | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| 3 | 1.5133 | 1.678 | 0.21115 | 1.1093 | 2.5382 |

**Interpretation**　Choose a consistent reference pathway. Inspect site-specific directions before summarizing, since opposing local contrasts may disappear in the pooled ratio.

Assumes a common rate ratio and independent counts. Sparse events can distort the interval.

[Back to the catalogue](README.md)

<a name="epi_paf"></a>

## Population attributable fraction

Estimate the share of delayed appointments associated with transport barriers. Define the alternative access level and use adjusted ratios for compatible populations.

**Input order**　One row per exposure category, including the reference. Enter case count, adjusted risk ratio.

**Choosing the method**　Use reference RR 1 to project the reference exposure category, or enter another category’s RR on that same scale. Set the target burden to the observed event total for the population and period under study.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Reference risk ratio | 1 | 1e-06 – 1000000.0 |
| Events in target population | 1000 | 1 – 1000000000.0 |

**Synthetic input · omit headings**

Cases · Adjusted RR

```text
480,1
180,1.4
90,2.3
```

**Worked result**

Case-weighted fraction relative to the selected target risk ratio.  Reference risk ratio = 1.0 · Events in target population = 1000.0

| Sample cases | Reference RR | Fraction | Attributable events | Remaining events |
| --- | --- | --- | --- | --- |
| 750 | 1 | 0.1364 | 136.4 | 863.6 |

**Interpretation**　Set the burden to the event count for the reporting period. Interpret projected reductions causally only when the exposure change is feasible and confounding addressed.

Requires representative cases, comparable adjusted risks and causal assumptions. Negative values imply an increase under the scenario.

[Back to the catalogue](README.md)

<a name="epi_pif"></a>

## Potential impact fraction

Model a partial shift toward shorter travel times after opening a new service. Use the same travel categories for current and projected populations.

**Input order**　One row per category. Current population weight, target weight, relative risk. Weights are normalized separately.

**Choosing the method**　Enter 0.5 to model half the planned shift or 1 for the complete shift. Set the burden to the baseline event count and hold it fixed when comparing uptake scenarios.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Fraction of shift achieved | 1 | 0 – 1 |
| Events in target population | 1000 | 1 – 1000000000.0 |

**Synthetic input · omit headings**

Current weight · Target weight · Relative risk

```text
60,75,1
30,20,1.5
10,5,2
```

**Worked result**

Mixture of the current and proposed risk distributions at the selected uptake.  Fraction of shift achieved = 1.0 · Events in target population = 1000.0

| Current mean RR | Target mean RR | Achieved fraction | Events avoided | Projected events |
| --- | --- | --- | --- | --- |
| 1.25 | 1.15 | 0.08 | 80 | 920 |

**Interpretation**　Vary uptake from partial to complete adoption. Compare projected events at a fixed baseline burden to see how reach shapes the scenario.

Use mutually exclusive categories of modifiable conditions. Risks must be transportable to the target population.

[Back to the catalogue](README.md)

<a name="epi_interaction"></a>

## Joint exposure interaction

Study whether cost and distance jointly affect unmet care. Keep the same observation window and define both barriers before constructing the four groups.

**Input order**　Four rows of events, total. Order neither, A only, B only, both. At least five events and five non-events per row.

**Choosing the method**　Choose non-event to analyse the complementary outcome without recoding counts. Prespecify the confidence level and use zero as the null for absolute interaction and RERI, or one for the ratio of risk ratios.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Endpoint | Event | Event · Non-event |

**Synthetic input · omit headings**

Events · Total

```text
20,200
30,200
40,200
76,200
```

**Worked result**

Delta method on independent cohort risks of events.  Confidence level (%) = 95.0 · Endpoint = Event

| Contrast | Estimate | Low | High | Null |
| --- | --- | --- | --- | --- |
| Absolute interaction | 0.13 | 0.021483 | 0.23852 | 0 |
| RERI | 1.3 | 0.28991 | 2.3101 | 0 |
| Ratio of risk ratios | 1.2667 | 0.67841 | 2.365 | 1 |

**Interpretation**　Select the outcome direction explicitly. Compare the excess joint risk on the absolute scale with the ratio contrast on the multiplicative scale.

95% intervals. The unexposed group is the reference. Interaction depends on the scale.

[Back to the catalogue](README.md)

<a name="epi_evalue"></a>

## E-value sensitivity

For an adjusted association between service availability and retention, set the reference to the null or a substantively meaningful target ratio.

**Input order**　One row. Risk ratio, lower bound, upper bound. All must be positive.

**Choosing the method**　Set reference RR to 1 to assess attenuation to no association. For a decision threshold such as RR 1.2, enter 1.2 and keep the exposure direction consistent with the reported ratio and both limits.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Reference risk ratio | 1 | 1e-06 – 1000000.0 |

**Synthetic input · omit headings**

Risk ratio · Lower bound · Upper bound

```text
2.5,1.4,4.2
```

**Worked result**

Equal-strength confounder associations on the risk ratio scale.  Reference risk ratio = 1.0

| RR | Target | E-value | Nearest interval point | Interval E-value |
| --- | --- | --- | --- | --- |
| 2.5 | 1 | 4.4365 | 1.4 | 2.1483 |

**Interpretation**　Compare the sensitivity threshold with plausible confounder associations in this setting. An interval reaching the reference needs no extra bias to include it.

An interval covering the target has E-value 1. This sensitivity bound addresses unmeasured confounding only.

[Back to the catalogue](README.md)

<a name="epi_confounder"></a>

## Binary confounder correction

If prior access to affirming care was unrecorded, specify plausible frequencies among participants who did and did not receive navigation support.

**Input order**　One row. Observed risk ratio, prevalence of the factor in exposed, prevalence in unexposed.

**Choosing the method**　Enter the outcome risk ratio comparing presence with absence of the confounder, common to both groups. Start at 1 as a check, then assess plausible protective values below 1 and adverse values above 1 for an adverse endpoint.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Risk ratio for the confounder | 2 | 1e-06 – 1000000.0 |

**Synthetic input · omit headings**

Observed RR · Factor in exposed · Factor in unexposed

```text
1.8,0.6,0.25
```

**Worked result**

Ratio of two prevalence-weighted confounder multipliers.  Risk ratio for the confounder = 2.0

| Observed RR | Confounder RR | Bias factor | Adjusted RR |
| --- | --- | --- | --- |
| 1.8 | 2 | 1.28 | 1.4062 |

**Interpretation**　Sweep the assumed outcome risk ratio for this factor. Record which combinations of prevalence imbalance and association change the substantive conclusion.

Assumes a common confounder risk ratio across exposure groups. Parameters describe a scenario.

[Back to the catalogue](README.md)

<a name="epi_misclass"></a>

## Outcome misclassification

Check how incomplete recording of referrals could affect a comparison. Derive plausible ascertainment properties from chart review in each setting.

**Input order**　Two rows, A then B. Observed events, total, sensitivity, specificity. Use fractions from 0 to 1.

**Choosing the method**　Choose group-specific parameters when recording systems differ, or use A for both if one validation study applies to both groups. A relative to B reports the risk difference A minus B.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Comparison | A relative to B | A relative to B · B relative to A |
| Accuracy assumptions | Group specific | Group specific · Use A for both |

**Synthetic input · omit headings**

Events · Total · Sensitivity · Specificity

```text
28,100,0.85,0.95
19,100,0.9,0.98
```

**Worked result**

Rogan–Gladen correction of observed proportions. Contrast A − B.  Comparison = A relative to B · Accuracy assumptions = Group specific

| Corrected A | Corrected B | Observed difference | Corrected difference |
| --- | --- | --- | --- |
| 0.2875 | 0.19318 | 0.09 | 0.094318 |

**Interpretation**　Switch between common and setting-specific accuracy. If corrected risks leave the feasible range, revisit the assumed error rates and case definition.

Use externally justified accuracy values. No uncertainty in those inputs is propagated.

[Back to the catalogue](README.md)

<a name="epi_selection"></a>

## Case–control selection bias

When recruitment varies by outreach channel and outcome, use enrolment logs to estimate the chance of inclusion for each case–control cell.

**Input order**　Four rows, each count and inclusion probability. Exposed case, exposed control, unexposed case, unexposed control.

**Choosing the method**　Use no continuity correction with positive cells. If a count is zero, choose 0.5 for all four cells and repeat at alternative inclusion probabilities because the selected confidence interval treats those probabilities as fixed.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Add to all cells if any zero | No correction | No correction · Add 0.5 |

**Synthetic input · omit headings**

Count · Inclusion probability

```text
80,0.8
60,0.5
90,0.6
120,0.5
```

**Worked result**

Selected-sample odds ratio divided by the inclusion probability cross-product ratio.  Confidence level (%) = 95.0 · Add to all cells if any zero = No correction

| Cell addition | Sample OR | Bias factor | Corrected OR | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| 0 | 1.7778 | 1.3333 | 1.3333 | 0.8655 | 2.0541 |

**Interpretation**　Check whether reweighting shifts the odds ratio. With sparse counts, document any continuity correction and vary uncertain inclusion probabilities separately.

Approximate log interval conditional on fixed selection probabilities. Sparse data need caution.

[Back to the catalogue](README.md)

<a name="epi_strata"></a>

## Stratified survey prevalence

If a survey oversamples small districts, align the sampling frame with eligible residents and retain each district’s population count.

**Input order**　At least two strata. Events, sample size ≥ 2, population size. Use equal selection probabilities within each stratum.

**Choosing the method**　Apply the finite correction when sampling without replacement from a fixed population. Omit it for a wider target population, retaining stratum sizes for weighting and the confidence level specified in the survey plan.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Target population | Finite, without replacement | Finite, without replacement · No population correction |

**Synthetic input · omit headings**

Events · Sample size · Population

```text
17,80,200
94,250,5000
25,120,700
```

**Worked result**

Stratum-weighted proportion with normal limits. Finite population correction.  Confidence level (%) = 95.0 · Target population = Finite, without replacement

| Sample | Population | Unweighted | Weighted | SE | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- | --- |
| 450 | 5900 | 0.30222 | 0.35056 | 0.0257 | 0.30019 | 0.40094 |

**Interpretation**　Use the finite correction for sampling without replacement from a known frame. Compare weighted prevalence with raw responses to assess the impact of allocation.

Limits truncated to [0, 1]. Check sparse strata, clusters and nonresponse before using them.

[Back to the catalogue](README.md)

<a name="epi_brr"></a>

## Replicate-weight analysis

For survey estimates of reported access, read the data provider’s replication instructions and align all replicate columns after any sample restrictions.

**Input order**　Per person enter outcome, full weight, then 2–200 supplied BRR weights in the same order for everyone.

**Choosing the method**　Enter 0 for ordinary BRR or the published Fay coefficient for a modified design. Choose the mean for binary proportions and total for population counts when the weights expand to the population.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Fay coefficient (0 for ordinary BRR) | 0 | 0 – 0.99 |
| Statistic | Mean | Mean · Total |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Outcome · Full weight · Rep. 1 · Rep. 2 · Rep. 3 · Rep. 4

```text
1,2,4,4,0,0
0,2,0,0,4,4
1,3,6,0,6,0
0,3,0,6,0,6
```

**Worked result**

Balanced repeated replication around the full estimate with Fay scaling.  Fay coefficient (0 for ordinary BRR) = 0.0 · Statistic = Mean · Confidence level (%) = 95.0

| Replicates | Fay | Mean | SE | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| 4 | 0 | 0.5 | 0.36056 | -0.20668 | 1.2067 |

**Interpretation**　Match Fay’s coefficient to the survey documentation. For totals, confirm that the supplied weights expand observations to the intended population size.

Use the coefficient specified by the survey provider. Normal limits require sufficient independent sampling units.

[Back to the catalogue](README.md)

<a name="epi_rake"></a>

## Two-margin raking

Calibrate an outreach survey to known age and region margins. Check that target categories are represented before assigning each record its targets.

**Input order**　One row per person. Outcome, weight, category A, category B, target share A, target share B. Use integer codes. Repeat shares within categories.

**Choosing the method**　Tolerance measures absolute error in proportions, so 0.001 allows 0.1 percentage point. Increase the iteration cap if convergence is slow and check category coverage and target consistency before loosening tolerance.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Margin tolerance | 1e-07 | 1e-10 – 0.001 |
| Maximum iterations | 200 | 1 – 500 |

**Synthetic input · omit headings**

Outcome · Weight · Code A · Code B · Target A · Target B

```text
1,1,1,1,.55,.4
0,1,1,2,.55,.6
0,1,2,1,.45,.4
1,2,2,2,.45,.6
```

**Worked result**

Alternately calibrate each margin until the largest discrepancy meets tolerance.  Margin tolerance = 1e-07 · Maximum iterations = 200.0

| Iterations | Max error | Initial mean | Calibrated mean | Initial ESS | Final ESS | Max weight multiplier |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | 8.7866e-08 | 0.6 | 0.57084 | 3.5714 | 3.7381 | 1.4479 |

**Interpretation**　Increase iterations if discrepancies persist. A sharp fall in effective sample size warrants inspecting sparse combinations, even after both margins converge.

Check effective sample size and influential weights. Marginal calibration does not recover an unknown joint distribution.

[Back to the catalogue](README.md)

<a name="epi_ipw"></a>

## Propensity score weighting

Compare reported access after opting into peer navigation. Estimate participation probabilities from characteristics measured before enrolment and document the model separately.

**Input order**　One row per person. Exposure (1 or 0), numeric outcome, fitted probability of exposure strictly between 0 and 1.

**Choosing the method**　Use ATE for the full population, ATT for exposed participants or ATO for participants with overlapping exposure probabilities. A trim threshold of 0.05 retains scores from 0.05 to 0.95 and changes the target population.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Target | Population (ATE) | Population (ATE) · Exposed (ATT) · Overlap (ATO) |
| Symmetric exclusion threshold | 0 | 0 – 0.49 |
| Confidence level (%) | 95.0 | 80 – 99.9 |

**Synthetic input · omit headings**

Exposure · Outcome · Propensity

```text
1,1,.6
1,0,.4
1,1,.5
0,0,.3
0,1,.4
0,0,.5
```

**Worked result**

ATE normalized weighted contrast with HC0 uncertainty conditional on fitted scores.  Target = Population (ATE) · Symmetric exclusion threshold = 0.0 · Confidence level (%) = 95.0

| Retained | Exposed mean | Unexposed mean | Difference | 95% low | 95% high | Exposed ESS | Unexposed ESS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 6 | 0.59459 | 0.3271 | 0.26749 | -0.51831 | 1.0533 | 2.919 | 2.9439 |

**Interpretation**　Choose the overall, participating or overlap population to match your question. Check balance again after trimming, which changes the population represented.

Trimming changes the target. Review overlap, balance and confounding. Limits omit score uncertainty and are withheld at zero variance.

[Back to the catalogue](README.md)

<a name="epi_balance"></a>

## Covariate balance

Before comparing outcomes after weighting, include access barriers and baseline service use. Represent each category of a nominal variable with an indicator.

**Input order**　One row per person. Exposure 1 or 0, nonnegative analysis weight, then 1–100 numeric covariates. Zero weight denotes exclusion.

**Choosing the method**　Use the root mean variance as a symmetric reference or the exposed group’s SD for an exposed-population target. An absolute threshold of 0.1 flags differences of at least one tenth of the reference SD for review.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Unweighted SD reference | Root mean variance | Root mean variance · Exposed |
| Absolute SMD threshold | 0.1 | 0.001 – 10 |

**Synthetic input · omit headings**

Exposure · Weight · Covariate 1 · Covariate 2

```text
1,1,22,1
1,2,30,0
1,1,26,1
0,1,19,0
0,1,25,1
0,2,28,0
```

**Worked result**

Exposed minus unexposed means standardized by pre-weighting sample SDs.  Unweighted SD reference = Root mean variance · Absolute SMD threshold = 0.1

| Covariate | Before | After | Absolute check |
| --- | --- | --- | --- |
| 1 | 0.46499 | 0.46499 | Review |
| 2 | 0.57735 | 0.43301 | Review |

**Interpretation**　Set the imbalance threshold before inspecting outcomes. Review each remaining discrepancy and consider revising the weighting model if important covariates remain imbalanced.

Threshold for review is 0.1. This diagnostic does not exclude unmeasured confounding.

[Back to the catalogue](README.md)

<a name="epi_concentration"></a>

## Health concentration index

Order districts by resources available per resident. Count people reporting unmet need during the same recall period in each district.

**Input order**　Two or more resource strata, ordered from low to high. Events, population total. Combine tied strata first.

**Choosing the method**　For an event proportion p and conventional concentration index C, Erreygers reports 4pC and Wagstaff reports C/(1−p). Selecting the complementary outcome reverses the sign of either corrected index with the resource ordering fixed.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Binary scaling | Erreygers | Erreygers · Wagstaff |
| Endpoint | Event | Event · Non-event |

**Synthetic input · omit headings**

Events · Population

```text
18,120
35,200
42,160
82,220
```

**Worked result**

Population midranks, ordered from fewer to more resources. Endpoint event.  Binary scaling = Erreygers · Endpoint = Event

| Strata | Population | Prevalence | Concentration index | Erreygers |
| --- | --- | --- | --- | --- |
| 4 | 700 | 0.25286 | 0.19387 | 0.19608 |

**Interpretation**　With unmet need as the event, a negative sign indicates concentration in lower-resource districts. Keep the correction fixed across time comparisons.

Positive values indicate concentration toward higher ranks. Use a meaningful resource ordering, never a ranking of identities.

[Back to the catalogue](README.md)

<a name="epi_theil"></a>

## Theil inequality decomposition

Map differences in appointment capacity per resident across districts nested in regions. Define regions independently of observed service levels.

**Input order**　One subregion per row. Parent region code (nonnegative integer), population, mean resource per person. At least two parent regions.

**Choosing the method**　Choose people to give more weight to larger populations or equal subregions to compare local service systems on equal terms. Enter resources per resident in a common unit and keep region boundaries consistent across periods.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Unit of comparison | People | People · Equally weighted subregions |

**Synthetic input · omit headings**

Region code · Population · Mean resource

```text
1,500,8
1,800,14
2,400,5
2,700,6
```

**Worked result**

Theil T from subregion means, weighted by population.  Unit of comparison = People

| Regions | Subregions | Mean | Total T | Between | Within |
| --- | --- | --- | --- | --- | --- |
| 2 | 4 | 8.9167 | 0.084016 | 0.059603 | 0.024413 |

**Interpretation**　Weight by residents for population exposure or equally for district comparisons. The between-region contribution shows how much geographic aggregation retains.

Within-region inequality compares subregions. Individual variation within a subregion is unobserved.

[Back to the catalogue](README.md)

<a name="epi_capture"></a>

## Two-source population size

Use aggregate overlap counts from two independently maintained service logs covering the same period. Verify that both use the same event definition.

**Input order**　One row. Total in source A, total in B, overlap. Both totals include the overlap. Aggregate counts only.

**Choosing the method**　Choose a minimum overlap before examining results, using the reliability of the source counts to guide the choice. The threshold controls whether an approximate interval appears, while confidence determines its width when available.

| Setting | Default | Available choices or range |
| --- | --- | --- |
| Confidence level (%) | 95.0 | 80 – 99.9 |
| Minimum overlap for interval | 10 | 2 – 1000000000 |

**Synthetic input · omit headings**

Source A · Source B · Overlap

```text
120,90,40
```

**Worked result**

Chapman two-list estimate with an approximate normal interval bounded below by the observed union.  Confidence level (%) = 95.0 · Minimum overlap for interval = 10.0

| Observed union | Estimated total | Estimated missed | Observed fraction | 95% low | 95% high |
| --- | --- | --- | --- | --- | --- |
| 170 | 267.56 | 97.561 | 0.63537 | 218.61 | 316.51 |

**Interpretation**　Set the minimum overlap for interval reporting before estimation. Examine whether the same recording process feeds both lists, since dependence can distort the unseen count.

Assumes closure, independent sources, homogeneous capture and accurate linkage. Intervals withheld below threshold or at zero variance.

[Back to the catalogue](README.md)
