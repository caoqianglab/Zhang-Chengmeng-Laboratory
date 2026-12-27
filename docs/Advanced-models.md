# Binary models and independent group comparisons

For all four tools, paste a comma- or tab-separated table without a header into the data field. Each calculator accepts a single `text` value through `methods.handle`. The shared parser accepts up to 50,000 rows and 3,000,000 characters. Use finite numbers with absolute value at most 10¹². Resolve missing observations before import and record the rule used.

The examples below are arithmetic checks. Use de-identified inputs in your own analyses. Keep the interpretation of group codes in your study documentation. Preserve participants' self-described categories and choose contrasts justified by your study question. The binary coding requirement applies to the **outcome** in the regression tools. It places no restriction on the number of identity categories in a study.

## Choose a measure

| Analysis goal | Action | Input | Primary estimate |
| --- | --- | --- | --- |
| Compare odds conditional on measured covariates | `logistic` | One independent observation per row | Odds ratio |
| Compare prevalences conditional on measured covariates | `modified_poisson` | One independent observation per row | Prevalence ratio |
| Compare group means on a shared measurement scale | `welch` | Two rows of summary statistics | Mean in A minus mean in B |
| Compare the ordering of outcomes across two groups | `rank_sum` | Group and observed value per row | Probability of a higher value in A, with half credit for ties |

These models assume independent observations. Repeated measurements, matched designs, clusters and complex survey sampling require analyses that account for their design. Review the risk of disclosing small groups before sharing results.

## Binary outcomes with one or more predictors

Use `0` and `1` for the outcome in column one. The event of interest is `1`. Enter 1–12 numeric predictor columns after the outcome. Columns are labeled X1, X2 and so on in input order. The model includes an intercept automatically and reports the slopes. For an unordered categorical predictor with k levels, use k − 1 indicator columns and document the reference level. Enter binary comparisons as 0 and 1. Define a meaningful unit for continuous predictors before fitting.

A short Python check creates 40 independent test rows for the two analyses.

```python
from methods import handle

rows = "0,0\n" * 12 + "1,0\n" * 8 + "0,1\n" * 6 + "1,1\n" * 14
for action in ("logistic", "modified_poisson"):
    print(handle(action, {"text": rows})["table"])
```

The observed proportions are 8/20 for X1 = 0 and 14/20 for X1 = 1. The odds ratio is (14/6)/(8/12) = 3.5. The prevalence ratio is (14/20)/(8/20) = 1.75. Both estimates describe the same observations. Their denominators answer different questions.

| Model | Log coefficient | SE | Ratio | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Logistic | 1.2528 | 0.66815 | 3.5 | 0.94479–12.966 |
| Modified Poisson | 0.55962 | 0.31053 | 1.75 | 0.95217–3.2163 |

### Logistic regression

The log odds are linear in the entered columns. The solver uses a damped Newton update and reports inverse Fisher information standard errors. Exponentiating a slope gives the odds ratio for a one-unit increase in that predictor, holding the others fixed. Check that a linear effect on the logit scale is appropriate for each continuous predictor.

### Modified Poisson regression

The log of the conditional mean is linear in the entered columns. The estimator uses the Poisson score with binary outcomes and the independent-observation HC0 sandwich covariance. The two outer matrices are the inverse Poisson information matrix. The middle matrix sums the outer products of observation-level score contributions. This approach estimates prevalence ratios for cross-sectional binary data. A fitted mean above one triggers a warning to review the specification. See [Zou's description of modified Poisson regression](https://pubmed.ncbi.nlm.nih.gov/15033648/).

### Diagnostics and reporting

Both regressions report the number of events, iteration count, maximum leverage, two-sided Wald p-values and 95% intervals on the ratio scale. Centering and scaling are internal to optimization. The output retains the original units. Assess overlap, the functional form and sensitivity to influential observations before drawing conclusions.

The application requires at least ten events and ten non-events per predictor column. Each level of a two-level predictor must contain at least five observations for each outcome. These are screening rules. Statistical precision also depends on the joint predictor distribution and effect sizes.

Constant columns, nearly collinear designs, nonconvergence, unit leverage and unstable information matrices trigger errors. A linear program checks for complete or quasi-complete logistic separation. A separate Poisson check identifies directions along which means for positive observations remain constant while at least one zero-outcome mean decreases and none increase. Review coding and overlap if a finite fit is unavailable. See [linear programming for separation detection](https://www.stat.ethz.ch/CRAN/web/packages/detectseparation/vignettes/separation.html).

## Welch difference and Hedges g

Enter group A first and group B second. Each row contains a mean, a positive sample standard deviation and an integer sample size of at least two.

```csv
20,5,30
15,4,25
```

The difference is 5 units, with SE 1.2138, Welch t = 4.1193, 52.927 Satterthwaite degrees of freedom, a 95% interval of 2.5653–7.4347 and a two-sided p-value of 0.00013411. The standard error is the square root of the sum of the two sample variances divided by their respective group sizes. Welch inference permits unequal variances. With small samples, assess approximate normality and sensitivity to extreme observations.

The standardized estimate uses the pooled within-group standard deviation, weighted by the sample degrees of freedom. Dividing the mean difference by that SD gives Cohen d. With v = nA + nB − 2, the exact correction is J = Γ(v/2) / [√(v/2) Γ((v − 1)/2)]. Hedges g = J × d = 1.0775 in this example. The usual bias correction assumes normally distributed outcomes with a common population SD. The interval and test in the table apply to the raw difference. See the [Campbell Collaboration equations for standardized mean differences](https://www.campbellcollaboration.org/calculator/equations).

## Independent rank-sum comparison

Use A or B in column one and a numeric response in column two. Enter at least five observations per group. At least two distinct responses are required.

```csv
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

Among 25 cross-group pairs, the value in A is higher in 18 and no pairs tie. Mann–Whitney U for A is 18. Dividing U by the number of pairs gives 0.72. The rank-biserial correlation equals twice that probability minus one, or 0.44. A positive sign indicates higher ranks in A. Whether higher values are desirable depends on the outcome.

Ties receive average ranks. For up to 100,000 possible label allocations, the two-sided test counts all allocations at least as far from the null mean U as observed. Tied observations retain their multiplicity. The example gives 78/252 = 0.30952. Larger allocation spaces use a [normal approximation with tie and continuity corrections](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html). The null assumes exchangeability of group labels. Interpreting a difference as a shift in medians additionally requires comparable distribution shapes.

