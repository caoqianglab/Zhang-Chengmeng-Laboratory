# Primary care avoidance in Trans PULSE Canada

[Open the example project](Canada-public.prism) · [Grouped data](groups.csv) · [Research record](Canada-analysis.docx) · [Community summary](Canada-community.docx) · [Numerical comparisons](numeric-check.csv)

**Source.** Tami A, Ferguson T, Bauer GR, Scheim AI. [Avoidance of primary healthcare among transgender and non-binary people in Canada during the COVID-19 pandemic](https://doi.org/10.1016/j.pmedr.2022.101789). *Preventive Medicine Reports*. 2022. [Europe PMC](https://europepmc.org/articles/PMC8979617) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The survey ran from 21 September to 20 October 2020. The analysis concerned 689 trans and non-binary respondents with a primary care provider. The [JATS file](PMC8979617.xml) contains bibliographic identifiers and the two published tables. Article text and contact information were omitted. The shortened education labels, table audit, illustrations, software project, derived statistics and reports are adaptations for this example. The project contains aggregate data. Its seven reviewed entries illustrate the reporting workflow.

![Counts and intervals from the published table, with the sample proportion and survey-weighted estimate shown separately.](../../figures/evidence.png)

## Reading the community summary

The overall care-avoidance estimate has its own question. Eligibility and the distinction between the simple count and the weighted estimate accompany the result. The optional response section leaves the decision to comment with the reader. The education comparison is in the research record. Version 1.3.0 exports both documents from the revised example. The original numerical calculations are retained from version 1.2.1.

## From the article to the data file

1. In **Literature**, search Europe PMC for `TITLE_ABS:"transgender" AND TITLE_ABS:"Canada" AND TITLE_ABS:"avoidance of primary healthcare"`. Query `10.1016/j.pmedr.2022.101789` across both indexes to confirm the citation. Select the matching record in **Evidence review**. Load its available full text or choose **Attach JATS XML** and use the file in this folder.
2. Compare [the exported physical cells](source-cells.csv) with Table 1. A data row number begins after the two header rows. Within **Check totals**, choose columns 2, 4 and 6 in Table 1, Grid 1. These are counts for all respondents, those who avoided primary care and those who did not.
3. Of the 41 data rows, 32 have comparable triplets. In rows 12 and 13, the printed totals are 50 and 73. The respective parts sum to 41 and 82. Neither row contributes to the calculations. Nine rows lack a full triplet.
4. Rows 44 and 45 identify 504 respondents who did not report avoidance and 185 who did. The published **25.7%** (95% CI 22.3–29.2%) uses survey weights. The [sample estimate](combined.csv) is **26.85%** (Wilson 95% interval 23.68–30.28%). The individual weights are unavailable from this table.
5. Rows 21–23 supply the [three education groups](groups.csv). Their counts reconcile independently to 689 respondents and 185 events. Columns 4 and 2 give events and total. The percentages alongside these columns describe the composition of each column.

## Six questions for the methods toolkit

| Analysis | Interpretation of the unweighted counts |
|---|---|
| [Independent group proportions](omnibus.csv) | Observed avoidance was 22.50%, 35.80% and 24.02%. Pearson χ²(2) = 9.709, *p* = 0.00779. Cramér’s V = 0.119. |
| [Ordered trend](trend.csv) | Scores 1, 2 and 3 encode educational levels. The estimated change per step was −2.64 percentage points (95% CI −7.28 to 2.00). The highest observed proportion occurred in the middle group. |
| [Slope and relative indices of inequality](equity_index.csv) | The fitted endpoint difference was −11.07 percentage points (95% CI −24.09 to 1.94), with a ratio of 0.661 (0.405–1.079). Both endpoints involve extrapolation. |
| [Proportion equivalence](agreement_limits.csv) | Comparing the first and final education groups gave −1.52 percentage points (90% CI −9.10 to 7.57). The interval crossed both limits of an illustrative ±5-point margin. |
| [Two-group effects](binary.csv) | Self-rated mental health rows 42 and 41 give 144/433 and 41/256. The unweighted prevalence ratio for fair or poor versus good to excellent mental health was 2.0765. |
| [Fisher exact test](fisher.csv) | Using the same two groups, the conditional odds ratio was 2.6094. The study’s published regression analyses use survey weights. |

The two stratifications describe the same people. Combining their denominators would count each respondent twice. These secondary analyses describe the surveyed sample. They do not establish causal effects.

## Replication

The [analysis inputs and outputs](analysis.json), [manifest](manifest.json), [cell-level comparisons](numeric-check.csv) and [verification summary](verified.json) accompany the project. From the source distribution, run `python -B tests/verify_canada.py` using the documented environment. The verifier checks cell positions, counts and text, solves the rank model independently, compares intervals and statistical tests, and confirms that the project, CSV and Word results agree.

