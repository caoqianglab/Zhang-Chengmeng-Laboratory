# Zhang Chengmeng’s Laboratory · 张橙萌的实验室

**A research workspace for transgender and gender-diverse health on Windows and Linux**

| System | English edition | Simplified Chinese edition |
| --- | --- | --- |
| Windows · Intel or AMD 64-bit | [**English**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Windows-x64.zip) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Windows-x64.zip.sha256) | [**简体中文**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Windows-x64-zh-CN.zip) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Windows-x64-zh-CN.zip.sha256) |
| Linux · Intel or AMD 64-bit | [**English**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Linux-x86_64.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Linux-x86_64.tar.gz.sha256) | [**简体中文**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Linux-x86_64-zh-CN.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Linux-x86_64-zh-CN.tar.gz.sha256) |
| Linux · ARM 64-bit | [**English**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Linux-aarch64.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Linux-aarch64.tar.gz.sha256) | [**简体中文**](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Linux-aarch64-zh-CN.tar.gz) · [SHA-256](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Linux-aarch64-zh-CN.tar.gz.sha256) |

[Start on Linux](#start-on-linux) · [Worked study](validation/canada/README.md) · [Methods](docs/Methods.md) · [Source and verification](#verification-and-source) · [All downloads](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.7.0)

![Participatory research workflow from joint study planning through evidence review, analysis and the return of findings to communities.](figures/workflow.png)

Who had an opportunity to receive care? Who wanted it? Who answered the question? Each choice of denominator changes what a study can say about access. The distinction becomes particularly important when respondents may describe themselves in several ways, when survey tables combine counts with weighted estimates, or when a service was received without having been requested.

Zhang Chengmeng’s Laboratory brings these decisions into the same research record as the estimates they produce. A team can agree on a question with community partners, retrieve the published evidence, check the cells underlying an estimate, examine alternative interpretations and prepare separate reports for researchers and community readers. The statistical and qualitative workspaces run locally. **No account, model subscription or Python installation is required to use either portable edition.**

## Start with a study

1. Extract the entire folder. On Windows, open **Zhang Chengmeng's Laboratory.exe** or **张橙萌的实验室.exe**. Keep the Chinese launcher and its `zh-CN.txt` file together. On Linux, [start **ZCL**](#start-on-linux). The application opens a local workspace in the default browser. The accompanying **Guide.html** is an illustrated guide for offline reading. Both editions share a project format and a calculation engine. Changing editions preserves researchers’ own text, imported records and numerical results.
2. Choose **New study** to begin with an empty project. To explore a completed analysis, choose **Open** and select [Canada-public.prism](validation/canada/Canada-public.prism) in the `validation/canada` folder. It contains published aggregate counts and seven linked findings.
3. Select **Save project** before refreshing or closing the tab. Save a new `.prism` file after each substantive revision. Passphrase protection is selected by default. Keep the passphrase and the original statistical inputs separately.
4. Reopen a saved file with **Open**. When the session is complete, select **Local session** and stop the service. Each browser tab has its own working copy.

## Start on Linux

Run `uname -m` to identify your architecture. Download the matching archive and its SHA-256 file from the same cell above. For the [Simplified Chinese edition](tools/locale/README.zh-CN.md), append `-zh-CN` to the folder name in the first line. Open a terminal in your download directory and run

```sh
folder="ZCL-1.7.0-Linux-$(uname -m)"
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

The catalog contains **40 calculators** and six links to dedicated workspaces. The guides specify input order, assumptions and worked examples. Select **Load CSV or TSV** for a table, choosing **Skip the first line as a header** when appropriate. The [synthetic exercises](examples/README.md) cover paired measures, service access, meta-analysis and coding.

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

## Verification and source

The 1.7.0 source passes **265 Python tests**. Browser checks cover paired reports, project reopening, community outputs and changes to linked evidence. In the Canadian example, independent calculations check **304 table cells and 138 numerical values**. [Verification and replication instructions](validation/linux/README.md)

A [cross-platform test of version 1.6.1](validation/linux/README.md#what-travels-with-a-project) exercised two hosted models with synthetic study data in the Windows x64, Linux x86_64 and Linux aarch64 applications. All 24 requests met the expected checks for selected context, follow-up, clearing and reuse of an edited denominator.

The [Linux source archive](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Source.zip) includes the shared research engine and browser interface, the native launcher and the [build instructions](platforms/linux/README.md#from-a-source-checkout). For an isolated source installation with Python 3.11, run `sh platforms/linux/start-source.sh` in the extracted directory. The [Linux verification record](validation/linux/README.md) covers both architectures and project exchange with Windows.

To run from the [Windows source archive](https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/download/v1.7.0/ZCL-1.7.0-Source.zip), use Python 3.11 on Windows and open PowerShell in the extracted directory.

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

> caoqianglab. (2026). *Zhang Chengmeng’s Laboratory* (Version 1.7.0) [Computer software]. GitHub. https://github.com/caoqianglab/Zhang-Chengmeng-Laboratory/releases/tag/v1.7.0

---

<sub>Zhang Chengmeng (formerly Zhang Chengyue) was a trans woman and methodologist. She completed her doctorate in her early twenties, and died of leukaemia. This workbench was built by her husband and her group members in her memory, and carries her name.</sub>

<sub>张橙萌（原名张澄悦），跨性别女性、方法学家，二十岁出头获博士学位，后因白血病离世。她的丈夫和课题组成员为纪念她，共同创建了这个以她命名的工作台。</sub>
