# Response audit

Use this page to describe a select-all-that-apply item without assigning mutually exclusive identity groups. Ask respondents how they describe themselves, keep language local and optional, and confirm with partners what can be shared.

## Prepare and run

1. Use a de-identified UTF-8 CSV or TSV with unique headers, one row per respondent and a single response field containing all choices for the item. Remove names, contacts and identifying narrative text first. Use an empty cell for a recorded blank. In one-column files, a blank line after the header is a blank response. A final line ending alone does not add a response. Empty lines in multi-column files are skipped. Use explicit blank cells to preserve a row.
2. Select the **Column separator**, then **Choose file** or **Read pasted table**. Use standard CSV quoting if the column separator appears inside a cell. The maximum is 10 MB, 100,000 rows and 1.5 million cells.
3. Select the **Response field** and enter the exact separator between choices, such as a semicolon or vertical bar. Choose a separator that never occurs in a label. Spelling and case remain distinct. Only outer spaces are trimmed. The audit permits up to 24 choices per respondent and 120 different labels per run.
4. Enter one exact code per line for **Declined**, **Blank** and **Not asked** as appropriate. Empty cells are always blank. Every unmarked nonempty value counts as a response. A status code mixed with any choice stops the audit for review. Repeated choices in the same row count once.
5. Select the optional alternative base if useful. Set the minimum cell size from 5 to 500, confirm the response structure and choose **Run audit**. Changing settings clears prior results.

## Read the denominators

Eligible rows include answered rows, explicit declines and blanks. Not-asked rows stay outside this denominator. The alternative removes explicit declines but keeps blanks. Answered rows contain at least one valid selection. Selections are counted once per row per option. A multiple response contains at least two distinct selections.

For each option, the numerator is its distinct respondent count. Dividing by answered or eligible rows gives a respondent percentage. Dividing by selections gives a share of all selections. Respondent percentages can sum to more than 100%. Off-diagonal matrix cells count joint selections. Diagonal cells count all respondents selecting the option. No inference about unselected terms is made.

## Disclosure review

A response and its complement among answered rows must each meet the minimum. Remaining options are considered in descending frequency, with ties broken by first appearance. An option is withheld if its pairing with any retained option exposes a small cell for both, first only, second only or neither. With exactly two different labels in the entire answered sample, the neither cell is zero by construction. Each observed combination of the retained labels must also reach the minimum. For example, the total number of answered rows and all single and pair counts can reveal a rare three-way overlap through inclusion–exclusion. The audit withholds the option that would expose that split. Hidden options and their counts stay out of the table and matrix. This ordering is a display rule, never a ranking of importance.

When an option is withheld or the single/multiple split contains a small cell, selection totals and multiple-response rates are withheld together. A positive nonresponse count below the minimum hides the complete nonresponse breakdown, total submitted, eligible and alternative denominators. These checks protect selected margins within a single display. Rare combinations, comparisons across repeated runs and outside information can still reveal information. Review each intended release with community partners.

Only **Show wording locally** reveals retained response wording. CSV downloads use temporary aliases even if wording is visible. **Pin summary** transfers aggregate counts and suppression information to Findings without labels or file details. The audit runs in the browser. Changing pages clears its table and results. Keep the original input, code definitions and extraction settings under separate access controls for reproducibility.

## Independent synthetic check

Run `node tests/identity.test.cjs` in the project directory. The fixture uses six copies of each nonempty subset of three synthetic tokens and six each of blank, decline and not-asked rows. Expected counts are 60 received, 54 eligible, 48 in the alternative base, 42 answered, 24 multiple and 72 selections. Each option receives 24 selections and each off-diagonal count is 12. The test also covers invalid code combinations, hidden margins and malformed CSV.

