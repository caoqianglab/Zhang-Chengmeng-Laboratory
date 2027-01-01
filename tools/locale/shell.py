"""Chinese UI strings for the shared project shell and workspace.

Only source literals are transformed during a build. Study data and imported
material never pass through the language compiler.
"""
import re

INDEX = r"""
lang="en"|lang="zh-CN"
Zhang Chengmeng's Laboratory|张橙萌的实验室
Research workspace|研究工作台
Skip to workspace|跳至工作区
<span class="lab-owner">Zhang Chengmeng's</span> Laboratory|张橙萌的实验室
Workspace|工作区
Menu|菜单
Privacy and local session|隐私与本地会话
Zhang Chengmeng (formerly Zhang Chengyue) was a trans woman and methodologist. She completed her doctorate in her early twenties, and died of leukaemia. This workbench was built by her husband and her group members in her memory, and carries her name.|张橙萌（原名张澄悦），跨性别女性、方法学家，二十岁出头获博士学位，后因白血病离世。她的丈夫和课题组成员为纪念她，共同创建了这个以她命名的工作台。
"""
CORE = r"""
Zhang Chengmeng\'s Laboratory|张橙萌的实验室
Untitled study|未命名研究
A quoted field is unfinished.|有字段缺少结束引号。
Could not read this file.|无法读取此文件。
Local session unreachable. Save your project and relaunch Zhang Chengmeng\'s Laboratory.|无法连接本地服务。请保存项目后重新启动张橙萌的实验室。
Local request failed.|本地请求失败。
Unsaved changes|更改尚未保存
Local session|本地会话
Disconnected|连接已断开
Nothing to capture.|暂无可保存的内容。
Finding|研究发现
Captured a finding from '+active|记录研究发现，来源：'+(info[active]?.[0]||active)
Saved to the findings notebook.|已保存至研究发现笔记。
Workspace|工作区
Study|研究准备
Research guide|研究指南
Choose a study topic, plan the comparison and adapt language with community partners.|选择研究主题，规划比较方案，并与社群伙伴共同斟酌用语。
Study design|研究设计
Set shared priorities, design inclusive measures and document community decisions.|共同确定研究重点，设计具有包容性的测量工具，记录社群决策。
Protocol|研究方案
Record the analytic plan, document amendments and compare decisions over time.|记录分析计划及其修订，比较不同阶段的研究决策。
Literature|文献检索
Find research across disciplines or import references and full texts.|跨学科检索研究，或导入参考文献与全文。
Evidence review|证据评阅
Screen records and connect each extracted finding to its source.|筛选文献，逐项关联提取的研究发现与原始出处。
Analyze|分析
Response audit|应答核查
Preserve multiple self-descriptions and compare which responses enter each denominator.|保留多项自我描述，比较不同分母所纳入的回答。
Data analysis|数据分析
Explore distributions, compare outcomes and examine intersecting groups.|探索数据分布，比较结局，分析多种特征交叉形成的群体。
Survey pilot|问卷预试
Explore how 200 fictional adults might interpret a questionnaire.|用 200 个虚构成年角色探索问卷题意、选项覆盖和作答差异。
Paired reports|配对应答
Study two experiences that can coexist. Check what can be learned from the published percentages.|研究可能同时发生的两种经历，判断已发表的百分比能支持哪些结论。
Meta-analysis|荟萃分析
Synthesize comparable effects and check how each study affects the estimate.|合并可比较的效应量，并检验各项研究对合并估计的影响。
Qualitative lab|质性研究
Interpret authorized excerpts with a codebook, independent coding and joint displays.|利用编码手册、独立编码和联合展示解读获准使用的摘录。
Methods toolkit|方法工具箱
Plan a study, check measurement quality and test how analytic choices affect the result.|规划研究，检验测量质量，评估不同分析选择对结果的影响。
Synthesize|综合与报告
Model assistant|模型助手
Review the exact evidence packet before sharing it with a language model.|向语言模型发送前，请核对本次请求所含的全部证据。
Findings|研究发现
Organize results, document uncertainty and link claims to the evidence.|整理结果、记录不确定性，并将每项论断关联至相应证据。
Reports & audit|报告与审计
Prepare an editable research record or a community summary.|生成可编辑的研究记录或面向社群的摘要。
Component unavailable. Reopen the full application.|组件不可用，请重新打开完整的应用程序。
Start a study|新建研究
Study details|研究信息
Study title|研究标题
Name this study|为研究命名
Research question|研究问题
Which outcome matters to the people this research serves?|这项研究所服务的人群最关注什么结局？
Focus area|研究领域
Select or write your own|选择或自行填写
Access to care|医疗服务可及性
Mental health & well-being|心理健康与福祉
Gender-affirming care|性别肯定医疗
Sexual & reproductive health|性与生殖健康
Family & relationships|家庭与人际关系
Voice & communication|嗓音与沟通
Public health|公共卫生
Community resilience|社群韧性
Policy & legal context|政策与法律环境
Ethics & participation|伦理与参与
Use a study label without names or identifying details. This workspace stays in memory until you save a project file.|研究名称请勿包含姓名或可识别身份的信息。保存项目文件之前，工作内容仅保存在内存中。
New study|新建研究
Cancel|取消
Create study|创建研究
Apply changes|应用更改
Replace the unsaved study in this tab? Save a copy first if you want to keep it.|要替换本标签页中尚未保存的研究吗？如需保留，请先保存副本。
Study created|已创建研究
Study details updated|已更新研究信息
Save a local project|保存本地项目
Includes the library, study notes, excerpts, saved outputs and project memories. API keys, recent conversation and raw analysis files stay out of the project.|项目包括文献库、研究笔记、摘录、已保存的结果和项目记忆。项目文件不包含 API 密钥、近期对话和原始分析文件。
Protect with a passphrase|使用口令加密
Passphrase|加密口令
Confirm passphrase|确认口令
At least 10 characters. Keep it separately. There is no recovery service.|至少 10 个字符。请单独妥善保管，遗失后无法找回。
Download project|下载项目
Unencrypted file. Everyone with a copy can read all its contents.|文件未加密。任何持有副本的人均可读取全部内容。
Passphrases do not match.|两次输入的口令不一致。
This project exceeds 180 MB. Remove long full texts before saving.|项目超过 180 MB。请移除较长的全文后再保存。
Download started. Check the file before closing.|已开始下载。请确认文件保存成功后再关闭。
Invalid project structure.|项目结构无效。
Invalid or repeated record identifiers.|记录标识符无效或重复。
Invalid collection.|数据集合无效。
Invalid project memories.|项目记忆格式无效。
Invalid research decisions.|研究决策记录无效。
Invalid or duplicate item identifiers.|条目标识符无效或重复。
Invalid protocol fields.|研究方案字段无效。
Invalid protocol version.|研究方案版本无效。
Invalid study design.|研究设计格式无效。
Invalid survey item.|问卷条目无效。
Invalid excerpt or permission.|摘录或授权信息无效。
Invalid finding fields.|研究发现字段无效。
Invalid source fields or decision.|文献字段或筛选决定无效。
Invalid finding.|研究发现记录无效。
Invalid source passages.|原文段落无效。
Invalid statistical output.|统计结果无效。
Project exceeds 256 MB.|项目超过 256 MB。
Invalid project encoding. Select an intact UTF-8 project file.|项目编码无效，请选择完整的 UTF-8 项目文件。
Invalid project file. Check that the download finished.|项目文件无效，请确认已完整下载。
Select a .prism project from Zhang Chengmeng\'s Laboratory.|请选择张橙萌的实验室创建的 .prism 项目文件。
Replace unsaved changes in this tab?|要替换本标签页中尚未保存的更改吗？
Project opened.|已打开项目。
Unlock project|解锁项目
Unlock|解锁
Check the passphrase and the integrity of the file.|请检查口令是否正确、文件是否完整。
Guide & methods|使用说明与方法
Menu|菜单
Open|打开
Save project|保存项目
This tab holds your project in memory. Save before refreshing or closing. You can encrypt the project file. Reports and spreadsheets are unencrypted.|本标签页将项目保存在内存中。刷新或关闭前请先保存。项目文件可以加密，报告和电子表格未加密。
Online searches send the terms you submit. Model calls send the packet you authorize. Avoid identifiable records and confirm permissions before sharing any text. No analytics or cloud sync.|在线检索会发送你提交的检索词。调用模型时只发送你授权的内容。请移除可识别身份的信息，分享前确认已获许可。软件不收集使用数据，也不自动同步至云端。
Close the tab to end work. The local service exits after 30 minutes without a heartbeat. Stop it immediately only if you are done in every tab.|关闭标签页即可结束当前工作。连续 30 分钟未收到心跳信号后，本地服务将退出。请在所有标签页完成工作后再手动停止服务。
Stop local service|停止本地服务
Close|关闭
Stop service for all tabs? Download unsaved projects before closing.|要停止所有标签页的本地服务吗？关闭前请先下载尚未保存的项目。
Service stopped. Close this tab when ready.|服务已停止，可以关闭本标签页。
"""

