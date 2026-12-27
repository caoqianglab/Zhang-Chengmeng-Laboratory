# Synthesis and measurement tools

Choose **Methods toolkit** and paste a complete numeric table with no header, or select **Skip the first line as a header** before importing a labelled UTF-8 CSV or TSV file. Keep estimates on a common scale and document the sampling unit, outcome definition and time window. The examples below use constructed values.

## Random-effects meta-regression

A review of care access might ask how a study's recall period relates to the reported contrast. Use one row per independent study, ordered as effect estimate, sampling standard error and numeric moderator. For a ratio, enter the natural log ratio and its log-scale SE. Record the moderator unit. Use a binary 0/1 indicator for a planned two-category comparison. The calculator accepts 10–5,000 rows and requires variation in the moderator. Ten studies is an input minimum. Check the spread, overlap and leverage of study characteristics before interpreting a slope.

The model uses an intercept at the unweighted mean moderator and a slope per one-unit increase. It fits weights 1/(SE² + τ²), choosing the residual variance τ² by restricted maximum likelihood. The search includes the zero boundary and refines interior minima on a log variance grid. The coefficient covariance is the inverse weighted information matrix multiplied by max(1, Q*/(k − 2)). Q* uses the fitted random-effects weights. Coefficient intervals and two-sided tests use a t distribution with k − 2 degrees of freedom. The residual Q test shown in the summary uses weights at τ² = 0. The printed effect at the mean moderator is a fitted study-level value. Participants within any study may show a different pattern.

For a numerical check, use 10 rows indexed j = 0 through 9. Enter effect j/10 for even j and (j+1)/10 for odd j, SE 0.2 and moderator j. The fitted effect at moderator 4.5 is 0.5, with a slope of 0.10303.

See the [metafor regression formulation](https://metafor-project.org/doku.php/tips%3Aregression_with_rma) and [Röver and colleagues on the modified Knapp–Hartung adjustment](https://pmc.ncbi.nlm.nih.gov/articles/PMC4647507/).

## Prediction intervals for ratios

Enter one scenario per row with four values in order.

1. Pooled effect on the natural log ratio scale.
2. Standard error of the pooled log effect.
3. Between-study standard deviation τ in log units. If a report provides τ², take its square root.
4. Independent study count k ≥ 3.

The confidence interval for the mean uses t with k − 1 degrees of freedom and the supplied SE. The prediction interval for a true effect in a comparable new setting uses t with k − 2 degrees of freedom and √(SE² + τ²). All bounds and the effect are exponentiated. The probability level is 95%. Holding the pooled estimate and its SE fixed while varying τ is a sensitivity exercise. A full change of the underlying synthesis requires a refit. With few studies the estimated heterogeneity and prediction limits can be unstable. See [Higgins, Thompson and Spiegelhalter](https://pmc.ncbi.nlm.nih.gov/articles/PMC2667312/).

```csv
0.2,0.1,0.15,12
0.2,0.1,0.30,12
```

Both scenarios give a pooled ratio of 1.2214. The prediction interval widens from 0.81735–1.8252 to 0.60375–2.4709.

## Paired equivalence test

Use the same complete pairs for every quantity. Enter one row with the number of pairs, earlier mean, earlier sample SD, later mean, later sample SD, within-pair correlation and positive equivalence margin in original units. At least five pairs and positive SDs are required. Define an acceptable margin with research partners before seeing the estimates.

```csv
30,10,2,10.2,2,0.7,1
```

The change is later minus earlier. Its SE is √[(s₁² + s₂² − 2rs₁s₂)/n]. Here the change is 0.2 with a 90% interval of −0.28059 to 0.68059. This interval lies strictly inside the chosen bounds of −1 and 1. Both one-sided tests use α = 0.05 and n − 1 degrees of freedom. Inspect paired differences and their distribution before using a t model. A nonsignificant test of zero change alone cannot establish equivalence. Compare the [TOSTER summary-statistic procedure](https://aaroncaldwell.us/TOSTERpkg/reference/tsum_TOST.html).

## Two-way intraclass correlation

Use one row per independent unit and one column for each of 2–12 raters. The same raters must have scored every unit on a common numeric scale. Supply 10–5,000 complete rows. For unordered codes, use a categorical agreement method instead. Choose a form before inspecting results.

| Form | Quantity |
|---|---|
| ICC(A,1) | Absolute agreement of a single rating |
| ICC(C,1) | Consistency of a single rating after allowing for systematic rater shifts |
| ICC(A,k) | Absolute agreement of a mean of k ratings |
| ICC(C,k) | Consistency of the mean across k raters |

The numerator in all four estimates is R − E, where R, C and E are target, rater and residual mean squares from a two-way analysis of variance. For n targets, the four denominators in table order are R + (k−1)E + k(C−E)/n, R + (k−1)E, R + (C−E)/n, and R. Negative estimates remain visible. The 95% percentile intervals resample entire rows 2,000 times with generator seed 11703, keeping the rater panel together. A dash marks an undefined estimate or fewer than 1,800 valid draws. These intervals represent variation across targets conditional on this panel. State whether raters were specifically chosen or sampled. See [Koo and Li](https://pmc.ncbi.nlm.nih.gov/articles/PMC4913118/).

The calculation subtracts each rater's first score before converting differences to floating point. It restores those offsets in the rater mean square. This preserves small differences between targets in the presence of large systematic shifts. Bootstrap draws with identical target profiles throughout are excluded from all four valid-draw counts.

A reproducible check uses ten rows (j, j+1, j+2) for j = 0 through 9. The single-rating absolute agreement is 55/61. Consistency is 1 because the offsets are constant.

## ROC discrimination

Enter one independent observation per line with a binary outcome followed by a continuous score. Higher scores correspond to outcome 1. Supply at least five observations in each class. Use evaluation data independent of model training. A suitable research use is assessing whether a service-level measure distinguishes sites with or without a prespecified access barrier. Never use this tool to infer a person's identity.

```csv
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

AUC is the proportion of concordant event and non-event pairs, with half credit for ties. Here 21 equivalent concordant pairs out of 25 give AUC 0.84. The [DeLong method](https://pubmed.ncbi.nlm.nih.gov/3203132/) combines the two sample variances of conditional concordance scores, each divided by its group size. The 95% normal interval is clipped to [0,1]. A zero estimated variance leaves that interval undefined. For each displayed false-positive rate cap, the table gives the greatest observed true-positive rate attainable without breaking ties. These operating points describe the sample. They provide no personal threshold or clinical recommendation.

