# Evidence review in Zhang Chengmeng's Laboratory

Start from a question that names the population, setting, outcome or experience, and intended use. Involve community partners in deciding which evidence counts, which terms are useful in local languages and how to report studies that grouped participants together.

## Collect references

1. Open **Literature → Discover**. Enter keywords, an article title or a DOI such as `10.xxxx/suffix`. Use a DOI on its own. Queries and year limits go to the selected indexes. Keep personal details and unpublished quotations out of search terms.
2. Choose **Europe PMC** for biomedical literature, fielded queries and optional open-access filtering. For example, `TITLE_ABS:("transgender" OR "nonbinary") AND TITLE_ABS:"primary care"` combines a population vocabulary with a setting. Try local-language synonyms in separate searches. Read the [Europe PMC syntax guide](https://europepmc.org/searchsyntax) before combining fields.
3. Choose **Crossref** for bibliographic keyword matches across disciplines, including law and social science. Its search ranking differs from Europe PMC, and some records contain citation metadata alone. For a search across **both indexes**, use plain terms or one DOI. Queries run independently. A failed source is identified alongside the results from the other.
4. Choose **Search & add**. The first 10, 20, 50 or 100 records per index enter the library. Hit counts are provider estimates before deduplication. Do not sum the two estimates as unique references. A combined query can return the same record twice. Record counts reflect what was actually retrieved. With Europe PMC alone, **Retrieve next page** uses the index continuation token for the same query. Each page has a separate log entry. Crossref and joint queries retrieve the first page. A page token is held only while the session stays open. Europe PMC uses publication year. Crossref keyword filters use publication date and displayed years use issued metadata. Records without a compatible year may be absent when filters apply.
5. Open **Search log** to reload a query or export a dated CSV. It contains search terms, limits, source responses, newly assigned IDs and matched IDs. A new query or repeated import enriches matching records without resetting decisions. Index content and ranking can change. Save the project to preserve the actual records reviewed.

For a comprehensive search, retrieve full result sets in each source database and import the exported bibliographies. Include regional databases, community publications or policy reports where relevant. The first page of ranked results alone does not establish complete coverage.

## Import and match

**Literature → Import** accepts UTF-8 RIS, common BibTeX, CSV, TSV and a single readable PDF. Paste a bibliography or choose a file. The local importer accepts up to 3,000 records per bibliography and 8 million text characters. A tabular file should include a `Title` column. Useful optional columns are `Authors`, `Year`, `Journal`, `DOI`, `Abstract`, `Language`, `PMID`, `PMCID` and `URL`. Authors separated with semicolons export as distinct RIS names. Review imported nonstandard BibTeX macros and author strings. Records without a title are counted as skipped.

A DOI resolver URL is decoded before matching. The index response must carry the requested DOI. Values such as `N/A` or `0` in a PMID column are treated as missing. A matching DOI, PMID or PMCID links incoming metadata to a stored record when the other comparable identifiers agree. Conflicting identifiers or several plausible matches leave a separate pending record with a warning. Check the source before combining records. Without an identifier match, the importer checks the same year and an identical normalized title of at least 12 letters or digits. The title rule keeps records apart if both have different values for the same identifier type. Punctuation, whitespace, case and Unicode compatibility forms are normalized in this comparison. Original titles remain visible. Check matched IDs against the original bibliography for translated titles, updates or misleading identifier reuse. Keep distinct publications of one study as separate citations and assign the same **Shared study ID** during extraction. A notice appears for repeated study IDs to flag potential sample overlap.

Use **Export RIS** for the currently filtered references. This citation export omits decisions and annotations. The saved project retains extractable text and the audit history.

## Screen and extract

- Select **Review** on a citation or open **Evidence review**. Filter by decision or search across metadata, abstracts and extraction fields. **Next pending** keeps the active text filter. Clearing a required exclusion reason reopens the record and refreshes the available queue. Use the record selector or arrows to move between records. **Include** marks eligible evidence. **Revisit** keeps an unresolved item in view. **Exclude** requires a reason. Removing an exclusion reason reopens the decision. Use **Reset** to return to pending. Deleting a record removes its passages and extraction from the project. Retrieval history and previously pinned notebook entries remain.
- Check bibliographic details, dates and any available editorial notices against the original publication. The notice display uses selected publication types, title terms and Crossref update metadata. A missing flag cannot certify editorial status. **Citation details** lets you edit metadata. Confirm those edits with **Update citation**.
- From **Source reader**, click **Load full text** for an eligible Europe PMC record. That request sends the PMCID. Published abstracts remain accessible when supplied by a provider. Text retrieval reads available body paragraphs and structured tables. The reader checks a supplied DOI and the PMCID when the source provides these identifiers. Open the source link for the authoritative version. Check image-only tables, figures, references and supplementary files directly.
- For an accessible local article, use **Attach PDF** on the matching record. Direct PDF import creates a separate record. The local parser reads text from up to 120 pages in a non-encrypted file of at most 12 MB. Scans require external OCR. Multi-column text may appear in the wrong order. The reader retains up to 650 segments and 480,000 text characters per article. A partial-text indicator marks an exceeded segment, character or page limit.
- Search within the reader by text or anchor, select contiguous text and choose **Save excerpt**. **Locate excerpt** returns to the matching passage and highlights the saved text. Without a selection, a segment of up to 1,200 characters can be captured. Each record keeps a single primary excerpt. The check compares the saved text and its abstract, article paragraph, formatted table row or PDF page anchor inside the imported text. Verify wording, figures and context against the publication. The anchor is local to this extraction. Replacing a source, changing an abstract or clearing the text can invalidate the match.
- Record eligibility, participant-reported terms, context and community roles separately. If participants and authors use different terminology, attribute each explicitly. Leave absent details blank rather than inferring identity, anatomy or a participant's views. Report observed outcomes with time points and denominators. Document alternative interpretations and missing perspectives. **Pin finding** copies an included finding and citation to the notebook as a snapshot. The citation ID links the pin to the record. The source excerpt stays in the review record.

## Import an article from local JATS XML

For a record with a PMCID, choose **Evidence review → Attach JATS XML** and select an authorized UTF-8 article file up to 12 MB. A matching PMCID or DOI in the article metadata is required. If the source and citation contain conflicting identifiers, import stops before replacing the stored text. A successfully attached source is labelled **Local JATS XML**. The full-text reader, structured tables and source mapping use the same parser as online retrieval. This action sends the XML to the local application process. It does not contact an online index.

## Check tabular evidence

For an open article, search for `Table 2` or a row label. Each structured table follows the body paragraphs. The locator specifies the PMCID, table sequence, printed label where needed, grid number for split tables, and the row within that grid. An XML table may continue in several grids. The reader expands row spans, displays a merged value once across its columns, assembles nested column headings and carries the first grid’s group headings into same-width grids with repeated units. A full-width heading supplies section context for the following rows. The parser also recognises the return to the left margin after rows indented with typographic spaces. Verify this display against the article, especially when a table changes denominators or units between grids.

A rendered row repeats headers alongside the original values. A slash separates header levels, a vertical line separates cells, and ∅ marks an empty cell. The reader preserves decimal punctuation. A formatted row is a transcription for checking the data. For a direct quotation, consult the published source. Read the caption, denominator rows and footnotes before interpreting percentages. A warning identifies a missing or oversized grid. The same size limits apply to table and prose segments.

Loading or clearing source text, changing citation details, or changing an excerpt marks linked findings for another review. Search history records a partial retrieval warning when one of two providers fails. A successful empty response is recorded as zero matches.

## Export source cells

After loading an open article, choose **Source reader → Source table cells**. Select all available grids in this article, a single table or one of its grids. **Table CSV** downloads one line per physical body or footer cell. This includes empty cells and full-width group headings. Column headings appear alongside each value. For example, a row containing a label and a single value spanning two columns contributes two CSV lines. The value has `colspan=2`. Never count a merged value twice.

The reader builds the CSV from XML elements. A literal vertical bar, equals sign, comma or quotation mark in a field remains part of that field. A PDF, image-only table, table with no readable data, ambiguous spans or a grid cut off by the reader’s length limit cannot produce a complete cell export. When a partial article contains complete grids, the selector offers those grids and displays a warning. An older project may require reloading the open article. Saving the project preserves the structured cells. **Clear text** or attaching a replacement PDF removes them.

| Columns | Interpretation |
| --- | --- |
| `pmcid`, `doi` | Article identifiers. DOI comes from article metadata when supplied, otherwise from the matched citation when available. |
| `table`, `table_label`, `table_id`, `caption`, `grid` | Table and grid numbers follow XML order and start at 1. The printed label and XML identifier can differ from this sequence. |
| `row`, `source_row`, `locator` | Reader row number, XML row number counting headers within this grid, and a search string for the reader. Both row numbers start at 1. |
| `row_kind`, `section`, `row_label` | Data, group heading or footer. Section context follows the full-width heading. The row label is the first column as displayed, including a label carried from a preceding row. Check any inferred sections against the published layout. |
| `column`, `column_header`, `rowspan`, `colspan` | First occupied column, counting from 1 after spans are expanded. Spans give the covered height and width. A merged value may cover more than one header. |
| `header_origin` | `current` uses this grid’s headings. `grid 1 + current` uses inherited group context. `position` identifies a column by position. Full-width group headings have no column header. |
| `value`, `raw_text` | Reader text with normalised spacing, and the XML cell’s concatenated text content with source spacing. Inline style tags are removed. Superscript characters can be footnotes, so check the printed table before interpreting them as digits. Empty cells have empty fields. |
| `escaped_fields` | A space-separated list of fields with a protective leading apostrophe. When using a plain-text parser, remove one apostrophe from each listed field to recover its original content. Keep the protective prefix for spreadsheet use. |

The download uses UTF-8 with a byte order mark and CSV quoting. Use a spreadsheet’s **Import from text/CSV** function and choose text columns. This preserves decimal punctuation, leading zeroes, signs, percentages and identifiers. Compare the original cell, header, sample denominator and table notes before using a number in analysis. Check licensing terms before sharing article text.

## Export and privacy

**Evidence matrix** exports all current records, decisions, excerpts, appraisal, reviewer notes and source checks, regardless of filters. **Flow CSV** records retrieved and matched counts, current decision totals and reasons for exclusion. These are counts of citations. Check shared study IDs, later removals and unrecorded searches before converting them into a study flow diagram. A duplicate match is a record event, not necessarily an independent publication.

The application reads imported files locally. **Save project** persists the library, queries, passages, extracts and notes. Protect projects containing quotations or unpublished material. Exports can include sensitive notes, so inspect them before sharing. Follow permissions for article text. Never infer demographic attributes from names, appearance or model predictions.

## Reproducible checks

From the distribution source root with Python and pypdf installed, use PowerShell.

```powershell
$env:PYTHONPATH = (Join-Path $PWD 'app')
python -B -m unittest discover -s tests -p "test_library*.py" -v
```

### Compare reported totals

In **Evidence review**, expand **Check totals** under a structured source. Choose the table and grid, the reported total and two mutually exclusive count columns. Verify that the two groups cover the total and that the numbers are unweighted. Select **Compare counts**. The comparison preserves the source text, separates skipped rows from matched rows and reports each mismatch with both its data-row and XML-row locations. Changing a column resets confirmation. Review contextual definitions and missing responses before choosing any analytic subset. The [Canada example](../validation/canada/README.md) shows the complete calculation.

### Offline checks

With Playwright and Microsoft Edge installed, `node tests/library-detail.cjs` checks the download in a local browser fixture. The fixture covers query preparation, screening, physical cell counts, merged labels, quoted text, formula protection and clearing the loaded source.

The tests include independent failures for each index, nested table spans, multiple grids and an optional source XML check. If Node.js is installed, a browser-code test checks conflicts between citation identifiers. The tests construct a two-page PDF locally and check citation parsing, multilingual fields, rejected inputs, year filters, notice preservation, partial source failure, source anchors and extraction limits. Online requests in these unit tests use fixed substitutes to keep outcomes independent of provider availability. The [Europe PMC API](https://europepmc.org/RestfulWebService) and [Crossref API](https://www.crossref.org/documentation/retrieve-metadata/rest-api/) are the live search services.

