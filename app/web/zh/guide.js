/* Local research planning aids. Nothing here is counted as study evidence. */
(()=>{
const {el,esc:e,icon:i}=P
const terms=['transgender','gender diverse','gender nonconforming','nonbinary','non-binary','gender minority','trans people','trans men','trans women']
const references=[
 ['测量与自我描述','美国国家科学院等，2022 年','https://doi.org/10.17226/26424'],
 ['跨性别健康研究伦理','Transgender Health, 2017','https://doi.org/10.1089/trgh.2017.0012'],
 ['与跨性别社群携手开展研究','Trans Health Research, Australia','https://www.transresearch.org.au/professional/engagement'],
 ['服务意愿与实际获得情况','Bolstad 等，2025 年','https://doi.org/10.1186/s12889-025-25243-1'],
 ['医疗服务可及性与地区背景','Trans PULSE Canada，2019 年调查','https://pmc.ncbi.nlm.nih.gov/articles/PMC8695530/'],
 ['理解受访者报告的就医障碍','Fisher 等，2024 年','https://doi.org/10.1007/s40618-023-02251-9']]
const topics=[
 ['服务可及性与未满足需求','heart-handshake',['access to care','unmet need','gender-affirming care','counselling','barriers to care'],
 '谁希望获得服务？谁实际获得了服务？','区分实际获得、个人意愿、未满足需求和尚不确定的意愿。有些人可能接受了自己并不希望获得的服务。注明时间范围，分别报告四类回答。',
 ['界定服务内容，说明向哪些人提问。','区分全体作答者与希望获得服务者。','说明如何统计等待、遭到拒绝、意愿不确定和未接触服务等情况。'],
 [['care','服务意愿与获得'],['cascade','服务路径'],['selection','无应答'],['omnibus','组间比较'],['clustered','整群调查'],['agreement_limits','率的等效性']],
 '为每项服务梳理分母。区分符合条件者、被问及者、作答者、希望获得服务者与获得了所需服务者。保留未提出需求却接受服务、意愿不确定以及信息缺失的情况。仅在分子和分母对应相同人群、时段和服务时计算比例。比较服务使用者遇到的障碍与有意愿者未满足的需求。指出报告中的矛盾并列明需要核实的单元格。',[3,4,5]],
 ['性别认同测量','list-checks',['gender identity measurement','self-identification','two-step','gender identity question','multiple response'],
 '受访者如何描述自己？','分别记录自我描述、出生时指定性别、性取向和行政登记标记。保留原始选项、当地用语和不同问卷版本之间的变化。',
 ['核实是否允许多选和自行填写。','区分回答次数和去重后的作答人数。','记录由谁提出、审核和翻译这些表述。'],
 [['design','调查工具设计'],['identity','作答核查'],['intersection','披露风险审查']],
 '编制测量指标对照表，保留资料原文。区分参与者自选的描述、研究者的分组、行政编码与作答状态。注明是否允许多选以及分母的统计方法。标出无法直接对应的定义，不推断任何人的身份。提出可供社群审阅的备选表述。',[0,1]],
 ['福祉与支持','sprout',['quality of life','wellbeing','well-being','resilience','social support','belonging'],
 '对受访者而言，分数越高意味着什么？','对齐量表版本、计分方向和随访时长。分别呈现支持、归属感、心理韧性和心理困扰等结局。',
 ['核对译文、条目计分方向及经验证的分值范围。','区分重复观测和独立样本。','与社群伙伴讨论多大的差异具有实际意义。'],
 [['scale','量表信度'],['welch','Welch 均值差'],['rank_sum','秩和检验'],['equivalence','等效性'],['paired_tost','配对等效性'],['auc','评分区分度']],
 '梳理文献中福祉和支持的测量方法。记录量表、计分方向、验证人群、语言和测量时间。区分组均值和个体内变化。检查可能的天花板效应与地板效应。指出哪些数据反映了优势、心理韧性或归属感。请勿把筛查阈值当作诊断。',[0,2,3]],
 ['公平性与情境','layers',['intersectionality','geographic disparities','rural','structural stigma','insurance','housing'],
 '统一比较口径后，哪些差异依然存在？','人群构成会影响粗略比较的结果。标准化前，先确定需考虑哪些情境分层，核实两组在各层中是否都有观测值，并商定目标人群。',
 ['说明选择参照人群的依据。','核实各层互不重叠，且两组在各层均有样本。','在报告交叉分组前审查披露风险。'],
 [['standardize','标准化'],['composition_gap','差异分解'],['mh','分层优势比'],['modified_poisson','患病率比'],['equity_index','资源梯度']],
 '说明每项比较的参照组、分析单位、研究场景及符合条件的基数。区分人群构成差异与层内差异。核实各比较人群是否都有相应数据，以及共同效应是否有意义。指出合理的情境解释和潜在混杂因素。请勿把身份认同归为不公平的成因。',[4,0,1]],
 ['政策与时间','landmark',['policy change','health insurance','legal gender recognition','health services','longitudinal'],
 '政策何时真正惠及研究对象？','区分政策发布、实施与实际可及的时间。将暴露时间窗与调查日期对应起来，并考虑资格条件的变化。',
 ['区分多轮横断面调查与对同一人群的随访。','评估干预前趋势、样本重叠与其他同期变化。','记录各轮调查中资格条件与无应答情况的变化。'],
 [['policy','政策比较'],['mcnemar','配对变化'],['selection','无应答'],['weights','调查权重'],['trend','趋势检验'],['paired_rates','配对率']],
 '按辖区梳理政策实施、各轮测量和资格条件的时间线。识别同期变化、既往趋势证据、重复参与者及聚类情况。说明每项拟议比较的假设。区分文献报告的关联和政策效应。法律描述仅用于交代研究背景，不能作为现行法律建议。',[4,1]],
 ['伙伴协作与叙事','messages-square',['community engagement','participatory','co-design','qualitative','lived experience'],
 '分析以谁的解读为依据？','记录伙伴如何选择问题、解读不同意见并审阅结果反馈方案。材料分析许可与引文使用许可须分别确认。',
 ['记录决策权限与报酬安排。','针对每种用途，分别核实语言可及性和使用许可。','记录未解决的分歧和回应渠道。'],
 [['design','伙伴决策'],['voices','质性研究室'],['multi_rater','编码一致性'],['ordinal','有序评分'],['reliability_icc','连续评分']],
 '区分参与者的陈述、研究者的推断和伙伴审阅的内容。保留不同解读及用语决策。说明每个阶段社群参与的证据。拟定易于理解和回答的反馈问题，避免代替参与者发言。请勿复制可识别个人身份的引文。',[1,2]],
 ['证据综合','book-open-check',['systematic review','meta-analysis','scoping review','patient reported outcomes'],
 '这些估计能否回答同一个问题？','跟踪研究人群、重复使用的队列、结局时间窗以及不兼容的作答定义。结合所在行或亚组总数核对百分比。',
 ['分别保留研究和报告的标识符。','检查非互斥的回答类别及分母变化。','就效应尺度、研究重叠和敏感性分析达成一致。'],
 [['rounding','分母核查'],['screening','筛选一致性'],['overlap','来源重叠'],['synthesis','Meta 分析'],['meta_regression','调节变量'],['prediction_interval','预测区间']],
 '按队列、出版物、招募场景、结局、随访、加权方式和分析单位绘制证据图谱。标记重复使用的样本、不一致的分母及性别定义的变化。说明哪些估计可按统一尺度比较。保留未解决的差异以待核实，区分信息缺失与支持某现象不存在的证据。',[5,3,0]],
 ['发表与隐私','shield-check',['data privacy','research ethics','confidentiality','disclosure','community dissemination'],
 '哪些内容适合分享？','地理位置、年龄、服务和个人叙事等信息组合后可能暴露身份。请一并审查关联表格、公开引文、既往发布内容和社群偏好。',
 ['检查罕见的交叉分组以及可反推的补集。','分别确认引用和传播的许可。','用通俗语言说明样本支持哪些结论。'],
 [['intersection','小样本单元格'],['identity','关联边际合计'],['design','结果反馈计划']],
 '为所提供的摘要拟定发布核对清单。检查关联边际合计、罕见组合和情境细节带来的间接识别风险。建议哪些内容应暂缓公开、合并呈现或退回审阅。请勿尝试还原隐藏的单元格。用通俗语言说明估计结果及其样本适用范围。',[1,2,0]]
]
const expression=a=>'('+a.map(x=>'TITLE_ABS:"'+x+'"').join(' OR ')+')'
const prompt=t=>t[7]+'请使用所提供记录的方括号标识符引用资料。区分报告值与自行计算的结果，逐一说明分母。请勿补填缺失值或擅自假定人群标签。'
P.guideTasks=topics.map(t=>[t[0]+' · 研究指南',prompt(t)])
const sessions=new WeakMap()
P.register('guide',(root,s)=>{
 let ui=sessions.get(s)
 if(!ui){ui={index:0,drafts:{}};sessions.set(s,ui)}
 function draw(){
  const t=topics[ui.index],title=t[0]
  const defaultQuery=expression(terms)+' AND '+expression(t[2])
  const mem=ui.drafts[ui.index]??={query:defaultQuery}
  const saved=s.guide||[]
  root.innerHTML=`<div class="stack"><div class="guide-cards">${topics.map(([name,icon],j)=>`<button data-guide="${j}" aria-pressed="${ui.index===j}">${i(icon)}<span>${e(name)}</span></button>`).join('')}</div>
  <div class="guide-main"><section class="card stack"><div class="between"><span class="pill">${e(title)}</span><small class="muted">研究规划</small></div>
  <h2>${e(t[3])}</h2><p>${e(t[4])}</p>
  <ol class="guide-list">${t[5].map(a=>'<li>'+e(a)+'</li>').join('')}</ol>
  <div class="row">${t[6].map(([k,n])=>`<button data-route="${k}">${e(n)} ${i('arrow-up-right')}</button>`).join('')}</div>
  <form id="gdForm" class="stack"><label class="field">本研究的决策<textarea rows="2" name="decision" maxlength="2000" required placeholder="记录采用的定义或分析方案。">${e(mem.decision)}</textarea></label><label class="field">决策依据与合作伙伴意见<textarea name="why" rows="2" maxlength="2000" required placeholder="依据是什么？还有哪些问题待解决？">${e(mem.why)}</textarea></label>
  <div class="between"><small class="muted">尚未记录的草稿只保留在本标签页。</small><button class="primary">${i('bookmark')} 记录决策</button></div></form></section>
  <aside class="stack"><article class="card stack"><h3>构建文献检索式</h3><label class="field">Europe PMC 检索式<textarea id="gdQuery" rows="6" maxlength="1000">${e(mem.query)}</textarea></label>
  <p class="small muted">请根据研究情境和语言调整用词。下一步可继续编辑检索式。</p>
  <div class="row"><button id="gdSend" class="primary">${i('search')} 准备检索</button><button id="gdReset">重置</button></div></article>
  <article class="card stack"><h3>使用模型审阅</h3><details><summary>查看任务</summary><p>${e(prompt(t))}</p></details><p class="small muted">请在模型助手中核对请求并选择资料来源。此处不会发送任何资料。</p>
  <button id="gdPrompt">${i('sparkles')} 准备提示词</button></article>
  <article class="card stack"><h3>延伸阅读</h3>${t[8].map(j=>{let [name,src,url]=references[j];return `<div><a href="${url}" class="pw-link" target="_blank" rel="noopener noreferrer">${e(name)} ${i('external-link')}</a><p class="muted small">${e(src)}</p></div>`}).join('')}<small class="muted">链接将打开外部网站。此处资源与已纳入证据分开管理。</small></article></aside></div>
  <div class="card stack"><div class="between"><h3>研究决策 · ${saved.length}</h3>${saved.length?'<button id="gdExport">导出 CSV</button>':''}</div>
  ${saved.map(x=>`<div class="callout"><div class="between"><b>${e(x.topic)} · ${e(x.when.slice(0,10))}</b><button class="ghost" data-gdelete="${e(x.id)}">删除</button></div><p>${e(x.decision)}</p><p>${e(x.why)}</p></div>`).join('')||'<p class="muted">请在上方记录并保存决策。研究报告可选取已记录的项目决策。</p>'}</div></div>`
  for(let b of root.querySelectorAll('[data-guide]'))b.onclick=()=>{ui.index=+b.dataset.guide;draw();root.querySelector('[aria-pressed=true]').focus({preventScroll:true})}
  for(let b of root.querySelectorAll('[data-route]'))b.onclick=()=>P.method(b.dataset.route)
  el('gdQuery').oninput=x=>mem.query=x.target.value
  el('gdReset').onclick=()=>{mem.query=defaultQuery;el('gdQuery').value=defaultQuery}
  el('gdSend').onclick=()=>{const q=mem.query.trim();if(!q||q.length>1000)return P.toast('请输入 1 至 1,000 个字符。','error');P.prepareQuery(q)}
  el('gdPrompt').onclick=()=>P.preparePrompt(prompt(t))
  const form=el('gdForm')
  form.oninput=x=>mem[x.target.name]=x.target.value
  form.onsubmit=ev=>{ev.preventDefault();const decision=form.elements.decision.value.trim(),why=form.elements.why.value.trim();if(!decision||!why)return P.toast('请填写两个字段。','error')
   ;(s.guide??=[]).push({topic:title,decision,why,when:new Date().toISOString(),id:P.uid()});P.save('记录研究决策');mem.decision=mem.why='';draw();P.toast('已记录决策。请保存项目以保留更改。')}
  for(let b of root.querySelectorAll('[data-gdelete]'))b.onclick=()=>{if(confirm('从项目中删除这项决策吗？')){s.guide=saved.filter(x=>x.id!==b.dataset.gdelete);P.save('已删除研究决策');draw()}}
  if(saved.length)el('gdExport').onclick=()=>P.download('Decisions.csv','\uFEFF'+P.csv([['主题','决策','原因','时间（UTC）'],...saved.map(x=>[x.topic,x.decision,x.why,x.when])]),'text/csv')
 }
 draw()
})
})()
