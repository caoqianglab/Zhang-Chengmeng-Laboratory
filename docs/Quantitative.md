# Quantitative research with Zhang Chengmeng's Laboratory

## Start with the unit of observation

Agree on the population, time window, measure and outcome direction with research partners. Specify how participants described their identities, which answers may be reported and how people who chose more than one response will be represented. Preserve distinctions among a blank, a declined answer and a self-description. The software accepts the labels that you supply. It makes no deductions about gender, anatomy, eligibility or clinical status.

Use **Data analysis** for de-identified observations and **Meta-analysis** for independent published estimates. Each page keeps its own most recent result. Before rerunning, download the previous analysis JSON or save a separate project copy. A pinned summary in Findings records the headline, method and source fingerprint. It does not contain all exported rows.

### Table import

1. Use **Choose file**, drop a table onto the import area or select **Paste table**. **Blank CSV** gives headers you may rename. All headings must be distinct. Rows with no content are skipped. Labels are case-sensitive and outer white space is trimmed.
2. Select UTF-8 or UTF-16 with a byte order mark for text. Automatic detection checks the header for commas, tabs and semicolons. Select a separator explicitly for ambiguous headers. Use decimal points and omit thousands separators. For a workbook, use a rectangular values-only XLSX sheet with no formulas or error cells. The first visible sheet opens initially. If the cover page does not contain a valid table, select another visible worksheet or export a clean CSV.
3. **Field profile** lists observed values, blanks, distinct levels and numeric entries by column. Check for unexpectedly low numeric counts before choosing a measure. The profile describes the imported table before any additional missing codes are applied.
4. Maximum input size is 16 MB. The parser accepts up to 100,000 data rows, 300 columns and 1.5 million cells including the header. Small limits on sheet size and expanded workbook contents help keep local processing responsive.

Raw tables are sent to the local analysis process on the same computer. They stay in the browser's working memory until you detach the table or end the session. Project files contain the selected settings, aggregate tables, study and group labels, source SHA-256 digest, worksheet, delimiter and run time. Keep these outputs under appropriate access controls. A source digest can link copies of a dataset. Inspect fields, rare groups and identifiers before publication or copying anything into a model request.

## Data analysis

For individual-level input each person contributes one independent row. For published summaries use **Grouped event counts**. Define extra missing codes as a comma-separated list, for example a survey export's agreed numeric sentinel. Codes apply to every selected variable. Blanks are always missing. A response excluded from the design denominator should be removed by a documented eligibility rule upstream. Separate counts for responses declined for privacy should be retained in a protected source log.

| Analysis | Required fields | Estimate |
| --- | --- | --- |
| Numeric distribution | Numeric outcome | Mean and two-sided 95% Student t interval, sample SD, median and quartiles with linear interpolation |
| Grouped event counts | Whole event counts, denominators and an optional unique group label | Wilson 95% intervals for independent, disjoint samples |
| Event proportion | Two-level outcome and explicit event value | Event count divided by observed responses, Wilson 95% interval |
| Paired change | Numeric follow-up as outcome and numeric baseline | Within-person follow-up minus baseline for complete pairs, summarized as a mean with a t interval |
| Linear regression | Continuous outcome and 1–12 numeric predictors | Ordinary least squares with intercept, HC3 standard errors, t intervals, R², adjusted R² and maximum leverage |

**Analyze frequency tables.** Choose **Grouped event counts** and map the Event count and Total count columns. Each row must represent a disjoint group with the same endpoint and observation window. Use whole counts, positive denominators and no missing values. The event count must not exceed the denominator. Rows containing overlapping subtotals or totals for the whole sample must be removed before analysis. A group field requires a unique nonblank label on each row. Suppressed rows do not appear in the saved table. With no group field, the software divides total events by total observations across rows, without expanding frequencies to person-level records. That pooled operation requires every contributing row to meet the cell minimum. The tool never computes contrasts or adjusts for survey weights in this mode.

**Explore intersections.** Choose a first grouping field and, optionally, a second field such as service setting or period. Each row belongs to one exact combination. The output excludes observations missing a grouping field. Up to 200 observed strata may be evaluated. Group labels can contain up to 130 characters. Event selection and reference lists are available for fields with at most 60 distinct nonblank values and short labels. For privacy, response options observed fewer than three times do not appear in these lists. The reporting threshold still applies to every analyzed cell.

**Choose a reference.** For each reportable first-field level, subtract the user-selected reference within the same level of the second field. Independent means use unequal-variance Welch intervals. Independent event proportions use Newcombe intervals combining the two Wilson intervals. Differences are on the proportion scale, so 0.08 represents eight percentage points. Contrasts require both cells. Each interval is pointwise. Set a multiplicity plan before interpreting a family of comparisons.

