# Standardization, imputation and matched responses

These tools use numeric summaries. Paste comma-separated or tab-separated rows without headers. The examples below are arithmetic illustrations. Project workspaces start empty.

## Direct standardization

**Question.** Would the observed difference in a binary outcome persist if both groups had the same mix of settings?

Define mutually exclusive strata and a common outcome window before calculating. Use comparable response definitions and independent observations. Choose the target population with community partners. Check that every stratum is represented in both groups and that the chosen stratifier is appropriate for the comparison.

Each row contains events in A, total in A, events in B, total in B and a positive target weight. The application normalizes the target weights to sum to one. It withholds the entire comparison if any group in any stratum has fewer than five events or fewer than five non-events.

```text
20,100,5,50,1
45,50,80,100,1
```

The observed percentages are 43.33% and 56.67%. Giving each stratum half the target population yields 55% and 45%. A minus B therefore moves from −13.33 to +10.00 percentage points. The last row gives the change under reweighting, +23.33 points.

Let p be the observed proportion in a group and stratum and n its denominator. The group variance is the sum of w²p(1 − p)/n over strata. For the observed mix, w is that group’s stratum share. For the common target, w is the normalized target share. For the change, w is the target share minus the observed share. Using the weight differences accounts for dependence between the two estimates. The variance of A minus B adds the two independent group contributions. The 95% limits use the normal approximation.

Inference conditions on fixed stratum sizes and fixed target weights. Complex surveys, paired observations or estimated target distributions need a design-specific variance calculation. A shift under reweighting describes sensitivity to composition. Causal interpretation requires additional assumptions. See [public health statistics guidance on direct standardization](https://www.haringey.gov.uk/sites/haringeygovuk/files/commonly_used_public_health_statistics_1mb.pdf).

## Rubin pooling

**Question.** How much uncertainty does imputation add to an estimate?

Create proper multiple imputations in a separate statistical workflow. Fit the same analysis to each completed dataset. Enter one estimate and its positive standard error per row. Keep the estimand, coding, model and estimation scale consistent. For a ratio, pool natural log estimates and natural log standard errors, then exponentiate the pooled estimate and interval endpoints. Never infer an individual’s identity from other fields.

```text
1,0.2
2,0.3
3,0.4
```

The mean estimate is 2. The within-imputation variance W is 0.09667 and the between-imputation sample variance B is 1. With m = 3, total variance T = W + (1 + 1/m)B = 1.43. The pooled standard error is √T. The reported Monte Carlo error √(B/m) separately describes variation from finite draws.

Let λ = (1 + 1/m)B/T. The added variance share is 100λ percent. The t interval uses Rubin’s large-sample degrees of freedom (m − 1)/λ². When B is zero the interval uses the normal limit. If complete-data degrees of freedom are small, a finite-sample method such as Barnard–Rubin may be appropriate. See [Rubin’s rules for scalar estimates](https://bookdown.org/mwheymans/bookmi/rubins-rules.html).

## Paired binary change

**Question.** Among people whose response changes, how often does it change in each direction?

Use a single complete pair per person and consistent response coding at both occasions. The four counts are no to no, no to yes, yes to no and yes to yes. Treat declined or missing answers separately from no. Examine retention and disclosure risk before sharing the counts.

```text
30,12,4,54
```

The initial proportion is 58% and the follow-up proportion is 66%, a change of +8 percentage points. Of 16 discordant pairs, 12 changed from no to yes. Under the null hypothesis the two directions have equal conditional probability. A two-sided exact binomial test gives p = 0.076813.

The Clopper–Pearson interval quantifies the no-to-yes share among discordant pairs. The overall percentage-point change has a different denominator. If all responses are concordant, the change is zero, the directional share is undefined and the tool reports p = 1 by convention. See the [exact McNemar test vignette](https://stat.ethz.ch/CRAN/web/packages/exact2x2/vignettes/exactMcNemar.pdf).

## Verification

The numerical checks in `tests/test_composition.py` include an observed-to-standardized sign reversal, variance of the reweighting shift, weight normalization, zero between-imputation variance, exhaustive binomial-tail arithmetic and checks for invalid or sparse inputs.

