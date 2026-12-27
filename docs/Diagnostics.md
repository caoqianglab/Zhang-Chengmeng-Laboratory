# Literature diagnostics

Use these two methods at different points in the review. Database overlap describes the records retrieved before screening. Agreement describes paired decisions made independently before the reviewers discuss them. Each calculation uses counts alone.

## Screening agreement

Choose one review stage and one inclusion rule. Match records by stable identifiers. Set aside pending decisions and records reviewed by one person alone. Count each fully screened record once.

| Reviewer A | Reviewer B | Input | Symbol |
|---|---|---|---|
| Exclude | Exclude | `neither` | d |
| Include | Exclude | `a_only` | b |
| Exclude | Include | `b_only` | c |
| Include | Include | `both` | a |

Let N = a + b + c + d. The workload for reconciliation is b + c records, or (b + c) / N. Observed agreement is Pₒ = (a + d) / N. [Category-specific agreement](https://www.sciencedirect.com/science/article/abs/pii/S089543561630837X) uses both reviewers’ decisions as its denominator.

- Positive agreement = 2a / (2a + b + c).
- Negative agreement = 2d / (2d + b + c).

For p = (a + b) / N, q = (a + c) / N and m = (p + q) / 2, both coefficients take the form (Pₒ − E) / (1 − E).

| Coefficient | Chance term E |
|---|---|
| [Cohen’s κ](https://link.springer.com/article/10.1186/1471-2288-13-61) | pq + (1 − p)(1 − q) |
| [Gwet’s AC1 for two categories](https://www.ncbi.nlm.nih.gov/sites/books/NBK82266/?report=reader) | 2m(1 − m) |

Read the coefficients alongside the exclusion and inclusion counts. [The two chance terms respond differently to the distribution of decisions](https://pmc.ncbi.nlm.nih.gov/articles/PMC10205778/). For unanimous exclusion, positive agreement and κ have zero denominators and appear as **Undefined**. The calculation describes consistency. Judging accuracy requires an independently established reference decision.

**Worked example.** Both reviewers exclude 78 records. A alone includes 8, B alone includes 2 and both include 12. The pair agrees on 90 of 100 records and needs to reconcile 10. Positive agreement is 0.70588 and negative agreement is 0.93976. The two coefficients are κ = 0.64789 and AC1 = 0.86069.

## Two-database overlap

Deduplicate each source internally. Align the date range, inclusion scope and unit of analysis. Count distinct reports if publications are the unit, or link related reports before counting distinct studies. Review matches involving translations and alternative titles.

Enter x = `unique_a`, y = `unique_b` and z = `shared`. The list sizes are A = x + z and B = y + z. The observed union is U = x + y + z.

| Measure | Formula | Interpretation |
|---|---|---|
| Jaccard similarity | z / U | Fraction of distinct records in both lists |
| A and B contribution | x / U and y / U | Fractions added uniquely by each source |
| Growth after adding B | y / A | Added records relative to the initial A list |
| Growth after adding A | x / B | Added records relative to the initial B list |
| Redundant fraction | z / (A + B) | Fraction of retrieved copies removed across sources |

**Worked example.** A contributes 40 unique records, B contributes 20 and 40 are shared. The two lists contain 80 and 60 records. Their union contains 100. Jaccard similarity is 0.4. Adding B after A increases the list by 20 / 80 = 25%. The redundant fraction is 40 / 140 = 28.57%.

Growth from an empty list is undefined. Results apply to the records actually retrieved, including any page limits. A count of unseen publications or overall recall would require additional evidence.

## Reproduction

Each input accepts whole counts from 0 through 10¹² with a positive total. The table displays five significant digits for ratios. The local method response also supplies unrounded `metrics` with `null` for undefined values. The independent tests check 624 paired tables against probability formulas and 124 overlap inputs against explicit sets, plus input validation and boundary cases.

```powershell
$env:PYTHONPATH = (Join-Path $PWD 'app')
python -B -m unittest discover -s tests -p test_diagnostics.py -v
```