WORK = r"""
Define a question|明确研究问题
Record community priorities|记录社群关注的重点
Gather evidence or run an analysis|收集证据或开展分析
Review a finding|审核研究发现
Plan how to return results|制定结果反馈计划
Working in Zhang Chengmeng\'s Laboratory|使用张橙萌的实验室
Close|关闭
A local workspace for research with trans, nonbinary and gender-diverse communities. Keep the language that people use for themselves. Document who decides what to measure, which interpretations to release and how to share results.|这是与跨性别、非二元及多元性别社群共同开展研究的本地工作台。请尊重每个人的自称，并记录由谁决定测量内容、公开哪些解读以及如何分享结果。
Start or resume|开始或继续研究
Name the study in the top bar. Use Open to restore a .prism project. Save after each session, including before a refresh. Downloads go to the folder set by your browser. A saved file opens in a new session with the same application.|在顶栏为研究命名。选择“打开”可载入 .prism 项目。每次结束工作或刷新页面前请保存。文件将下载到浏览器指定的文件夹，之后可在新会话中打开。
Community & measurement|社群与测量
Use Study design for partnership decisions, a printable survey and a codebook. Record the reason for each sensitive item. Keep self-description optional. Include local language and distinguish an unanswered item from a decision to skip.|在“研究设计”中记录合作决策，生成可打印的问卷和编码手册。说明设置各项敏感问题的理由。允许参与者自愿描述自身，尊重当地语言，区分未作答和主动跳过。
Literature & appraisal|文献与评价
Build a search using concepts and synonyms. Use short search terms and Boolean operators for Europe PMC. Review the search log, deduplicate, and open the evidence review for eligibility decisions. Check the source passage for every claim.|用核心概念及同义词构建检索式。在 Europe PMC 中使用简短检索词和布尔运算符。核对检索记录、去重，并在“证据评阅”中决定是否纳入。逐项对照原文核实结论。
Data & synthesis|数据与综合
Use de-identified inputs and inspect headers. Choose outcomes explicitly. Set the privacy threshold with community partners. Verify effect scales, independence and comparable time windows before pooling studies. Methods toolkit offers separate design and sensitivity checks.|请使用已去标识的数据并检查表头，明确选择结局，与社群伙伴共同设定隐私保护阈值。合并研究前，请核实效应量尺度、独立性和观察时间窗的可比性。“方法工具箱”另提供研究设计和敏感性分析工具。
Qualitative analysis|质性分析
Import authorized excerpts, build a codebook and compare two passes. Store identifying information separately. Check the quotation permission and the risk of identification through context. Use a joint display to relate themes to quantitative findings.|导入获准使用的摘录，建立编码手册，比较两轮编码。请分开存放可识别身份的信息，核查引用许可及语境带来的再识别风险。通过联合展示关联质性主题与定量结果。
Models & findings|模型与研究发现
Use only non-identifying material with permission. The model tool supports local servers and remote providers. Choose project memories and prior turns explicitly. Use Add API key for a provider or custom endpoint. Inspect the packet before approving a request. Save verified findings, cite sources and provide a plain-language interpretation.|仅使用已获授权且无法识别个人的信息。模型助手支持本地服务和远程服务。请主动选择项目记忆和历史对话，使用“添加 API 密钥”配置服务商或自定义接口。授权发送前先核对内容，保存经核查的研究发现，注明出处并提供通俗解读。
Reports & privacy|报告与隐私
Reports include exactly the sections in the preview. Review them for small cells, quoted text and identifying combinations before release. Encrypted project files protect stored content. CSV, Word and text exports are unencrypted. Keep files on trusted devices.|报告仅包含预览中所列章节。发布前请检查小样本单元格、引文以及可能暴露身份的特征组合。项目文件可加密保存。导出的 CSV、Word 和文本文件未加密，请保存在可信设备上。
Zhang Chengmeng\'s Laboratory|张橙萌的实验室
Research use. Clinical decisions require individual care and professional judgment.|供科研使用。临床决策需结合个体情况与专业判断。
Untitled study|未命名研究
Literature search|文献检索
Search public indexes and organize references.|检索公开文献索引，整理参考文献。
Data analysis|数据分析
Explore outcomes and compare groups.|探索研究结局，比较不同群体。
Qualitative lab|质性研究
Code narratives and connect themes.|为叙述材料编码，梳理主题之间的联系。
Model assistant|模型助手
Examine selected evidence with a model.|借助模型分析所选证据。
Transgender health research|跨性别健康研究
Research workspace|研究工作台
Bring community perspectives, research evidence and data analysis together in one study.|将社群视角、研究证据与数据分析融入同一项研究。
Edit study|编辑研究
New study|新建研究
Study design|研究设计
Open project|打开项目
Research pathways|研究路径
Explore all tools|浏览全部工具
Study overview|研究概览
View report|查看报告
References|文献
Included|已纳入
Excerpts|摘录
Findings|研究发现
Recent activity|近期操作
Audit log|审计日志
Ready to begin|准备开始
Your study actions will appear here as you work.|研究过程中的操作将显示在这里。
Study checklist|研究清单
of 5</span>|/ 5</span>
Participation is a choice. Keep self-description optional and return findings in a format partners can use.|参与研究出于自愿。请尊重参与者是否自我描述的选择，以社群伙伴便于使用的形式反馈研究发现。
Research team|研究团队
Removed source|已移除的来源
Review finding|审核研究发现
New finding|新增研究发现
Finding title|研究发现标题
Observation or result|观察或结果
Source or method|来源或方法
Context, uncertainty or disagreement|背景、不确定性或意见分歧
Share a finding with community readers|与社群读者分享研究发现
Complete all five fields and review the finding to include it in a community report. Research notes can remain private. Use inclusive terms chosen by respondents. Avoid identifying contact or participant information.|填写以下五项并审核通过后，即可将此发现纳入社群报告。研究笔记可保持私密。请采用受访者认可的包容性用语，避免包含可识别个人身份的联系方式或参与者信息。
What question does this result answer?|这个结果回答了什么问题？
Describe this estimate or comparison|描述这项估计或比较
Who is included and when?|纳入了哪些人？涵盖哪个时期？
Eligibility, setting and time window|纳入条件、研究场景和时间窗
What was counted or weighted?|统计或加权的对象是什么？
Name the base of each figure, weights or other method|说明每个数值的分母、权重或其他计算方法
Plain-language interpretation for community partners|面向社群伙伴的通俗解读
How can a reader question this privately?|读者如何私下提出疑问？
Choose a private route and say who can respond and when|说明私下反馈的渠道、答复人和答复时间
Link evidence (|关联证据（共
available)</summary>|项）</summary>
unavailable for reporting|不可用于报告
Include records in Evidence review to link them to this finding.|请先在“证据评阅”中纳入文献，再将其关联至此项发现。
A contributing finding was revised or removed. Recheck this interpretation and its evidence before approving it again.|作为依据的研究发现已修订或移除。再次批准前，请重新核查解读及其证据。
I checked the original evidence and approved this finding for reporting.|我已核对原始证据，同意将此项发现用于报告。
Cancel|取消
Save finding|保存研究发现
Complete for community reporting after saving.|保存后即可纳入社群报告。
Review and approve this finding to share it.|请审核并批准此项发现后再分享。
Research record only. |仅用于研究记录。社群报告的 5 项内容中还有
of 5 community fields are still blank.|项未填写。
Check unavailable links. Include the source again or explicitly remove the link after reviewing the finding.|请检查失效的关联。重新纳入来源，或在核查此项发现后手动解除关联。
Reviewed a finding|已审核一项研究发现
Saved a draft finding|已保存研究发现草稿
Who is included — |纳入人群：
How to read the figures — |如何理解这些数字：
Questions and corrections — |提问与更正：
Recheck source|重新核查来源
Reviewed|已审核
Draft|草稿
Source unavailable|来源不可用
Review|审核
Delete finding|删除研究发现
No matches|无匹配记录
Collect your first finding|记录第一项研究发现
Write a note or capture an estimate, extracted result or theme from another workspace.|撰写笔记，或从其他工作区保存估计值、提取结果或主题。
Delete this finding from the project?|要从项目中删除这项研究发现吗？
Removed a finding|已移除一项研究发现
Search findings|搜索研究发现
Source SHA-256|源文件 SHA-256
Research question|研究问题
What we learned|研究发现
A private way to respond|私下反馈
You may leave this section blank. Use the route next to the finding you want to discuss. No name or identity information is needed.|此处可留空。请使用对应发现旁列出的渠道反馈。无需提供姓名或身份信息。
Which statement would you like to discuss?|你想讨论哪一项表述？
What would you like changed or explained?|你希望我们修改或解释哪些内容？
You can request a private conversation or share this note yourself. Check the document properties before sharing a file. The software sends nothing to the study team.|你可以提出私下交流的请求，也可以自行分享这份意见。发送文件前请检查文档属性。软件不会自动向研究团队发送任何内容。
Sharing results and inviting feedback|分享结果与征求反馈
What matters to the community|社群关注的重点
Recorded protocol · version|已记录的研究方案 · 版本
Community benefit|社群获益
Population and context|研究人群与背景
Primary outcome or interpretive aim|主要结局或解读目标
Denominator and participation|分母与参与情况
Analysis and alternative explanations|分析与其他可能解释
Release and return plan|发布与反馈计划
Participation and study decisions|研究参与和决策
Shared decisions|共同决策
Community priorities|社群关注的重点
Resources|资源
Data stewardship|数据管理
Return of results|结果反馈
Research decisions|研究决策
Recorded by the research team. Each entry describes a design or reporting choice.|由研究团队记录，每条说明一项设计或报告决定。
Area|领域
Decision|决定
Reason|理由
Recorded|记录日期
Evidence selection|证据筛选
Current library decisions, counting each retained record once.|当前文献库的筛选结果，每条保留的记录计数一次。
Records|记录数
Search history|检索历史
'Date','Source','Query','Added','Merged'|'日期','来源','检索式','新增','合并'
Reviewed findings|已审核的研究发现
Quantitative analysis|定量分析
Evidence synthesis|证据综合
First 120 rows. See the full CSV export.|仅列前 120 行，全部数据见导出的 CSV 文件。
Distribution details|分布详情
Group contrasts|组间对比
Leave-one-out analysis|逐一剔除分析
First 120 rows. See complete CSV export.|仅列前 120 行，全部数据见导出的 CSV 文件。
Qualitative material|质性材料
excerpts in the project,|条摘录，
codes and|个编码，
links to quantitative findings. No quotations included.|处与定量结果的关联。未包含引文。
Extracted evidence|提取的证据
'Source','Population','Setting','Outcome / theme','Finding','Appraisal'|'来源','人群','场景','结局或主题','研究发现','评价'
Included references|纳入的参考文献
Project activity|项目活动
UTC time|协调世界时（UTC）
Action|操作
Research record|研究记录
Community summary|社群摘要
Report sections|报告章节
Start with a study question or add a reviewed finding.|请先填写研究问题或添加已审核的研究发现。
Each reviewed statement travels with its own question, population, method and private response route.|每项已审核的陈述均附有相应的问题、人群、方法和私下反馈渠道。
Draft findings and raw qualitative excerpts are excluded. Review numbers and references before sharing.|报告不包含草稿及原始质性摘录。分享前请核对数字和文献。
reviewed statements need context.|项已审核陈述需要补充背景信息。
Complete the community fields in |请前往
. Details stay local until you share an export.|填写社群报告所需的各项信息。主动分享导出文件前，信息仅保存在本机。
Export Word|导出 Word
Export text|导出文本
Audit trail|审计记录
project events. Action labels and timestamps are stored within your project.|条项目活动。操作名称与时间戳均保存在项目内。
Export activity CSV|导出活动记录 CSV
Analysis metadata|分析元数据
Print preview|打印预览
Unencrypted export|导出文件未加密
Choose at least one section. Add reviewed notes and approved sources to build the report.|请至少选择一个章节。可添加已审核的笔记和已纳入的文献。
Report selection changed. Export again to use the current preview.|报告选择已改变，请重新导出当前预览内容。
Time UTC|时间（UTC）
Activity.csv|项目活动.csv
Analysis.json|分析元数据.json
"""

