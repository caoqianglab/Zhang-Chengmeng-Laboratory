# Study design and qualitative research

These two workspaces support community participation from setting priorities through the return of findings. The project begins blank. The people whose experiences shape the research determine how their identities and words are represented.

## Make decisions together

1. In **Study design → Partnership plan**, agree on decision rights with trans and gender-diverse partners. Record where partners have authority to revise or stop work. Include payment, accessibility, language, interpretation and authorship arrangements.
2. Record which community priority the project addresses, what evidence would be useful, who might be missing, which materials may be collected, who can access them and how findings will be returned. The progress indicator counts filled topics. A filled plan conveys no approval or endorsement.
3. In **Decision record**, add the stage, the substance of a concern, a response and its current status. A decision can remain open or deferred. Use a role or neutral label in place of a name. Changes to existing entries replace the text. Save project versions to preserve earlier decisions.
4. **Download plan** includes the project title, research question, all five topics and the decision record. Read it for confidentiality before sharing. Plan edits update the current session. Use **Save project** to retain them.

## Prepare an inclusive questionnaire

In **Survey builder**, type one item at a time. Choose multiple responses, one response, free text or a 1–5 rating. Supply one label per line for choices, or exactly two labels for the low and high endpoints of a rating. Reorder items using **Move up** and **Move down**. Existing question identifiers are retained across edits and reordering.

For a question about self-description, consult local partners on labels and translations. Multiple responses and a write-in line are available together. All questions are optional. A blank response remains distinct from an explicit choice to decline. Keep these states separate during analysis. Include a purpose for any item you flag as sensitive. Avoid assuming that identity determines pronouns, anatomy, care preferences or past experiences.

- **Survey HTML** exports a blank, printable draft. Open it locally in a browser and use Print or Save as PDF. The draft sends no responses and contains no investigator rationale. Review the project title before distribution.
- **Codebook CSV** retains the stable item identifier, order, prompt, response format, JSON list of labels, self-description flag, optional status, decline label, sensitivity and purpose. The scale labels describe 1 and 5 in that order.
- **Language review** checks the questions and choices, plus an optional scratchpad. It flags a short, fixed vocabulary of possible concerns, including compulsory disclosure, identity assumptions and direct identifiers. It leaves the text intact. Review context with partners, especially when using local languages or first-person terms. Scratchpad text stays out of the saved project. Removing a flagged word does not establish validity.

