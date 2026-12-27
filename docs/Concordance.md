# Agreement across raters

Use independently sampled items, with one rating per coder per item. Paste CSV or tab-separated values without a header or ID column. Blank physical lines and entirely blank rows are ignored. Both tools require at least five usable rows. The output contains aggregate statistics and no entered category names.

## Ordered instrument scores

Use two complete columns of integer scores for the same ordered instrument, with a common direction and equally spaced score steps. **Never rank identities or use an ordering of gender labels as an instrument.** Specify the instrument's actual minimum and maximum, including unused levels. They must be integers between −10,000 and 10,000 spanning 1 to 100 steps.

For a score gap divided by the scale span, linear disagreement uses the gap and quadratic disagreement uses its square. Each coefficient is 1 − observed disagreement / expected disagreement. The expected value uses all combinations of the two raters’ marginal distributions. Quadratic weighting gives larger gaps greater relative influence. Compare weighting rules in light of the instrument's interpretation.

Synthetic example with scale endpoints 1 and 5

```csv
1,1
2,2
3,2
4,5
5,5
1,4
```

The six pairs give 50% exact agreement, linear weighted Cohen’s κ of 0.53125 and quadratic weighted κ of 0.62921.

## Nominal codes with missing ratings

Use one row per item and 2–60 columns, one per coder. Enter one mutually exclusive code per available judgment. A blank cell means missing. Text such as `NA` is a literal category. Leading and trailing spaces are removed and case is preserved. The table may contain up to 500,000 cells. Use separate presence/absence analyses for overlapping codes. Treat community self-description as reported by the person, outside the scope of a coder agreement exercise.

Nominal Krippendorff’s α uses items with at least two judgments. For an item with m judgments, divide its number of ordered pairs of different codes by m − 1. Sum these contributions and divide by the number of pairable judgments to obtain observed disagreement. Expected disagreement is the fraction of unequal ordered pairs sampled without replacement from all pairable judgments. The coefficient equals 1 − observed / expected. Check selective missingness and groups of coders with no shared items before interpretation.

Synthetic example with three coders

```csv
a,a,b
a,,a
b,b,b
b,,a
a,b,b
a,,
```

The last item has one rating and is omitted. The other five contribute 13 judgments. Observed disagreement is 6/13, expected disagreement 7/13, and α is 1/7, approximately 0.14286.

## Uncertainty and checks

The 95% percentile intervals use 1,000 draws with replacement of entire eligible rows, retaining coder positions and missing cells. NumPy’s default random generator uses seed 28413. Zero expected disagreement makes the coefficient undefined. Such draws are counted and excluded. If fewer than 900 draws are valid, interval limits display **Unstable**. These intervals describe item sampling conditional on the observed raters. Use a design-specific analysis for repeated observations or clustered sampling. Small samples may yield unstable or degenerate intervals.

For an independent check, `tests/test_concordance.py` enumerates all ordered comparisons for synthetic data and verifies point estimates and bootstrap limits. Reference descriptions include [Cohen’s weighted kappa](https://doi.org/10.1037/h0026256) and [Computing Krippendorff’s Alpha-Reliability](https://repository.upenn.edu/server/api/core/bitstreams/0421f871-f005-4322-b06a-a66bec328e3b/content).