ASSISTANT = r"""
en-US|zh-CN
Compare findings|比较研究发现
Compare the selected studies by population, setting, outcome, and follow-up. Explain agreement, differences and gaps. Cite each source using its bracketed ID.|按研究人群、场景、结局与随访情况比较选定研究，说明一致之处、差异及证据空白。请用方括号内的编号标注每项来源。
Audit the methods|核查研究方法
Check the stated design, estimand, uncertainty, missing responses and sensitivity checks. Identify which conclusions the supplied evidence can support.|核查研究设计、目标估计量、不确定性、缺失应答和敏感性分析，指出现有证据能支持哪些结论。
Review inclusivity|审视包容性
Review wording and decisions for voluntary self-description, language access, participant agency, privacy and power sharing. Suggest questions for community partners.|围绕自愿自我描述、语言可及性、参与者自主权、隐私和权力共享审视措辞和决策。提出可与社群伙伴讨论的问题。
Explain results|解读结果
Write a plain-language summary of what the supplied results show, who contributed, what remains uncertain and what partners could discuss. Preserve denominators.|用通俗语言概括所给结果、贡献者、尚存的不确定性及可与伙伴讨论的内容。保留每项估计的分母。
Check policy claims|核查政策相关论断
Distinguish the legal text, implementation, healthcare access and reported outcomes. Identify missing jurisdiction, dates and comparison groups. Avoid causal or legal advice.|区分法律文本、实施情况、医疗服务可及性和报告的结局。指出缺失的司法管辖区、日期和对照组信息。避免推断因果关系或提供法律建议。
Custom request|自定义请求
Wait for the current request to finish.|请等待当前请求完成。
Replace your edited instructions with this research task?|要用此研究任务替换已编辑的指令吗？
Model connection|模型连接
Connection settings|连接设置
Add API key|添加 API 密钥
Prepare a request|准备请求
Research task|研究任务
Instructions and context|指令与背景
Evidence to attach|随附证据
Include a study, run an analysis or review a finding to make it available here. You can also type a standalone request above.|纳入文献、运行分析或审核研究发现后，即可在此选择。也可在上方直接输入独立请求。
Selected literature contributes titles, year, DOI and extracted fields. Analysis tables include the first 40 results at most.|所选文献将提供标题、年份、DOI 和已提取字段。每个分析表最多附上前 40 条结果。
Review & send|核对并发送
>Provider<|>服务商<
Model ID|模型 ID
Installed or hosted ID|本地或托管模型的标识符
API key for this request|本次请求的 API 密钥
System instructions|系统指令
Exact user message|将发送的完整用户消息
I have permission to send this text to the selected provider. I have removed identifying details.|我已获准向所选服务商发送这些内容，并已移除可识别身份的信息。
Run analysis|运行分析
Save prompt|保存提示词
' selected'|' 项已选'
characters · Check for identifying details before sending.|字符 · 发送前请检查是否包含可识别身份的信息。
Response for review|待审核的回答
 sources | 项来源
 tokens'| 个词元'
A source or memory changed or is no longer available. Related turns have been removed from follow-up requests. Review the current evidence and run a new analysis before adding a finding.|来源或记忆已更改或不可用。后续请求已移除相关对话。请核查现有证据并重新分析，再添加研究发现。
The provider returned a partial response. It was excluded from conversation history. Shorten the request or try again before saving a finding.|服务商仅返回部分回答，未计入对话历史。请精简请求或重试后再保存研究发现。
The last request failed. This answer belongs to an earlier request.|上次请求失败。此处显示的是更早一次请求的回答。
Unknown source IDs: |未知来源编号：
Check compound or ranged IDs against the original request.|请对照原始请求核查组合编号或编号范围。
All detected source IDs occur in the request. Check the actual claims against the original sources.|检测到的全部来源编号均出现在请求中。请对照原始来源逐项核实论断。
No bracketed source IDs detected. Verify every interpretation against your records.|未检测到方括号标注的来源编号。请对照研究记录核实各项解读。
Request used for this response|生成此回答的请求
Add as draft finding|添加为研究发现草稿
Save to memory|保存至记忆
Export run record|导出运行记录
Remove possible credentials or email addresses before exporting.|导出前请移除可能的密钥或电子邮箱地址。
Choose Connection settings to enter the endpoint.|请在“连接设置”中填写接口地址。
Enter a model ID, a message and any required credential.|请填写模型 ID、消息及所需密钥。
Review the user message and confirm permission first.|请先核对用户消息并确认已获授权。
Reduce the packet to 40,000 characters.|请将请求内容缩短至 40,000 个字符以内。
Remove possible credentials or email addresses from the message.|请从消息中移除可能的密钥或电子邮箱地址。
Waiting for the selected model…|正在等待所选模型返回结果…
Wait for the system instructions to load, then try again.|请等待系统指令加载完成后重试。
(Attached context only)|（仅附加背景信息）
Received a partial model response|收到不完整的模型回答
Received a model response for review|收到待审核的模型回答
Response received. Review it below.|已收到回答，请在下方审核。
Model response available in Model assistant.|模型回答已返回，请在“模型助手”中查看。
Changed or unavailable sources were deselected. Review the current packet.|已取消选择发生变化或无法使用的来源。请核查当前请求内容。
Model-run.json|模型运行记录.json
Model-prompt.txt|模型提示词.txt
"""
CONNECTION = r"""
Custom JSON|自定义 JSON
Ollama · local|Ollama · 本地
LM Studio · local|LM Studio · 本地
Custom API|自定义 API
Destination · |发送至 ·
Select Add API key to configure your endpoint.|选择“添加 API 密钥”以配置接口地址。
Change API key|更换 API 密钥
Add API key|添加 API 密钥
Ready for one request|可供本次请求使用
Connection required|待配置连接
Key required|需要密钥
Local connection|本地连接
Connect a model|连接模型
One request|单次请求
>Provider<|>服务商<
Model ID|模型 ID
Provider model ID|服务商提供的模型 ID
Full endpoint URL|完整接口地址
Request format|请求格式
Authentication|身份验证
Custom X- header|自定义 X- 请求头
No key · loopback|无密钥 · 本地环回
Key header|密钥请求头
Request JSON|请求 JSON
Use {system} and {message} in string values. Include {model} if needed. Keep credentials out of the template.|在字符串值中使用 {system} 和 {message}，按需加入 {model}。请勿在模板中填写密钥。
Response text path|回答文本路径
Use HTTPS or a local loopback service. The URL may contain {model} in its path and an api-version query.|请使用 HTTPS 或本地环回服务。网址路径可包含 {model}，并可带有 api-version 查询参数。
>API key<|>API 密钥<
Paste your key for this request|粘贴本次请求的密钥
Apply prepares the connection in this tab. Only Run analysis sends a request. Your project does not store keys or endpoint settings.|应用连接后，可在本标签页使用该配置。选择“运行分析”才会发送请求。项目不保存密钥或接口设置。
Cancel|取消
Apply connection|应用连接
Enter the full URL of a provider you trust.|请输入可信服务商的完整接口地址。
Check the endpoint. Never put a credential in the URL.|请核对接口地址。切勿将密钥写入网址。
Enter a model identifier.|请输入模型标识符。
Enter an API key for this request.|请输入本次请求的 API 密钥。
Enter the credential only in the key field.|请仅在密钥栏输入密钥。
Enter a complete HTTPS endpoint without credentials. HTTP and key-free access require loopback.|请输入不包含密钥的完整 HTTPS 地址。仅本地环回服务可使用 HTTP 或免密钥访问。
Use an X- header name.|请求头名称须以 X- 开头。
Check the JSON object, both required placeholders and response path.|请检查 JSON 对象、两个必需的占位符以及回答文本路径。
Remove credentials or personal addresses from the configuration.|请从配置中移除密钥或个人邮箱地址。
Edit memory|编辑记忆
New project memory|新增项目记忆
Category|类别
Terminology:'Terminology'|Terminology:'术语'
Methods:'Methods'|Methods:'方法'
Writing preference|写作偏好
Study context|研究背景
>Name<|>名称<
Short name for this choice|为此项选择简短名称
What should the assistant remember?|希望助手记住什么？
Describe the terminology, assumptions or reporting conventions to use.|请说明要使用的术语、假设或报告规范。
Only the first 3,000 characters are shown. |仅显示前 3,000 个字符。
Review for sensitive details and remove names and identifiers. Saved memories travel with this project. Select each memory before use.|请检查敏感信息，删除姓名和身份标识。记忆保存在本项目中，使用前需逐项选择。
I reviewed the text against current evidence and approve it as a new, independent memory.|我已对照当前证据核查文本，同意将其作为一条新的独立记忆。
Save memory|保存记忆
Use a name and text without credentials or email addresses.|名称和内容中请勿包含密钥或电子邮箱地址。
Review or remove a memory before adding another. Maximum 80 per project.|每个项目最多保存 80 条记忆。请先检查或移除现有记忆。
Revised a project memory|已修订一条项目记忆
Added a project memory|已添加一条项目记忆
Project memory|项目记忆
Add memory|添加记忆
Choose saved preferences for this request. The preview shows exactly what will be sent.|为本次请求选择已保存的偏好。预览将显示实际发送的完整内容。
>Edit<|>编辑<
>Remove<|>移除<
Review required. The supporting context changed or the project was reopened. Choose Edit to review this memory before reuse.|需要复核。相关背景已更改或项目已重新打开。再次使用前，请选择“编辑”核查此条记忆。
Recent conversation|近期对话
This session|本次会话
Use previous turns|使用历史对话
Do not include previous turns|不附加历史对话
Include last turn|附加上一轮对话
Include up to 3 turns|最多附加最近 3 轮
Include up to 5 turns|最多附加最近 5 轮
Inspect previous turns|查看历史对话
Clear conversation|清空对话
Remove all memories|移除全部记忆
Remove this memory from the project?|要从项目中移除此条记忆吗？
Removed a project memory|已移除一条项目记忆
Remove all saved memories from this project?|要从项目中移除全部已保存的记忆吗？
Cleared project memories|已清空项目记忆
Wait for this request to complete before clearing the conversation.|请等待本次请求完成后再清空对话。
Clear recent turns and the current answer? Saved memories and findings stay in this project.|要清空近期对话和当前回答吗？已保存的记忆和研究发现仍会保留在项目中。
Earlier request|先前请求
Earlier response|先前回答
Project memory · context only|项目记忆 · 仅供参考
Earlier conversation · context only. Source labels here belong to earlier requests.|历史对话 · 仅供参考。以下来源编号属于先前请求。
"""

