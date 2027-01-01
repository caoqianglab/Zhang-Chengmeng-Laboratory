<a name="en"></a>

# Zhang Chengmeng’s Laboratory · 张橙萌的实验室

**A research workspace for transgender and gender-diverse health on Windows and Linux**　[简体中文 ↓](#zh-cn)

**[New in 1.9.0 · Methods toolkit](#methods-190)** · Explore **80 new calculators** in general statistics, epidemiology, meta-analysis and clinical research. [All 120 methods and examples](#catalogue-190) · [Offline handbook](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Handbook.zip)

**[Survey pilot](#pilot-186)** · Pretest a Word or Excel questionnaire with 200 fictional profiles and 17 sampling methods. Inspect skip patterns and compare [six independent runs](#pilot-checks-186).

| System | English edition | Simplified Chinese edition |
| --- | --- | --- |
| Windows · Intel or AMD 64-bit | [**English**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Windows-x64.zip) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Windows-x64.zip.sha256) | [**简体中文**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Windows-x64-zh-CN.zip) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Windows-x64-zh-CN.zip.sha256) |
| Linux · Intel or AMD 64-bit | [**English**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-x86_64.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-x86_64.tar.gz.sha256) | [**简体中文**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-x86_64-zh-CN.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-x86_64-zh-CN.tar.gz.sha256) |
| Linux · ARM 64-bit | [**English**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-aarch64.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-aarch64.tar.gz.sha256) | [**简体中文**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-aarch64-zh-CN.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-aarch64-zh-CN.tar.gz.sha256) |

[Start on Linux](#start-on-linux) · [Worked study](validation/canada/README.md) · [Methods](docs/Methods.md) · [Source and verification](#verification-and-source) · [All downloads](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.9.0)

![Participatory research workflow from joint study planning through evidence review, analysis and the return of findings to communities.](figures/workflow.png)

Who had an opportunity to receive care? Who wanted it? Who answered the question? Each choice of denominator changes what a study can say about access. The distinction becomes particularly important when respondents may describe themselves in several ways, when survey tables combine counts with weighted estimates, or when a service was received without having been requested.

Zhang Chengmeng’s Laboratory brings these decisions into the same research record as the estimates they produce. A team can agree on a question with community partners, retrieve the published evidence, check the cells underlying an estimate, examine alternative interpretations and prepare separate reports for researchers and community readers. The statistical and qualitative workspaces run locally. **No account, model subscription or Python installation is required to use either portable edition.**

<a name="methods-190"></a>

## From an analysis question to a reproducible estimate

Suppose a clinic follows 25 people who requested a referral. All 25 complete it within 30 days. The observed proportion of incomplete referrals is zero. How precisely does a sample of this size establish the underlying proportion?

The **Methods toolkit** lets a research team hold the outcome, observation window and denominator fixed while changing a statistical assumption. Version 1.9.0 adds **80 calculators** and extends the settings for **18 existing calculators**. Across these 98 tools, **175 controls** let researchers choose methods, specify assumptions and examine how those choices affect an estimate.

[![A synthetic example with zero events in 25 observations. Two-sided 95% upper limits are 13.32% for Wilson, 13.72% for Clopper–Pearson and 16.58% for continuity-corrected Wilson.](figures/methods-toolkit.png)](docs/methods/statistics.md#stat_binomial)

### Reproduce the interval comparison

1. **Define the event.** Open **Methods toolkit → Single proportion → Load example**. Read the first row, `0,25`, as zero incomplete referrals among 25 people with known outcomes. The other rows represent separate samples.
2. **Set the interval.** Leave the confidence level at `0.95`, choose **Wilson score**, calculate and select **Keep for comparison**. The two-sided 95% interval runs from 0% to 13.32%.
3. **Change one setting.** Recalculate with **Clopper–Pearson**, then with **Continuity-corrected Wilson**. The upper limits are 13.72% and 16.58%. The same observed zero is compatible with appreciable uncertainty. Specify the primary interval in the study plan.
4. **Keep a record.** Download the full table as **CSV**. **Export settings** saves a separate JSON file with the method, selected options, column order and a fingerprint of the inputs and settings. Keep the input data separately. The comparison is cleared when you leave the calculator.

<a name="catalogue-190"></a>

### Find a method by research task

The catalogue contains **26 basic, 50 intermediate and 44 advanced calculators**. Select **New in 1.9** to see the 80 additions, or search across all 120. Expand a field below and select any calculator to see its input order, assumptions and worked result.

<details>
<summary><strong>General statistics</strong> · 20 new</summary>

| Research task | Calculators and worked examples |
|---|---|
| Distributions and reference values | [Distribution summary](docs/methods/statistics.md#stat_summary) · [Single proportion](docs/methods/statistics.md#stat_binomial) · [One-sample t test](docs/methods/statistics.md#stat_one_t) · [Normality assessment](docs/methods/statistics.md#stat_normal) · [Quantile interval](docs/methods/statistics.md#stat_quantile) |
| Associations and measurement | [Correlation and concordance](docs/methods/statistics.md#stat_corr) · [Partial correlation](docs/methods/statistics.md#stat_partial) · [Deming measurement regression](docs/methods/statistics.md#stat_deming) |
| Independent groups | [One-way ANOVA](docs/methods/statistics.md#stat_anova) · [Equality of variances](docs/methods/statistics.md#stat_variance) · [Pairwise mean comparisons](docs/methods/statistics.md#stat_posthoc) · [Kruskal–Wallis test](docs/methods/statistics.md#stat_kw) |
| Paired and repeated observations | [Wilcoxon signed ranks](docs/methods/statistics.md#stat_signed) · [Friedman repeated ranks](docs/methods/statistics.md#stat_friedman) · [Cochran Q for paired proportions](docs/methods/statistics.md#stat_cochran) · [Repeated-measures ANOVA](docs/methods/statistics.md#stat_repeated) |
| Categorical data | [Contingency table residuals](docs/methods/statistics.md#stat_contingency) · [Goodness of fit](docs/methods/statistics.md#stat_gof) |
| Structure of a scale | [Principal component analysis](docs/methods/statistics.md#stat_pca) · [Factorability diagnostics](docs/methods/statistics.md#stat_kmo) |

</details>

<details>
<summary><strong>Epidemiology</strong> · 20 new</summary>

| Research task | Calculators and worked examples |
|---|---|
| Incidence and standardisation | [Person-time incidence](docs/methods/epidemiology.md#epi_rate) · [Exact incidence rate ratio](docs/methods/epidemiology.md#epi_irr) · [Age-standardized incidence](docs/methods/epidemiology.md#epi_dsr) · [Indirect standardization](docs/methods/epidemiology.md#epi_smr) · [Stratified incidence ratio](docs/methods/epidemiology.md#epi_mh_rate) |
| Attribution and interaction | [Population attributable fraction](docs/methods/epidemiology.md#epi_paf) · [Potential impact fraction](docs/methods/epidemiology.md#epi_pif) · [Joint exposure interaction](docs/methods/epidemiology.md#epi_interaction) |
| Bias and sensitivity | [E-value sensitivity](docs/methods/epidemiology.md#epi_evalue) · [Binary confounder correction](docs/methods/epidemiology.md#epi_confounder) · [Outcome misclassification](docs/methods/epidemiology.md#epi_misclass) · [Case–control selection bias](docs/methods/epidemiology.md#epi_selection) |
| Survey sampling | [Stratified survey prevalence](docs/methods/epidemiology.md#epi_strata) · [Replicate-weight analysis](docs/methods/epidemiology.md#epi_brr) · [Two-margin raking](docs/methods/epidemiology.md#epi_rake) |
| Weighting and balance | [Propensity score weighting](docs/methods/epidemiology.md#epi_ipw) · [Covariate balance](docs/methods/epidemiology.md#epi_balance) |
| Inequality and population size | [Health concentration index](docs/methods/epidemiology.md#epi_concentration) · [Theil inequality decomposition](docs/methods/epidemiology.md#epi_theil) · [Two-source population size](docs/methods/epidemiology.md#epi_capture) |

</details>

<details>
<summary><strong>Meta-analysis</strong> · 20 new</summary>

| Research task | Calculators and worked examples |
|---|---|
| Prepare study estimates | [Ratio interval to log SE](docs/methods/synthesis.md#meta_ratio_se) · [Combine study arms](docs/methods/synthesis.md#meta_combine_arms) · [Recover change-score SD](docs/methods/synthesis.md#meta_change_sd) |
| Continuous outcomes | [Hedges’ g](docs/methods/synthesis.md#meta_hedges) · [Ratio of means](docs/methods/synthesis.md#meta_rom) |
| Binary outcomes and correlations | [Peto odds ratio](docs/methods/synthesis.md#meta_peto) · [Mantel–Haenszel risk ratio](docs/methods/synthesis.md#meta_mh_rr) · [Prevalence synthesis](docs/methods/synthesis.md#meta_prevalence) · [Correlation synthesis](docs/methods/synthesis.md#meta_fisher_z) |
| Accumulation and heterogeneity | [Cumulative synthesis](docs/methods/synthesis.md#meta_cumulative) · [Subgroup heterogeneity](docs/methods/synthesis.md#meta_subgroups) · [Q-profile interval for τ²](docs/methods/synthesis.md#meta_q_profile) · [Heterogeneity estimator sensitivity](docs/methods/synthesis.md#meta_tau_sensitivity) |
| Small-study effects | [Egger regression test](docs/methods/synthesis.md#meta_egger) · [Begg–Mazumdar rank test](docs/methods/synthesis.md#meta_begg) · [PET and PEESE extrapolation](docs/methods/synthesis.md#meta_pet_peese) |
| Synthesis across study designs | [Combine independent p-values](docs/methods/synthesis.md#meta_combine_p) · [Anchored indirect comparison](docs/methods/synthesis.md#meta_bucher) · [Correlated effects within studies](docs/methods/synthesis.md#meta_correlated) · [Bayesian synthesis with known τ](docs/methods/synthesis.md#meta_bayes) |

</details>

<details>
<summary><strong>Clinical studies</strong> · 20 new</summary>

| Research task | Calculators and worked examples |
|---|---|
| Survival and follow-up | [Kaplan–Meier survival](docs/methods/clinical.md#clin_km) · [Reverse Kaplan–Meier follow-up](docs/methods/clinical.md#clin_followup) · [Log-rank test](docs/methods/clinical.md#clin_logrank) · [Restricted mean survival](docs/methods/clinical.md#clin_rmst) · [Competing risks](docs/methods/clinical.md#clin_competing) · [Cox proportional hazards](docs/methods/clinical.md#clin_cox) |
| Diagnostic accuracy | [Diagnostic accuracy](docs/methods/clinical.md#clin_accuracy) · [Predictive values across settings](docs/methods/clinical.md#clin_transport) · [Diagnostic study size](docs/methods/clinical.md#clin_diag_size) · [Paired ROC comparison](docs/methods/clinical.md#clin_delong) |
| Prediction and calibration | [Logistic recalibration](docs/methods/clinical.md#clin_calibration) · [Calibration by risk band](docs/methods/clinical.md#clin_reliability) · [Probability scoring](docs/methods/clinical.md#clin_scores) · [Precision–recall analysis](docs/methods/clinical.md#clin_pr) |
| Decision thresholds | [Decision curve analysis](docs/methods/clinical.md#clin_netbenefit) |
| Trial design and inference | [Survival trial event target](docs/methods/clinical.md#clin_schoenfeld) · [Binary superiority trial size](docs/methods/clinical.md#clin_binary_size) · [Noninferiority by risk difference](docs/methods/clinical.md#clin_noninferiority) |
| Robustness of conclusions | [Missing outcome tipping point](docs/methods/clinical.md#clin_tipping) · [Fragility index](docs/methods/clinical.md#clin_fragility) |

</details>

<details>
<summary><strong>Study design, measurement, equity and inference</strong> · 40 existing</summary>

| Research task | Calculators and worked examples |
|---|---|
| Study planning and privacy | [Power & sample size](docs/methods/design.md#power) · [Survey precision](docs/methods/design.md#precision) · [Intersectional privacy](docs/methods/design.md#intersection) |
| Measurement and agreement | [Scale reliability](docs/methods/design.md#scale) · [Interrater reliability · ICC](docs/methods/design.md#reliability_icc) · [Bland–Altman agreement](docs/methods/design.md#agreement) · [Ordinal agreement](docs/methods/design.md#ordinal) · [Multiple coders](docs/methods/design.md#multi_rater) |
| Service access and recorded counts | [Service preference & receipt](docs/methods/design.md#care) · [Service pathway](docs/methods/design.md#cascade) · [Reported denominator check](docs/methods/design.md#rounding) |
| Missing outcomes and nonresponse | [Missing outcome bounds](docs/methods/design.md#missing) · [Nonresponse sensitivity](docs/methods/design.md#selection) · [Multiple imputation pooling](docs/methods/design.md#rubin) |
| Survey design and population composition | [Survey weights](docs/methods/design.md#weights) · [Clustered survey proportion](docs/methods/design.md#clustered) · [Direct standardization](docs/methods/design.md#standardize) · [Composition of a gap](docs/methods/design.md#composition_gap) |
| Policy and inequality | [Policy comparison](docs/methods/design.md#policy) · [Ordered trend test](docs/methods/design.md#trend) · [Slope & relative inequality](docs/methods/design.md#equity_index) |
| Comparisons of proportions | [Two-group effects](docs/methods/design.md#binary) · [Fisher exact test](docs/methods/design.md#fisher) · [Independent group proportions](docs/methods/design.md#omnibus) · [Stratified odds ratio](docs/methods/design.md#mh) · [Paired prevalence change](docs/methods/design.md#paired_rates) · [Paired binary change](docs/methods/design.md#mcnemar) |
| Means, ranks and multiple testing | [Welch mean difference](docs/methods/design.md#welch) · [Rank sum comparison](docs/methods/design.md#rank_sum) · [Multiplicity control](docs/methods/design.md#adjust) |
| Equivalence | [Equivalence testing](docs/methods/design.md#equivalence) · [Paired equivalence](docs/methods/design.md#paired_tost) · [Proportion equivalence](docs/methods/design.md#agreement_limits) |
| Regression and discrimination | [Logistic regression](docs/methods/design.md#logistic) · [Modified Poisson](docs/methods/design.md#modified_poisson) · [ROC discrimination · AUC](docs/methods/design.md#auc) |
| Evidence review and synthesis | [Screening agreement](docs/methods/design.md#screening) · [Search overlap](docs/methods/design.md#overlap) · [Random-effects meta-regression](docs/methods/design.md#meta_regression) · [Prediction intervals for ratios](docs/methods/design.md#prediction_interval) |

</details>

**Six workspace links** open related tasks directly from the toolkit. **Protocol history** and **Inclusive instruments** support study planning. **Response audit** and **Regression & contrasts** connect survey definitions to estimates. **Evidence synthesis** and **Coding agreement** support quantitative and qualitative review. These links are counted separately from the 120 calculators.

**Use your own data.** Select **Clear inputs** after working with an example. In the 113 calculators that accept tables, choose **Edit cells**, paste rows or load a UTF-8 CSV or TSV file. If the event count is in column 3 and the eligible total in column 1, enter `3,1` to use those columns in that order. The selection retains every observation.

[Browse all 120 worked examples](docs/methods/README.md) · [Input and export guide](docs/Methods.md) · [Download the bilingual handbook](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Handbook.zip)

Extract both HTML files into the same folder. Open **Handbook-en.html** to search offline by research task, input or method. Switching languages keeps the selected example in view.

[Epidemiology and equity](docs/Toolkit-epidemiology.md) · [Evidence synthesis](docs/Toolkit-meta.md)

<a name="pilot-186"></a>

## Survey pilot · From a questionnaire to a checked response

A person may have a partner and still prefer to attend an appointment alone. A questionnaire that treats one answer as evidence for the other can send a respondent past a relevant question. The [survey pilot](docs/Survey-pilot.md) lets a research team trace that decision from the profile to the completed form.

[![Survey pilot in four steps. Read the profile, set up the model and questionnaire, check which follow-ups apply and compare independent runs.](figures/survey-pilot.png)](docs/Survey-pilot.md)

1. **Read the profile.** In **Profiles**, select a name to read **Routines and decisions**. Each of the [200 bilingual profiles](docs/Pilot-profiles.md#reading-a-profile) now describes everyday choices alongside family acceptance, financial independence, education and relationships. The same circumstances accompany each block and retry. Each new run starts without answers from earlier runs.
2. **Choose how to run the pretest.** Import a blank Word or Excel form in **Questionnaire**. Choose **Connect API key**. With DeepSeek selected, **Pretest → Preflight** offers **Lower variation · temperature 0.35** by default and **Provider default** as an alternative. Review the destination, prompt and estimated calls before selecting **Run pretest**.
3. **Trace a blank response.** A follow-up can become eligible when two answers arrive together or when a corrected answer opens a new branch. The workbench can ask once about an unexplained blank. It respects explicit refusals and preserves a repeated blank. In **Results**, **Responses before targeted review** shows the original answer, the reason for the check and the final response.
4. **Compare independent runs.** In **Results**, review the scale diagnostics and select **Download ZIP**. Each archive contains labelled synthetic forms in the original file format. In **Compare runs**, load `SYNTHETIC-summary.json` from two to five exports with the same questionnaire, profiles, model and settings. Compare each setting separately. [See the six-run test](#pilot-checks-186).

## Start with a study

1. Extract the entire folder. On Windows, open **Zhang Chengmeng's Laboratory.exe** or **张橙萌的实验室.exe**. Keep the Chinese launcher and its `zh-CN.txt` file together. On Linux, [start **ZCL**](#start-on-linux). The application opens a local workspace in the default browser. The accompanying **Guide.html** is an illustrated guide for offline reading. Both editions share a project format and a calculation engine. Changing editions preserves researchers’ own text, imported records and numerical results.
2. Choose **New study** to begin with an empty project. To explore a completed analysis, choose **Open** and select [Canada-public.prism](validation/canada/Canada-public.prism) in the `validation/canada` folder. It contains published aggregate counts and seven linked findings.
3. Select **Save project** before refreshing or closing the tab. Save a new `.prism` file after each substantive revision. Passphrase protection is selected by default. Keep the passphrase and the original statistical inputs separately.
4. Reopen a saved file with **Open**. When the session is complete, select **Local session** and stop the service. Each browser tab has its own working copy.

## Start on Linux

Run `uname -m` to identify your architecture. Download the matching archive and its SHA-256 file from the same cell above. For the [Simplified Chinese edition](tools/locale/README.zh-CN.md), append `-zh-CN` to the folder name in the first line. Open a terminal in your download directory and run

```sh
folder="ZCL-1.9.0-Linux-$(uname -m)"
sha256sum -c "$folder.tar.gz.sha256" &&
  tar -xzf "$folder.tar.gz" &&
  cd "$folder" &&
  ./ZCL
```

The application runs as a regular user on a glibc desktop with a current browser. Both architectures were tested on Ubuntu 22.04 and 24.04. For manual launch, run `./ZCL --no-browser` from the extracted folder and open the printed local address. To add an application menu entry, move the folder to its permanent location and run `./ZCL --install-desktop` there.

Save the project before stopping the local service. To continue across operating systems, transfer your saved `.prism` file and open it in the other edition. Keep the passphrase separately. [Linux guide](platforms/linux/README.md) · [Windows and Linux verification](validation/linux/README.md)

## Contact and barriers can coexist

**Paired reports** asks how many people experienced a barrier even when they had contact with a service. Enter counts, percentages at their printed precision or 80 matched Household Pulse Survey replicate summaries. When the source omits the overlap, the workspace displays every compatible range and whether the available information settles the order of two groups. Sampling intervals are kept separate. [Worked example, inputs and equations](docs/Paired-reports.md)

**When the survey offers separate response options**, choose **Unmet and received are separate options** in Paired reports. A single published row can then answer two questions. What proportion of all item responses describe unmet demand? Among those reporting demand, what proportion have yet to receive the service? With two services the order can change. The workbench tests whether that change survives rounding and whether the source of the reported total matters. [How to read the two denominators](docs/Demand.md)

Two additional checks address the information a table leaves out. If the questions have different valid respondents, a verified lower limit on the weight retained in the paired sample can bound the corresponding percentages. For two disjoint groups, the workbench compares the information in one additional joint percentage from either group. With rounded percentages, the comparison accounts for every reply at the same precision. It displays the largest possible remaining width under each choice. This helps a team decide whether a further request is worthwhile while respecting the data holder’s disclosure rules.

## A worked analysis of primary care avoidance

In a Canadian survey of 689 trans and non-binary respondents with a primary care provider, **185 respondents reported avoiding primary care**. The article reports a weighted estimate of **25.7%**. Dividing the published counts gives **26.85%**. The paper’s table footnote explains why the figures differ. Its counts describe respondents, while its percentages apply weights to reflect the earlier survey. [Tami et al., *Preventive Medicine Reports*, 2022](https://doi.org/10.1016/j.pmedr.2022.101789).

[![Trans PULSE Canada. Table checks, published and crude estimates and three education groups with Wilson confidence intervals.](figures/evidence.png)](validation/canada/README.md)

The analysis below uses the unweighted counts. It illustrates why a team should examine the observed proportions before interpreting a fitted gradient.

| Education as grouped for this analysis | Avoided care / total | Sample proportion | Wilson 95% interval |
|---|---:|---:|---:|
| High school or less | 18 / 80 | 22.50% | 14.73–32.79% |
| Some postsecondary education | 63 / 176 | 35.80% | 29.09–43.11% |
| Postsecondary degree | 104 / 433 | 24.02% | 20.23–28.26% |

A comparison across all three groups detected variation in avoidance (Pearson χ² = 9.709, 2 df, *p* = 0.00779). A test of equally spaced ordered scores gave *z* = −1.087 and *p* = 0.277. **The middle group had the highest observed proportion.** A single linear trend would obscure this feature of the sample. These are secondary comparisons of the published counts. The source paper reports its own survey-weighted analyses.

### Reproduce the result

1. In **Evidence review**, select the included article and expand **Check totals**. Choose Table 1, Grid 1, then C2 for the total and C4 and C6 for its two parts. Check that the groups are disjoint and exhaustive, confirm the choice and select **Compare counts**. Among 41 data rows, 30 reconciled, two differed and nine lacked a complete set of counts. The example preserves the source values and excludes both discordant rows from the calculations.
2. In **Data analysis**, open [groups.csv](validation/canada/groups.csv) and choose **Grouped event counts**. Select `Avoided` as the numerator, `Total` as the denominator and `Group` as the label. Select **Run analysis**. Leave the group label empty and rerun to recover 185/689.
3. Open **Methods toolkit**. Run **Independent group proportions**, **Ordered trend test** and **Slope & relative inequality** separately using the three lines below. The input order represents educational attainment. Each row gives an event count followed by the total.
   
   ```text
   18,80
   63,176
   104,433
   ```

4. Choose **Add finding**. In **Findings**, add the context, link the publication and review the interpretation. Preserve the observation field to retain the editable result table. In **Reports & audit**, compare the research record with the community summary.

[Study and source tables](validation/canada/README.md) · [Research record in Word](validation/canada/Canada-analysis.docx) · [Community summary in Word](validation/canada/Canada-community.docx) · [Independent numerical checks](validation/canada/numeric-check.csv)

## Research decisions the workspace preserves

### Who enters the denominator

**Response audit** retains multiple self-descriptions and distinguishes an unanswered item, a declined response and a question that was never asked. Repeated selections within a row count once. Analysts can examine how a change of denominator affects a proportion while retaining the labels supplied by respondents. [Response audit guide](docs/Response-audit.md)

For service research, **Service preference & receipt** distinguishes wanting care from obtaining it. In the [Norwegian TransNor survey](validation/norway/README.md), 161 respondents reported wanting counselling without receiving it. They accounted for **28.40% of 567 item respondents** and **36.43% of the 442 who wanted counselling**. The same count supports two different statements about access. [Denominator methods](docs/Denominators.md)

### Which evidence supports an estimate

**Research guide** connects eight areas of inquiry to editable searches and methods. **Literature** searches Europe PMC and Crossref and accepts local bibliographies. **Evidence review** records eligibility separately from appraisal. A researcher can locate a passage, inspect an available full text, export a structured JATS table and compare its row totals before selecting cells for analysis. A revision to the underlying evidence reopens review of dependent findings. [Search and extraction](docs/Evidence.md) · [Research guide](docs/Research-guide.md)

### Where accounts and estimates agree or diverge

In **Study design**, partners can document priorities, decision rights and plans for returning the findings. **Protocol** retains versions and reasons for amendments. In **Qualitative lab**, two reviewers can code authorized passages independently, compare their assignments and connect themes to quantitative results. A joint display keeps disagreement visible alongside the estimate it qualifies. Permission to quote is recorded separately. [Community and qualitative methods](docs/Community.md)

### What each audience receives

**Findings** separates the observation, sources and interpretation. In **Reports & audit**, each community statement carries its question, population, calculation, plain-language interpretation and a private way to request a correction. Incomplete entries stay out of the community report. An optional response section can be returned on paper or in a conversation. The workspace sends nothing automatically. Check combinations of figures for possible disclosure before sharing.

## Analytical methods

The catalog contains **120 calculators** and six links to dedicated workspaces. The guides specify input order, assumptions and worked examples. Select **Load CSV or TSV** for a table, choosing **Skip the first line as a header** when appropriate. The [synthetic exercises](examples/README.md) cover paired measures, service access, meta-analysis and coding.

| Research task | Methods and documentation |
|---|---|
| Estimate differences in access | [Missing-outcome bounds, service pathways, decomposition, stratified comparisons and exact tests](docs/Advanced-access.md) |
| Examine participation and survey design | [Cluster-adjusted proportions, paired outcomes, ordered trends, inequality indices and equivalence](docs/Survey-methods.md) |
| Fit models and compare outcomes | [Continuous, paired and grouped outcomes](docs/Quantitative.md) · [Binary regression, effect sizes and rank comparisons](docs/Advanced-models.md) |
| Examine measurement and coding | [Ordinal and multiple-coder agreement](docs/Concordance.md) · [Intraclass correlation, paired equivalence and ROC analysis](docs/Research-methods.md) |
| Assess robustness | [Standardization, pooling multiply imputed estimates and paired binary change](docs/Composition.md) · [Study selection and search overlap](docs/Diagnostics.md) |
| Synthesize independent studies | [Meta-analysis and influence checks](docs/Quantitative.md) · [Random-effects meta-regression and prediction intervals](docs/Research-methods.md) |

## Optional model-assisted review

Open **Model assistant → Add API key**. Choose a provider and model, configure an approved custom endpoint, or use a supported local model server. Select **Apply connection**. Choose the evidence, inspect the destination and the exact message, and confirm permission before selecting **Run analysis**. A hosted request sends the selected content to that provider.

**Project memory** can hold agreed terminology, analytical choices and reporting preferences. Select each entry for the request that needs it. **Recent conversation** can supply up to five previous exchanges. Reopening a project restores saved entries with no memory selected. Memories derived from a response with supporting context require review after a source changes or a project is reopened. Keys, connection settings and temporary conversation history stay outside the project file. A response enters the findings notebook as a draft after an explicit action. [Connection and data handling guide](docs/Models-and-data.md)

<a name="pilot-checks-186"></a>

## Six runs of the same questionnaire · 1.8.6

In six runs with DeepSeek Flash, 200 fictional profiles answered the same 120-item questionnaire concurrently. Three runs used the provider default and three requested a temperature of 0.35. The settings alternated across runs. **Same-profile agreement was 55.14% at the provider default and 78.76% at 0.35.**

[![Six synthetic runs. Same-profile agreement exceeded agreement between different profiles by 5.86 and 14.54 percentage points respectively. Of 42,000 conditional items, 18,922 were answered and 23,078 were skipped as required.](figures/pilot-agreement.png)](validation/survey-pilot/README.md)

Different profiles also chose the same answer more often at 0.35. To distinguish that tendency from consistency within a profile, **Compare runs** compares the same and different profiles on items they answered in both runs. The gap widened from **5.86 to 14.54 percentage points**.

Nine forms needed another pass. All 1,200 forms passed the final routing and choice-count checks. These checks concern simulated responses. Community review and participant studies address how people interpret the questions and how well the instrument measures their experiences. [Methods and counts](validation/survey-pilot/README.md) · [Pairwise results (CSV)](validation/survey-pilot/agreement-1.8.6.csv)

## Verification and source

The 1.9.0 source passes **520 Python tests**. [Release checks](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/actions/runs/53181744303) cover Windows x64 and both Linux architectures. Survey tests exercise all 17 sampling methods, agreement diagnostics, interrupted responses and two file formats. A 120-item test checks long-range routing, selective recovery and unanswered optional items. The [browser test](tests/pilot.cjs) runs both languages against a local model fixture at a concurrency setting of 200, with a simulated HTTP 503 and automatic recovery. Browser checks cover paired reports, project reopening, community outputs and changes to linked evidence. In the Canadian example, independent calculations check **304 table cells and 138 numerical values**. [Verification and replication instructions](validation/linux/README.md)

A [cross-platform test of version 1.6.1](validation/linux/README.md#what-travels-with-a-project) exercised two hosted models with synthetic study data in the Windows x64, Linux x86_64 and Linux aarch64 applications. All 24 requests met the expected checks for selected context, follow-up, clearing and reuse of an edited denominator.

The [Linux source archive](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Source.zip) includes the shared research engine and browser interface, the native launcher and the [build instructions](platforms/linux/README.md#from-a-source-checkout). For an isolated source installation with Python 3.11, run `sh platforms/linux/start-source.sh` in the extracted directory. The [Linux verification record](validation/linux/README.md) covers both architectures and project exchange with Windows.

To run from the [Windows source archive](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Source.zip), use Python 3.11 on Windows and open PowerShell in the extracted directory.

```powershell
python -m venv build/venv
& build/venv/Scripts/python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = Join-Path $pwd 'app'
& build/venv/Scripts/python.exe -B -m unittest discover -s tests -v
& build/venv/Scripts/python.exe -B tests/verify_canada.py
& build/venv/Scripts/python.exe -B app/main.py
```

The Windows source includes [the Windows build script](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/blob/main/build/release.ps1). The portable application, public examples and source archive are available from [Releases](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases). The example directories identify the publications, adaptations and licenses for the material they contain. [Third-party notices](docs/Third-party-notices.txt) · [Lucide license](docs/Lucide-LICENSE.txt)

### Language and typography

The package determines the startup language. To open the other interface during a session, append `zh/` or `en/` to the local address in a new tab and open the saved project there. When running from source, add `--zh` to the launch command for Simplified Chinese. Rebuild the translated interface with `python -B tools/locale/build.py` after updating the language catalogs.

The Chinese interface, offline guide and printable forms use FangSong. Systems without a local copy load [Zhuque Fangsong](https://github.com/TrionesType/zhuque/releases/tag/v0.212) from the package under the [SIL Open Font License](app/web/Zhuque-OFL.txt). For editable Word reports, install the supplied font from `fonts/` if the document editor has no FangSong family. The English edition retains its original typography.

## License and citation

Zhang Chengmeng’s Laboratory is distributed under the [MIT License](LICENSE). Commercial use, modification and redistribution are permitted. Copies or substantial portions of the software must retain the copyright and permission notices. The [third-party components](docs/Third-party-notices.txt), [Lucide icons](docs/Lucide-LICENSE.txt) and [published study materials](validation/README.md) retain their respective licenses.

If you use Zhang Chengmeng’s Laboratory in research, we welcome a citation to the version you used. Citation is voluntary. [Citation metadata](CITATION.cff) is available for reference managers.

> caoqianglab. (2027). *Zhang Chengmeng’s Laboratory* (Version 1.9.0) [Computer software]. GitHub. https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.9.0

---

<a name="zh-cn"></a>

# 张橙萌的实验室 · Zhang Chengmeng’s Laboratory

**面向跨性别与多元性别健康研究的工作台，支持 Windows 和 Linux**　[English ↑](#en)

**[1.9.0 版新功能 · 方法工具箱](#methods-190-zh)** · **新增 80 个计算工具**，覆盖基础与多元统计、流行病学、Meta 分析和临床研究。[全部 120 项方法与算例](#catalogue-190-zh) · [离线手册](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Handbook.zip)

**[问卷预试](#pilot-186-zh)** · 导入 Word 或 Excel 问卷，从 200 位虚构角色中按 17 种方式抽样，核对跳题路径，查看[六轮独立预试结果](#pilot-checks-186-zh)。

| 操作系统 | 英文版 | 简体中文版 |
| --- | --- | --- |
| Windows · Intel 或 AMD 64 位 | [**英文版**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Windows-x64.zip) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Windows-x64.zip.sha256) | [**简体中文版**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Windows-x64-zh-CN.zip) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Windows-x64-zh-CN.zip.sha256) |
| Linux · Intel 或 AMD 64 位 | [**英文版**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-x86_64.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-x86_64.tar.gz.sha256) | [**简体中文版**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-x86_64-zh-CN.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-x86_64-zh-CN.tar.gz.sha256) |
| Linux · ARM 64 位 | [**英文版**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-aarch64.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-aarch64.tar.gz.sha256) | [**简体中文版**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-aarch64-zh-CN.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Linux-aarch64-zh-CN.tar.gz.sha256) |

[在 Linux 上启动](#在-linux-上启动) · [分析实例](validation/canada/README.md) · [分析方法](docs/Methods.md) · [验证与源代码](#验证与源代码) · [全部下载](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.9.0)

![参与式研究流程。从与社群伙伴共同规划研究，到评阅证据、分析数据，再到向社群反馈研究结果。](figures/workflow-zh-CN.png)

谁有机会获得医疗服务？谁希望获得这些服务？又有谁回答了问卷中的这道题？分母选得不同，研究能说明的医疗服务可及性问题也随之改变。当受访者可以从多个角度描述自己的身份、调查表同时列出实际人数与加权估计值，或有人虽未提出需求却已获得服务时，区分这些人群尤其重要。

张橙萌的实验室将每一项分析决策与由此得出的估计值保存在同一份研究记录中。研究团队可以与社群伙伴共同确定研究问题，检索已发表的证据，逐格核对估计值所依据的原始表格，考察其他可能的解释，并分别为研究者和社群读者编写报告。统计分析和质性研究都在本机完成。**使用任一语言的便携版均无需注册账号、订阅模型或安装 Python。**

<a name="methods-190-zh"></a>

## 从研究问题到可复算的估计值

假设一家门诊随访了 25 位提出转诊需求的就诊者，所有人都在 30 天内完成了转诊。样本中未按期完成转诊的比例为零。根据这 25 人的随访结果，我们能把目标人群中未按期完成转诊的比例估计得多精确？

在**方法工具箱**中，研究者可以固定结局定义、观察时间和分母，单独考察统计假设对估计结果的影响。1.9.0 版**新增 80 个计算工具**，并为**原有的 18 个工具**扩展了分析选项。这 98 个工具共增加 **175 个可调参数**，可用于选择方法、设定假设和比较分析结果。

[![模拟算例中，25 人均未发生所定义的事件。双侧 95% 置信区间的上限分别为 Wilson 得分法 13.32%、Clopper–Pearson 精确法 13.72%、连续性校正 Wilson 法 16.58%。](figures/methods-toolkit-zh-CN.png)](docs/methods/statistics-zh.md#stat_binomial)

### 复现三种区间算法的比较

1. **明确事件。** 依次打开“方法工具箱 → 单组率与区间估计 → 载入示例”。第一行 `0,25` 表示 25 位已知随访结局的就诊者中，未按期完成转诊的人数为零。其余各行代表独立样本。
2. **设定区间。** 置信水平保留为 `0.95`，选择“Wilson 得分法”，计算后点击“保留作对照”。双侧 95% 置信区间为 0% 至 13.32%。
3. **每次调整一个参数。** 依次改选“精确法”（Clopper–Pearson）和“连续性校正 Wilson 法”并重新计算，上限分别为 13.72% 和 16.58%。样本中未观察到事件，目标人群的事件比例仍有相当大的不确定性。请在研究方案中预先确定主要分析采用的区间算法。
4. **保存分析记录。** 点击“CSV”下载完整结果表。“导出参数”会另存一份 JSON 文件，记录方法、所选参数、列序以及输入与参数的校验指纹。原始数据请另行保管。离开当前工具时，临时保留的对照结果会被清除。

<a name="catalogue-190-zh"></a>

### 按研究任务查找方法

工具箱包含**基础 26 项、中级 50 项、高级 44 项**。勾选“1.9 版新增”即可集中查看本次新增的 80 项，也可在全部 120 项中检索。展开下方任一领域，点击工具名称即可查阅输入顺序、方法假设和计算实例。

<details>
<summary><strong>基础与多元统计</strong> · 新增 20 项</summary>

| 研究任务 | 计算工具与算例 |
|---|---|
| 分布与参照值 | [分布与离散程度](docs/methods/statistics-zh.md#stat_summary) · [单组率与区间估计](docs/methods/statistics-zh.md#stat_binomial) · [单样本 t 检验](docs/methods/statistics-zh.md#stat_one_t) · [正态性检验](docs/methods/statistics-zh.md#stat_normal) · [分位数的次序统计量区间](docs/methods/statistics-zh.md#stat_quantile) |
| 关联与测量 | [相关性与秩相关](docs/methods/statistics-zh.md#stat_corr) · [偏相关分析](docs/methods/statistics-zh.md#stat_partial) · [Deming 测量误差回归](docs/methods/statistics-zh.md#stat_deming) |
| 独立组比较 | [单因素方差分析](docs/methods/statistics-zh.md#stat_anova) · [方差齐性检验](docs/methods/statistics-zh.md#stat_variance) · [多组均值的事后比较](docs/methods/statistics-zh.md#stat_posthoc) · [Kruskal–Wallis 多组秩检验](docs/methods/statistics-zh.md#stat_kw) |
| 配对与重复测量 | [Wilcoxon 配对符号秩检验](docs/methods/statistics-zh.md#stat_signed) · [Friedman 重复测量秩检验](docs/methods/statistics-zh.md#stat_friedman) · [Cochran Q 多组配对率检验](docs/methods/statistics-zh.md#stat_cochran) · [单因素重复测量方差分析](docs/methods/statistics-zh.md#stat_repeated) |
| 分类资料 | [列联表残差诊断](docs/methods/statistics-zh.md#stat_contingency) · [分类分布拟合优度](docs/methods/statistics-zh.md#stat_gof) |
| 量表结构 | [主成分分析](docs/methods/statistics-zh.md#stat_pca) · [因子分析适用性诊断](docs/methods/statistics-zh.md#stat_kmo) |

</details>

<details>
<summary><strong>流行病学</strong> · 新增 20 项</summary>

| 研究任务 | 计算工具与算例 |
|---|---|
| 发生率与标化 | [人时发生率](docs/methods/epidemiology-zh.md#epi_rate) · [发生率比精确推断](docs/methods/epidemiology-zh.md#epi_irr) · [年龄标化发生率](docs/methods/epidemiology-zh.md#epi_dsr) · [间接标化比](docs/methods/epidemiology-zh.md#epi_smr) · [分层发生率比](docs/methods/epidemiology-zh.md#epi_mh_rate) |
| 归因与交互作用 | [人群归因分值](docs/methods/epidemiology-zh.md#epi_paf) · [潜在影响分值](docs/methods/epidemiology-zh.md#epi_pif) · [联合暴露交互作用](docs/methods/epidemiology-zh.md#epi_interaction) |
| 偏倚与敏感性 | [E 值敏感性分析](docs/methods/epidemiology-zh.md#epi_evalue) · [二元混杂因素校正](docs/methods/epidemiology-zh.md#epi_confounder) · [结局错分校正](docs/methods/epidemiology-zh.md#epi_misclass) · [病例对照研究选择偏倚](docs/methods/epidemiology-zh.md#epi_selection) |
| 调查抽样与校准 | [分层调查现患率](docs/methods/epidemiology-zh.md#epi_strata) · [重复权重分析](docs/methods/epidemiology-zh.md#epi_brr) · [双边际迭代校准](docs/methods/epidemiology-zh.md#epi_rake) |
| 加权与平衡 | [倾向评分加权](docs/methods/epidemiology-zh.md#epi_ipw) · [协变量平衡诊断](docs/methods/epidemiology-zh.md#epi_balance) |
| 健康不平等与总体规模 | [健康集中指数](docs/methods/epidemiology-zh.md#epi_concentration) · [泰尔指数分解](docs/methods/epidemiology-zh.md#epi_theil) · [双来源总体规模估计](docs/methods/epidemiology-zh.md#epi_capture) |

</details>

<details>
<summary><strong>Meta 分析</strong> · 新增 20 项</summary>

| 研究任务 | 计算工具与算例 |
|---|---|
| 整理研究数据 | [从比值区间反推标准误](docs/methods/synthesis-zh.md#meta_ratio_se) · [合并同一研究的多个组](docs/methods/synthesis-zh.md#meta_combine_arms) · [重建变化值标准差](docs/methods/synthesis-zh.md#meta_change_sd) |
| 连续型结局 | [Hedges g 标准化均差](docs/methods/synthesis-zh.md#meta_hedges) · [均值比](docs/methods/synthesis-zh.md#meta_rom) |
| 二分类结局与相关性 | [Peto 法合并比值比](docs/methods/synthesis-zh.md#meta_peto) · [Mantel–Haenszel 法合并风险比](docs/methods/synthesis-zh.md#meta_mh_rr) · [患病率与比例的合并分析](docs/methods/synthesis-zh.md#meta_prevalence) · [相关系数合并](docs/methods/synthesis-zh.md#meta_fisher_z) |
| 累积证据与异质性 | [累积 Meta 分析](docs/methods/synthesis-zh.md#meta_cumulative) · [亚组间异质性检验](docs/methods/synthesis-zh.md#meta_subgroups) · [τ² 的 Q 剖面区间](docs/methods/synthesis-zh.md#meta_q_profile) · [异质性估计方法敏感性分析](docs/methods/synthesis-zh.md#meta_tau_sensitivity) |
| 小样本研究效应 | [Egger 回归检验](docs/methods/synthesis-zh.md#meta_egger) · [Begg–Mazumdar 秩相关检验](docs/methods/synthesis-zh.md#meta_begg) · [PET 与 PEESE 外推](docs/methods/synthesis-zh.md#meta_pet_peese) |
| 不同设计下的证据合并 | [合并独立检验的 p 值](docs/methods/synthesis-zh.md#meta_combine_p) · [基于共同对照的间接比较](docs/methods/synthesis-zh.md#meta_bucher) · [研究内相关效应合并](docs/methods/synthesis-zh.md#meta_correlated) · [给定 τ 的贝叶斯合并](docs/methods/synthesis-zh.md#meta_bayes) |

</details>

<details>
<summary><strong>临床研究</strong> · 新增 20 项</summary>

| 研究任务 | 计算工具与算例 |
|---|---|
| 生存与随访 | [Kaplan–Meier 生存估计](docs/methods/clinical-zh.md#clin_km) · [反向 Kaplan–Meier 随访时间](docs/methods/clinical-zh.md#clin_followup) · [对数秩检验](docs/methods/clinical-zh.md#clin_logrank) · [限制平均生存时间差](docs/methods/clinical-zh.md#clin_rmst) · [竞争风险累积发生率](docs/methods/clinical-zh.md#clin_competing) · [Cox 比例风险回归](docs/methods/clinical-zh.md#clin_cox) |
| 诊断准确性 | [诊断准确性](docs/methods/clinical-zh.md#clin_accuracy) · [不同患病率下的预测值](docs/methods/clinical-zh.md#clin_transport) · [诊断研究样本量](docs/methods/clinical-zh.md#clin_diag_size) · [配对 ROC 曲线比较](docs/methods/clinical-zh.md#clin_delong) |
| 预测与校准 | [逻辑回归再校准](docs/methods/clinical-zh.md#clin_calibration) · [分段校准分析](docs/methods/clinical-zh.md#clin_reliability) · [概率预测评分](docs/methods/clinical-zh.md#clin_scores) · [精确率与召回率](docs/methods/clinical-zh.md#clin_pr) |
| 决策阈值 | [决策曲线分析](docs/methods/clinical-zh.md#clin_netbenefit) |
| 试验设计与推断 | [生存试验目标事件数](docs/methods/clinical-zh.md#clin_schoenfeld) · [二分类结局优效试验样本量](docs/methods/clinical-zh.md#clin_binary_size) · [率差非劣效检验](docs/methods/clinical-zh.md#clin_noninferiority) |
| 结论稳健性 | [缺失结局临界点](docs/methods/clinical-zh.md#clin_tipping) · [脆弱性指数](docs/methods/clinical-zh.md#clin_fragility) |

</details>

<details>
<summary><strong>研究设计、测量、公平与统计推断</strong> · 原有 40 项</summary>

| 研究任务 | 计算工具与算例 |
|---|---|
| 研究设计与隐私保护 | [统计功效与样本量](docs/methods/design-zh.md#power) · [调查精度](docs/methods/design-zh.md#precision) · [交叉分组隐私](docs/methods/design-zh.md#intersection) |
| 测量与一致性 | [量表信度](docs/methods/design-zh.md#scale) · [评分者间信度 · ICC](docs/methods/design-zh.md#reliability_icc) · [Bland–Altman 一致性分析](docs/methods/design-zh.md#agreement) · [有序评分一致性](docs/methods/design-zh.md#ordinal) · [多名编码者一致性](docs/methods/design-zh.md#multi_rater) |
| 服务可及性与人数核对 | [服务意愿与获得情况](docs/methods/design-zh.md#care) · [服务路径](docs/methods/design-zh.md#cascade) · [报告分母核查](docs/methods/design-zh.md#rounding) |
| 结局缺失与无应答 | [结局缺失时的估计界限](docs/methods/design-zh.md#missing) · [无应答敏感性分析](docs/methods/design-zh.md#selection) · [多重插补结果合并](docs/methods/design-zh.md#rubin) |
| 调查设计与人群构成 | [调查权重](docs/methods/design-zh.md#weights) · [整群调查比例](docs/methods/design-zh.md#clustered) · [直接标化](docs/methods/design-zh.md#standardize) · [差距构成](docs/methods/design-zh.md#composition_gap) |
| 政策与健康不平等 | [政策比较](docs/methods/design-zh.md#policy) · [有序趋势检验](docs/methods/design-zh.md#trend) · [斜率不平等指数与相对不平等指数](docs/methods/design-zh.md#equity_index) |
| 比例比较 | [两组效应](docs/methods/design-zh.md#binary) · [Fisher 精确检验](docs/methods/design-zh.md#fisher) · [独立组比例比较](docs/methods/design-zh.md#omnibus) · [分层比值比](docs/methods/design-zh.md#mh) · [配对患病率变化](docs/methods/design-zh.md#paired_rates) · [配对二分类变化](docs/methods/design-zh.md#mcnemar) |
| 均值、秩与多重检验 | [Welch 均值差](docs/methods/design-zh.md#welch) · [秩和比较](docs/methods/design-zh.md#rank_sum) · [多重检验校正](docs/methods/design-zh.md#adjust) |
| 等效性 | [等效性检验](docs/methods/design-zh.md#equivalence) · [配对等效性](docs/methods/design-zh.md#paired_tost) · [比例等效性](docs/methods/design-zh.md#agreement_limits) |
| 回归与区分度 | [Logistic 回归](docs/methods/design-zh.md#logistic) · [改良 Poisson 回归](docs/methods/design-zh.md#modified_poisson) · [ROC 区分度 · AUC](docs/methods/design-zh.md#auc) |
| 证据评阅与综合 | [筛选一致性](docs/methods/design-zh.md#screening) · [检索结果重叠](docs/methods/design-zh.md#overlap) · [随机效应元回归](docs/methods/design-zh.md#meta_regression) · [比值预测区间](docs/methods/design-zh.md#prediction_interval) |

</details>

**六个专题工作区入口**可从工具箱直接打开。“方案历史”和“包容性调查工具”用于研究设计。“应答核查”和“回归与对比”帮助研究团队从核对调查口径进入统计建模。“证据综合”和“编码一致性”分别支持定量证据综合与质性资料评阅。六个入口单独列出，未计入 120 个计算工具。

**使用自己的数据。** 练习结束后先点击“清空输入”。在支持表格的 113 个工具中，可选择“逐格录入”、直接粘贴或导入 UTF-8 编码的 CSV 或 TSV 文件。假如事件数在原表第 3 列、符合条件的总人数在第 1 列，在选列框填入 `3,1` 即可按所需顺序取列，保留全部观测行。

[查阅全部 120 个算例](docs/methods/README-zh.md) · [数据录入与导出](docs/Methods.md) · [下载中英文离线手册](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Handbook.zip)

将两份 HTML 文件解压到同一文件夹，打开 **Handbook-zh-CN.html**，即可按研究任务、输入字段或方法名称离线检索。切换语言后仍会停留在同一算例。

[流行病学与健康公平](docs/Toolkit-epidemiology.md) · [Meta 分析方法](docs/Toolkit-meta.md)

<a name="pilot-186-zh"></a>

## 问卷预试 · 从设计问卷到核对答卷

有伴侣的人也可能更愿意独自就诊。如果问卷把“是否有伴侣”当成“是否希望伴侣陪同”的答案，就可能跳过本应询问的问题。研究团队可以通过[问卷预试](docs/Survey-pilot.md#中文使用指南)，从人物小传一路追溯到最终答卷，查看每道后续题为什么出现或被跳过。

[![问卷预试分为四步。阅读人物小传，设置模型与问卷，核对后续题的适用条件，再比较多轮独立作答。](figures/survey-pilot-zh-CN.png)](docs/Survey-pilot.md#中文使用指南)

1. **阅读人物小传。** 在 **角色与抽样** 中点击姓名，阅读 **日常习惯与取舍**。[200 位角色的双语档案](docs/Pilot-profiles.md#阅读人物档案)在家庭接纳、经济独立程度、教育经历和婚恋状况之外，新增了各自日常做决定的具体情境。分段作答和补跑时，角色的生活背景保持一致。新一轮预试不会带入上一轮答案。
2. **设置预试。** 在 **问卷** 中导入空白 Word 或 Excel 问卷，点击 **接入 API 密钥**。选择 DeepSeek 后，在 **预试 → 发送前检查** 中可设置作答随机性。界面默认选用 **较低随机性 · 温度 0.35**，也可改选 **服务商默认**。核对接收地址、提示词和预计调用次数，再点击 **开始预试**。
3. **核对空答。** 如果前题和后续题在同一批次返回，或修正前题后开启了新分支，工作台会重新判断后续题是否适用。对于符合条件但未说明原因的空答，工作台可单独复核一次。明确拒答不再追问，复核后仍留空则保留空白。在 **结果** 页的 **定向复核前的原答** 表中，可以对照原答、复核原因与最终回答。
4. **比较独立轮次。** 每轮结束后，在 **结果** 页查看量表诊断并点击 **下载压缩包**。包内的答卷沿用原问卷的文件格式，均标有合成数据标识。选取问卷、角色、模型与设置相同的 2 至 5 轮预试，从各自的压缩包中提取 `SYNTHETIC-summary.json`，在 **跨轮比较** 中载入。不同随机性设置分别比较。[查看六轮实测](#pilot-checks-186-zh)。

## 开始一项研究

1. 将压缩包完整解压。在 Windows 上，打开 **Zhang Chengmeng's Laboratory.exe** 或 **张橙萌的实验室.exe**。请将中文版启动程序与 `zh-CN.txt` 保存在同一目录。在 Linux 上，请按说明[启动 **ZCL**](#在-linux-上启动)。程序会在默认浏览器中打开本地工作区。随附的 **Guide.html** 是可离线阅读的图文指南。两个语言版本共用项目格式和计算程序，切换版本后，研究者撰写的文字、导入的记录和数值结果都会保留。
2. 选择 **新建研究**，从空白项目开始。若想查看一项已经完成的分析，请选择 **打开**，载入 `validation/canada` 目录中的 [Canada-public.prism](validation/canada/Canada-public.prism)。该项目包含已发表的汇总计数及与之关联的七项研究发现。
3. 刷新或关闭浏览器标签页前，请选择 **保存项目**。每次进行实质性修改后，请另存一份 `.prism` 文件。工作台默认启用口令加密，请将口令与原始统计输入数据分开保管。
4. 选择 **打开** 可重新载入已保存的文件。结束本次工作时，请在 **本地会话** 中选择 **停止本地服务**。各浏览器标签页中的工作副本彼此独立。

## 在 Linux 上启动

运行 `uname -m` 查看处理器架构。在上方下载表中，找到对应的架构和语言版本，下载同一单元格内的压缩包和 SHA-256 校验文件。使用[简体中文版](tools/locale/README.zh-CN.md)时，请在下方第一行的目录名末尾、右引号之前加上 `-zh-CN`。在下载目录打开终端，依次执行以下命令。

```sh
folder="ZCL-1.9.0-Linux-$(uname -m)"
sha256sum -c "$folder.tar.gz.sha256" &&
  tar -xzf "$folder.tar.gz" &&
  cd "$folder" &&
  ./ZCL
```

在使用 glibc 且装有较新版本浏览器的 Linux 桌面系统上，普通用户即可运行工作台。两种处理器架构均已在 Ubuntu 22.04 和 24.04 上通过测试。如需手动打开工作区，请在解压目录中运行 `./ZCL --no-browser`，再用浏览器访问终端显示的本地地址。若要将工作台加入应用程序菜单，请先将解压后的文件夹移至准备长期使用的位置，再在该目录中运行 `./ZCL --install-desktop`。

停止本地服务前，请先保存项目。如需在另一种操作系统上继续工作，将已保存的 `.prism` 文件传到目标设备，再用相应版本打开即可。请单独保管口令。[Linux 使用指南](platforms/linux/README.md) · [Windows 与 Linux 验证记录](validation/linux/README.md)

## 使用过服务，也可能遇到障碍

**配对应答** 关注的是，在同一时期，有多少人既接触过某项服务，又在获取该服务时遇到过障碍？可以输入人数、按原文精度报告的百分比，或美国家庭脉搏调查（Household Pulse Survey）中按重复权重编号一一配对的 80 组汇总结果。若原文未报告两种经历的重叠情况，工作台会列出与已知数据相容的各项取值范围，并判断现有信息能否确定两组的高低次序。反映抽样不确定性的区间会单独列示。[实例、输入格式与计算公式](docs/Paired-reports.md)

**当问卷将“需求未满足”和“已获得服务”列为互斥选项时**，请在 **配对应答** 中选择 **未满足与已获得为互斥选项**。由此，同一行已发表的数据就能回答两个问题。这道题的全部有效回答中，有多少比例表示需求尚未得到满足？在有需求的人中，又有多少比例尚未获得服务？比较两项服务时，换一个分母，次序就可能颠倒。工作台会检验计入四舍五入的影响后，次序是否仍会改变，以及需求总量的计算方式是否影响这一判断。[如何理解两个分母](docs/Demand.md)

对于表格中缺失的信息，工作台还提供两项核查。如果两道题的有效应答者不同，只要能核实配对样本所保留的权重占比下限，就可以据此限定相应百分比的取值范围。比较两个互不重叠的群体时，如果只能向数据持有方多申请一个数字，应该选哪一组同时报告两种经历的比例？工作台可以比较这两种选择分别能把组间差异的取值范围缩小多少。若百分比经过四舍五入，工作台会考虑按相同精度可能得到的每一种答复，分别列出两种选择下剩余区间的最大宽度。研究团队可据此判断是否值得再向数据持有方申请信息，同时遵守对方的数据披露规则。

## 分析实例：回避初级医疗服务

在加拿大的一项调查中，689 位跨性别及非二元性别受访者均有为其提供初级医疗服务的医务人员。其中，**185 位受访者表示曾回避初级医疗服务**。论文报告的加权估计值为 **25.7%**，而用表中人数直接相除得到的比例为 **26.85%**。原表脚注解释了两者为何不同。表中的人数是实际应答人数，百分比则经过加权，以反映前一次调查的样本构成。[Tami 等，*Preventive Medicine Reports*，2022 年](https://doi.org/10.1016/j.pmedr.2022.101789)。

[![Trans PULSE Canada 调查。核对原表计数，比较论文报告的加权估计值与未加权比例，并展示三个教育程度组的观察比例及 Wilson 置信区间。](figures/evidence-zh-CN.png)](validation/canada/README.md)

下面的分析采用未加权计数。这个例子说明了为何在解释模型拟合出的趋势之前，应先看一看各组实际观察到的比例。

| 教育程度（按本次分析分组） | 回避就医人数 / 总人数 | 样本比例 | Wilson 95% 置信区间 |
|---|---:|---:|---:|
| 高中及以下 | 18 / 80 | 22.50% | 14.73–32.79% |
| 接受过部分高等教育 | 63 / 176 | 35.80% | 29.09–43.11% |
| 取得高等教育学历 | 104 / 433 | 24.02% | 20.23–28.26% |

三组总体比较显示，回避就医的比例存在组间差异（Pearson χ² = 9.709，自由度为 2，*p* = 0.00779）。按教育程度从低到高赋予等间距分值后，趋势检验得到 *z* = −1.087，*p* = 0.277。**观察比例最高的是中间组。** 如果只考察线性趋势，便会忽略样本的这一特征。以上比较是对已发表计数的二次分析。原论文另行报告了采用调查权重的分析结果。

### 复现分析结果

1. 在 **证据评阅** 中选中已纳入的文章，展开 **核对合计**。选择表 1 的第 1 个表格区域，将 C2 设为总数列，C4 和 C6 分别设为两个组成部分的计数列。核实两组互不重叠且合起来覆盖全部样本，确认选择后点击 **比较计数**。在 41 行数据中，30 行的分项之和与总数相符，2 行不符，另有 9 行因计数不全而无法核对。示例保留了原表中的数值，计算时排除了两行不相符的数据。
2. 在 **数据分析** 中打开 [groups.csv](validation/canada/groups.csv)，选择 **分组事件计数**。将 **事件数**（分子）设为 `Avoided`，**总数**（分母）设为 `Total`，**组别标签** 设为 `Group`。点击 **运行分析**。将组别标签改回 **全部行 · 合并估计值** 后重新运行，即可得到合并结果 185/689。
3. 打开 **方法工具箱**，将下面三行数据分别用于 **独立组比例比较**、**有序趋势检验** 和 **斜率不平等指数与相对不平等指数**。各行按教育程度从低到高排列，每行的第一个数为事件数，第二个数为该组总人数。

   ```text
   18,80
   63,176
   104,433
   ```

4. 选择 **添加研究发现**。在 **研究发现** 中补充背景信息，关联原始文献并审核结果解读。请保留 **观察或结果** 栏的原文，以便在导出的 Word 报告中保留可编辑的结果表。随后在 **报告与审计** 中对照查看研究记录和社群摘要。

[研究资料与原始表格](validation/canada/README.md) · [研究记录（Word）](validation/canada/Canada-analysis.docx) · [社群摘要（Word）](validation/canada/Canada-community.docx) · [独立数值核验](validation/canada/numeric-check.csv)

## 工作台记录了哪些研究决策

### 哪些人计入分母

**应答核查** 保留受访者对自身身份的多种描述，并区分未作答、明确拒答和未被问及三种情形。同一行中重复选择的同一选项只计一次。研究者可以保留受访者自己的表述，同时考察更换分母对比例的影响。[应答核查指南](docs/Response-audit.md)

在服务研究中，**服务意愿与获得情况** 将希望获得服务与实际获得服务区分开来。在[挪威 TransNor 调查](validation/norway/README.md)中，161 位受访者表示希望获得咨询服务却未能获得。以 **回答该题的 567 人** 为分母，这一比例为 **28.40%**。以 **希望获得咨询服务的 442 人** 为分母，则为 **36.43%**。同样是这 161 人，两个分母分别揭示了服务可及性的不同侧面。[分母的选择与计算](docs/Denominators.md)

### 哪些证据支持一项估计

**研究指南** 为八个研究方向提供了可编辑的检索式与相应的研究方法。**文献检索** 支持检索 Europe PMC 和 Crossref，也可导入本地书目。**证据评阅** 将纳入资格与质量评价分开记录。研究者可以定位原文段落，查阅可获取的全文，导出结构化 JATS 表格，逐行核对合计数，再选取用于分析的单元格。基础证据一经修订，依赖该证据的研究发现便会重新进入审核流程。[文献检索与数据提取](docs/Evidence.md) · [研究指南](docs/Research-guide.md)

### 受访者的叙述与定量估计如何相互印证，又有何分歧

在 **研究设计** 中，合作伙伴可以记录研究的优先事项、决策权的分配以及向社群反馈结果的计划。**研究方案** 保存历次版本和修订理由。在 **质性研究** 中，两位评阅者可以独立编码经授权使用的文本片段，比对各自的编码，并将主题与定量结果联系起来。联合展示将不同意见与相应的估计值并列呈现，让读者看到这些分歧如何影响结果的解读。是否获准引用原文另行记录。[社群参与与质性研究方法](docs/Community.md)

### 不同读者会收到哪些内容

**研究发现** 将观察结果、证据来源和研究者的解读分别记录。在 **报告与审计** 中，面向社群的每一项陈述都附有研究问题、适用人群、计算方法、通俗解读，以及可私下提出更正请求的渠道。信息不完整的条目不会进入社群报告。读者可自愿填写反馈栏，通过纸质表格或交谈反馈意见。工作台不会自动发送任何内容。分享前，请检查多个数字结合起来是否可能泄露个人信息。

## 分析方法

方法工具箱收录了 **120 个计算工具**，另有六个入口通往相应的专题工作区。各指南列明了数据输入顺序、方法假设和计算实例。如需导入表格，可选择 **加载 CSV 或 TSV**。若首行为列名，请在加载前勾选 **将首行视为表头并跳过**。[模拟数据练习](examples/README.md)涵盖配对测量、服务可及性、荟萃分析和质性编码。

| 研究任务 | 方法与文档 |
|---|---|
| 估计服务可及性的差异 | [结局缺失时的估计界限、服务路径、差异分解、分层比较与精确检验](docs/Advanced-access.md) |
| 考察参与情况与调查设计 | [经聚类校正的比例、配对结局、有序趋势、不平等指数与等效性](docs/Survey-methods.md) |
| 拟合模型并比较结局 | [连续结局、配对结局与分组结局](docs/Quantitative.md) · [二分类回归、效应量与秩比较](docs/Advanced-models.md) |
| 评价测量与编码 | [有序分类的一致性与多名编码者之间的一致性](docs/Concordance.md) · [组内相关系数、配对等效性与 ROC 分析](docs/Research-methods.md) |
| 评估稳健性 | [标准化、多重插补估计值合并与配对二分类结局的变化](docs/Composition.md) · [研究筛选与检索结果重叠](docs/Diagnostics.md) |
| 综合多项独立研究 | [荟萃分析与影响分析](docs/Quantitative.md) · [随机效应荟萃回归与预测区间](docs/Research-methods.md) |

## 模型辅助评阅（可选）

打开 **模型助手 → 添加 API 密钥**。可以选择服务商和模型，配置获准使用的自定义接口，也可以连接受支持的本地模型服务。点击 **应用连接**，选择要附上的证据，核对接收地址和即将发送的完整消息，确认已获授权后再点击 **运行分析**。使用托管模型时，所选内容会发送给相应的服务商。

**项目记忆** 可保存团队商定的术语、分析选择和报告偏好。每次请求时，请逐项勾选本次需要的记忆。**近期对话** 最多可附加此前五轮问答。重新打开项目时，已保存的记忆会恢复，默认均未勾选。若某条记忆来自结合所附材料生成的模型回答，在来源发生变化或重新打开项目后，需要再次审核。项目文件不保存密钥、连接设置或临时对话记录。只有主动选择 **添加为研究发现草稿**，回答才会以草稿形式写入研究发现。[模型连接与数据处理指南](docs/Models-and-data.md)

<a name="pilot-checks-186-zh"></a>

## 同一份问卷的六轮实测 · 1.8.6

使用 DeepSeek Flash 对同一份 120 题问卷开展六轮预试，每轮由 200 位虚构角色并发作答。两种设置交替使用，服务商默认设置和温度 0.35 各三轮。**在可比较的作答中，同一角色跨轮选择相同答案的比例分别为 55.14% 和 78.76%。**

[![六轮模拟预试中，同角色同答率分别比异角色同答率高出 5.86 和 14.54 个百分点。42,000 个条件题位中，18,922 个符合条件并作答，23,078 个按规则跳过。](figures/pilot-agreement-zh-CN.png)](validation/survey-pilot/README.md#zh-cn)

温度为 0.35 时，不同角色也更常给出相同的答案。为区分这种共同倾向和每位角色自身的稳定性，**跨轮比较** 会逐题找出两轮均有效作答的角色，再分别计算同一角色和不同角色的同答率。两者的差值从 **5.86 个百分点扩大到 14.54 个百分点**。

有 9 份答卷需要补跑，最终 1,200 份答卷均通过跳题与选项数量校验。这些结果反映模拟作答的表现。研究者还需通过社群审阅与真人参与的研究，了解参与者如何理解问题，以及问卷能否准确反映他们的经历。[实测方法与计数](validation/survey-pilot/README.md#zh-cn) · [各轮配对结果（CSV）](validation/survey-pilot/agreement-1.8.6.csv)

## 验证与源代码

1.9.0 版源代码通过了 **520 项 Python 测试**。[发布检查](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/actions/runs/53181744303)覆盖 Windows x64 和两种 Linux 架构。问卷测试覆盖 17 种抽样方式、相似作答诊断、中断处理及两种文件格式。120 题回归测试核查远距离跳题、定向恢复与可选题留空。[浏览器测试](tests/pilot.cjs)使用本机模型替身，对两个语言版本分别验证 200 个角色并发及 HTTP 503 故障后的自动补跑。浏览器测试涵盖配对应答、重新打开项目、生成面向社群的材料及关联证据的变更。加拿大调查实例还通过独立计算核对了 **304 个表格单元格和 138 个数值**。[验证记录与复现说明](validation/linux/README.md)

[1.6.1 版跨平台测试](validation/linux/README.md#what-travels-with-a-project)在 Windows x64、Linux x86_64 和 Linux aarch64 上使用模拟研究数据测试了两个托管模型。全部 24 次请求均通过了相应检查，涵盖选定上下文、连续追问、清除对话，以及修改分母后再次使用该定义。

[Linux 源码包](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Source.zip)包含共用的研究计算程序与浏览器界面、原生启动器及[构建说明](platforms/linux/README.md#from-a-source-checkout)。若要使用 Python 3.11 在独立环境中安装源码版，请在解压目录内运行 `sh platforms/linux/start-source.sh`。[Linux 验证记录](validation/linux/README.md)涵盖两种处理器架构以及与 Windows 之间的项目互通。

如需从 [Windows 源码包](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.9.0/ZCL-1.9.0-Source.zip)运行程序，请在 Windows 上使用 Python 3.11，并在解压目录打开 PowerShell，依次执行以下命令。

```powershell
python -m venv build/venv
& build/venv/Scripts/python.exe -m pip install -r requirements.txt
$env:PYTHONPATH = Join-Path $pwd 'app'
& build/venv/Scripts/python.exe -B -m unittest discover -s tests -v
& build/venv/Scripts/python.exe -B tests/verify_canada.py
& build/venv/Scripts/python.exe -B app/main.py
```

Windows 源码中包含 [Windows 构建脚本](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/blob/main/build/release.ps1)。便携版程序、公开示例与源码包均可从[发布页](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases)下载。各示例目录列明了原始出版物、对材料所作的改编及相应的许可协议。[第三方声明](docs/Third-party-notices.txt) · [Lucide 许可协议](docs/Lucide-LICENSE.txt)

### 语言与字体

启动时的界面语言由下载的软件包决定。如需在同一次会话中使用另一种语言，请新建浏览器标签页，在本地地址末尾加上 `zh/` 或 `en/`，然后打开已保存的项目。从源码启动时，在启动命令末尾加上 `--zh` 即可使用简体中文。更新翻译词条后，运行 `python -B tools/locale/build.py` 重新生成中文界面。

中文界面、离线指南和可打印表单均使用仿宋。系统未安装仿宋时，程序会加载软件包随附的[朱雀仿宋](https://github.com/TrionesType/zhuque/releases/tag/v0.212)。该字体采用 [SIL 开放字体许可证](app/web/Zhuque-OFL.txt)。编辑 Word 报告时，若文字处理软件中没有仿宋，可安装软件包 `fonts/` 目录内的字体。英文版保留原有排版。

## 许可与引用

张橙萌的实验室采用 [MIT 许可证](LICENSE)发布，允许商业使用、修改和再分发。凡复制本软件的全部或实质性部分，均须保留版权声明和许可声明。[第三方组件](docs/Third-party-notices.txt)、[Lucide 图标](docs/Lucide-LICENSE.txt)及[已发表的研究材料](validation/README.md)分别沿用各自的许可协议。

若您在研究中使用了张橙萌的实验室，欢迎引用实际使用的版本。引用完全自愿。文献管理软件可读取[引用元数据](CITATION.cff)。

> caoqianglab. (2027). *Zhang Chengmeng’s Laboratory* (Version 1.9.0) [Computer software]. GitHub. https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.9.0

---

<p align="center">
  <picture>
    <source media="(max-width: 700px) and (prefers-color-scheme: dark)" srcset="figures/dedication-compact-dark.png">
    <source media="(max-width: 700px)" srcset="figures/dedication-compact.png">
    <source media="(prefers-color-scheme: dark)" srcset="figures/dedication-dark.png">
    <img src="figures/dedication.png" width="760" alt="Zhang Chengmeng (formerly Zhang Chengyue) was a trans woman and methodologist. She completed her doctorate in her early twenties, and died of leukaemia. This workbench was built by her husband and her group members in her memory, and carries her name. 张橙萌（原名张澄悦），跨性别女性、方法学家，二十岁出头获博士学位，后因白血病离世。她的丈夫和课题组成员为纪念她，共同创建了这个以她命名的工作台。">
  </picture>
</p>
