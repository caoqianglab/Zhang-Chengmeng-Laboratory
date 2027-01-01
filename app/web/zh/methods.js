(()=>{
const {esc:e,icon:i}=P
const group=['全部工具','研究设计','测量','统计推断','公平与政策','证据评审','医疗服务可及性','高级模型','调查与纵向研究','元研究']
const englishKeywords={"protocol": "Protocol history Compare research plans and record amendments.", "power": "Power & sample size Paired change or two independent means, with attrition.", "precision": "Survey precision Set a target margin and account for survey design.", "identity": "Response audit Compare denominators and overlapping survey responses.", "intersection": "Intersectional privacy Check how joint categories change the risk of small cells.", "scale": "Scale reliability Item–total correlations, α if dropped and bootstrap intervals.", "agreement": "Bland–Altman agreement Compare two measurement methods for the same people.", "missing": "Missing outcome bounds Compare respondent-only and full-cohort denominators.", "weights": "Survey weights Kish effective sample size and a weight-capping diagnostic.", "policy": "Policy comparison Difference in differences across two periods and two settings.", "binary": "Two-group effects Risk difference, risk ratio and odds ratio with intervals.", "adjust": "Multiplicity control Compare Benjamini–Hochberg, Holm and Bonferroni.", "equivalence": "Equivalence testing Two one-sided tests against a meaningful symmetric margin.", "standardize": "Direct standardization Compare crude and standardized differences using a shared population.", "rubin": "Multiple imputation pooling Combine estimates and uncertainty using Rubin’s rules.", "mcnemar": "Paired binary change Examine transitions and run an exact McNemar test.", "ordinal": "Ordinal agreement Linear and quadratic weighted κ with bootstrap intervals.", "multi_rater": "Multiple coders Estimate nominal Krippendorff’s α with incomplete ratings.", "screening": "Screening agreement Review discordant decisions, κ, Gwet’s AC1 and class agreement.", "overlap": "Search overlap Compare unique citations and overlap between two sources.", "care": "Service preference & receipt Separate unmet need among all respondents from unmet need among those who wanted care.", "cascade": "Service pathway Compare retention at each step with the share of everyone who started.", "selection": "Nonresponse sensitivity Examine how missing outcomes could shift a difference between two groups.", "composition_gap": "Composition of a gap Separate composition and within-stratum differences using the Kitagawa decomposition.", "rounding": "Reported denominator check Find integer denominators consistent with a rounded percentage and sample size.", "fisher": "Fisher exact test Compare two independent proportions with an exact conditional odds ratio interval.", "omnibus": "Independent group proportions Test a common proportion, measure Cramér’s V and locate departures with adjusted residuals.", "mh": "Stratified odds ratio Mantel–Haenszel pooling with a conditional association test.", "logistic": "Logistic regression Estimate adjusted odds ratios with confidence intervals and model checks.", "modified_poisson": "Modified Poisson Estimate adjusted prevalence ratios with robust standard errors for a binary outcome.", "welch": "Welch mean difference Compare two means with unequal variances and estimate Hedges’ g.", "rank_sum": "Rank sum comparison Compare two independent distributions using the Mann–Whitney statistic.", "meta_regression": "Random-effects meta-regression Assess a study-level moderator with REML and modified Knapp–Hartung inference.", "prediction_interval": "Prediction intervals for ratios Compare intervals for the pooled ratio and a new setting as heterogeneity changes.", "paired_tost": "Paired equivalence Test whether a paired mean change lies within a prespecified symmetric margin.", "reliability_icc": "Interrater reliability · ICC Compare absolute agreement and consistency for repeated numerical ratings.", "auc": "ROC discrimination · AUC Estimate concordance and uncertainty for a measured binary outcome and continuous score.", "clustered": "Clustered survey proportion Allow for dependence within sites in an overall proportion.", "paired_rates": "Paired prevalence change Compare binary outcomes in the same participants at two time points.", "trend": "Ordered trend test Cochran–Armitage trend across equally spaced exposure or time categories.", "equity_index": "Slope & relative inequality Estimate absolute and relative gaps across the distribution of an ordered social measure.", "agreement_limits": "Proportion equivalence Check a two-group proportion difference against a prespecified margin.", "data": "Regression & contrasts Model an outcome with covariates or analyze paired change.", "synthesis": "Evidence synthesis Forest plots, heterogeneity and leave-one-out analyses.", "voices": "Coding agreement Double coding, disagreements and theme comparison.", "design": "Inclusive instruments Write participant-defined options and export a codebook."}
const tools=[
 ['protocol',1,'book-marked','方案历史','比较研究方案并记录修订内容。'],
 ['power',1,'target','统计功效与样本量','估算配对变化或两独立样本均值比较的样本量，考虑失访。',
 [['type','比较方式',['independent','paired']],['effect','标准化差异'],['power','目标功效',.8],['alpha','双侧 α',.05],['loss','预计失访比例',0]]],
 ['precision',1,'scan-line','调查精度','设定目标误差范围，并考虑调查设计。',
 [['proportion','预期比例'],['margin','绝对误差限'],['design_effect','设计效应',1],['loss','无应答比例',0]]],
 ['identity',4,'list-checks','应答核查','比较分母与调查回答的重叠情况。'],
 ['intersection',4,'scan-eye','交叉分组隐私','检查联合分类对低频单元格风险的影响。',[['minimum','最小单元格计数',5]],'每行填写两个明确的分类字段。每人一行，为拒答单设标签，无需姓名或标识符。'],
 ['scale',2,'sliders-horizontal','量表信度','计算题总相关、删除各题后的 α 系数及自助法区间。',[],'每人一行，含 2–60 个数值型条目。请先处理反向计分，仅提供完整观测。'],
 ['agreement',2,'git-compare','Bland–Altman 一致性分析','比较同一组受试者的两种测量方法。',[],'按顺序填写测量值 A、测量值 B。每人一行，至少提供 5 对完整数据。'],
 ['missing',4,'scan-search','结局缺失时的估计界限','比较以应答者和完整队列作分母的结果。',[['events','已观测到的事件数'],['observed','已观测到的结局数'],['eligible','符合条件的总人数']]],
 ['weights',4,'scale','调查权重','计算 Kish 有效样本量并评估权重截尾的影响。',[],'依次填写结局和正权重，每个独立观测一行，至少 5 行。'],
 ['policy',4,'landmark','政策比较','对两个时期、两个地区进行双重差分分析。',[],'每行填写事件数和总数，共 4 行。依次为政策地区实施前、实施后，对照地区实施前、实施后。'],
 ['binary',3,'columns-2','两组效应','计算风险差、风险比、比值比及其区间。',[['events_a','A 组事件数'],['total_a','A 组总数'],['events_b','B 组事件数'],['total_b','B 组总数']]],
 ['adjust',3,'list-checks','多重检验校正','比较 Benjamini–Hochberg、Holm 和 Bonferroni 校正。',[],'同一检验族至少输入 2 个 p 值，每行一个。'],
 ['equivalence',3,'equal','等效性检验','以有实际意义的对称界值进行双单侧检验。',[['estimate','效应估计值'],['se','标准误'],['df','自由度'],['margin','等效界值']]],
 ['standardize',4,'sliders-vertical','直接标化','使用共同标准人群比较粗差异与标化差异。',[],'每层一行。依次输入 A 组事件数、A 组总数、B 组事件数、B 组总数、目标权重。至少 2 个独立分层，每层每组至少各含 5 个事件和 5 个非事件。正的目标权重将归一化。'],
 ['rubin',3,'combine','多重插补结果合并','按 Rubin 法则合并估计值及其不确定性。',[],'每个插补数据集一行，填写标量估计值及标准误。至少提供 2 个使用相同估计尺度的完整数据集。'],
 ['mcnemar',3,'arrow-left-right','配对二分类变化','分析状态转变并进行 McNemar 精确检验。',[],'在同一行依次填写四种转变的计数。否→否、否→是、是→否、是→是。每人提供一对完整观测。'],
 ['ordinal',2,'list-ordered','有序评分一致性','计算线性和二次加权 κ 系数及自助法区间。',[['min_score','最低可能得分'],['max_score','最高可能得分']],'每个项目输入两个有序评分。请在相同整数尺度上至少输入 5 对完整评分。仅用于有序量表得分，切勿给身份认同排序。'],
 ['multi_rater',2,'users-round','多名编码者一致性','在部分评分缺失时估计名义尺度的 Krippendorff α 系数。',[],'每个项目一行，每位编码者一列，共 2–60 列，缺失的判断留空。至少有 5 个项目各获 2 份或以上评分。'],
 ['screening',5,'list-check','筛选一致性','核查判断分歧、κ 系数、Gwet AC1 及各类别一致率。',[['neither','双方均排除'],['a_only','仅 A 纳入'],['b_only','仅 B 纳入'],['both','双方均纳入']]],
 ['overlap',5,'blend','检索结果重叠','比较两个来源各自独有及共有的文献。',[['unique_a','来源 A 独有'],['unique_b','来源 B 独有'],['shared','A 与 B 共有']]],
 ['care',6,'heart-handshake','服务意愿与获得情况','分别估计全体应答者与有服务意愿者的需求未满足比例。',[],'同一服务的 4 个计数填在同一行。依次为希望且获得、希望但未获得、无意愿但获得、无意愿且未获得。每格至少 5 人，明确排除其他回答。'],
 ['cascade',6,'list-start','服务路径','比较各步留存率与占全部初始参与者的比例。',[],'从符合条件的人数开始，每行输入一个逐步嵌套的累积计数。即便随访不完整，各步仍须来自同一队列，且后一步人群包含于前一步。'],
 ['selection',6,'scan-eye','无应答敏感性分析','评估结局缺失对两组差异的影响。',[],'依次填写 A、B 两行，每组依次输入已观测事件数、应答者人数、符合条件人数。最后一项包含全部符合条件的参与者。'],
 ['composition_gap',6,'split','差距构成','使用 Kitagawa 分解法区分构成差异与层内差异。',[],'每个共有分层一行。依次输入 A 组事件数、A 组总数、B 组事件数、B 组总数。每人须且仅能归入一层。'],
 ['rounding',5,'scan-line','报告分母核查','根据四舍五入后的百分比和样本量，查找可能的整数分母。',[],'每行输入事件数、报告百分比（0–100）、符合条件的最大人数。保留原始小数位，使用未加权计数。'],
 ['fisher',3,'table-2','Fisher 精确检验','比较两个独立样本的比例，计算比值比的精确条件区间。',[],'按 A、B 顺序填写两个独立组的事件数和总数。请勿输入百分比或非事件数。'],
 ['omnibus',3,'chart-column','独立组比例比较','检验各组比例是否相同，计算 Cramér V，使用调整残差定位偏离。',[],'每个互斥组一行，依次输入事件数、总数。每组至少 5 个事件及 5 个非事件。组号按输入顺序排列。'],
 ['mh',7,'layers','分层比值比','采用 Mantel–Haenszel 法合并并进行条件关联检验。',[],'至少提供 2 个独立分层。每行输入 A 组事件数、A 组总数、B 组事件数、B 组总数。请先检查各层效应是否存在差异。'],
 ['logistic',7,'trending-up','Logistic 回归','估计调整后的比值比及置信区间，并进行模型诊断。',[],'输入二分类结局（0 或 1）及 1–12 个数值型预测变量。每行一个独立观测，每个预测变量至少对应 10 个事件和 10 个非事件。二分类预测变量每格至少 5 个观测。'],
 ['modified_poisson',7,'chart-no-axes-combined','改良 Poisson 回归','使用稳健标准误估计二分类结局的调整患病率比。',[],'每人一行，各行相互独立。先输入结局（0 或 1），再输入 1–12 个数值型预测变量。每个预测变量至少对应 10 个事件和 10 个非事件。二分类预测变量每格至少 5 个观测。'],
 ['welch',7,'between-horizontal-end','Welch 均值差','比较方差不等的两个均值并估计 Hedges g。',[],'按 A、B 顺序输入两行，依次填写均值、样本标准差、样本量。使用同一测量工具和尺度的两个独立组。'],
 ['rank_sum',7,'list-ordered','秩和比较','使用 Mann–Whitney 统计量比较两个独立样本的分布。',[],'每行一个观测，先输入组别（A 或 B），再输入数值得分。每组至少 5 个独立观测。'],
 ['meta_regression',9,'scatter-chart','随机效应元回归','采用 REML 和修正 Knapp–Hartung 推断评估研究层面的调节变量。',[],'每项独立研究依次输入效应、标准误、数值型调节变量。至少 10 项研究。比值类指标请使用对数比值。'],
 ['prediction_interval',9,'chart-no-axes-combined','比值预测区间','比较异质性变化时合并比值的区间与新情境下的预测区间。',[],'每种情境输入合并对数比值、标准误、研究间标准差（τ）和研究数量。至少 3 项研究。'],
 ['paired_tost',8,'between-horizontal-end','配对等效性','检验配对均值变化是否落在预设的对称界值内。',[],'在同一行输入完整配对数、基线均值、基线标准差、随访均值、随访标准差、相关系数及正的等效界值。界值与结局单位一致。'],
 ['reliability_icc',2,'chart-column','评分者间信度 · ICC','比较重复数值评分的绝对一致性与相对一致性。',[],'每人或每个项目一行，按固定列顺序填写相同 2–12 位评分者的评分。至少 10 行完整数据。'],
 ['auc',7,'chart-spline','ROC 区分度 · AUC','估计实测二分类结局与连续评分之间的一致性及不确定性。',[],'输入事件（0 或 1）、得分。分数越高表示事件越可能发生。各结局组至少 5 人。结局须独立测量，不可预测身份认同。'],
 ['clustered',8,'network','整群调查比例','估计总体比例时考虑同一地点内观测的相关性。',[],'每个独立群一行，依次输入事件数、总数。至少 5 个群。使用相互排斥的未加权计数。'],
 ['paired_rates',8,'repeat-2','配对患病率变化','比较同一批参与者在两个时间点的二分类结局。',[],'在同一行依次输入两次均未发生、仅随访时发生、仅基线时发生、两次均发生的人数。使用完整配对，每格至少 5 人。'],
 ['trend',8,'trending-up','有序趋势检验','对等间距暴露或时间类别进行 Cochran–Armitage 趋势检验。',[],'按升序填写各独立组的事件数、总数，至少 3 组。切勿对性别认同排序。'],
 ['equity_index',8,'scale','斜率不平等指数与相对不平等指数','估计有序社会指标分布上的绝对和相对差距。',[],'按暴露或资源水平由低到高输入各独立组的事件数、总数。至少 3 行，明确记录排序方向。切勿给身份认同排序。'],
 ['agreement_limits',3,'git-compare','比例等效性','根据预设界值检验两组比例差的等效性。',[],'在同一行依次输入 A 组事件数、A 组总数、B 组事件数、B 组总数和以比例表示的正界值。两组须相互独立。'],
 ['data',3,'chart-spline','回归与对比','使用协变量对结局建模，或分析配对变化。'],
 ['synthesis',3,'chart-no-axes-column','证据综合','森林图、异质性及逐项剔除分析。'],
 ['voices',2,'messages-square','编码一致性','双人编码、分歧和主题比较。'],
 ['design',1,'clipboard-pen-line','包容性调查工具','编写由参与者自行定义的选项并导出编码手册。']]
const kit=P.toolkit;kit.extend(group,tools)
let next=''
P.method=k=>{next=k;P.go('tools')}
P.register('tools',(root,s)=>{
 let filt=0,query=''
 const mode={level:0,fresh:false}
 function catalog(){
 root.innerHTML=`<div class="stack"><div class="between"><input id="mSearch" aria-label="查找方法" style="max-width:365px" placeholder="搜索方法、检验或研究任务" value="${e(query)}"><span id="mCount" aria-live="polite" class="small muted"></span></div><div class="row" id="mTabs">${group.map((g,j)=>`<button data-mtab="${j}" class="${j===filt?'primary':''}" aria-pressed="${j===filt}">${g}</button>`).join('')}</div>
 <div class="three m-grid">${tools.filter(t=>!filt||filt===t[1]).map(([key,j,ico,label,desc])=>`<button class="m-tile" data-tool="${key}"><span class="m-icon ${j%2?'':'m-rose'}">${i(ico)}</span><strong>${label}</strong><span class="muted">${desc}</span><span class="m-next">${i('arrow-up-right')}</span></button>`).join('')}</div><p id="mNone" hidden>没有匹配的工具。请清空搜索框或选择“全部工具”。</p></div>`
 const search=root.querySelector('#mSearch')
 kit.filters(root,mode,filter)
 function filter(){
  const aliases={meta_regression:'meta analysis meta regression moderator reml heterogeneity',prediction_interval:'meta analysis prediction interval pi',paired_tost:'paired tost pre post equivalence',reliability_icc:'icc intraclass correlation',auc:'roc auc delong',clustered:'survey design effect clusters',paired_rates:'paired binary change risk difference',trend:'cochran armitage',equity_index:'sii rii ridit inequality',agreement_limits:'two groups newcombe noninferiority',mh:'cmh stratified odds ratio',modified_poisson:'glm regression risk ratio robust',rank_sum:'wilcoxon ranks',selection:'tipping point',omnibus:'chi square pearson cramers',care:'counselling unmet needs wanted obtained gender affirming treatment',cascade:'retention attrition',rounding:'audit precision',binary:'risk ratio odds ratio newcombe',equivalence:'tost',adjust:'fdr bonferroni holm benjamini hochberg',scale:'cronbach alpha',data:'hc3 linear ols paired change',synthesis:'meta-analysis random effects paule mandel hartung knapp',policy:'did difference in differences',weights:'kish',multi_rater:'alpha reliability',screening:'cohen kappa',ordinal:'kappa',overlap:'jaccard',voices:'cohen kappa qualitative',agreement:'bland altman',standardize:'standardisation composition',intersection:'disclosure small groups',missing:'attrition sensitivity'}
  let count=0
  for(let tile of root.querySelectorAll('[data-tool]')){
   let corpus=(tile.innerText+' '+(aliases[tile.dataset.tool]||'')).toLowerCase()
   if(tile.style.display==='none')corpus=(tile.textContent+' '+(aliases[tile.dataset.tool]||'')).toLowerCase()
   corpus+=' '+kit.terms(tile.dataset.tool)
   corpus+=' '+(englishKeywords[tile.dataset.tool]||'').toLowerCase()
   let ok=query.trim().toLowerCase().split(/\s+/).every(v=>corpus.includes(v))
   ok=ok&&kit.accept(tile.dataset.tool,mode)
   tile.style.display=ok?'':'none';if(ok)count++
  }
  root.querySelector('#mCount').textContent=count+(count===1?' 个工具':' 个工具')
  root.querySelector('#mNone').hidden=!!count
 }
 search.oninput=()=>{query=search.value;filter()};filter()
 root.querySelectorAll('[data-mtab]').forEach(b=>b.onclick=()=>{filt=+b.dataset.mtab;catalog()})
 root.querySelectorAll('[data-tool]').forEach(b=>b.onclick=()=>tool(b.dataset.tool))
 }
 function tool(k){
 let t=tools.find(x=>x[0]===k);if(!t)return catalog()
 let [key,j,ico,label,desc,fields,hint]=t
 if(!fields)return P.go(k)
 root.innerHTML=`<div class="stack"><div class="between"><button type="button" id="mBack">${i('arrow-left')} 全部工具</button><span class="pill">${group[j]}</span></div><article class="card stack"><div><h2>${label}</h2><p class="muted">${desc}</p></div>
 <form id="mForm" class="stack"><div class="three">${fields.map(([name,text,v])=>`<label class="field">${text}${Array.isArray(v)?`<select name="${name}">${v.map(o=>`<option value="${o}">${o==='paired'?'配对样本':o==='independent'?'独立样本':o}</option>`).join('')}</select>`:`<input required name="${name}" type="number" step="any" value="${v??''}">`}</label>`).join('')}</div>
 ${hint?`<label class="field">${hint}<textarea name="text" required rows="6" placeholder="粘贴以逗号或制表符分隔的数据，不含表头"></textarea></label><div class="row"><button type="button" id="mLoad">${i('upload')} 加载 CSV 或 TSV</button><input id="mFile" type="file" hidden accept=".csv,.tsv,.txt"><label><input id="mHeader" type="checkbox"> 将首行视为表头并跳过</label><span class="small muted" id="mFileNote" role="status"></span></div>`:''}
 <div class="between"><span class="muted small">${i('shield-check')} 输入内容留在本机。${k==='rounding'?'请输入 0–100 范围内的已发表百分比，并保留末尾的零。':'比例请输入 0–1 之间的小数，计数仅输入数字。'}</span><button class="primary">${i('calculator')} 计算</button></div></form></article><div id="mOut" aria-live="polite"></div></div>`
 root.querySelector('#mBack').onclick=catalog;window.scrollTo(0,0)
 const form=root.querySelector('form'),out=root.querySelector('#mOut')
 let rev=0,reading=false;form.oninput=()=>{reading=false;rev++;out.classList.remove('m-error');out.replaceChildren()}
 if(hint){
  P.serviceMap(form,s,k)
  const file=root.querySelector('#mFile'),text=form.elements.text,note=root.querySelector('#mFileNote')
  root.querySelector('#mLoad').onclick=()=>file.click()
  file.onchange=async()=>{
   const f=file.files[0];file.value='';if(!f)return
   const retained=text.value.trim()?' 已保留上次输入。':''
   form.oninput()
   note.textContent='正在读取所选表格…'
   if(f.size>3e6){note.textContent='请选择不超过 3 MB 的 UTF-8 表格。'+retained;return}
   let current=rev,header=root.querySelector('#mHeader').checked;reading=true
   try{
    let body=(await f.text()).replace(/^\uFEFF/,'')
    if(current!==rev||!root.isConnected)return
    if(header)body=body.replace(/^[^\r\n]*(?:\r\n?|\n|$)/,'')
    if(!body.trim()||body.includes('\uFFFD')||body.includes('\x00'))throw Error()
    controls.study();text.value=body;text.dispatchEvent(new Event('input',{bubbles:true}))
    note.textContent='已在当前页面加载。请核对首行数据和列顺序。'
   }catch{if(current===rev)note.textContent='请选择非空的 UTF-8 表格。'+retained}finally{if(current===rev)reading=false}
  }
  form.addEventListener('input',ev=>{if(ev.target===text||ev.target.id==='mHeader')note.textContent=''})
 }
 const controls=kit.mount(form,k)
 form.onsubmit=async ev=>{
 ev.preventDefault()
 if(reading)return
 let n=++rev;out.classList.remove('m-error');out.textContent='正在计算…'
 try{
 const params=Object.fromEntries(new FormData(form)),run=new Date().toISOString()
 controls.collect(params)
 const link=form.mapped&&form.mapped.values===params.text?form.mapped:null
 const encoded=new TextEncoder().encode(JSON.stringify([k,params]))
 const inputSHA256=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',encoded)),v=>v.toString(16).padStart(2,'0')).join('')
 let r=await P.api('methods/'+k,params)
 if(n!==rev||s!==P.state()||!out.isConnected)return
 controls.label(r)
 let table=r.table,summary=[r.title,r.method,table.slice(0,41).map(a=>a.join(' | ')).join('\n'),table.length>41?'显示前 40 行。可另行导出完整表格。':'',r.note].filter(Boolean).join('\n\n')
 out.innerHTML=`<article class="card stack"><div class="between"><h3>${e(r.title)}</h3><div class="row"><button id="mCsv">${i('download')} CSV</button><button id="mPin">${i('notebook-pen')}添加研究发现</button></div></div><p>${e(r.method)}</p><div class="table-wrap" style="max-height:400px"><table>${table.slice(0,401).map((a,j)=>'<tr>'+a.map(x=>j?'<td>'+e(x)+'</td>':'<th>'+e(x)+'</th>').join('')+'</tr>').join('')}</table></div>${table.length>401?'<p>此处预览 400 行，CSV 包含全部行。</p>':''}<p class="callout">${e(r.note)}</p><span class="small muted">分享前请核查较小计数。点击“添加研究发现”后，结果才会写入研究项目。</span></article>`
 out.querySelector('#mCsv').onclick=()=>P.download('ZCL-'+key+'.csv','\uFEFF'+P.csv(table),'text/csv')
 out.querySelector('#mPin').onclick=()=>P.pin({title:r.title,body:summary,rows:table.slice(0,41),analysis:{method:k,run,inputSHA256},source:link?.source||'统计方法工具箱',refs:link?.refs})
 controls.compare(out,inputSHA256,r,params)
 out.scrollIntoView({block:'nearest'})
 }catch(err){if(n===rev&&s===P.state()&&out.isConnected){out.className='m-error';out.textContent=err.message}}
 }
 }
 if(next){let k=next;next='';tool(k)}else catalog()
})
})()
