# Survey inference and contextual gradients

The five procedures use aggregate counts. Select a calculator and paste a comma- or tab-separated block without a header. Examples are synthetic arithmetic checks. Use the original wording of the item, define the eligible population, and decide how to handle missing responses before entering counts.

Each row needs five events and five non-events. The paired procedure requires five observations in each of its four cells. These local thresholds do not cover the disclosure risk from linked releases. Values must be whole counts up to one billion. Review all results with authorized research partners before sharing.

## Cluster-adjusted event proportion

Enter one row of events and total per independent cluster. At least five clusters are needed. For instance, clinics may contribute different numbers of unique survey respondents. This model assumes a single stage of equal-probability cluster sampling and all members counted once. Sampling weights, stratification, finite-population corrections and repeated respondents across clinics require a different design.

    5,20
    8,20
    12,20
    9,20
    6,20

For G clusters let Y and N be total events and respondents, and p = Y/N. Each cluster contributes a residual yᵢ − p nᵢ. The variance is G/(G−1) times the sum of squared residuals divided by N². This estimates the rate among respondents, with larger clusters contributing more observations. The interval applies the Student t critical value with G−1 degrees of freedom to the logit of p using SE/[p(1−p)], then transforms the endpoints back. The design effect divides the estimated variance by p(1−p)/N. The example gives p = 0.400, robust SE = 0.06124 and a design effect of 1.5625. Identical observed proportions in all clusters yield zero estimated variation and no interval. With few or highly unequal clusters the approximation deserves particular scrutiny.

## Paired binary change and correlation

Use one row in this order.

| Neither occasion | Follow-up only | Baseline only | Both occasions |
|---|---|---|---|
| 50 | 20 | 10 | 40 |

    50,20,10,40

Use the same event definition at both times. Restrict inputs to independent complete pairs. The example gives a change in proportion of 0.08333 or 8.33 percentage points and within-pair φ = 0.5071. Baseline and follow-up rates have Wilson intervals. If b and c are follow-up-only and baseline-only counts and n is the number of pairs, the change estimate is (b−c)/n. The change interval uses the sample standard deviation of individual differences divided by √n, a t critical value with n−1 degrees of freedom and the logical bounds [−1, 1].

For correlation φ, standardize each binary variable using its empirical population moment to obtain X and Y. The influence value for each possible pair is XY − φ(X²+Y²)/2. The sum of squared influence values across all pairs divided by n² estimates the variance. The 95% normal interval uses the Fisher transformation with derivative 1/(1−φ²) and the inverse hyperbolic transformation back to correlation. This approximate interval quantifies association. For directional discordance use the exact paired binary test separately. Report exclusions from pairing and possible changes in who responded.

## Trend across ordered groups

Enter events and total in each of three to 100 independent groups. Prespecify an ordered contextual variable such as travel time to a service. Never assign ranks to gender identities. The procedure assigns equally spaced integer scores in input order. Choose a different method when physical distances between categories matter.

    10,50
    20,50
    30,50

Let sᵢ be the score and s̄ its respondent-weighted mean. The Cochran–Armitage statistic uses U = Σ(sᵢ−s̄)yᵢ and D = Σnᵢ(sᵢ−s̄)². Conditional on the margins, the null variance is Y(N−Y)D/[N(N−1)]. The two-sided normal approximation gives z = 4.0689 for this example. Each expected cell must reach five. The slope is 100U/D in percentage points per step. Its variance uses independent estimated event-count variances yᵢ(nᵢ−yᵢ)/(nᵢ−1) weighted by [100(sᵢ−s̄)/D]². The example slope is 20 percentage points. A non-monotone pattern may be missed, so inspect the group rates too.

## Slope and relative indices of inequality

Use the same input as the trend procedure, with rows ordered from the low to the high end of a contextual exposure. Both orientation and outcome definition determine the sign. Choose ordering with community partners and document the rationale. Never treat identity categories as a hierarchy.

Rank each group at (number in earlier rows + half its own size)/N. These fractional midpoints are also called ridit scores. A grouped binomial logistic model fits a linear effect of rank on the log odds. It predicts event probabilities p₀ and p₁ at ranks 0 and 1. SII = 100(p₁−p₀) percentage points and RII = p₁/p₀. The shared example gives SII = 56.331 points and RII = 4.9453. These two estimated endpoints extrapolate beyond the observed midpoints. They describe a fitted gradient across the full distribution.

The covariance is the inverse binomial information matrix conditional on the observed group sizes. Endpoint intervals use the logit scale. The delta method uses gradients of the probability difference and the log probability ratio, including the covariance of the two predicted probabilities. The relative interval is exponentiated. All limits are approximate 95% model-based limits. Model instability or extreme extrapolation stops the calculation. Examine actual group rates alongside the fitted gradient.

## Equivalence of independent proportions

Enter one row with events A, total A, events B, total B and a prespecified absolute margin in fractions. Use independent groups on the same outcome and time scale.

    45,100,43,100,0.15

The observed difference d = pA − pB is 0.02. Compute two-sided 90% Wilson limits L and U for each proportion. The lower Newcombe limit subtracts √[(pA−LA)² + (UB−pB)²] from d. The upper limit adds √[(UA−pA)² + (pB−LB)²] to d. The example interval is approximately [−0.09433, 0.13359]. Each bound is also a one-sided 95% limit. Equivalence requires both strict comparisons with the prespecified margins. Here both boundaries lie inside ±0.15. Decide the margin with stakeholders before examining the counts. An inconclusive result leaves meaningful differences possible.

## Verification

The source package includes tests/test_survey_methods.py. Reference checks use individual paired and ranked synthetic observations, numerical differentiation of multinomial and logistic estimands, a separate score-equation solver and independent Wilson limits. The tests also cover changing the group order, zero cluster variance, exact equality to a decision threshold, ambiguous totals and small cells.

