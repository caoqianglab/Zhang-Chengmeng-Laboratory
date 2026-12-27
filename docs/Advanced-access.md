# Aggregate access and response analyses

Choose an instrument in **Methods toolkit**, paste the matching block without a header and select **Calculate**. The examples below use synthetic counts. The same input works as tab-separated data. Each count must be a whole number from 0 through 1,000,000,000.

Define the population, time window, service outcome and comparison with the people affected by the study. A and B represent two prespecified groups, such as two service settings. Retain participants’ own definitions. Never derive identity from a visit, a name, a missing answer or any other proxy. Use a consistent binary endpoint. A positive event can represent either an opportunity or a barrier, so interpret the direction in context. Review small cells and links to other releases before sharing output.

## Two independent groups

For `fisher`, supply events and total for A on line 1 and B on line 2.

```csv
1,10
11,14
```

The observed rates are 10% and 78.571%. Their difference is −68.571 percentage points (pp). The conditional odds ratio (OR) is 0.037209 with central 95% limits of 0.000636 and 0.42587. Fisher’s two-sided p is 0.0027595. The uncorrected Pearson χ² is 10.971 on one degree of freedom. Use the exact test when expected counts are small.

The fixed margins allow a finite set of event allocations. Fisher’s p sums null probabilities no greater than that of the observed allocation. For the conditional OR, each allocation with x events in A receives weight proportional to `choose(nA,x) × choose(nB,t−x) × OR^x` where t is the pooled event count. Matching the conditional mean to the observation gives the point estimate. Inverting the two inclusive tail probabilities at 0.025 gives central limits. These two-sided conventions can differ near a test threshold. Conditional inference uses up to 250,001 possible allocations. The two risk intervals use Wilson scores.

See the SciPy references for [Fisher’s test](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.fisher_exact.html) and [conditional odds ratios](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.contingency.odds_ratio.html).

## Stratified odds

For `mh`, enter one line per disjoint stratum in this order — A events, A total, B events, B total. Use at least two strata. Each group needs a positive denominator in every stratum.

```csv
12,40,6,35
8,30,7,45
```

The pooled OR is 2.0248 (95% interval 0.91386 to 4.4864). The uncorrected Cochran–Mantel–Haenszel χ² is 3.0394, p = 0.081267.

Within each stratum let a and b count A events and non-events, and c and d count B events and non-events. With stratum total k, use `r = ad/k`, `s = bc/k`, `p = (a+d)/k` and `q = (b+c)/k`. The pooled estimate is `R/S` with `R = Σr` and `S = Σs`. The Robins–Breslow–Greenland variance of the log estimate is

```text
[Σ(pr)/R² + Σ(ps+qr)/(RS) + Σ(qs)/S²] / 2
```

For an independent check, the CMH statistic squares the sum of observed minus hypergeometric expected A events and divides by the sum of their conditional variances. Strata with constant outcomes carry zero information. A zero pooled cross-product leaves the log interval undefined. Review each stratum’s direction and the plausibility of common odds before pooling. See the [stratified table variance reference](https://www.statsmodels.org/stable/_modules/statsmodels/stats/contingency_tables.html#StratifiedTable.logodds_pooled_se).

## Rate and composition differences

For `composition_gap` use the same four-column format. Use mutually exclusive, exhaustive strata represented in both groups.

```csv
15,20,18,30
8,40,6,20
```

Overall risks are 38.333% in A and 48% in B. The within-stratum contribution is +1.6667 pp. The composition contribution is −11.333 pp. Together they account for the −9.6667 pp difference before rounding.

Let u and v denote stratum shares in A and B, with event rates p and q. The symmetric [Kitagawa decomposition](https://pmc.ncbi.nlm.nih.gov/articles/PMC12074319/) uses `Σ(u+v)(p−q)/2` for the within component and `Σ(u−v)(p+q)/2` for composition. These are descriptive contributions. Opposite signs indicate offsetting components.

## Service reach

For `cascade`, the first line counts all eligible people. Each subsequent line counts those who reached the next step among those who reached its predecessor. Use one observation window and one count per person per step.

```csv
100
75
55
40
```

At the final transition, 40 of 55 reached the next step. Retention is 72.727% (Wilson 95% interval 59.768–82.719%) and 15 people did not progress within the window. Cumulative reach is 40 of 100, or 40% (30.94–49.8%). The intervals assume independent people and describe individual steps. Transitions from an empty preceding step are undefined.

An increase signals incompatible counts. A positive step count or loss below five withholds the whole pathway because adjacent totals reveal their difference. This rule also applies to the eligible baseline. A service record alone cannot distinguish personal choice from barriers to care.

## Missing outcomes and tipping points

For `selection`, enter observed events, respondents with a known outcome and total eligible. Use A followed by B. Preserve distinct reasons for an unavailable outcome in the source data.

```csv
30,60,80
20,50,75
```

Among respondents the difference is +10 pp. There are 20 missing outcomes in A and 25 in B. Full-cohort bounds range from −22.5 pp to +35.833 pp. If 10 missing outcomes in A are positive, B would need 18 additional positive outcomes to exceed A. If all 20 missing outcomes in A are positive, the required 27 events in B exceed the 25 available.

The bounds set every missing outcome in one group positive and every missing outcome in the other negative, then reverse the assignments. They measure identification uncertainty. For each fixed B count k, the first additional A count giving a strict A > B is `max(0, floor((eventsB + k) × eligibleA / eligibleB) + 1 − eventsA)`. The reverse contrast uses the same rule. The fixed counts span zero, half rounded down and all missing outcomes. Exact integer calculations preserve strict ties. These are hypothetical aggregate scenarios for the outcome. No individual record is filled in.

## Reproduce the checks

From the project folder with the Python dependencies installed, run `python -B tests/test_advanced_access.py -v`. The tests enumerate contingency tables and missing-event assignments, check stratified inference against fixed-margin allocations, reconstruct both orders of population reweighting, compare Wilson limits and check suppressed pathways.

