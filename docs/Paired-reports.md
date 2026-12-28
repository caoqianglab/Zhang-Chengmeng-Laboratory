# Paired reports of care and barriers

A respondent can have contact with a service and encounter a barrier to care during the same period. Recording one event as the inverse of the other erases that experience. **Paired reports** examines the two answers together. The module works with aggregate results and keeps the terms people use to describe themselves.

If a survey defines unmet demand as a mutually exclusive response alongside service use, follow the [guide to separate categories](Demand.md). For questions where both reports are possible, use the steps below.

## Before entering values

1. Check that both items were asked, each could independently receive a yes, and the reference period is shared. A follow-up asked exclusively of people who had no contact does not meet this condition.
2. Restrict each group to the same people with valid answers to both questions. Exclude skipped, declined, unasked and unknown answers from this particular analysis. Document the exclusions in the research record. If the bases differ, obtain the common-base tabulation or use the weight limits described below.
3. Choose neutral labels from the source or agree them with participants. An answer to a single identity question describes that answer. Never assign an identity from other fields. Run overlapping groups separately.
4. Check permissions, actual cell support, disclosure risks and earlier exports. A weighted share cannot tell the software the underlying number of respondents. If pooling would obscure experiences or reveal a small group, pause to agree a safer description.

## Check the base

If the margins were calculated separately from a single response file, select **Separate tabulations from one file**. Enter the number of people with valid answers to each item and the number with both valid, using unweighted counts. All three numbers must agree. For example, two items with 100 valid answers each may have 96 respondents in common. Calculate both margins again on those 96 before proceeding. Confirm the weights and period separately. The check relies on correct counts from the same file. A published table that lacks this information cannot establish a common base by itself.

## If only separate weighted rates are available

Select **Percentages**, then **Different bases**. Use a single source file and the same person weights for both items. For each item, divide the total weight of all valid pairs by the total weight of valid answers to that item. Enter that percentage or a known lower limit. Round down when needed. A proportion based on head counts is inappropriate when weights vary. Never guess a limit from two printed sample sizes. Keep reported precision separate from the precision of the lower limits.

For example, suppose that 30% of valid answers report a barrier, and records with both answers retain at least 90% of the weight for that item. Treat 30% as exact. If every record outside the paired set reported a barrier, the paired proportion could be as low as (30 − 10)/90. If none did, it could reach 30/90. The result is 22.22% to 33.33%. The example is illustrative.

More generally, let [a, b] be the interval consistent with the printed proportion and t the positive lower limit on the weight fraction retained, all on a 0–1 scale. The weighted rate is a mixture of the paired and remaining rates. The paired rate lies between max(0, 1 − (1 − a)/t) and min(1, b/t). The workspace applies this calculation to each rate, then uses the two derived intervals. It never combines percentages on different bases as if they were directly comparable. These are continuous weighted ranges. Do not enter a joint event percentage on one of the two original bases.

## If one further tabulation is possible

Choose the measure before comparing requests. With exact margins for two disjoint groups, the width of a difference is the sum of the two within-group widths. Supplying an exact overlap fixes the selected measure for that group, provided the denominator is positive. If the two requests have equal cost and are both permitted, the larger within-group width tells you which request would narrow the contrast more. This comparison uses the margins alone even if you have entered the overlaps as a check. It does not predict a direction or reduce sampling uncertainty. For rounded inputs, use the section below. The comparison is omitted when the percentages come from different item bases.

### If the reply is also rounded

Choose a common precision for the two margins and the potential joint reply. For each group the application calculates the largest width that could remain after any compatible reply. If one group's current width is W and its largest residual width is M, a request to that group removes at least W − M points. For a difference between two disjoint groups, the other group's width is unchanged. Compare the two guaranteed reductions. The larger one minimises the worst possible width. The result can differ from selecting the group whose initial range is wider. An actual response can give a narrower interval than this upper limit.

For a teaching example, enter whole percentages, with both margins 35 in A and both margins 12 in B. Leave both joint percentages blank. Select **Barrier among those reporting either event**. The two groups' initial widths are 50.71 and 52.08 points. The widest remaining difference is 57.56 points after asking for A or 65.53 after asking for B. The A request therefore provides the stronger guarantee. This conclusion uses no joint data or identity labels.

On the common rounding grid, it suffices to check the bin at the smaller reported margin and its immediate predecessor, where feasible. Earlier bins have weakly increasing widths for each of the six measures that depend on overlap. Bins above the smaller displayed margin can touch its bin at an endpoint under the closed tie convention. The numerical checks cover boundary percentages, possible empty denominators and swapping the two groups.

### Two questions on a fixed reporting base

