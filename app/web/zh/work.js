(()=>{
const {esc:e,el,icon:i,download,toast,show}=P
const first=(root,k)=>root.querySelector(k), clicks=(root,k,fn)=>root.querySelectorAll(k).forEach(x=>x.onclick=()=>fn(x))
const short=(s,len=90)=>String(s||'').length>len?String(s).slice(0,len-1)+'…':String(s||'')
const date=x=>String(x||'').slice(0,10)
const list=v=>Array.isArray(v)?v:[]
const link=(page,label)=>`<a href="#${page}" class="pw-link">${e(label)} ${i('arrow-up-right')}</a>`
const trail=s=>[
 ['明确研究问题',!!s.question,'project'],
 ['记录社群关注的重点',!!(s.design.partnership||s.design.impact||s.design.decisions?.length),'design'],
 ['收集证据或开展分析',!!(s.library.length||s.voices.excerpts?.length||s.quant.data||s.quant.synthesis||s.notes.length),'library'],
 ['审核研究发现',s.notes.some(n=>ready(s,n)),'notebook'],
 ['制定结果反馈计划',!!s.design.returnPlan,'design']]
function tcard(p,icon,title,desc,c){return `<a class="pw-tile" href="#${p}"><div class="between"><span class="pw-emblem ${c}">${i(icon)}</span>${i('arrow-up-right')}</div><strong>${title}</strong><span>${desc}</span></a>`}
function help(){
 const d=show(`<div class="stack"><div class="between"><h2>使用张橙萌的实验室</h2><button data-cancel aria-label="关闭">${i('x')}</button></div>
 <p>这是与跨性别、非二元及多元性别社群共同开展研究的本地工作台。请尊重每个人的自称，并记录由谁决定测量内容、公开哪些解读以及如何分享结果。</p>
 ${[
 ['开始或继续研究','在顶栏为研究命名。选择“打开”可载入 .prism 项目。每次结束工作或刷新页面前请保存。文件将下载到浏览器指定的文件夹，之后可在新会话中打开。'],
 ['社群与测量','在“研究设计”中记录合作决策，生成可打印的问卷和编码手册。说明设置各项敏感问题的理由。允许参与者自愿描述自身，尊重当地语言，区分未作答和主动跳过。'],
 ['文献与评价','用核心概念及同义词构建检索式。在 Europe PMC 中使用简短检索词和布尔运算符。核对检索记录、去重，并在“证据评阅”中决定是否纳入。逐项对照原文核实结论。'],
 ['数据与综合','请使用已去标识的数据并检查表头，明确选择结局，与社群伙伴共同设定隐私保护阈值。合并研究前，请核实效应量尺度、独立性和观察时间窗的可比性。“方法工具箱”另提供研究设计和敏感性分析工具。'],
 ['质性分析','导入获准使用的摘录，建立编码手册，比较两轮编码。请分开存放可识别身份的信息，核查引用许可及语境带来的再识别风险。通过联合展示关联质性主题与定量结果。'],
 ['模型与研究发现','仅使用已获授权且无法识别个人的信息。模型助手支持本地服务和远程服务。请主动选择项目记忆和历史对话，使用“添加 API 密钥”配置服务商或自定义接口。授权发送前先核对内容，保存经核查的研究发现，注明出处并提供通俗解读。'],
 ['报告与隐私','报告仅包含预览中所列章节。发布前请检查小样本单元格、引文以及可能暴露身份的特征组合。项目文件可加密保存。导出的 CSV、Word 和文本文件未加密，请保存在可信设备上。'],
 ].map(([h,x])=>`<details><summary>${h}</summary>${x}</details>`).join('')}
 <p class="muted small">张橙萌的实验室 1.8.3 · 供科研使用。临床决策需结合个体情况与专业判断。</p></div>`)
}
el('help').onclick=help
P.register('home',(root,s)=>{
 let done=trail(s).filter(x=>x[1]).length,started=!['未命名研究','Untitled study'].includes(s.title)||s.question||s.log.length>0||s.notes.length>0||s.library.length>0||Object.values(s.design).some(v=>v?.length)||Object.values(s.protocol).some(v=>v?.length)||s.voices.excerpts?.length||s.guide?.length||s.memory?.length
 let pathways=[
 ['library','book-open-text','文献检索','检索公开文献索引，整理参考文献。',''],
 ['data','chart-no-axes-combined','数据分析','探索研究结局，比较不同群体。','blush'],
 ['voices','messages-square','质性研究','为叙述材料编码，梳理主题之间的联系。',''],
 ['assistant','sparkles','模型助手','借助模型分析所选证据。','blush']]
 root.innerHTML=`<section class="pw-hero"><div class="pw-copy">
 <div class="pw-brow"><span class="pw-flag" aria-hidden="true"></span>跨性别健康研究</div>
 <h1>${started?e(short(s.title,55)):'研究工作台'}</h1>
 <p>${e(s.question?short(s.question,156):'将社群视角、研究证据与数据分析融入同一项研究。')}</p>
 <div class="row"><button id="heroStart" class="primary">${i(started?'pen-line':'plus')} ${started?'编辑研究':'新建研究'}</button><button id="heroSecond">${i(started?'clipboard-pen-line':'folder-open')} ${started?'研究设计':'打开项目'}</button></div></div></section>
 <div class="between pw-hline"><h2>研究路径</h2>${link('tools','浏览全部工具')}</div>
 <div class="pw-paths">${pathways.map(x=>tcard(...x)).join('')}</div>
 <div class="pw-columns">
 <section class="card pw-overview"><div class="between"><h2>研究概览</h2>${link('reports','查看报告')}</div>
 <div class="pw-counts">${[['library',s.library.length,'文献'],['screen',s.library.filter(x=>x.status==='included').length,'已纳入'],['voices',s.voices.excerpts?.length||0,'摘录'],['notebook',s.notes.length,'研究发现']].map(([p,n,l])=>`<a href="#${p}"><b>${n}</b>${l}</a>`).join('')}</div>
 <div class="between"><h4>近期操作</h4>${s.log.length?link('reports','审计日志'):''}</div>
 ${s.log.length?s.log.slice(-3).reverse().map(x=>`<div class="pw-entry"><span>${e(x.event)}</span><time>${e(date(x.when))}</time></div>`).join(''):`<div class="pw-first">${i('history')}<div><b>准备开始</b><p>研究过程中的操作将显示在这里。</p></div></div>`}</section>
 <section class="card"><div class="between"><h2>研究清单</h2><span class="pill">${done} / 5</span></div><div class="pw-meter"><span style="width:${20*done}%"></span></div>
 ${trail(s).map(([label,ok,p])=>`<button class="ghost pw-step ${ok?'done':''}" data-step="${p}">${i(ok?'circle-check':'circle')}<span>${label}</span>${i('chevron-right')}</button>`).join('')}</section></div>
 <div class="pw-foot">${i('heart-handshake')}<span>参与研究出于自愿。请尊重参与者是否自我描述的选择，以社群伙伴便于使用的形式反馈研究发现。</span></div>`
 el('heroStart').onclick=()=>P.project(!started)
 el('heroSecond').onclick=()=>started?P.go('design'):el('open').click()
 clicks(root,'[data-step]',b=>b.dataset.step==='project'?P.project():P.go(b.dataset.step))
})
const addBtn=(ico,lab,id,cls='')=>`<button type="button" class="${cls}" id="${id}">${i(ico)} ${lab}</button>`
function noteEdit(s,n){
 let v=n||{id:P.uid(),title:'',body:'',refs:[],context:'',source:'研究团队',plain:'',created:new Date().toISOString()},studies=s.library.filter(r=>r.status==='included'||list(v.refs).includes(r.id))
 for(let id of list(v.refs))if(!studies.some(x=>x.id===id))studies.push({id,title:'已移除的来源',status:'missing'})
 let d=show(`<form class="stack"><h2>${n?'审核研究发现':'新增研究发现'}</h2><label class="field">研究发现标题<input id="nTitle" required value="${e(v.title)}" maxlength="180"></label><label class="field">观察或结果<textarea id="nBody" required rows="5">${e(v.body)}</textarea></label>
 <label class="field">来源或方法<input id="nSource" value="${e(v.source)}"></label>
 <label class="field">背景、不确定性或意见分歧<textarea id="nContext">${e(v.context)}</textarea></label>
 <details class="pa-share" open><summary>与社群读者分享研究发现</summary>
 <div class="stack"><p>填写以下五项并审核通过后，即可将此发现纳入社群报告。研究笔记可保持私密。请采用受访者认可的包容性用语，避免包含可识别个人身份的联系方式或参与者信息。</p>
 <label class="field">这个结果回答了什么问题？<textarea id="nPrompt" maxlength="600" rows="2" placeholder="描述这项估计或比较">${e(v.prompt)}</textarea></label>
 <label class="field">纳入了哪些人？涵盖哪个时期？<textarea id="nScope" maxlength="900" rows="2" placeholder="纳入条件、研究场景和时间窗">${e(v.scope)}</textarea></label>
 <label class="field">统计或加权的对象是什么？<textarea id="nBasis" maxlength="900" rows="2" placeholder="说明每个数值的分母、权重或其他计算方法">${e(v.basis)}</textarea></label>
 <label class="field">面向社群伙伴的通俗解读<textarea id="nPlain" rows="3">${e(v.plain)}</textarea></label>
 <label class="field">读者如何私下提出疑问？<textarea id="nRoute" maxlength="900" rows="2" placeholder="说明私下反馈的渠道、答复人和答复时间">${e(v.route)}</textarea></label>
 <p class="muted small" id="nStatus" role="status"></p></div></details>
 ${studies.length?`<details><summary>关联证据（共${studies.length} 项）</summary><div class="stack" style="max-height:220px;overflow:auto">${studies.map(r=>`<label><input type="checkbox" name="cite" value="${e(r.id)}" ${list(v.refs).includes(r.id)?'checked':''}>${e(r.title)}${r.status!=='included'?' · 不可用于报告':''}</label>`).join('')}</div></details>`:'<p class="muted small">请先在“证据评阅”中纳入文献，再将其关联至此项发现。</p>'}
 ${v.parentChanged?'<p class="callout">作为依据的研究发现已修订或移除。再次批准前，请重新核查解读及其证据。</p>':''}
 <label><input type="checkbox" id="nReady" ${v.reviewed?'checked':''}>我已核对原始证据，同意将此项发现用于报告。</label>
 <div class="row"><button type="button" data-cancel>取消</button><button class="primary">保存研究发现</button></div></form>`)
 const form=d.querySelector('form')
 const publicFields=()=>Object.fromEntries(['prompt','scope','basis','plain','route'].map(k=>[k,el('n'+k[0].toUpperCase()+k.slice(1)).value.trim()]))
 function shareStatus(){let fields=publicFields(),total=Object.values(fields).filter(Boolean).length
  el('nStatus').textContent=total===5?(el('nReady').checked?'保存后即可纳入社群报告。':'请审核并批准此项发现后再分享。'):'仅用于研究记录。社群报告的 5 项内容中还有'+(5-total)+' 项未填写。'}
 form.addEventListener('input',x=>{if(x.target.id!=='nReady')el('nReady').checked=false;shareStatus()});shareStatus()
 form.onsubmit=x=>{x.preventDefault()
 if(!el('nTitle').value.trim()||!el('nBody').value.trim())return
 let refs=new FormData(form).getAll('cite')
 if(el('nReady').checked&&refs.some(id=>!s.library.some(r=>r.id===id&&r.status==='included'))){
  const detail=form.querySelector('details');if(detail)detail.open=true
  el('nReady').checked=false
  let hint=form.querySelector('#nAlert')
  if(!hint){hint=document.createElement('p');hint.id='nAlert';hint.setAttribute('role','alert');hint.className='callout';form.insertBefore(hint,el('nReady').parentElement)}
  hint.textContent='请检查失效的关联。重新纳入来源，或在核查此项发现后手动解除关联。'
  return
 }
 const edits={title:el('nTitle').value.trim(),body:el('nBody').value.trim(),source:el('nSource').value,context:el('nContext').value,...publicFields(),reviewed:el('nReady').checked}
 const sameLinks=refs.length===list(v.refs).length&&refs.every(id=>list(v.refs).includes(id))
 if(n&&sameLinks&&Object.entries(edits).every(([k,t])=>(v[k]??(k==='reviewed'?false:''))===t)){d.close();return}
 if(v.rows&&v.body!==edits.body){delete v.rows;delete v.analysis}
 Object.assign(v,edits,{refs,updated:new Date().toISOString()})
 if(v.reviewed)delete v.parentChanged
 if(!n)s.notes.unshift(v);else P.invalidateChildren(v.id)
 P.save(v.reviewed?'已审核一项研究发现':'已保存研究发现草稿');d.close();P.refresh()}
}
const broken=(s,n)=>list(n.refs).some(id=>!s.library.find(r=>r.id===id&&r.status==='included'))
const ready=(s,n)=>n.reviewed&&!n.parentChanged&&!broken(s,n)
const canShare=n=>['prompt','scope','basis','plain','route'].every(k=>typeof n[k]==='string'&&n[k].trim())
const publicText=n=>[n.prompt,'纳入人群：'+n.scope,'如何理解这些数字：'+n.basis,n.plain,'提问与更正：'+n.route].join('\n\n')
P.register('notebook',(root,s)=>{
 function render(q=''){
 let notes=s.notes.filter(n=>[n.title,n.source,n.body,n.context].join(' ').toLowerCase().includes(q.toLowerCase()))
 el('notes').innerHTML=notes.length?notes.map(n=>`<article class="card stack"><div class="between"><span class="pill ${ready(s,n)?'':'pink'}">${broken(s,n)||n.parentChanged?'重新核查来源':ready(s,n)?'已审核':'草稿'}</span><small class="muted">${e(date(n.updated||n.created))}</small></div><h3>${e(n.title)}</h3><pre style="max-height:260px;overflow:auto">${e(n.body)}</pre>${n.context?`<p class="callout">${e(n.context)}</p>`:''}
 ${list(n.refs).map(id=>`<small>${i('link')} ${e(s.library.find(r=>r.id===id)?.title||'来源不可用')}</small>`).join('')}<div class="between"><span class="small muted">${e(n.source)}</span><div class="row"><button data-note="${e(n.id)}">审核</button><button class="ghost" aria-label="删除研究发现" data-delete="${e(n.id)}">${i('trash-2')}</button></div></div></article>`).join(''):`<div class="card stack"><h3>${s.notes.length?'无匹配记录':'记录第一项研究发现'}</h3><p class="muted">撰写笔记，或从其他工作区保存估计值、提取结果或主题。</p></div>`
 clicks(root,'[data-note]',b=>noteEdit(s,s.notes.find(n=>n.id===b.dataset.note)))
 clicks(root,'[data-delete]',b=>{if(confirm('要从项目中删除这项研究发现吗？')){P.invalidateChildren(b.dataset.delete);s.notes=s.notes.filter(n=>n.id!==b.dataset.delete);P.save('已移除一项研究发现');P.refresh()}})
 }
 root.innerHTML=`<div class="stack"><div class="between"><input id="noteSearch" aria-label="搜索研究发现" style="max-width:400px" placeholder="搜索研究发现">${addBtn('plus','新增研究发现','addNote','primary')}</div><div id="notes" class="stack"></div></div>`
 el('addNote').onclick=()=>noteEdit(s);el('noteSearch').oninput=x=>render(x.target.value);render()
})
const cite=r=>[short(r.authors,400),r.year&&'('+r.year+')',r.title,r.journal,r.doi?'https://doi.org/'+r.doi:''].filter(Boolean).join(' ')
const pretty=r=>[r.summary,r.methods,r.digest?'源文件 SHA-256 '+r.digest:''].filter(Boolean).join('\n')
async function wordSections(selected){
 return Promise.all(selected.map(async({chart,heading,text,rows})=>{
 const section={heading,text,rows};if(!chart)return section
 const url=URL.createObjectURL(new Blob([await P.withFangSong(chart)],{type:'image/svg+xml;charset=utf-8'}))
 try{
  let img=new Image();img.src=url;await img.decode()
  let canvas=document.createElement('canvas');canvas.width=img.naturalWidth*3;canvas.height=img.naturalHeight*3
  canvas.getContext('2d').drawImage(img,0,0,canvas.width,canvas.height)
  section.png=canvas.toDataURL('image/png').split(',')[1]
  return section
 }finally{URL.revokeObjectURL(url)}
 }))
}
function sections(s,community){
 let refs=s.library.filter(r=>r.status==='included'),notes=s.notes.filter(n=>ready(s,n)),d=s.design,v=s.voices
 let out=[]
 const put=(key,heading,text,rows,checked=true)=>{if(text||rows?.length>1)out.push({key,heading,text:text||'',rows:rows?.length>1?rows:undefined,checked})}
 if(!community)put('question','研究问题',[s.question,s.area].filter(Boolean).join('\n'))
 if(community){
  notes.filter(canShare).forEach((n,j)=>put('plain'+j,'研究发现 · '+(j+1),publicText(n)))
  if(out.length)put('slip','私下反馈','此处可留空。请使用对应发现旁列出的渠道反馈。无需提供姓名或身份信息。\n\n你想讨论哪一项表述？\n\n________________________________________________\n\n你希望我们修改或解释哪些内容？\n\n________________________________________________\n\n________________________________________________\n\n你可以提出私下交流的请求，也可以自行分享这份意见。发送文件前请检查文档属性。软件不会自动向研究团队发送任何内容。')
  put('reply','分享结果与征求反馈',d.returnPlan,null,false)
  put('impact','社群关注的重点',d.impact,null,false)
  return out
 }
 const plan=list(s.protocol.versions).at(-1)
 if(plan)put('protocol','已记录的研究方案 · 版本 '+s.protocol.versions.length,[plan.when,plan.why,...Object.entries(plan.values).map(([k,v])=>({question:'研究问题',benefit:'社群获益',eligible:'研究人群与背景',measure:'主要结局或解读目标',denom:'分母与参与情况',method:'分析与其他可能解释',release:'发布与反馈计划'}[k]||k)+'\n'+v),'SHA-256 '+plan.hash].join('\n\n'),null,false)
 put('plan','研究参与和决策',[['共同决策',d.partnership],['社群关注的重点',d.impact],['资源',d.resources],['数据管理',d.privacy],['结果反馈',d.returnPlan]].filter(a=>a[1]).map(a=>a.join('\n')).join('\n\n'),null,false)
 if(s.guide?.length)put('guide','研究决策','由研究团队记录，每条说明一项设计或报告决定。',[['领域','决定','理由','记录日期'],...s.guide.map(r=>[r.topic,r.decision,r.why,date(r.when)])],false)
 put('review','证据筛选',s.library.length?'当前文献库的筛选结果，每条保留的记录计数一次。':'',s.library.length?[['决定','记录数'],...['pending','included','excluded','maybe'].map(k=>[({pending:'待筛选',included:'已纳入',excluded:'已排除',maybe:'待复核'})[k],s.library.filter(a=>a.status===k).length])]:[])
 put('search','检索历史','',[['日期','来源','检索式','新增','合并'],...list(s.searchHistory).map(x=>[date(x.when),x.provider,x.query,x.added,x.duplicates])],false)
 const plain=[]
 for(let [j,n] of notes.entries()){
  let rows=list(n.rows),valid=rows.length>1&&rows.length<=41&&rows.every(a=>Array.isArray(a)&&a.length>0&&a.length<=8&&a.length===rows[0].length)
  const tableText=valid?rows.map(a=>a.join(' | ')).join('\n'):''
  const structured=tableText&&n.body.includes(tableText)
  let content=[structured?(n.body.startsWith(n.title+'\n\n')?n.body.slice(n.title.length+2):n.body).replace(tableText,'').replace(/\n{3,}/g,'\n\n'):n.body,n.context,n.source,list(n.refs).map(id=>{let r=refs.find(a=>a.id===id);return r.doi?'https://doi.org/'+r.doi:r.title}).join('\n')].filter(Boolean).join('\n')
  if(structured)put('method'+j,n.title,content,rows)
  else plain.push(n.title+'\n'+content)
 }
 put('find','已审核的研究发现',plain.join('\n\n'))
 for(let [k,name] of [['data','定量分析'],['synthesis','证据综合']]){
  let r=s.quant[k];if(!r)continue
  const rounded=cell=>typeof cell==='number'&&!Number.isInteger(cell)&&Math.abs(cell)<1e6&&Math.abs(cell-Math.round(cell))>1e-6?Number(cell.toPrecision(8)):cell
  let tab=r.table.map(row=>row.map(rounded)),wide=tab[0]?.length>8
  let table=tab.slice(0,121),extra=null
  if(wide){
   let first=tab[0].findIndex(v=>['Valid n','有效样本量','有效 n','有效例数'].includes(v)),group=Math.max(1,first)
   extra=table.map(row=>[...row.slice(0,group),...row.slice(8)])
   table=table.map(row=>row.slice(0,8))
  }
  put(k,name,pretty(r)+(tab.length>121?'\n仅列前 120 行，全部数据见导出的 CSV 文件。':''),table,false)
  if(r.points?.length&&r.points.length<=20&&out.at(-1)?.key===k)out.at(-1).chart=P.forest(r)
  if(extra)put(k+'extra','分布详情','',extra,false)
  for (const [col,heading] of [['contrast','组间对比'],['sensitivity','逐一剔除分析']])if(r[col]?.length>1)put(k+col,heading,r[col].length>121?'仅列前 120 行，全部数据见导出的 CSV 文件。':'',r[col].slice(0,121).map(row=>row.map(rounded)),false)
 }
 put('voice','质性材料',v.excerpts?.length?`${v.excerpts.length} 条摘录， ${v.codes?.length||0} 个编码， ${v.bridges?.length||0} 处与定量结果的关联。未包含引文。`:'',null,false)
 put('matrix','提取的证据','',[['来源','人群','场景','结局或主题','研究发现','评价'],...refs.filter(r=>r.finding||r.outcome||r.appraisal).map(r=>[r.doi||r.title,r.population||'',r.context||'',r.outcome||'',r.finding||'',r.appraisal||''])],false)
 put('refs','纳入的参考文献',refs.map((r,j)=>'['+(j+1)+'] '+cite(r)).join('\n\n'))
 put('log','项目活动','',[['协调世界时（UTC）','操作'],...s.log.map(v=>[v.when,v.event])],false)
 return out
}
P.register('reports',(root,s)=>{
 let community=false,opts=[],selected=[]
 function render(){
 opts=sections(s,community)
 root.innerHTML=`<div class="stack"><div class="row"><button id="research" class="${community?'':'primary'}">研究记录</button><button id="public" class="${community?'primary':''}">社群摘要</button></div>
 <div class="pw-report"><div class="stack"><div class="card stack"><h3>报告章节</h3>${opts.map((r,j)=>`<label><input type="checkbox" name="sec" value="${j}" ${r.checked?'checked':''}> ${e(r.heading)}</label>`).join('')||'<p class="muted">请先填写研究问题或添加已审核的研究发现。</p>'}
 <div class="muted small">${community?'每项已审核的陈述均附有相应的问题、人群、方法和私下反馈渠道。':'报告不包含草稿及原始质性摘录。分享前请核对数字和文献。'}</div>
 ${community?`<div class="pa-review"><em>${s.notes.filter(n=>ready(s,n)&&n.plain&&!canShare(n)).length} 项已审核陈述需要补充背景信息。</em> 请前往<a href="#notebook">研究发现</a>填写社群报告所需的各项信息。主动分享导出文件前，信息仅保存在本机。</div>`:''}${addBtn('file-text','导出 Word','docx','primary')}${addBtn('download','导出文本','txt')}</div>
 <div class="card stack"><h3>审计记录</h3><span class="muted small">${s.log.length} 条项目活动。操作名称与时间戳均保存在项目内。</span>${addBtn('list','导出活动记录 CSV','audit')}${addBtn('fingerprint','分析元数据','manifest')}</div></div>
 <section class="card stack"><div class="between"><span class="kicker">打印预览</span><span class="pill pink">导出文件未加密</span></div><h2>${e(s.title)}</h2><div id="pwPreview" class="stack"></div></section></div></div>`
 el('research').onclick=()=>{community=false;render()};el('public').onclick=()=>{community=true;render()}
 let revision=0,exporting=false
 function refresh(){
 revision++
 selected=[...root.querySelectorAll('[name=sec]:checked')].map(a=>opts[+a.value])
 if(community&&!selected.some(x=>x.key.startsWith('plain')))selected=selected.filter(x=>x.key!=='slip')
 el('pwPreview').innerHTML=selected.map(r=>`<div class="stack"><h3>${e(r.heading)}</h3>${r.text?'<pre>'+e(r.text)+'</pre>':''}${r.chart?`<div class="pw-plot">${r.chart}</div>`:''}${r.rows?`<div class="table-wrap" style="max-height:380px"><table>${r.rows.map((a,j)=>'<tr>'+a.map(c=>j?'<td>'+e(c)+'</td>':'<th>'+e(c)+'</th>').join('')+'</tr>').join('')}</table></div>`:''}</div>`).join('')||'<p class="callout">请至少选择一个章节。可添加已审核的笔记和已纳入的文献。</p>'
 el('txt').disabled=!selected.length;el('docx').disabled=exporting||!selected.length
 }
 root.querySelectorAll('[name=sec]').forEach(a=>a.onchange=refresh);refresh()
 let kind=community?'社群摘要':'研究记录'
 el('docx').onclick=async ev=>{
  const b=ev.currentTarget,version=revision
  if(exporting||!selected.length)return
  exporting=true;b.disabled=true
  const current=()=>b.isConnected&&P.state()===s
  try{
   const sections=await wordSections(selected)
   if(!current()||version!==revision)return
   const doc=await P.api('report',{title:s.title,kind,sections})
   if(current()&&version===revision)download(kind+'.docx',doc)
  }catch(err){if(current()&&version===revision)toast(err.message,'error')}
  finally{
   exporting=false
   if(current()){
    b.disabled=!selected.length
    if(version!==revision)toast('报告选择已改变，请重新导出当前预览内容。')
   }
  }
 }
 el('txt').onclick=()=>download(kind+'.txt',[s.title,...selected.map(r=>[r.heading,r.text,...(r.rows||[]).map(a=>a.join('\t'))].filter(Boolean).join('\n'))].join('\n\n'))
 el('audit').onclick=()=>download('项目活动.csv','\uFEFF'+P.csv([['时间（UTC）','操作'],...s.log.map(x=>[x.when,x.event])]),'text/csv')
 el('manifest').onclick=()=>download('分析元数据.json',JSON.stringify({version:'1.8.3',project:s.id,analyses:Object.values(s.quant).filter(x=>x&&x.digest).map(({digest,spec,sheet,delimiter,run,methods})=>({digest,spec,sheet,delimiter,run,methods})),toolkit:s.notes.filter(n=>n.analysis&&n.rows).map(n=>({finding:n.id,reviewed:ready(s,n),sources:n.refs,method:n.analysis.method,run:n.analysis.run,inputSHA256:n.analysis.inputSHA256}))},null,2),'application/json')
 }
 render()
})
})()