**Protect small cells.** The minimum defaults to five observed responses and can be set between 3 and 500 according to the disclosure plan. Event analyses also require at least the minimum in both the event and non-event cells. Small strata are omitted, including their group names. Missing counts between one and the threshold appear as a bound. No aggregate suppression rule can protect against every linked release or subtraction from another table. Inspect the source profile privately and review the final tables with community partners before wider distribution. If a group cannot be reported, document that constraint without relabeling or involuntarily merging communities.

**Fit a model.** Select numerically encoded predictors. For categorical predictors, define indicators outside the application and document the reference. The design is centered and scaled for the QR solve. Coefficients and HC3 errors are transformed back to the original units. The fitted model uses complete observations and at least four more rows than predictors. Near-singular designs, unit leverage, constant terms and numerical exact fits trigger a review message. A low-cardinality variable with a rare category can also stop a fit. The robust covariance uses squared residuals divided by (1 − leverage)² in the sandwich estimator. Intervals use residual degrees of freedom. Conditional associations require substantive interpretation. Repeated observations, clustered samples and complex survey weights require a corresponding design-specific model.

## Meta-analysis

Prepare columns for **study**, **estimate** and **se**. Stable study labels make each forest entry traceable. **Use included studies** places DOI or title labels from Evidence review in a tab-separated template. Fill in extracted estimates and standard errors yourself. Check that related papers represent distinct samples. An optional cohort column checks for repeated source cohorts, including those reported under different publication labels. The app rejects duplicate study or supplied cohort labels, ignoring case. Unique labels alone cannot establish independence.

Use 2–250 independent estimates with compatible definitions. Enter a short outcome and time window for figure headings. Choose the appropriate scale.

- **Additive effect** uses the supplied estimate and standard error on their original common scale.
- **Ratio with log SE** takes the natural logarithm of each positive ratio. Enter the standard error of the natural log ratio.
- **Log ratio with log SE** receives both quantities on the natural log scale. Both ratio modes display exponentiated intervals on a log axis. Never mix different effect measures in one synthesis.

**Common effect** uses inverse within-study variances and a normal interval. **Random effects** uses the Paule–Mandel estimate of between-study variance. For k estimates, the fitted variance is zero when the common-effect Q is at most k − 1. Otherwise it solves Q(τ²) = k − 1 with weights 1/(SE² + τ²). The modified Knapp–Hartung interval uses t with k − 1 degrees of freedom and the variance multiplier max[1, Q(τ²)/(k − 1)]. Each study's displayed interval uses the normal approximation. I² is max[0, 1 − (k − 1)/Q] expressed as a percentage, with zero assigned at Q = 0. The Q p-value uses the chi-squared distribution. The common-effect model fixes τ² at zero by design.

For at least three studies the random-effects display includes an approximate 95% prediction interval calculated as the pooled estimate ± t with k − 2 degrees of freedom times √(τ² + pooled SE²). Apply particular caution with few studies or markedly unequal precision. Open **Leave one study out** to examine each refit. The shift is the omitted-study refit minus the complete fit on the displayed scale. A large shift calls for inspection of the original report, its population and its precision.

## Reproduce a result

Use **Analysis JSON** to retain the full-precision output, selected columns, source digest and settings. Use **Estimates CSV** and the separate contrast or refit files for further checks. **Vector figure** saves an SVG. Long labels may be abbreviated in the figure. The table retains all labels. Open the source again and inspect the fingerprint before reproducing the analysis. Text-file formatting and changes to XLSX metadata can change the byte digest even if numerical cells match.

Independent numerical checks are available in `tests/test_quant.py`, `tests/test_quant_regressions.py` and `tests/test_methods.py`. From the project root, use the supplied Python dependencies and PowerShell.

```powershell
$env:PYTHONPATH = Join-Path $PWD 'app'
python -B -m unittest discover -s tests -p "test_quant*.py"
python -B -m unittest discover -s tests -p test_methods.py
```

## Statistical references

- [Newcombe, 1998. Interval estimation for the difference between independent proportions](https://onlinelibrary.wiley.com/doi/10.1002/%28SICI%291097-0258%2819980430%2917%3A8%3C873%3A%3AAID-SIM779%3E3.0.CO%3B2-I) compares approaches to independent binomial contrasts.
- [Cochrane Handbook, Chapter 10](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-10) covers choice of model, heterogeneity, interpretation and sensitivity analysis.
- [Röver, Knapp and Friede, 2015](https://pmc.ncbi.nlm.nih.gov/articles/PMC4647507/) discuss the modified Knapp–Hartung approach in random-effects synthesis.