Among people reporting a barrier or contact, three disjoint categories are possible. People may report a barrier alone, both events, or contact alone. With a known joint count H and margins U and R, divide U, U − H and H by the same total U + R − H to see the full barrier share, the share without contact and the difference. The last two shares sum to the first in a complete table. In a partially reported table their extreme values can occur at different overlaps. Do not add separate interval endpoints. When using replicate weights, compute the difference inside each replicate to preserve the dependence between the two estimators.

Small groups and sensitive intersections deserve particular care. Prefer a directly calculated contrast or a broader interval if releasing the overlap would compromise confidentiality. No recommendation overrides a participant agreement, a data steward’s decision or a suppression rule.

## Read a table

Open **Paired reports**, enter the wording, population, reference period and source, then choose one or two groups. Enter the barrier total **U**, contact total **R** and, if available, the overlap **H**. Each of U and R includes H. Leave H blank when unknown. A zero percentage explicitly records zero at the selected precision.

- **Counts** use whole, unweighted values with a common total. A reported joint table requires at least five observations in each of its four cells. With just margins, the two sides of each reported margin must reach five. This check cannot detect all risks of disclosure.
- **Percentages** must use the same weight basis and a 0–100 scale. Retain the published precision for all fields. If the source uses mixed precision, return to the underlying estimates. “Treat as exact” fixes the supplied values.
- **Household Pulse Survey replicates** accepts the full set of percentages followed by 80 ordered person-weight replicate summaries in CSV. Use the same records in every row. The first line is `replicate,u_a,r_a,h_a`. For two groups append `,u_b,r_b,h_b`. Number rows 0 through 80. Row 0 contains the full estimate. Do not include individual identifiers or person-level records. The variance calculation is specific to this design.

Confirm the shared base, permission to analyse the summaries and, where applicable, disjoint membership. Select **Examine overlap**. The measure menu switches the contrast between joint events, contact among barrier reports, barriers among people reporting either event and other outcomes. The comparison is always A minus B in percentage points. The zero line marks equality. The ranges change as overlap information is made available.

## An example to calculate by hand

Consider a teaching example with 100 paired answers in each of two groups.

| Group | Barrier reports | Contacts | Both |
| --- | ---: | ---: | ---: |
| A | 30 | 40 | 10 |
| B | 20 | 15 | 8 |

In A, 10 of the 30 people reporting a barrier also reported contact. A total of 60 people reported at least one event. Half of these 60 reported a barrier. In B the corresponding fraction is 20/27. With both overlaps available, A minus B is −24.07 percentage points. Without the two overlaps the difference could range from −57.14 to +17.86 points. Supplying just the A overlap already places the entire range below zero. A requested statistic can be useful even when a full cross-tabulation cannot be shared.

## What the limits mean

Write u, r and h for proportions with a common denominator. The four response shares are h, u − h, r − h and 1 − u − r + h. Nonnegative shares imply max(0, u + r − 1) ≤ h ≤ min(u, r). A margin printed at d decimal places in percent represents a closed interval extending half of 10^(−d) percentage points either way, clipped to the scale. Closed limits include boundary ties.

If u, r and h lie in [a,b], [c,d] and [e,f], the allowable overlap runs from max(e, a + c − 1, 0) to min(f, b, d). An omitted overlap uses [0,1]. For each fixed h, the barrier fraction among those reporting either event, u/(u + r − h), is smallest at the lowest feasible u and greatest feasible r. The reverse gives its upper limit. Both extrema increase or remain constant as h increases. Evaluating the two endpoints therefore includes all compatible tables. If a base can be empty the display marks that ratio unavailable. For separate groups the endpoint differences are lower A minus upper B, and upper A minus lower B. Equality, a determined direction and an unresolved order describe these tables.

**Sampling uncertainty** addresses a different question. For each of the 80 replicates the module calculates the entire statistic, including any subtraction of groups. It calculates the standard error as the square root of 4/80 times the sum of squared departures from the full value. A two-sided 95% normal interval is displayed separately. Its limits are untruncated. A missing replicate denominator prevents a corresponding standard error. Check the [Census Bureau design documentation](https://www2.census.gov/programs-surveys/demo/technical-documentation/hhp/Phase3-2_Source_and_Accuracy_Week%2035.pdf) before use.

## Share one finding

Save the result as a draft snapshot in **Findings**. Inspect the source, record exclusions and complete the fields under **Share a finding with community readers**. State the question answered, who is included, how each figure was calculated, what the result means and how to raise a concern privately. Arrange a real route and response time with the people involved. Review and approve the entry. A later run creates a separate snapshot.

**Reports & audit** opens a community preview with each interpretation beside its context. Earlier projects remain readable. A statement without its required context stays in the research record until completed and reviewed. Editing linked evidence revokes the affected approvals. Review any copies you have already shared separately.

The optional response section can be returned privately, left blank or replaced by a conversation. No message is sent by the workbench. Word processors may add an editor name to properties or tracked changes. Inspect the file before sharing it or use a paper copy.