def translate(name, text):
    corpus = {"index.html": INDEX, "core.js": CORE, "work.js": WORK,
              "assistant.js": ASSISTANT, "model-context.js": CONNECTION}.get(name)
    if not corpus:
        return text
    entries = dict(row.split("|", 1) for row in corpus.splitlines() if row)
    # A single pass lets a longer phrase override its shorter constituents.
    def token(t):
        pattern = re.escape(t)
        if re.fullmatch(r"[A-Za-z]+", t):
            return r"(?<![A-Za-z0-9_$])" + pattern + r"(?![A-Za-z0-9_$])"
        return pattern
    pattern = "|".join(token(k) for k in sorted(entries, key=len, reverse=True))
    result = re.sub(pattern, lambda match: entries[match[0]], text)
    if name == 'core.js':
        result = result.replace("'X-Prism':", "'X-ZCL-Language':'zh-CN','X-Prism':")
    if name == 'work.js':
        result = result.replace("s.title!=='未命名研究'", "!['未命名研究','Untitled study'].includes(s.title)")
        result = result.replace("map(k=>[k,s.library.filter", "map(k=>[({pending:'待筛选',included:'已纳入',excluded:'已排除',maybe:'待复核'})[k],s.library.filter")
        result = result.replace("let first=tab[0].indexOf('Valid n')", "let first=tab[0].findIndex(v=>['Valid n','有效样本量','有效 n','有效例数'].includes(v))")
    if name == 'model-context.js':
        result = result.replace("const all=()=>s.memory||[]", "const all=()=>s.memory||[],kindName=k=>({Terminology:'术语',Methods:'方法',Writing:'写作偏好',Context:'研究背景'})[k]||k")
        result = result.replace("e(m.kind)", "e(kindName(m.kind))").replace("m=>m.kind+' · '","m=>kindName(m.kind)+' · '")
    return result