These tools prepare draft instruments. Test comprehension and acceptability with the people who will use them. For background on the distinction between constructs, see [National Academies, Measuring Sex, Gender Identity, and Sexual Orientation](https://doi.org/10.17226/26424).

## Import excerpts responsibly

Use **Qualitative lab → Excerpts**. Review each passage for identifying details, including combinations of dates, places and rare events, before bringing it into the project. Use a neutral source code that cannot by itself identify a person. Confirm permission for the intended analysis.

- Enter one passage, paste one excerpt per line or choose a UTF-8 CSV or TSV file. Download **CSV template** for the exact headers. Use a required `text` column and an optional `source` column. Put commas, double quotes and embedded line breaks inside properly quoted CSV fields. Additional columns are ignored.
- Each row or passage becomes one coding unit. Blank passages and exact duplicate text with the same source code, after trimming outer whitespace, are skipped. Repeated words from distinct sources should have different neutral source codes. Use a file under 10 MB, up to 5,000 excerpts per project, 40,000 characters per passage and 120 per source code.
- Bulk import always marks passages **Internal analysis only**. For an approved verbatim quotation, select the passage in **Coding desk**, choose **Edit**, review the permission setting and confirm authorization. To revoke it, edit the passage and return the setting to internal use.
- Changing the passage, input mode, file or source resets quotation permission to internal use. Confirm permission again after your final edit. The importer rejects broken CSV quoting, malformed rows, missing headers and invalid text encoding before adding any passage. The quotation download contains just the authorized passages. Even an authorized quotation can be searchable or recognizable. Recheck the scope of permission and current disclosure risk for each use. Revocation affects future downloads. Manage prior copies separately.
- The project file includes internal passages, source codes, assignments, memos and reflections. Store it confidentially. Plain CSV and text exports can disclose sensitive details through notes, code names, small cells or finding titles. Apply a separate disclosure review before distribution. These two workspaces make no network requests to model providers.

## Code and compare readings

Create codes in **Codebook**. Each code has a label, a theme and a definition with inclusion and exclusion criteria. Use one theme spelling consistently. The codebook CSV contains the definitions without excerpts. Adding, changing or deleting a code returns completed reviews to draft status. Existing selections are preserved for surviving codes and need confirmation again. Changing an excerpt’s text or source clears its coding and associated memos after confirmation.

In **Coding desk**, select the active reviewer and excerpt, apply zero or more codes and add a memo if useful. Choose **Confirm review**. An empty set needs explicit confirmation. A changed selection becomes a draft. **Undo selection changes** restores the previous confirmed set until you confirm a replacement, change the codebook or revise the passage. Coder memo edits are independent of selection changes. Assignments with missing or duplicate code identifiers are excluded from confirmed reviews. Only confirmed reviews enter counts. The two roles share local storage in the same project, with one role’s controls visible at a time. Arrange independent passes before looking at disagreements. Role selection is a convenience and provides no access control. For a study requiring separate protected files or formal masking, plan that workflow independently.

In **Agreement**, compare the same units after both reviews are complete. For each code, let a be both positive, b A only, c B only, d neither, and n = a + b + c + d. Unreviewed units are excluded. Confirmed empty assignments contribute negative decisions.

- Observed agreement is (a + d) / n.
- Expected agreement is [(a + b)(a + c) + (c + d)(b + d)] / n².
- Cohen’s κ is (observed − expected) / (1 − expected). It is undefined for expected agreement of one. The display also counts exact matches of the complete code sets across the reviewed pairs.

The unit is an excerpt. Several excerpts may come from one source, and codes can overlap. Review the full four-cell table alongside κ. Agreement describes coding consistency under this codebook. It does not certify an interpretation or require consensus. Open a disagreement to read both memos and record a shared interpretation without overwriting the two assignments. See [Cohen, A coefficient of agreement for nominal scales](https://doi.org/10.1177/001316446002000104).

## Integrate evidence without losing differences

In **Joint display**, each theme counts an excerpt at most once per reviewer, regardless of how many of its codes apply. **Both** requires a positive code in that theme from each reviewer. The two codes can differ. **Either** is their union and includes singly reviewed positives. The CSV includes the number of completed reviews for each reader. Counts describe passages rather than population prevalence.

To connect evidence, save a quantitative or literature result to **Findings**, then select an observed theme and that finding. Record convergence, complementarity, divergence or an unresolved relationship and a short aggregate interpretation. Consider time, sampling and unequal access when accounting for a difference. Avoid inserting participant quotations into the interpretation field. The joint CSV includes the theme, positive passage count, current finding title, relationship and interpretation. Check linked evidence again after any recoding, theme name change or finding edit. A one-to-one rename of the last code’s theme carries its links to the new name. Removing or merging the final code detaches links for explicit review. Reusing the name does not reconnect them. The CSV marks unresolved links as **Needs review** and counts for unavailable themes as **Unavailable**.

## Verify the workflow

On a Windows development machine with Node.js, Playwright and an installed browser, start an isolated local instance. Use its local URL as the first argument to `node tests/voices.spec.cjs`. Set `VOICES_BROWSER` to `msedge` for Edge. The test creates temporary synthetic records in a fresh browser context. It exercises project edits, responsive widths, involuntary disclosure prompts, coded review counts, quotation scope and mixed-methods links. A four-row coding fixture produces 75% observed agreement and κ = 0.5 for one code, and undefined κ for a constant code. No study data are needed. Run `node tests/voices.integrity.cjs` to check malformed input, permission changes, draft restoration and link edits in an offline synthetic page.

