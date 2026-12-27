# Service preferences, denominators and group comparisons

## Service preference & receipt

Define a single service, recall period and set of people asked. Enter four mutually exclusive unweighted counts on one line in this order.

| Position | Wanted the service | Received it |
|---|---|---|
| A | Yes | Yes |
| B | Yes | No |
| C | No | Yes |
| D | No | No |

Keep people who were unsure, skipped the question or were never asked separate. The minimum is five per cell. If the survey combines categories, use its actual definitions instead of completing missing cells from assumptions.

With N = A + B + C + D, the tool reports B/N, B/(A+B), A/(A+B), C/(C+D) and (A+B)/N. The first describes unmet need among people with an answer. The second describes unmet need among those who wanted the service. These estimates share observations. The Wilson 95% limits for x of n use centre (x + z²/2)/(n + z²) and half-width z√[x(n − x)/n + z²/4]/(n + z²), with z the 97.5th standard normal percentile. This calculation assumes independent observations. Recruitment and weighting affect what the results represent.

## From an open article to a calculation

Use **Evidence review** to load an available structured Europe PMC full text or attach authorized JATS XML to the matching PMC record. Review the study and mark it included if eligible. Under **Methods toolkit**, open **Service preference & receipt** or **Independent group proportions**. Choose **Map four responses from an included article**. The panel appears for included records with a structured table.

1. Select the source, table and grid. Map one different row to each response in the order above. The rows must be from the same section. Read the article to verify mutual exclusivity.
2. Check the original headers, counts and sums. The panel uses four explicit unsigned integer cells in the same data column and skips columns labelled as percentages or p values. A merged cell or an annotation attached to a count needs manual review. Keep only the relevant columns. A column number gives the physical position within that grid.
3. Select one column for preference and receipt. For a group test, select at least two disjoint groups in source order. The comparison uses B of N within each group. Common total labels are disabled. Check for other subtotals and overlapping categories yourself.
4. Confirm the mapping and choose **Use selected counts**, then **Calculate**. **Add finding** links the article and stores its table, grid, rows and columns in the source field. Editing or replacing the numeric input removes the automatic link. The numerical input fingerprint is in the analysis manifest. After a manual change record the source and transformation during review.

Try the [TransNor demonstration](../validation/norway/README.md) for a complete example.

## Reported denominator check

Use one row per published quantity. Enter the count, the percentage as printed on a 0–100 scale, and the maximum possible denominator. Retain decimal places, including the last zero. For count x, percentage p and d decimal places the search includes all integers n between max(1,x) and the maximum for which p − 0.5 × 10⁻ᵈ ≤ 100x/n < p + 0.5 × 10⁻ᵈ. Boundaries use exact rational arithmetic with half-up rounding. Zero through six decimal places are accepted.

A match is an arithmetic possibility. Survey weights, multiple responses, rounding conventions and suppression can change the result. For example, 161 and 28.4% with a cap of 579 admit 566 or 567. Summing the four published responses resolves the base in the Norwegian example.

## Independent group proportions

Each row contains events and total for one disjoint group. The test uses a two-column Pearson contingency table with events and non-events, without continuity correction. Group count k gives k − 1 degrees of freedom. Cramér’s V is √(χ²/N). Each observed and expected cell must contain at least five. Testing requires two through 100 independent groups.

For group i with events xᵢ, total nᵢ and pooled rate p, the adjusted residual is (xᵢ − nᵢp)/√[nᵢp(1 − p)(1 − nᵢ/N)]. Holm adjustment covers the k two-sided normal residual tests. A residual compares one observed count with the common-rate expectation. Pairwise comparisons, repeated observations and complex survey designs require separate methods. Group differences describe the observed setting. Investigating causes requires an appropriate design.

