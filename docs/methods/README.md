# Methods handbook

[中文版](README-zh.md)

Every worked example uses synthetic inputs. Choose **Load example** inside a calculator to reproduce it. The output tables below show the first three rows at the default settings. Export CSV in the application for all rows.

Start with the study design and unit of observation. Compare plausible methods using **Keep for comparison** before changing settings. Save the input separately. [Data entry and result export](../Methods.md).

## [General statistics](statistics.md) · 20

| Method | Level | Use |
| --- | --- | --- |
| [Distribution summary](statistics.md#stat_summary) | Basic | Before comparing referral centres, examine waiting days, travel minutes and out-of-pocket costs separately. Preserve the measurement unit for each column. |
| [Single proportion](statistics.md#stat_binomial) | Basic | Estimate the fraction completing a voluntary referral within 30 days. Define who was eligible and observed for the full window. |
| [One-sample t test](statistics.md#stat_one_t) | Basic | Compare a service’s mean response time against a published target. Use one observation per independently sampled request and retain the target’s time unit. |
| [Wilcoxon signed ranks](statistics.md#stat_signed) | Intermediate | For paired patient-reported scores before and after service changes, preserve respondent matching and check whether the distribution of changes is roughly symmetric. |
| [Normality assessment](statistics.md#stat_normal) | Basic | When checking assumptions for a model of appointment delays, examine residuals on the scale used for inference and inspect their distribution visually. |
| [Correlation and concordance](statistics.md#stat_corr) | Basic | Explore the relationship between travel burden and satisfaction. Plot the paired values first to distinguish linear patterns from other monotonic trends. |
| [Partial correlation](statistics.md#stat_partial) | Advanced | Check the association between waiting time and satisfaction after accounting for prespecified factors such as travel time and baseline expectations. |
| [One-way ANOVA](statistics.md#stat_anova) | Intermediate | Compare average accessibility ratings across independently sampled service settings. Check whether the score has a meaningful numeric scale and comparable interpretation. |
| [Equality of variances](statistics.md#stat_variance) | Basic | Services with similar average waits may differ in consistency. Examine variation by service type so that long and unpredictable delays remain visible. |
| [Pairwise mean comparisons](statistics.md#stat_posthoc) | Intermediate | After comparing multiple intake formats, estimate each pairwise difference in the original rating units. Include all groups belonging to the planned comparison family. |
| [Kruskal–Wallis test](statistics.md#stat_kw) | Intermediate | Compare ordered experience ratings across independent clinics. Keep the same response categories and coding direction at each site. |
| [Contingency table residuals](statistics.md#stat_contingency) | Intermediate | Cross-tabulate preferred appointment channel against service region. Keep each response in one cell and handle multiple selections separately. |
| [Goodness of fit](statistics.md#stat_gof) | Basic | Check recruitment across regions against a planned sampling allocation. Use target weights from the design and retain categories with zero observed recruits. |
| [Friedman repeated ranks](statistics.md#stat_friedman) | Intermediate | Ask the same reviewers to rate several consent form layouts. Match each reviewer across versions and record presentation order separately. |
| [Cochran Q for paired proportions](statistics.md#stat_cochran) | Intermediate | Compare whether each reviewer can find privacy settings in several interface versions. Apply the same success criterion at every presentation. |
| [Repeated-measures ANOVA](statistics.md#stat_repeated) | Advanced | Track a continuous quality-of-life score at several planned visits. Verify the ordering of visits and review how complete cases differ from other respondents. |
| [Principal component analysis](statistics.md#stat_pca) | Advanced | Explore shared patterns among travel time, costs and waiting days. Decide whether measurement units should influence which dimensions explain the most variation. |
| [Factorability diagnostics](statistics.md#stat_kmo) | Advanced | Before exploring a new access questionnaire, check item coding and remove redundant copies. Consider ranks when the response ordering carries most information. |
| [Quantile interval](statistics.md#stat_quantile) | Intermediate | To describe unusually long waits, select a high percentile in advance and count each independently sampled wait once. |
| [Deming measurement regression](statistics.md#stat_deming) | Advanced | Compare travel times recorded by two measurement methods on the same journeys. Estimate their error variances using repeated measurements when available. |

## [Epidemiology](epidemiology.md) · 20

| Method | Level | Use |
| --- | --- | --- |
| [Person-time incidence](epidemiology.md#epi_rate) | Basic | To describe gaps in follow-up among transgender patients, count new interruptions and accrue time only while each participant remains at risk. |
| [Exact incidence rate ratio](epidemiology.md#epi_irr) | Intermediate | Compare two outreach programmes using the same rule for a missed visit. Assign each participant’s person-time to one independent group. |
| [Age-standardized incidence](epidemiology.md#epi_dsr) | Advanced | When clinics serve different age distributions, agree on common age bands and a single reference population before comparing rates of interrupted care. |
| [Indirect standardization](epidemiology.md#epi_smr) | Intermediate | A small service may have few events per age band. Borrow stable age-specific rates from a larger network with equivalent ascertainment. |
| [Stratified incidence ratio](epidemiology.md#epi_mh_rate) | Advanced | To compare referral pathways across sites, retain sites with both pathways and express all follow-up in the same time unit. |
| [Population attributable fraction](epidemiology.md#epi_paf) | Intermediate | Estimate the share of delayed appointments associated with transport barriers. Define the alternative access level and use adjusted ratios for compatible populations. |
| [Potential impact fraction](epidemiology.md#epi_pif) | Intermediate | Model a partial shift toward shorter travel times after opening a new service. Use the same travel categories for current and projected populations. |
| [Joint exposure interaction](epidemiology.md#epi_interaction) | Advanced | Study whether cost and distance jointly affect unmet care. Keep the same observation window and define both barriers before constructing the four groups. |
| [E-value sensitivity](epidemiology.md#epi_evalue) | Intermediate | For an adjusted association between service availability and retention, set the reference to the null or a substantively meaningful target ratio. |
| [Binary confounder correction](epidemiology.md#epi_confounder) | Intermediate | If prior access to affirming care was unrecorded, specify plausible frequencies among participants who did and did not receive navigation support. |
| [Outcome misclassification](epidemiology.md#epi_misclass) | Intermediate | Check how incomplete recording of referrals could affect a comparison. Derive plausible ascertainment properties from chart review in each setting. |
| [Case–control selection bias](epidemiology.md#epi_selection) | Advanced | When recruitment varies by outreach channel and outcome, use enrolment logs to estimate the chance of inclusion for each case–control cell. |
| [Stratified survey prevalence](epidemiology.md#epi_strata) | Intermediate | If a survey oversamples small districts, align the sampling frame with eligible residents and retain each district’s population count. |
| [Replicate-weight analysis](epidemiology.md#epi_brr) | Advanced | For survey estimates of reported access, read the data provider’s replication instructions and align all replicate columns after any sample restrictions. |
| [Two-margin raking](epidemiology.md#epi_rake) | Advanced | Calibrate an outreach survey to known age and region margins. Check that target categories are represented before assigning each record its targets. |
| [Propensity score weighting](epidemiology.md#epi_ipw) | Advanced | Compare reported access after opting into peer navigation. Estimate participation probabilities from characteristics measured before enrolment and document the model separately. |
| [Covariate balance](epidemiology.md#epi_balance) | Intermediate | Before comparing outcomes after weighting, include access barriers and baseline service use. Represent each category of a nominal variable with an indicator. |
| [Health concentration index](epidemiology.md#epi_concentration) | Intermediate | Order districts by resources available per resident. Count people reporting unmet need during the same recall period in each district. |
| [Theil inequality decomposition](epidemiology.md#epi_theil) | Advanced | Map differences in appointment capacity per resident across districts nested in regions. Define regions independently of observed service levels. |
| [Two-source population size](epidemiology.md#epi_capture) | Advanced | Use aggregate overlap counts from two independently maintained service logs covering the same period. Verify that both use the same event definition. |

## [Meta-analysis](synthesis.md) · 20

| Method | Level | Use |
| --- | --- | --- |
| [Ratio interval to log SE](synthesis.md#meta_ratio_se) | Basic | Extract adjusted risk ratios for a shared endpoint across reports. Check whether each interval was constructed symmetrically on the log scale. |
| [Combine study arms](synthesis.md#meta_combine_arms) | Basic | When two eligible navigation programmes share one control group, decide whether combining their arms answers the planned review question. |
| [Recover change-score SD](synthesis.md#meta_change_sd) | Basic | For paired quality-of-life measurements, look for a baseline to follow-up correlation from a comparable instrument, follow-up window and participant group. |
| [Hedges’ g](synthesis.md#meta_hedges) | Intermediate | Use standardized contrasts when studies assess the same aspect of wellbeing with different scales. Align score direction across instruments first. |
| [Ratio of means](synthesis.md#meta_rom) | Intermediate | Travel time has a meaningful zero and may vary substantially across settings. A proportional comparison can make study estimates easier to interpret. |
| [Peto odds ratio](synthesis.md#meta_peto) | Intermediate | For uncommon events in trials with similarly sized arms, inspect allocation ratios and the plausible size of the effect before pooling. |
| [Mantel–Haenszel risk ratio](synthesis.md#meta_mh_rr) | Intermediate | Combine trials reporting completion of a referral within the same interval. Keep randomized groups intact and distinguish incomplete observations from noncompletion. |
| [Prevalence synthesis](synthesis.md#meta_prevalence) | Intermediate | For surveys of unmet service needs among transgender adults, align eligibility, the screening question and recall period before combining estimates. |
| [Correlation synthesis](synthesis.md#meta_fisher_z) | Intermediate | Combine correlations between perceived support and wellbeing when both scales measure comparable constructs. Check that participants appear in a single estimate. |
| [Cumulative synthesis](synthesis.md#meta_cumulative) | Intermediate | Arrange independent reports by publication date to reconstruct how evidence about access changed as new service settings entered the literature. |
| [Subgroup heterogeneity](synthesis.md#meta_subgroups) | Intermediate | Group studies by a prespecified service feature such as remote versus in-person intake. Check for differences in population and assessment timing. |
| [Q-profile interval for τ²](synthesis.md#meta_q_profile) | Advanced | Use this interval when a review spans settings with different care pathways and the extent of underlying variation matters for interpretation. |
| [Heterogeneity estimator sensitivity](synthesis.md#meta_tau_sensitivity) | Advanced | In a small review, check how much the pooled result depends on estimating between-study variation from a few service settings. |
| [Egger regression test](synthesis.md#meta_egger) | Advanced | Investigate whether smaller evaluations of a support programme report systematically different effects. Inspect study recruitment and outcome definitions by study size. |
| [Begg–Mazumdar rank test](synthesis.md#meta_begg) | Advanced | Use ranks to examine whether less precise studies tend to report larger standardized deviations. Check for identical estimates caused by rounding. |
| [PET and PEESE extrapolation](synthesis.md#meta_pet_peese) | Advanced | Explore the influence of smaller studies when programmes range from local pilots to large evaluations and study precision varies appreciably. |
| [Combine independent p-values](synthesis.md#meta_combine_p) | Intermediate | When independent evaluations address the same null hypothesis using different outcome scales, verify the test directions and independence of samples. |
| [Anchored indirect comparison](synthesis.md#meta_bucher) | Advanced | Compare two service models linked by a common comparator. Verify that usual care and important effect modifiers are comparable across both contrasts. |
| [Correlated effects within studies](synthesis.md#meta_correlated) | Advanced | When one cohort contributes several measures of the same construct, assign them a common study code and align their measurement scales. |
| [Bayesian synthesis with known τ](synthesis.md#meta_bayes) | Advanced | Translate a meaningful change in access into the effect scale and specify prior uncertainty using information independent of the included studies. |

## [Clinical studies](clinical.md) · 20

| Method | Level | Use |
| --- | --- | --- |
| [Kaplan–Meier survival](clinical.md#clin_km) | Intermediate | To study time from referral to a first appointment, use a common starting event and document when observation ended for each participant. |
| [Reverse Kaplan–Meier follow-up](clinical.md#clin_followup) | Intermediate | Before reporting long-term service retention, determine how long participants could have been observed given recruitment dates and the study closing date. |
| [Log-rank test](clinical.md#clin_logrank) | Intermediate | Compare time to first contact under two referral pathways. Establish a common origin and use the same rules for censoring in each group. |
| [Restricted mean survival](clinical.md#clin_rmst) | Advanced | Compare average days spent waiting within the first three months after referral, provided both groups have adequate observation over that period. |
| [Competing risks](clinical.md#clin_competing) | Advanced | For referrals that can end in either local intake or transfer elsewhere, record the first resolution and preserve the distinction between pathways. |
| [Cox proportional hazards](clinical.md#clin_cox) | Advanced | Assess time to completion of intake in two groups with a shared origin. Inspect survival curves for major changes in relative event rates. |
| [Diagnostic accuracy](clinical.md#clin_accuracy) | Basic | Validate a service-record flag for missed referrals against independent record review. Apply both classifications to the same eligible requests. |
| [Predictive values across settings](clinical.md#clin_transport) | Intermediate | Project the workload of reviewing automated alerts across services with different frequencies of incomplete referrals. Use locally relevant scenarios. |
| [Diagnostic study size](clinical.md#clin_diag_size) | Intermediate | Plan a validation study for a referral tracking rule. Estimate the frequency of true missed referrals using an independent audit. |
| [Paired ROC comparison](clinical.md#clin_delong) | Advanced | Compare two scores for predicting unresolved requests using predictions from the same held-out participants. Confirm that both scores share the same direction. |
| [Logistic recalibration](clinical.md#clin_calibration) | Advanced | Check a model of referral completion in a new service using predictions recorded before completion status became known. |
| [Calibration by risk band](clinical.md#clin_reliability) | Intermediate | Review predicted and observed request resolution in an independent sample. Match the outcome horizon exactly to the one used during prediction. |
| [Probability scoring](clinical.md#clin_scores) | Basic | Assess whether individual forecasts of follow-up attendance improve on a single probability derived from historical attendance at comparable services. |
| [Decision curve analysis](clinical.md#clin_netbenefit) | Advanced | Evaluate a voluntary offer of navigation support. Agree with community partners on plausible thresholds reflecting the burden of unnecessary outreach and missed opportunities. |
| [Precision–recall analysis](clinical.md#clin_pr) | Intermediate | For infrequent unresolved referrals, examine the trade-off between finding more missed cases and increasing the number of alerts requiring review. |
| [Survival trial event target](clinical.md#clin_schoenfeld) | Intermediate | Plan a two-group study of time to first contact. Estimate the proportion likely to reach that endpoint during available follow-up. |
| [Binary superiority trial size](clinical.md#clin_binary_size) | Intermediate | For a randomized comparison of appointment reminders, choose a meaningful improvement in attendance and estimate usual attendance from comparable sites. |
| [Noninferiority by risk difference](clinical.md#clin_noninferiority) | Advanced | When evaluating a more convenient intake process, agree on the largest acceptable absolute reduction in successful completion before reviewing results. |
| [Missing outcome tipping point](clinical.md#clin_tipping) | Intermediate | When trial participants miss outcome assessment, retain original allocation totals and count completed assessments separately in each group. |
| [Fragility index](clinical.md#clin_fragility) | Advanced | For an equal-allocation trial with a binary endpoint, assess sensitivity to changes in event classification using the chosen significance threshold. |

## [Study design, measurement, equity and inference](design.md) · 40

| Method | Level | Use |
| --- | --- | --- |
| [Random-effects meta-regression](design.md#meta_regression) | Advanced | Examine how a study characteristic relates to reported effects across independent studies. Enter estimates, sampling standard errors and a numeric moderator, using the log scale for ratios and their errors. |
| [Prediction intervals for ratios](design.md#prediction_interval) | Advanced | Compare uncertainty about a pooled ratio with variation expected in a comparable new setting. Supply the pooled log ratio, its standard error, between-study SD and independent study count. |
| [Paired equivalence](design.md#paired_tost) | Intermediate | Assess whether the mean change within people falls inside a meaningful symmetric margin. Use means, sample SDs and correlation from the same complete pairs and express the margin in original units. |
| [Interrater reliability · ICC](design.md#reliability_icc) | Advanced | Estimate reliability when the same raters score every item numerically. Decide whether the intended use relies on one score or a panel average and whether systematic rater shifts matter. |
| [ROC discrimination · AUC](design.md#auc) | Intermediate | Measure how well a score ranks observations with and without a measured event on independent evaluation data. Specify which score direction denotes the event and retain tied values. |
| [Clustered survey proportion](design.md#clustered) | Advanced | Estimate an overall proportion when respondents are grouped within independently sampled sites. Provide event counts and totals per site under a single-stage equal-probability cluster design with each person counted once. |
| [Paired prevalence change](design.md#paired_rates) | Intermediate | Estimate a change in prevalence and within-person association from two binary measurements on the same people. Enter all four paired counts and select the time direction for the difference. |
| [Ordered trend test](design.md#trend) | Intermediate | Test a linear trend in event proportions across independent groups ordered by a contextual measure. Rows receive equally spaced scores, so specify their order and any one-sided hypothesis in advance. |
| [Slope & relative inequality](design.md#equity_index) | Advanced | Estimate absolute and relative inequality across an ordered distribution of social resources. Enter independent groups from lowest to highest resources and define whether the event represents a benefit or barrier. |
| [Proportion equivalence](design.md#agreement_limits) | Intermediate | Assess equivalence of two independent event proportions against an absolute margin agreed before analysis. Use comparable eligibility criteria and time windows, entering the margin as a fraction. |
| [Logistic regression](design.md#logistic) | Advanced | Estimate adjusted odds ratios for a binary outcome measured once per person. Code the event as one, define meaningful predictor units and use indicator columns with a documented reference for unordered categories. |
| [Modified Poisson](design.md#modified_poisson) | Advanced | Estimate adjusted prevalence ratios for a binary cross-sectional outcome using a log link and robust standard errors. Enter independent observations and specify predictor units and reference categories before fitting. |
| [Welch mean difference](design.md#welch) | Intermediate | Compare means on a common scale between two independent groups. Supply each mean, sample SD and sample size. Choose Welch inference for unequal variances or justify a common variance model. |
| [Rank sum comparison](design.md#rank_sum) | Intermediate | Compare the ordering of two independent outcome distributions when ranks offer a meaningful summary. Enter each group label and observed value, then choose the direction for the comparison. |
| [Fisher exact test](design.md#fisher) | Basic | Compare two independent event proportions when sparse counts make large-sample tests unreliable. Enter events and totals for each group and select a one-sided direction only when justified in advance. |
| [Stratified odds ratio](design.md#mh) | Advanced | Estimate a common odds ratio across independent strata when a shared conditional association is plausible. Enter event counts and totals for both groups in each stratum and specify the contrast direction. |
| [Composition of a gap](design.md#composition_gap) | Advanced | Separate an overall difference into contributions from population composition and rates within strata. Choose mutually exclusive strata represented in both groups and use the same outcome definition and follow-up window. |
| [Service pathway](design.md#cascade) | Basic | Track successive steps in one service pathway. Start with the eligible cohort, count each person once per step and ensure that everyone reaching a later step also completed the preceding steps. |
| [Nonresponse sensitivity](design.md#selection) | Advanced | Assess how missing binary outcomes might change a difference between two populations. Enter observed events, respondents with known outcomes and everyone eligible for each group, then specify the comparison direction. |
| [Service preference & receipt](design.md#care) | Basic | Distinguish service preference from receipt within a common recall period. Enter four mutually exclusive counts for the same service and retain uncertain, skipped and ineligible responses separately. |
| [Reported denominator check](design.md#rounding) | Basic | Check a published percentage against a reported count and the largest plausible denominator. Preserve trailing zeros because printed decimal precision determines which integer denominators can reproduce the percentage. |
| [Independent group proportions](design.md#omnibus) | Basic | Check whether several independent groups share a common event proportion. Use one row per disjoint group with consistent eligibility, counting rules and time windows, and retain the original row order. |
| [Power & sample size](design.md#power) | Basic | Plan a study comparing two independent means or measuring change within people. Define the smallest meaningful standardized difference, target power, two-sided error rate and anticipated loss before recruitment. |
| [Survey precision](design.md#precision) | Basic | Estimate how many responses a prevalence survey needs for a chosen absolute margin of error. Enter the expected proportion, design effect, anticipated nonresponse and desired confidence level. |
| [Intersectional privacy](design.md#intersection) | Basic | Review a proposed cross-tabulation before release. Supply two categorical fields per person, preserve declined responses as distinct labels and choose a minimum cell size appropriate to the disclosure context. |
| [Scale reliability](design.md#scale) | Intermediate | Assess internal consistency when several items contribute to one score. Align item directions, use complete responses and inspect corrected item–total correlations, raw Cronbach’s alpha and its bootstrap interval. |
| [Bland–Altman agreement](design.md#agreement) | Intermediate | Evaluate two measurements taken on the same people in common units. Choose the subtraction order, coverage of individual differences and confidence level for the mean bias before inspecting paired values. |
| [Missing outcome bounds](design.md#missing) | Basic | Bound a binary outcome across everyone eligible when some responses are missing. Enter the number of observed events, the number with known outcomes and the full eligible population. |
| [Survey weights](design.md#weights) | Intermediate | Check how strongly survey weights influence a mean or binary proportion. Supply an outcome and a positive weight per independent observation, then select percentile limits for a sensitivity analysis. |
| [Policy comparison](design.md#policy) | Advanced | Compare changes across two settings using independent cross-sectional samples. Enter counts before and after implementation in the policy area, followed by the same periods in the comparison area. |
| [Two-group effects](design.md#binary) | Basic | Compare a binary outcome in two independent populations with the same eligibility criteria and observation window. Define the event, contrast direction, confidence level and correction for any zero cells. |
| [Multiplicity control](design.md#adjust) | Basic | Control multiple testing across a prespecified family of related hypotheses. Enter every raw p-value once and choose procedures that match the error criterion and dependence structure of the tests. |
| [Equivalence testing](design.md#equivalence) | Intermediate | Use two one-sided tests when differences inside a prespecified symmetric margin would be practically negligible. Enter an effect estimate, its standard error, degrees of freedom and the margin in matching units. |
| [Direct standardization](design.md#standardize) | Advanced | Compare two populations under a common mix of mutually exclusive strata. Enter stratum counts and target weights, then select the reference population that matches the intended public health comparison. |
| [Multiple imputation pooling](design.md#rubin) | Advanced | Pool one estimate and standard error from each properly imputed dataset. Fit the same model, coding and contrast throughout, using natural logarithms for ratios and corresponding log-scale standard errors. |
| [Paired binary change](design.md#mcnemar) | Intermediate | Evaluate directional change in a binary response measured twice per person. Supply the four transition counts from complete pairs and choose the test direction before examining discordant responses. |
| [Ordinal agreement](design.md#ordinal) | Intermediate | Assess agreement between two raters using the same ordered instrument. Specify its full integer score range, including unused levels, and compare linear and quadratic weights for disagreement severity. |
| [Multiple coders](design.md#multi_rater) | Advanced | Quantify agreement when several coders assign one nominal category to each excerpt. Keep a consistent column per coder and leave unavailable decisions blank so incomplete panels remain interpretable. |
| [Screening agreement](design.md#screening) | Basic | Review two independent screening decisions per record before reconciliation. Use one screening stage, set aside pending records and count all four combinations of inclusion and exclusion under a shared rule. |
| [Search overlap](design.md#overlap) | Basic | Assess the additional yield of a second literature source after deduplication. Match the search period, distinguish publications from studies and count records unique to each source or shared by both. |
