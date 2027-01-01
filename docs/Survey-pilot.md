# Questionnaire pretesting with simulated profiles

[中文版](#中文使用指南) · [Profile design](Pilot-profiles.md) · [Model connections](Models-and-data.md)

A question about the privacy of a video appointment may assume that everyone who wants one can find a quiet room. A question about missed appointments may give someone who never booked a visit no way to answer. The pretest makes these assumptions easier to spot before a questionnaire reaches participants.

The workbench contains 200 fictional adult profiles with different circumstances in China. Some describe reliable support. Others describe family pressure, coercive attempts to change gender identity or confinement. The scenarios are written for questionnaire review. **All answers are synthetic.** Their distribution cannot establish a population estimate, consent, lived experience, reliability or validity in people. Keep a separate record of community review and any subsequent participant study.

## A first run

1. In **Profiles**, select a few contrasting profiles. For example, P001 shares a room, P006 shares a phone and P007 has reasons to approach counselling cautiously. Read the descriptions before selecting them and press **Apply selection**.
2. In **Questionnaire**, import a blank DOCX or XLSX. Check every item, response choice and skip instruction. The example below fits on one worksheet.
3. Use **Connect API key** at the top of the window. Select a provider, check the destination and enter the exact model ID. Local models require a running compatible server. In **Pretest**, review the outgoing prompt and estimated call count before approving the batch and selecting **Run pretest**.
4. In **Results**, compare the missing, declined and substantive responses. Inspect individual forms, download the ZIP and note the wording you plan to revise. Save the archive before closing the workbench.

### An example worksheet

Use one row per item. In the last column, separate choices with a vertical bar. Leave the choices cell empty for free text. The following example tests whether a form distinguishes access from privacy.

| ID | Question | Type | Options |
|---|---|---|---|
| 1 | In the past four weeks, did you try to arrange a video appointment? | single | Yes &#124; No &#124; Prefer not to answer |
| 2 | Answer only if Q1 is “Yes”. What made booking difficult? Select up to two options. | multi | Finding a private space &#124; Device access &#124; Cost &#124; Other &#124; No difficulty |
| 3 | Answer only if Q1 is “Yes”. How much control did you have over who could hear you? | scale | None &#124; A little &#124; Some &#124; A lot &#124; Full control &#124; Not applicable |
| 4 | What wording would make the previous questions easier to answer? | text | |

To try the same form in Word, copy the table as an editable table, or use numbered paragraphs with lettered choices on separate lines. In Excel, alternatives include **Question**, **Type**, **Option A**, **Option B** and **Option C** as distinct columns. For a rating matrix, put **Question** in the first column and the ordered categories across the rest of the header row.

The example has one ordinal item. Review its category use and skip patterns. It has no multi-item scale to score. When a real instrument contains several items for one construct, give them the same construct label and verify every reverse-keyed item.

## 1. Profiles and sampling

Open a profile by selecting its name. Read the full biography without changing the draw. The previous and next controls follow the filtered list. Select profiles using their checkboxes. Family acceptance, financial independence, education and relationship status are available as filters and grouping fields. Maximum variation keeps the original six dimensions for continuity.

A profile identifier such as P006 always refers to a fictional scenario in the current profile revision. Review the [profile notes](Pilot-profiles.md) when choosing the range of circumstances to cover. Filters narrow the eligible frame. Multiple values within a field are alternatives, and different fields must all match. The fields are identity group, age band (18–24, 25–34, 35+), region, setting, support and recorded experience. An experience left unspecified in a sketch does not rule it out.

For a first pass, try a small manual set or a maximum-variation draw. For a comparison of wording, save the selected IDs and hold the sampling frame, instructions, model and scoring rules constant. The sampling seed is an integer from 0 to 4,294,967,295. It controls selection within the local frame. Repeating a model request may produce different wording or choices.

| Method | What to set and what it selects |
|---|---|
| Manual | Choose distinct eligible IDs. |
| All eligible profiles | Use **All 200** to clear the filters and include the full panel. |
| Simple random | Draw *n* distinct eligible profiles with equal probability. |
| Systematic | Order by ID or age, then take *n* evenly spaced positions from a random start. |
| Proportional stratification | Choose a grouping field. Divide *n* among strata in proportion to eligible counts. |
| Equal allocation | Distribute *n* as evenly as available stratum sizes allow. |
| Quota | Enter a nonnegative integer per eligible stratum. The sum determines the draw size. No stratum can exceed its available count. |
| Neyman allocation | Supply a nonnegative anticipated standard deviation for each stratum. Allocation is proportional to eligible count times that value. |
| Sequential weighted draw without replacement | Assign a size or weight per profile or stratum. Draw according to remaining weights and remove each selected profile. |
| Uniform sampling with replacement | Take *n* equal-probability draws. IDs can recur. |
| Weighted sampling with replacement | Take *n* draws using the supplied profile or stratum weights. IDs can recur. |
| Cluster | Choose a grouping field and a number of clusters. Include all profiles in the selected clusters. |
| Two-stage | Select clusters, then draw up to the requested count per cluster. |
| Maximum variation | Start with a random profile. Add profiles whose nearest selected neighbour differs on the most of the six fields. |
| Bernoulli | Set an inclusion probability greater than 0 and at most 1. Each eligible profile has a separate draw. A draw may be empty. |
| Snowball | Supply starting IDs and a fictional referral list. Traverse new links until the target or the reachable set is exhausted. |
| Convenience | Take the first *n* in frame order. Useful for a quick check of file parsing and model output. |

For methods with an editable JSON field, keep the field names shown by the interface. For example, with all three support categories eligible, `{"high":2,"mixed":3,"low":3}` assigns eight quota places. For a fictional referral graph, choose P001 as a starting ID and try `{"P001":["P006","P007"]}` with all three IDs eligible and a target of three.

Use a target size from 1 to 200 where applicable. For sampling without replacement, stay within the eligible pool. Positive weights range from 0.000001 to 1,000,000. A weight of zero excludes a unit, and at least one weight must be positive. A stratum weight in a weighted draw applies to each eligible member. For example, a weight of 2 on a group of five gives that group a total starting weight of 10.

The audit distinguishes draw order, repeated draws, distinct IDs and completed forms. A profile drawn three times receives **one** questionnaire. Analysis uses each returned profile once, without survey weights. No method here converts the profile library into a representative sample.

## 2. Questionnaire preparation

Use a **blank** local form with no participant information, contact details, credentials, links or embedded files. The parser extracts editable candidate questions. Keep the original blank file for comparison.

- Supported inputs are unencrypted DOCX and XLSX files up to **8 MiB**. Convert older DOC and XLS files first. Macros, external relationships and embedded objects are rejected. Scanned pages and pictures require transcription into editable text.
- Word import reads body paragraphs and tables. Excel import reads visible worksheets in workbook order. Hidden rows and columns and formula cells are skipped. Use literal text for all prompts and choices. The parser reads up to 64 visible worksheets, 256 columns and 60,000 cells. Package expansion limits also apply.
- Review 1–200 items. Each stem can contain up to 1,200 characters. Closed items need 2–50 distinct choices of up to 240 characters each. All stems and choices together can contain up to 65,000 characters. Use at most 1,000 characters in the shared instructions and 80 in a construct name.
- Confirm the type of each item. Single choice accepts one category, multiple choice accepts a set, ordinal scales use the displayed order and text accepts an open response. Confirm that response choices have not become questions or headings. Recheck all references to Q1, Q2 and later items after inserting or removing rows.
- Put the recall window and routing conditions in the relevant prompts. Refer to an earlier choice item by ID and quote the exact option label. Use a separate sentence for a choice limit, as in Q2. Use a single operator within a rule. For example, `Only if Q1 is "Yes" and Q2 includes "Video".` tests two conditions together. In `Only if Q1 is "Yes" or Q3 is "Unsure".` either match is sufficient. Use `includes` for a multiple-choice source. The workbench follows earlier branches across blocks. A structurally skipped question cannot open a later branch. Mixed operators, ambiguous references and free-form exclusions such as “none of the above” require manual review. Keep options to decline, self-describe or indicate that an item does not apply.
- Enable **option rotation** individually for single- or multiple-choice items. It balances starting positions across the selected profiles using the sample seed and item ID. Use it for unordered categories. Keep scales, ranked lists and references such as “the last two options” in fixed order. The same profile keeps its assigned order on retry.

## 3. Pretest and data handling

**Connect API key** opens the connection settings. Enter a key in the designated field, never in the questionnaire, model name or shared instructions. Check the host, provider policy and expected costs. A custom JSON connection must include both `{system}` and `{message}`. The pilot holds its key in memory for the batch. It clears the connection when the batch ends. You can also select **Clear connection** before running. Project and pretest exports omit the key. Close the application when finished. A provider may retain requests under its own policy.

Parsing and sampling run locally. Each approved request sends one fictional profile, shared directions, current questions, a reminder and that profile’s recent context. The original Office file and other profiles’ answers stay out of the request. The model is asked to respect each profile’s circumstances and disclosure boundaries.

**Context budget** offers 4K, 8K, 16K and 32K. The planner uses a conservative UTF-8 byte estimate and keeps up to 12 complete items in each block. It repeats the profile and directions and can bring earlier answers explicitly referenced by ID back into scope. If a question or its required context will not fit, shorten it or increase the budget within the model’s supported window.

**Concurrent profiles** sets a server-side ceiling of 1, 2, **4** (default), 8, 16, 24, 50, 100 or 200. Blocks for one profile run in order. Start with four and check provider rate limits, available memory and cost before increasing concurrency. Eight profiles and three blocks imply 24 initial calls regardless of concurrency. Additional calls can incur charges.

**Automatic checks and recovery.** After approval, the default allows up to two follow-up rounds at lower concurrency. Validated items are retained in memory. Recoverable transmission or format failures trigger requests for unresolved items. A rate-limit response (HTTP 429) prompts a wait before retrying. Authentication, permission or balance failures and a manual stop do not trigger automatic retries.

In each block, short single-choice items with rotated options or at least eight choices ask for the exact option text. Numeric, long, multiple-choice and scale items use numbered positions. Either representation must identify an unambiguous option. At larger context settings the model sees a longer history from this form. It cannot read another profile or an earlier run through this feature.

**DeepSeek.** In Preflight, choose lower variation (temperature 0.35, the interface default) or the provider default. The audit records the requested setting. Use the same setting across runs for built-in comparison. Each run starts with the same fictional present and no responses from previous runs. Repetition within a profile and similarity across profiles are separate quantities.

When eligibility is established and a model returns an unexplained blank, automatic recovery can request one clarification. A resolved opening condition in a separate sentence can be omitted from the eligible prompt. The source form retains the complete wording. The model may leave it blank again. Explicit opt-outs, coded omissions and unresolved routes do not prompt clarification. A final pass checks blanks that became eligible within a block or after format recovery. A remaining violation of a known branch or selection limit is held for recovery even on the last automatic pass. When a corrected response changes eligibility, the workbench checks dependent items in order, including branches opened by the repair. The report and `audit.reviewHistory` retain both the reason and the initial answer. Review the final value in the response sheet. Additional requests count toward usage.

A nonblank answer outside an explicit branch or a choice count outside explicit bounds can trigger a targeted recheck. The prior conflicting value and reason remain available for review. Voluntary blanks, refusals and naturally similar answers are never grounds for rewriting responses. The report distinguishes expected skips, answers outside the branch, eligible blanks and unresolved routes. Check the separate list of format repairs by profile, call and item. The audit records the profile revision and the SHA-256 digest of the system prompt.

**Stop** prevents new requests while outstanding calls finish. To continue an interrupted batch in the same session, keep the form, instructions, sample and context unchanged. Reconnect to the same provider, endpoint and model and use **Run missing profiles**. The workbench resumes from confirmed items where a checkpoint exists. Download completed forms before closing the tab or changing the batch.

## 4. Results and revision

Compare **First pass**, **Recovered** and **Unresolved**. In **Batch checks and recovery**, distinguish profiles that failed a check from those still queued. **Responses before targeted review** lists the profile and item IDs, reason, prior value and final answer when a conflict was rechecked. Count a recovered profile once. A missing form and a blank item have different denominators.

| Diagnostic | Reading the output |
|---|---|
| Item coverage | Check completed forms, blanks, invalid responses, explicit opt-outs and scored observations separately. A blank may reflect a skip rule. A selected refusal is a recorded category. |
| Choice shares | Divide by valid responses to the item, including explicit opt-outs. Multiple-choice shares can sum to more than 100%. |
| Routing and choice limits | Compare blanks among applicable forms with nonblank answers outside the branch. A missing or invalid source leaves routing unknown. Check choice counts on valid, nonblank answers within the applicable branch. An upper limit alone allows a blank. |
| Concentration | With at least five comparable answers, review a modal response or an individual multiple-choice option appearing in ≥80%. Check whether the wording or response list restricts the range of answers. |
| Floor and ceiling | For a scored item, inspect the proportions at the lowest and highest ordered ranks after reverse coding. Recognised opt-outs are excluded from scoring. |
| Scale consistency | Group ordinal items by construct. Use complete forms for that construct. Review raw and standardised Cronbach’s α, odd–even correlation and the Spearman–Brown adjustment for equal-length halves. At least two items and three complete forms are required. An unavailable estimate is displayed as a dash. |
| Item review | Corrected item–rest correlation compares an item with the sum of the others. The recalculated α after removal uses the same complete forms. Examine polarity, item content and repeated wording before editing. |
| Structure | KMO and the component screen require at least three items, 20 complete forms, more forms than items and a usable correlation matrix. Parallel analysis uses up to 30 items, 199 independent within-item permutations and seed 3719. Leading observed eigenvalues must exceed the corresponding 190th ordered values. |
| Whole-form similarity | An exact match requires substantive agreement on every item. A near match requires at least 10 comparable items and agreement on ≥90% of all items. The closed-item screen uses at least five comparable items and ≥80% of all closed items. Multiple-choice sets must match in full. |
| Agreement on shared items | Include pairs with at least five jointly comparable closed items covering ≥60% of all closed items. Calculate agreement over that pair’s shared items. Compare the median, 95th percentile, maximum and counts at ≥80% and 100%. Each pair counts once. |
| Pairs at or above 80% | Inspect the matched and jointly answered counts on concentrated items and on all remaining items. A concentrated item has at least five usable forms and at least 80% agreement on the most frequent answer, using the full set for multiple choice. The remaining-item percentage requires five comparable items. This diagnostic leaves the raw answers and primary comparison intact. |
| Open-text repetition | Within each item, compare answers after Unicode NFKC normalisation and case folding, retaining letters and numbers. Count repeats separately. For distinct normalised answers of 10–2,000 characters each, flag Dice similarity ≥0.80 based on adjacent character pairs. |

Blanks, invalid responses and recognised opt-outs do not count as matches. The whole-form and closed-item counts cover all pairs. Each list shows up to 200 pairs for inspection. Agreement can arise naturally from similar circumstances or a short list of choices.

In Q2, check whether a response combines “No difficulty” with a barrier. The answer may satisfy the two-choice limit and still reveal a wording problem. In Q3, review any answer after a “No” in Q1. These are concrete issues to discuss with community partners.

A triggered question shows which earlier item opened the branch. A blank parent leaves its clause unresolved. An independent true clause can still open an OR branch, and an independent false clause closes an AND branch. An unresolved branch remains separate from an expected skip. The audit records only voluntary blank codes explicitly returned by the model. A plain null carries no evidence about motive. The queue repairs broken formats or interrupted requests and preserves valid answers, including genuine agreement.

### Download and verification

The ZIP includes a newly generated DOCX or XLSX for every completed profile in the same file format as the input. Each carries a simulation label. The layout is rebuilt from the reviewed questions so original document metadata, hidden objects and formulas are left behind.

- **SYNTHETIC-summary.xlsx** includes settings, an item codebook, ordered choices, responses and diagnostics. The answer sheet shows choice positions or a blank or text status. Long cells have a separate reading view.
- **SYNTHETIC-summary.json** retains item definitions, sampling, model identifiers, call counts and diagnostic tables. `answerIndex` records selected positions in the original questionnaire, blank item IDs and a SHA-256 checksum per profile and item. `audit.optionLeftShifts` records rotations. For example, a left shift of one presents A, B, C as B, C, A. Selecting B still maps to original position 2. `answerEncoding` describes the checksum input. The file also lists SHA-256 checksums for the other archive entries.
- A batch can contain up to four million answer characters. The ZIP limit is 64 MiB. Use smaller batches for long questionnaires. Keep the synthetic labels and archive separate from any data collected from people.


---

## 5. Compare runs

Extract **SYNTHETIC-summary.json** from each of two to five independent ZIP exports. Open **Compare runs**, add the files and compare the full form or specify the first N questions. Keep profiles, order settings, questionnaire, model and prompt constant. The analysis runs locally without a key. It checks the option positions against the recorded hashes and rejects duplicate exports and mismatched settings. Save the comparison as JSON.

For each pair of runs, the same-profile agreement uses all closed items answered substantively in both. To check how much agreement comes from common choices, compare each profile with every other eligible profile on the same item. This contrast uses items with at least two shared profiles, weighted by the number of shared profiles per item. Multi-select answers match as complete sets. Review recurring pairs alongside item concentration. A shared constraint can produce a common answer. Repeated synthetic answers describe model behavior, not population prevalence or human test–retest reliability.

# 中文使用指南

[English](#questionnaire-pretesting-with-simulated-profiles) · [角色设计依据](Pilot-profiles.md) · [模型连接](Models-and-data.md)

“视频问诊时，你有隐私吗？”这道题隐含了两个前提。答题者曾经尝试预约，也有可供选择的通话空间。若有人与家人共用手机，或从未预约成功，现有选项能否容纳这种处境？问卷预试可以帮助研究团队在正式发放前发现这些问题。

工作台内置 200 位生活在中国不同地区的虚构成年角色。有人拥有稳定的支持网络，也有人经历过家庭施压、强制改变性别认同的干预或机构限制。**所有回答均为合成模拟。** 它们不能代表真人经历、知情同意或人群分布，也不能确立问卷在真实人群中的信度与效度。请另行记录社群审阅意见和后续的真人研究结果。

## 首次使用

1. 在**角色与抽样**中选几位处境不同的角色。可先读读 P001、P006 和 P007 的介绍。这三位角色分别面临宿舍隐私、共用手机及既往不良咨询经历带来的不同问题。勾选后点击**应用抽样**。
2. 在**问卷**中导入空白 DOCX 或 XLSX 文件，逐题核对题干、选项和跳题条件。可先试用下方四道题。
3. 点击窗口上方的**接入 API 密钥**，选择服务商，确认请求地址并填写准确的模型标识。使用本地模型时需先启动兼容服务。在**预试**中审阅将要发送的内容和预计请求数，确认后点击**开始预试**。
4. 在**结果**中对照空白、明确拒答和有效作答，查看单份模拟问卷，记录需要改写的题目。关闭工作台前先下载 ZIP。

### 可直接试用的表头与示例

一行一道题，多个选项用竖线分隔。开放题的选项列留空。这组示例用于区分预约可及性与通话隐私。

| 题号 | 题目 | 题型 | 选项 |
|---|---|---|---|
| 1 | 过去四周里，你是否尝试预约视频问诊？ | 单选 | 是 &#124; 否 &#124; 不愿回答 |
| 2 | 仅当 Q1 选“是”时回答本题。预约时遇到了哪些困难？最多选两项。 | 多选 | 找不到私密空间 &#124; 设备使用受限 &#124; 费用 &#124; 其他 &#124; 没有困难 |
| 3 | 仅当 Q1 选“是”时回答本题。你能在多大程度上决定谁能听到通话内容？ | 量表 | 完全不能 &#124; 很少 &#124; 一般 &#124; 大部分时候能 &#124; 完全能 &#124; 不适用 |
| 4 | 前面几道题怎样改写会更容易回答？ | 文本 | |

Word 可直接使用可编辑表格，也可以按题号分段，在题干之后逐行填写 A、B、C 等选项。Excel 也可以分列设置“题目”“题型”“选项 A”“选项 B”“选项 C”。矩阵量表可在首列写“题目”，其余表头依次写出各个等级。

本例有一道等级题，适合查看选项分布和跳题情况。多题量表分析需要同一构念下有多道测量题。导入真实量表时，请为同一维度的各题填写一致的构念名，并逐一核对反向计分。

## 一、角色与抽样

点击姓名展开完整小传。浏览时可用上一位和下一位切换筛选范围内的人物。只有勾选复选框才会手动改变名单。可按家庭接纳、经济独立程度、教育经历和婚恋状况筛选或分组。最大差异抽样沿用原有六个维度。

P006 这样的编号在当前角色库版本中指向固定的虚构情境。可先阅读[角色设计说明](Pilot-profiles.md)，再决定希望覆盖的生活处境。筛选时，同一字段内满足任一选项即可，不同字段则需要同时满足。可用字段包括性别认同分组、年龄组（18–24 岁、25–34 岁、35 岁及以上）、区域、城乡环境、支持情况和已写入角色描述的经历。某段经历未被提及，不等于它一定没有发生过。

第一次试用可先手动挑选几位角色，或使用最大差异抽样。比较两种问法时，保存抽中的编号，尽量固定角色范围、答题说明、模型和评分方法。随机种子可取 0 至 4,294,967,295 的整数。它控制本地抽样过程，模型重复作答时仍可能出现差异。

| 抽样方式 | 设置和含义 |
|---|---|
| 手动选择 | 从符合条件的角色中逐一勾选，每个编号选一次。 |
| 全部纳入 | 纳入筛选范围内的所有角色。点击“全部 200 人”即可清除筛选条件并纳入全库。 |
| 简单随机 | 从符合条件的角色中等概率抽取 *n* 位，不放回。 |
| 系统抽样 | 按编号或年龄排序，随机选取起点，再等间隔抽取 *n* 位。 |
| 按比例分层 | 选定分层字段，按各层符合条件的角色数分配总数 *n*。 |
| 等额分层 | 在每层可用人数允许的范围内尽量平均分配名额。 |
| 配额抽样 | 为每层填写非负整数，配额之和决定抽取总数。每层配额不能超过该层可用人数。 |
| 奈曼分配 | 填入各层预期标准差，根据层内可用人数与预期标准差的乘积分配名额。 |
| 逐次加权不放回 | 为角色或组指定权重。每次按剩余权重抽取，抽中后从候选范围移除。 |
| 等概率有放回 | 等概率抽取 *n* 次，同一编号可以重复出现。 |
| 加权有放回 | 按角色权重或组权重抽取 *n* 次，同一编号可以重复出现。 |
| 整群抽样 | 选择分组字段和抽取的群数，纳入被抽中群内的全部角色。 |
| 两阶段抽样 | 先抽群，再从每个抽中的群里抽取指定人数。群内人数不足时全部纳入。 |
| 最大差异 | 随机选择首位角色，随后优先选择在六个字段上与已有角色差异较大的情境。 |
| 伯努利抽样 | 设置大于 0 且不超过 1 的纳入概率，每位角色独立抽取。可能无人入选。 |
| 滚雪球抽样 | 提供起始编号和虚构转介关系表，沿关系逐步抽取，直至达到目标或没有可继续访问的角色。 |
| 便利抽样 | 取当前角色顺序中的前 *n* 位，便于快速检查文件和模型返回格式。 |

使用可编辑 JSON 输入框时，请保留界面显示的字段名。若三个支持水平都在候选范围内，填写 `{"high":2,"mixed":3,"low":3}` 即可设置合计八个配额。若要试用虚构转介关系，可在 P001、P006、P007 均符合条件时选 P001 作为起始编号，设置目标数为三，并填入 `{"P001":["P006","P007"]}`。

需要填写目标数量时，取值范围为 1–200。不放回抽样不得超过可用角色数。正权重范围为 0.000001 至 1,000,000，权重为零则不纳入，至少一项须为正。加权抽样中的组权重适用于组内每一位角色。例如，某组有五位角色，每位权重为 2，该组初始权重合计为 10。

审计记录会区分抽取顺序、重复次数、不同编号和完成答卷的角色。同一角色即使被抽中三次，也只生成**一份**问卷。每份完成的模拟答卷在分析中计一次，不套用抽样权重。各种抽样方法用于改变预试所覆盖的情境，不能把虚构角色库转换为具有总体代表性的样本。

## 二、准备问卷

请使用**空白**问卷，提前移除参与者资料、联系方式、凭据、链接和嵌入文件。导入后得到的是可编辑的候选题目，请保留原始空白文件以便核对。

- 支持不超过 **8 MiB** 的未加密 DOCX 和 XLSX。旧版 DOC、XLS 需先转换。带宏、外部链接或嵌入对象的文件会被拒绝。扫描件和图片请先转为可编辑文字。
- Word 读取正文段落和表格。Excel 按工作簿顺序读取可见工作表，跳过隐藏行列和公式单元格。题干和选项请使用固定文本。最多读取 64 张可见工作表、256 列和 60,000 个单元格。压缩包另有解压体积限制。
- 每次可用 1–200 道题，每道题干不超过 1,200 字符。封闭题须有 2–50 个不同选项，每个选项不超过 240 字符。所有题干和选项合计上限为 65,000 字符。统一答题说明上限为 1,000 字符，构念名上限为 80 字符。
- 单选题选一项，多选题选若干项，量表题按显示顺序计分，文本题接受开放回答。请核对题型，特别留意被误识别为题目的选项或小标题。增删题目后，重新检查 Q1、Q2 等题号引用。
- 在相关题干中写明回忆时间窗和跳题条件。用题号引用前面的选择题，触发选项须与原文逐字一致。选择数量限制单独写成一句，可参考示例 Q2。同一条件句使用一种连接词。例如，`仅当 Q1 选择“愿意”且 Q2 选择“文字”时回答。`要求两项均满足，`仅当 Q1 选择“愿意”或 Q3 选择“未决定”时回答。`满足任一项即可。多选题按包含相应选项判定。跨段时程序按前答判断，已被上游条件排除的题不能触发后续分支。混用“且”和“或”、模糊引用及“以上都不是”等互斥条件须人工核查。保留拒答、自行描述和不适用等必要选项。
- **选项轮换**可在单选题和多选题中逐题开启。程序根据抽样种子和题号，在选定角色之间均衡安排选项的起始位置。适用于无先后顺序的类别。量表题、排序题以及含“最后两项”等位置引用的题目应保持固定顺序。补跑时同一角色沿用原分配顺序。

## 三、预试和信息处理

点击**接入 API 密钥**打开连接设置。密钥应填入专用栏，请勿写入问卷、模型名或答题说明。核对请求地址、服务商的数据处理政策和可能产生的费用。自定义 JSON 连接需要同时包含 `{system}` 与 `{message}`。预试密钥仅保存在本批次运行内存中，批次结束即清除连接。发送前也可点击**清除连接**。密钥不随项目或预试结果导出。结束后请关闭程序。服务商是否留存请求由其自身政策决定。

问卷解析和抽样在本机执行。授权后，每次请求发送一位虚构角色的资料、统一答题说明、当前题目、角色提醒及该角色近期作答的有限摘要，不附原始 Office 文件或其他角色的回答。模型按角色情境与个人表达边界作答。

**上下文预算**有 4K、8K、16K、32K 四档。程序按 UTF-8 字节保守估算容量，每段最多包含 12 道完整题目。每段重申角色资料和答题说明，并可补入通过题号明确引用的较早回答。若单题或所需上下文超出容量，请缩短题目或在模型支持的范围内调高预算。

**并行角色上限**由服务端控制，可选 1、2、**4**（默认）、8、16、24、50、100 或 200。同一角色的各段依次作答。建议从 4 开始，提高并发前先核对服务商限额、可用内存和费用。以 8 位角色、每份问卷 3 段为例，无论并发设为多少，初始均计划调用 24 次。额外调用可能产生费用。

授权后，**自动校验与补跑**默认最多以较低并发补跑两轮。已经核验的回答保留在当前会话中。遇到可恢复的传输或格式错误，程序仅请求未完成的题目。收到限流提示（HTTP 429）后先等待再重试。认证或权限异常、余额不足和手动停止均不会触发自动补跑。

对于轮换选项或至少有八个选项、且选项均为非数字短文本的单选题，预试优先请模型按原文返回选项。其余选择题和量表按序号返回。程序只接受能唯一对应选项的回答。较大的上下文预算可保留更多本次答卷的前文。各角色、各轮次之间不共享作答历史。

**DeepSeek** 在发送前可选择较低随机性（温度 0.35，界面默认）或服务商默认值。导出的核验记录包含请求设置。使用内置跨轮比较时请保持设置相同。每轮从同一虚构生活时点独立开始，不传入前轮答案。应分别考察同一角色的稳定性与不同角色之间的相似性。

若已确认本题符合条件，模型却留空且没有说明原因，自动补跑可单独复核一次。已核实的独立跳题句可在本次提问中省略，原问卷保留全文。复核时仍可留空。明确拒答、有原因码的空答和分支未定不触发此项复核。全卷检查还覆盖同一题段内和格式修复后才确认符合条件的空答。最后一轮补跑后仍有明确跳题冲突或选择数量错误的问卷会保留待处理状态。若修正前题改变后续分支，程序会按题号重新检查受影响的题目，补问新开放的题。复核前的原答和原因保存在报告及 `audit.reviewHistory` 中，最终值可在答卷中核对。额外请求计入使用量。

若明确不满足跳题条件却有非空作答，或选择数超出明确规定的范围，程序可针对该题重新核查，保留原冲突值和原因。自主跳过、明确拒答和不同角色自然达成一致都不会触发改写。报告区分按条件跳过、越界作答、符合条件但留空和分支未定。格式修复明细按角色、调用次序和题号列出。审计表同时记录角色库版本和系统提示词的 SHA-256 校验值。

点击**停止**后，程序不再发起新请求，等待在途请求结束。如需在同一会话中继续，请保持问卷、说明、抽样和上下文设置不变，重新接入相同服务商、接口和模型，点击**补跑未完成角色**。已有分段记录时，程序从已确认的作答处继续。关闭标签页或更改批次前，请先下载已完成的问卷。

## 四、结果和修订

先对照**首轮通过**、**补跑恢复**和**仍缺失**。在**批次校验与自动补跑**表中，区分各轮未通过校验和仍在排队的角色。发生定向复核时，**定向复核前的原答**表会列出角色编号、题号、复核原因、原答及最终回答。补跑完成的角色只计一份。整份未返回和某道题空白使用不同分母。

| 指标 | 解读方法 |
|---|---|
| 题目覆盖 | 分开核对完成答卷数、空白、无效、明确拒答以及可计分数。空白可能由跳题产生，明确选中的拒答选项则单独保留。 |
| 选项占比 | 分母为该题有效回答数，包括明确选择的有效拒答选项。多选题各选项的占比之和可能超过 100%。 |
| 跳题和选择数 | 分别核对适用分支内的空白和分支外的非空回答。来源题空白或无效时，分支记为未知。选择数核查仅使用适用分支内有效且非空的回答。单独设置上限不要求必须作答。 |
| 逐题集中度 | 至少有五份可比回答时，若最常见回答或多选题中某个选项的占比达到 80%，请检查题干和选项是否限制了表达空间。 |
| 地板与天花板 | 量表题按选项顺序和反向计分设置计算最低、最高得分占比。已识别的拒答及不适用类别不进入量表计分。 |
| 量表一致性 | 按构念分组，采用该构念下完整作答的问卷。查看原始及标准化 Cronbach’s α、奇偶分半相关和两半等长时的 Spearman–Brown 校正。至少需要两道题和三份完整答卷。无法计算时显示横线。 |
| 逐题检查 | 校正题总相关比较某题与其余各题总分。删题后重算 α 使用相同的一组完整答卷。先检查方向、题意和重复措辞，再决定是否修订。 |
| 结构检查 | KMO 与主成分检查至少需要三道题、20 份完整问卷，完整问卷数要大于题数，相关矩阵须可用。平行分析最多支持 30 题，每题独立置换 199 次，种子为 3719。依序比较实测特征值与对应置换值从小到大的第 190 个，遇到未超出阈值的成分即停止累计。 |
| 整卷相似度 | 完全一致要求每道题的实质回答都相同。高度相似要求至少 10 道可比题，相同回答占全部题目的 90% 及以上。单独核查封闭题时，要求至少五道可比题且相同回答占全部封闭题的 80% 及以上。多选题须整个选项集合相同。 |
| 共同有效题一致率 | 每对角色至少有五道共同可比的封闭题，且覆盖全部封闭题的 60% 及以上，才按这对角色共同可比的题目计算一致率。各对等权，查看中位数、第 95 百分位数、最大值，以及一致率达到 80% 和 100% 的对数。 |
| 高相似角色对与题目集中度 | 对共同题一致率达到 80% 的角色对，分别给出集中题与其余题的相同数和可比数。集中题须有至少五份有效回答，最常见答案占比达到 80%。多选按完整选项集合计算。其余可比题不足五道时不显示该部分的百分比。保留原答和全题结果。 |
| 开放题措辞重复 | 按题进行 Unicode NFKC 规范化与大小写折叠，保留汉字、字母和数字。完全重复单独计数。若两份规范化后的文字不同，长度各为 10–2,000 字符，则用相邻双字符计算 Dice 相似度，达到 0.80 时提示复核。 |

空白、无效回答和已识别的拒答选项不计为一致。整卷与封闭题统计均涵盖所有角色对，每张明细表最多展示 200 对。相似处境或较短的选项列表也会带来自然一致。

以 Q2 为例，可检查是否同时勾选了“没有困难”和某个具体困难。这种回答可能符合“最多选两项”的要求，却提示选项之间缺少互斥说明。Q3 则可检查 Q1 已选“否”时是否仍然作答。两种情况都值得交给社群伙伴进一步审阅。

条件成立时，预试请求会标记触发该题的前题。前题留空时，该条件保持未定。“或”条件中任一项成立即可进入，“且”条件中任一项不成立即可跳过。无法判定的分支单列，和确认跳题分开。核查记录只保存模型明确报告的留空原因，普通空值不推测动机。自动补跑处理格式错误和请求中断，保留有效的相同选择及自主留空。

### 下载与核对

ZIP 中每位完成预试的角色对应一份明确标为模拟的 DOCX 或 XLSX，文件类型与导入时一致。程序依据核对后的题目重新排版，不复制原文件的元数据、隐藏对象或公式。

- **SYNTHETIC-summary.xlsx** 提供设置、题目编码、选项顺序、模拟应答明细和统计结果。应答明细标明选项位置或空白、文本状态。超长单元格另有分段阅读视图。
- **SYNTHETIC-summary.json** 保留题目定义、抽样细节、模型标识、调用次数及诊断表。`answerIndex` 记录原问卷中的选项位置、空白题号及逐角色逐题的 SHA-256 校验值。`audit.optionLeftShifts` 记录选项向左轮换的位置数。例如，A、B、C 左移一位后显示为 B、C、A，此时选择 B 仍记作原问卷第 2 项。`answerEncoding` 说明了校验值的计算输入。文件还列出包内其他文件的 SHA-256 校验值。
- 每批最多导出 400 万个作答字符，ZIP 上限为 64 MiB。长问卷可分批运行。请保留合成模拟标识，将压缩包与真人研究数据分开保存。

## 五、跨轮比较

从 2 至 5 次独立预试的 ZIP 文件中分别解压 **SYNTHETIC-summary.json**，在“跨轮比较”中一次选入或逐一添加。保持问卷、角色、选项顺序设置、提示词和模型一致。留空可比较全卷，填写 N 可限定为前 N 题。计算在本机完成，无需密钥。软件核对选项位置与作答校验值，检查重复导出及设置差异。结果可另存为 JSON。

每两轮按同一角色共同有效作答的封闭题统计一致率。为了解常见选项本身产生的一致程度，每题再将同一批角色与其他角色逐一错配，限至少两位共同有效角色的题目，按每题共同有效人数加权。多选按完整集合比较。将反复出现的高相似组合与集中题一起审阅。同样的实际约束可能产生同样的回答。重复模拟反映模型在特定问卷上的表现，不能推算人群比例或真人重测信度。
