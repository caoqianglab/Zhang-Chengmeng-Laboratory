# Unmet demand on two denominators

A survey may ask about one service at a time and offer separate options for people who have received the service and people who want it and have yet to receive it. The definition of unmet demand in that item excludes receipt. Someone who has received a service may still have needs the question does not capture.

Open **Paired reports** and choose **Unmet and received are separate options** for this type of question. Use **Two answers can overlap** for two questions on which both answers can be affirmative.

## Reading the table

1. Record who could answer the item, how the responses were summarised, the period, the survey and the source location. Retain the terms people use for themselves. Different services may be relevant to different people.
2. Check the source definition of demand. Use this calculator if the category for unmet demand and the categories for service use are mutually exclusive and together cover the reported demand. Other responses may include uncertainty or no current demand. Never treat a skipped item as an indication that someone did not want a service.
3. Enter percentages on the same base within each service. Match the printed precision. The inputs refer to all valid item responses. A percentage already conditional on demand is a separate check.
4. Select one source of information below. For two items, confirm that eligibility, reference period and weighting are comparable. Some people can answer both items. The contrasts are descriptive comparisons of two published tables.
5. Check disclosure permissions. Do not supply personal records, small identifiable groups or a withheld response. The workbench accepts a public upper or lower bound on a receipt category, such as `<1`. It treats that threshold as a limit and does not estimate the number of people behind the label.
6. Select **Compare denominators**. Save a draft to review in Findings, or download a text brief or a CSV. A change in the inputs clears the displayed interpretation. An earlier saved draft remains a snapshot.

## How was the total obtained?

* **Unmet demand and an independent total** uses a total calculated from the original data and rounded separately. Both expressed percentages must use the same item base.
* **Unmet demand and receipt categories** calculates the range for total demand from the parts. Use this option if the printed total was formed by adding rounded numbers or if its origin is uncertain. Use one combined receipt figure or two disjoint categories, never a combined figure together with its parts.
* **All categories and an independent total** uses every constraint together and shows the result without the printed total. This separates the information in the categories from information contributed by a separately rounded total.

An independent total here means a separate calculation from the source data. No statistical independence between the total and the categories is assumed.

## A worked example

Suppose that 48% of valid item responses describe unmet demand for service A, and 32% describe receipt. For a second service the corresponding percentages are 30% and 5%. These illustrative numbers refer to two services with the same eligibility rules.

| Service | Unmet among item responses | Received | Demand | Unmet among demand |
|---|---:|---:|---:|---:|
| A | 48% | 32% | 80% | 60.00% |
| B | 30% | 5% | 35% | 85.71% |

If the inputs are exact, service A has a higher share of unmet demand among all responses. Among those reporting demand, service B has a higher share still awaiting access. Choosing whole-percentage rounding and using the categories alone preserves both signs. Try it first with one service and then with both.

This difference concerns the questions answered by the two denominators. It cannot rank services by clinical importance. Work with the people concerned to decide which measure is useful, how to describe it and which additional information is needed.

## Calculation

Let U denote the unmet category, R the combined receipt categories and D the demand category, all on the scale from zero to one. The source definition gives D = U + R. The two measures are U and U/D. Each rounded value contributes an interval of half a reporting unit on either side, restricted to the range from zero to one. Receipt intervals from separate categories add. A published one-sided inequality is treated as open at its threshold during consistency checks. Displayed limits use the closure.

If the original bands are [a,b], [c,f] and [l,h] for U, R and D, respectively, the possible U values lie in [max(a,l−f), min(b,h−c)] and the possible R values lie in [max(c,l−b), min(f,h−a)]. The lowest U can occur with the highest compatible R and conversely. The resulting ratios give the extreme U/D values. An impossible table is rejected. If demand can be zero the calculator withholds that ratio.

For each measure the smallest contrast is the lower endpoint for A minus the upper endpoint for B. The largest is the upper endpoint for A minus the lower endpoint for B. An order reversal is reported only if both contrasts exclude zero on opposite sides. These ranges concern the numbers a rounded table permits. A population comparison needs separate information about sampling and covariance.
