# Optional synthetic walkthrough

Every row and passage here was constructed for software checks. There are no participant records, identity labels, publications or empirical findings. Nothing loads automatically. Start a separate project and keep its findings out of research reports.

## 1. Trace two denominators

Open **Data analysis → Choose file** and select `synthetic-paired.csv`. Each of 144 synthetic rows represents one paired record. The score ranges from 0 to 10 and refers to progress toward a participant-defined wellbeing goal, with higher scores indicating more progress. `Flexible` denotes flexible appointment hours and `Weekday` weekday-only hours. Access means obtaining a requested appointment by week eight. Service context and route are separate fields.

1. Choose **Paired change**. Set **Outcome** to `wellbeing_week8` and **Baseline measure** to `wellbeing_initial`.
2. Set **First grouping field** to `context`, **Intersect with** to `route` and **Subtract reference** to `Weekday`. Keep minimum cell size 5. Select **Run analysis**, then **Pin summary** before changing the analysis.
3. Choose **Event proportion**. Set **Outcome** to `access_outcome` and **Event value** to `Yes`. Keep the same groups and reference. Run again.

| Context | Route | Paired n | Mean change [95% CI] | Access |
|---|---|---:|---:|---:|
| Flexible | On site | 30 | 0.733 [0.244, 1.223] | 20/36 (55.56%) |
| Flexible | Online | 30 | 1.733 [1.244, 2.223] | 24/36 (66.67%) |
| Weekday | On site | 30 | −1.267 [−1.756, −0.777] | 14/36 (38.89%) |
| Weekday | Online | 30 | −0.267 [−0.756, 0.223] | 16/36 (44.44%) |

Each stratum has six blank follow-up scores and complete access responses. Subtracting Weekday gives a change contrast of 2.000 points for each route. The corresponding access differences are 0.1667 on site and 0.2222 online. With **All rows** selected, the first analysis yields 120 complete pairs and a mean change of 0.2333. The second yields 74 events in 144 rows.

## 2. Check the pooling model

Open **Meta-analysis** and load `synthetic-effects.csv`. The six independent synthetic units represent eight-week mean changes on the same scale. They are separate from the paired dataset. Assign `study`, `estimate`, `se` and `cohort` to **Study label**, **Estimate**, **Standard error** and **Cohort check**. Select **Additive effect**, enter “Wellbeing change at eight weeks”, confirm comparability and select **Pool studies**.

- **Random effects · PM + modified KH** gives 0.500 [−0.0602, 1.0602], Q = 15.8333, I² = 68.42% and τ² = 0.195. Leave-one-out means range from 0.360 to 0.660.
- **Common effect · inverse variance** gives 0.500 [0.2600, 0.7400]. All input standard errors equal 0.30. The mean stays fixed while the interval changes.

## 3. Link a theme to a finding

In **Qualitative lab → Excerpts**, choose **CSV or TSV file**. Select `synthetic-excerpts.csv`, confirm authorization for these four purpose-written practice passages and choose **Add to project**. The passages are freely available for this exercise. Bulk import defaults to internal use.

In **Codebook**, create the code “Timing” in the theme “Access” and define it as an appointment timing or scheduling issue. In **Coding desk**, use the following deliberate assignments to check the calculation. For coder A select Timing for A and B. For coder B select it for A alone. For each reviewer confirm all four passages, explicitly confirming empty selections for the rest.

**Agreement** shows one shared positive, one A-only and two shared negatives, giving 75% observed agreement and κ = 0.500. **Joint display** counts two passages under Either and one under Both. Link “Access” to the saved finding, choose **Complementarity** and reflect on how time and privacy might be measured separately. The passages and the numeric rows have no individual links.

## Independent check

Run `python examples/verify.py` from the application folder if Python 3.10 or later is available. The standard-library script regenerates the expected input rows in memory, compares all three CSVs and checks the arithmetic without importing application code. For equal standard errors the random-effects variance is the positive part of the sample variance of the six estimates minus 0.09. The paired intervals use 29 degrees of freedom and the random-effects interval uses five. To reconstruct missing files, add `--make-missing`. Existing files are preserved.

