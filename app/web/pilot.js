/* Files, selections and credentials are transient. No project or browser storage. */
(()=>{
'use strict'
const {el,esc:e,icon:i,toast}=P, zh=document.documentElement.lang==='zh-CN', t=(en,cn)=>zh?cn:en
const api=(path,data)=>P.api('pilot/'+path,data), error=err=>toast(err.message||String(err),'error')
const fresh=()=>({tab:0,rows:[],methods:[],query:'',page:0,config:{method:'random',n:8,seed:2027,field:'group',filters:{},order:'id',ids:[],clusters:2,per:4,probability:.25},params:'',paramStore:{},resume:{},receipts:[],selection:null,questions:[],instructions:'',format:'',parallel:4,budget:8192,style:'focused',results:[],failed:[],summary:null,run:'',busy:false})
let u=fresh(), cx=null
const fieldNames={family:t('Family acceptance','家庭接纳'),finances:t('Financial independence','经济独立程度'),education:t('Education','教育经历'),relationship:t('Relationship status','婚恋状况'),group:t('Gender group','身份组'),ageBand:t('Age','年龄'),region:t('Region','地区'),setting:t('Locality','居住地'),support:t('Support','可及支持'),experience:t('Pressure / coercion','施压与强制经历')}
const names={feminine:t('Trans women','跨性别女性'),masculine:t('Trans men','跨性别男性'),nonbinary:t('Nonbinary / genderqueer','非二元或性别酷儿'),Northeast:t('Northeast','东北'),North:t('North','华北'),East:t('East','华东'),Central:t('Central','华中'),South:t('South','华南'),Southwest:t('Southwest','西南'),Northwest:t('Northwest','西北'),urban:t('City','城市'),town:t('Town','城镇'),rural:t('Rural','乡村'),low:t('Limited','较少'),mixed:t('Mixed','因场景而异'),high:t('Strong','较多'),institution:t('Coercive institution','强制机构'),conversion:t('Conversion attempts','强制扭转'),pressure:t('Pressure','施压'),none:t('Unspecified','未设定')}
const methods={
 random:t('Simple random · no replacement','简单随机 · 不放回'),manual:t('Individual selection','手动指定'),census:t('All eligible profiles','所有符合条件的角色'),systematic:t('Systematic · random start','等距系统抽样 · 随机起点'),proportional:t('Stratified · proportional','分层 · 按比例'),equal:t('Stratified · balanced','分层 · 等额'),quota:t('Stratified · fixed quotas','分层 · 指定配额'),neyman:t('Neyman allocation','奈曼分配'),pps:t('Sequential weighted · no replacement','逐次加权 · 不放回'),replacement:t('Simple random · with replacement','简单随机 · 有放回'),weightedWR:t('Weighted · with replacement','加权 · 有放回'),cluster:t('Whole clusters','整群抽样'),twoStage:t('Two-stage clusters','两阶段整群'),variation:t('Purposive · maximum variation','目的抽样 · 最大差异'),bernoulli:t('Bernoulli','伯努利独立抽样'),snowball:t('Referral chains · fictional graph','滚雪球 · 指定虚构关系'),convenience:t('Convenience · ID order','便利抽样 · 编号顺序')}
const field=(id,label,control)=>`<label class="field" for="${id}">${label}${control}</label>`
const options=(map,v)=>Object.entries(map).map(([k,n])=>`<option value="${e(k)}" ${k===String(v)?'selected':''}>${e(n)}</option>`).join('')
const sel=(id,label,map,v)=>field(id,label,`<select id="${id}">${options(map,v)}</select>`)
const number=(id,label,val,max=200,min=1,step=1)=>field(id,label,`<input type="number" id="${id}" min="${min}" max="${max}" step="${step}" value="${val}">`)
const val=(r,k)=>k==='ageBand'?(r.age<=24?'18-24':r.age<=34?'25-34':'35+'):r[k]
const levels=(k,rows=u.rows)=>[...new Set(rows.map(r=>val(r,k)))].sort()
const eligible=()=>u.rows.filter(r=>Object.entries(u.config.filters).every(([k,vs])=>!vs.length||vs.includes(val(r,k))))
const here=()=>Boolean(el('plShell'))
const nReady=()=>u.selection?.ids.length||0
function keyBadge(){
 const b=el('connectPilot')
 b.title=t('Connect a model for the survey pilot','为问卷预试接入模型')
 b.innerHTML=i('key-round')+`<span>${cx?t('API ready','已接入 API'):t('Connect API key','接入 API 密钥')}</span>`
 b.disabled=u.busy
}
function connect(){
 if(u.busy)return
 P.connection({provider:'deepseek',model:'deepseek-flash'},()=>{},v=>{
   cx=v;keyBadge();if(here())render()
   toast(t('Ready for one survey batch. Review before sending.','已准备好一批次问卷预试。发送前请核对。'))
   if(!here())P.go('pilot')
 })
 const d=el('dialog')
 d.querySelector('h2').textContent=t('Survey pilot · connect a model','问卷预试 · 接入模型')
 d.querySelector('.pill').textContent=t('One batch','一个批次')
 d.querySelector('p.small').textContent=t('This tab only. Run the reviewed batch to send questions. For a single research query, open Model assistant.','仅本标签页有效，核对并启动批次后才发送问卷。单独提问请使用模型助手。')
 el('cxKey').placeholder=t('API key for this batch','本批次 API 密钥')
 if(cx){
   const b=document.createElement('button');b.type='button';b.textContent=t('Clear connection','清除连接')
   b.onclick=()=>{d.close();cx=null;keyBadge();if(here())render()}
   el('cxApply').before(b)
 }
}
el('connectPilot').onclick=connect;keyBadge()
function stop(){
 if(u.run){const run=u.run;u.run='';api('stop',{run}).catch(()=>{})}
 cx=null;keyBadge()
}
P.forgetKeys=()=>{
 stop()
 for(const id of ['aiKey','cxKey'])if(el(id))el(id).value=''
 if(el('connectionForm'))el('dialog').close()
}
P.pilotReset=()=>{P.forgetKeys();u=fresh();keyBadge()}
window.addEventListener('pagehide',P.pilotReset)
window.addEventListener('pageshow',event=>{if(event.persisted){P.pilotReset();P.refresh()}})
P.pilotEntry=root=>root.querySelector('.pw-hero')?.insertAdjacentHTML('afterend',`<a class="pl-link" href="#pilot"><span class="pl-badge">${i('list-checks')}</span><span><b>${t('Survey pilot','问卷预试')}</b> · ${t('200 fictional profiles','200 个虚构角色')}<small>${t('Review a Word or Excel survey before fieldwork. Compare simulated answer patterns and missing items.','用 Word 或 Excel 在正式调查前检查题意、作答模式与漏答。')}</small></span>${i('arrow-up-right')}</a>`)
P.register('pilot',async root=>{
 const current=u
 root.innerHTML=`<div id="plShell" class="stack">${t('Loading profiles…','正在载入角色…')}</div>`
 try{
   if(!u.rows.length)Object.assign(current,await api('profiles'))
   if(here()&&u===current)render()
 }catch(err){if(here())el('plShell').textContent=err.message}
})
function move(tab){u.tab=tab;render();el('plShell')?.scrollIntoView({block:'start'})}
function render(){
 if(!here()||!u.rows.length)return
 if(u.busy)u.tab=2
 const labels=[t('Profiles','角色与抽样'),t('Questionnaire','问卷'),t('Pretest','预试'),t('Results','结果'),t('Compare runs','跨轮比较')]
 el('plShell').innerHTML=`<div class="pl-strip"><div><strong>${t('Synthetic pretest','合成预试')}</strong><p>${t('Explore survey design. Simulated answers cannot establish population estimates, lived experience or human validity.','用于改进问卷设计。模拟回答不能代表真人经历、总体比例或真人信效度。')}</p></div><button id="plReset" ${u.busy?'disabled':''}>${i('rotate-ccw')}${t('Clear','清空')}</button></div>
 <div class="pl-tabs">${labels.map((x,j)=>`<button data-tab="${j}" aria-pressed="${u.tab===j}" ${u.busy&&j!==2?'disabled':''}><b>0${j+1}</b>${x}<span>${[nReady(),u.questions.length,u.busy?'…':'',u.results.length][j]||''}</span></button>`).join('')}</div>
 <div id="plPane" class="stack"></div>`
 el('plShell').querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>move(+b.dataset.tab))
 el('plReset').onclick=()=>{if(confirm(t('Clear this pretest and connection?','清空本次预试和连接？'))){P.pilotReset();P.refresh()}}
 ;[profiles,questionnaire,review,results,repeat][u.tab]()
}
const clearResults=()=>{u.resume={};u.receipts=[];u.stats=null;u.snapshot=null;u.results=[];u.failed=[];u.summary=null;u.plan=null;u.run=''}
function allowEdit(){
 if(u.results.length&&!confirm(t('Replace the current results? Download the ZIP first to keep them.','是否替换当前结果？如需保留，请先下载压缩包。')))return false
 clearResults();return true
}
const personal=['family','finances','education','relationship']
const portraitMeta=r=>{
 const area=zh?names[r.region]+names[r.setting]:({urban:'City',town:'Town',rural:'Village'})[r.setting]+' in '+({Northeast:'northeastern',North:'northern',East:'eastern',South:'southern',Central:'central',Southwest:'southwestern',Northwest:'northwestern'})[r.region]+' China'
 return [zh?r.age+' 岁':'Age '+r.age,r.identity,area].map(e).join(' · ')
}
function portrait(list,at,origin){
 if(!list[at]||el('plPortrait')?.open)return
 const modal=document.createElement('dialog')
 modal.id='plPortrait';modal.setAttribute('aria-labelledby','plLifeName')
 modal.innerHTML=`<header><span id="plLifeIndex"></span><button id="plLifeClose" autofocus>${t('Close','关闭')} ${i('x')}</button></header>
 <div id="plLifeText" tabindex="0"></div>
 <footer><button id="plLifeBack">${i('arrow-left')}${t('Previous','上一位')}</button><span id="plLifePage"></span><button id="plLifeForward">${t('Next','下一位')}${i('arrow-right')}</button></footer>`
 el('plShell').append(modal)
 const main=el('plLifeText'),back=el('plLifeBack'),forward=el('plLifeForward')
 function page(index){
   if(index<0||index>=list.length)return
   at=index
   const r=list[at]
   el('plLifeIndex').textContent=t('Fictional profile','虚构人物档案')+'　/　'+r.id
   el('plLifePage').textContent=(at+1)+' / '+list.length
   back.disabled=!at;forward.disabled=at+1===list.length
   main.innerHTML=`<section class="pl-life-head"><div><h2 id="plLifeName" aria-live="polite">${e(r.label)}</h2><p>${portraitMeta(r)}</p></div><span>${e(r.title)}</span></section>
    <dl>${personal.map(k=>`<div><dt>${e(fieldNames[k])}</dt><dd>${e(r[k])}</dd></div>`).join('')}</dl>
    ${[[t('Background','成长经历'),r.background],[t('Daily life','生活与人际'),r.context],[t('Formative experiences','性格与经历'),r.voice],[t('Family and everyday choices','家庭与日常取舍'),r.familyStory+t(' ','')+r.choice],[t('Routines and decisions','日常习惯与取舍'),r.routine]].map(([title,paragraph],index)=>`<section class="pl-life-part"><h3><span>0${index+1}</span>${title}</h3><p>${e(paragraph)}</p></section>`).join('')}
    <p class="pl-life-end">${t('Support across settings','身边可得的支持')} · ${e(names[r.support])}　/　${t('Fictional names and life histories for survey pretesting.','姓名和经历均为问卷预试创作的虚构情境。')}</p>`
   main.scrollTop=0
   if(document.activeElement?.disabled)main.focus({preventScroll:true})
 }
 back.onclick=()=>page(at-1);forward.onclick=()=>page(at+1)
 el('plLifeClose').onclick=()=>modal.close()
 modal.onkeydown=ev=>{
   if(ev.altKey||ev.ctrlKey||ev.metaKey||ev.shiftKey)return
   if(ev.key==='ArrowLeft'||ev.key==='ArrowRight'){ev.preventDefault();page(at+(ev.key==='ArrowLeft'?-1:1))}
 }
 modal.onclick=ev=>{
   if(ev.target!==modal)return
   const rect=modal.getBoundingClientRect()
   if(ev.clientX<rect.left||ev.clientX>rect.right||ev.clientY<rect.top||ev.clientY>rect.bottom)modal.close()
 }
 modal.onclose=()=>{modal.remove();if(origin?.isConnected)origin.focus({preventScroll:true})}
 page(at);modal.showModal()
}
function profiles(){
 const c=u.config,m=c.method,k=c.field,rows=eligible(),groups=levels(k,rows)
 const paramKey=m==='snowball'?m:[m,k].join(':')
 u.params=u.paramStore[paramKey]||''
 const weighted=['quota','neyman','pps','weightedWR','snowball'].includes(m)
 const tips={manual:t('Tick cards below and apply. Search changes visibility only.','勾选下方角色后应用。搜索只改变显示范围。'),census:t('Clear all filters to activate all 200.','清除筛选可启用全部 200 人。'),quota:t('Enter a count per group. The sum sets the size.','为每组指定人数，合计为抽样人数。'),neyman:t('Supply a positive or zero pilot standard deviation per group.','按组填写外部先导标准差，允许为零。'),variation:t('Start at random, then maximize the nearest distance on all six categories.','从随机角色开始，逐次最大化六项分类的最小差异。'),cluster:t('Take all members of randomly chosen groups.','随机选组，纳入组内全部角色。'),twoStage:t('Sample groups, then sample within each up to group capacity.','先随机选组，再在组内随机抽取，不超过各组容量。'),snowball:t('Tick seeds and enter fictional links, e.g. {"P001":["P002","P003"]}. Stops at exhaustion.','勾选起始角色，输入虚构转介图，如 {"P001":["P002","P003"]}。链条耗尽时停止。'),bernoulli:t('Independent draws can yield an empty selection.','每人独立入选，结果可能为空。')}
 const extra=['pps','weightedWR'].includes(m)?t('Weights per member by group, or one for each eligible ID.','按组给每位成员指定权重，或为每个符合条件的编号指定权重。'):''
 const example=JSON.stringify(m==='snowball'?{}:Object.fromEntries(groups.map(g=>[g,1])))
 const counts=groups.map(g=>`<span>${e(names[g]||g)} <b>${rows.filter(r=>val(r,k)===g).length}</b></span>`).join('')
 el('plPane').innerHTML=`<section class="card stack">
 <div class="between"><h2>${t('Choose a panel','选择预试角色')}</h2><span class="pill">${rows.length} / ${u.rows.length} ${t('eligible','人符合条件')}</span></div>
 <div class="pl-fields">${sel('plMethod',t('Sampling method','抽样方式'),methods,m)}${sel('plField',t('Group by','分组依据'),fieldNames,k)}
 ${!['manual','census','quota','cluster','twoStage','bernoulli'].includes(m)?number('plN',t('Draws','抽取数'),c.n):''}
 ${number('plSeed',t('Random seed','随机种子'),c.seed,4294967295,0)}
 ${m==='systematic'?sel('plOrder',t('Order','排列'),{id:t('Profile ID','角色编号'),age:t('Age','年龄')},c.order):''}
 ${['twoStage','cluster'].includes(m)?number('plClusters',t('Clusters','抽取簇数'),c.clusters,groups.length):''}
 ${m==='twoStage'?number('plPer',t('Per cluster','每簇上限'),c.per):''}
 ${m==='bernoulli'?number('plProbability',t('Probability','入选概率'),c.probability,1,.0001,.0001):''}</div>
 <div class="pl-counts">${counts}</div>
 <details id="plFilters" ${u.expanded?'open':''}><summary>${t('Eligibility filters','筛选条件')} · ${t('empty = all','留空表示全部')}</summary><div class="pl-fields">${Object.entries(fieldNames).map(([f,title])=>`<div><strong>${title}</strong>${levels(f).map(v=>`<label class="pl-check"><input data-filter="${f}" type="checkbox" value="${e(v)}" ${c.filters[f]?.includes(v)?'checked':''}>${e(names[v]||v)}</label>`).join('')}</div>`).join('')}</div><button id="plClearFilters">${t('Clear filters','清除筛选')}</button></details>
 ${tips[m]||extra?`<p>${tips[m]||''} ${extra}</p>`:''}
 ${weighted?field('plParams',t('Allocation or links · editable JSON','分配值或转介关系 · 可编辑 JSON'),`<textarea id="plParams" rows="2" spellcheck="false" maxlength="28000">${e(u.params||example)}</textarea>`):''}
 <div class="between"><div class="row"><button class="primary" id="plDraw">${i('shuffle')}${t('Apply selection','应用抽样')}</button><button id="plRandom">${t('New seed','更换种子')}</button><button id="plAll">${t('All 200','全部 200 人')}</button></div>
 <button id="plNext" ${nReady()?'':'disabled'}>${t('Questionnaire','下一步 · 问卷')} ${i('arrow-right')}</button></div>
 <div id="plRealized" role="status"></div>
 <details><summary>${t('How these profiles were built','角色分布与依据')}</summary><p>${t('The 2021 online survey in China informs three self-description groups (89 / 46 / 65). Adult age and conversion exposure are separate margins (148 aged 18–24, 6 with conversion attempts). Names, biographies, family acceptance, finances, education and relationships are fictional. Family acceptance concerns gender identity. Support across settings can come from friends or colleagues. These are design choices, not national estimates.','依据中国 2021 年网络调查中三个身份组的相对比例设计，跨性别女性 89、跨性别男性 46、非二元或性别酷儿 65。另按成人分组设定 18–24 岁 148 人，经历扭转 6 人。姓名、经历及四项个人资料均为虚构，不代表全国人口比例。家庭接纳指家人对本人性别认同的态度，可及支持还包括朋友和同事等。')}</p><a target="_blank" rel="noopener noreferrer" href="https://www.nature.com/articles/s44220-023-00041-z">Nature Mental Health · 2023</a></details>
 </section>
 <section class="stack"><div class="between"><h2>${t('Profile library','角色库')}</h2><input id="plSearch" type="search" aria-label="${t('Find a profile','查找角色')}" placeholder="${t('Name, ID or life experience','搜索姓名、编号或生活经历')}" value="${e(u.query)}"></div>
 <div class="between"><label class="pl-check"><input type="checkbox" id="plOnly" ${u.only?'checked':''}>${t('Selected only','只看已选')}</label><span id="plMarked"></span></div><div id="plCards" class="pl-cards"></div><div id="plPager" class="row"></div></section>`
 function invalidate(refresh=false){
   u.ticket=(u.ticket||0)+1;u.selection=null;u.only=false;u.page=0;u.plan=null;if(el('plOnly'))el('plOnly').checked=false
   if(refresh){profiles()}else {realized();cards()}
 }
 function sync(){
   for(const key of ['n','seed','clusters','per','probability','order']){
     const input=el('pl'+key[0].toUpperCase()+key.slice(1))
     if(input)c[key]=key==='order'?input.value:input.valueAsNumber
   }
   if(el('plParams')){u.params=el('plParams').value;u.paramStore[paramKey]=u.params}
 }
 el('plFilters').ontoggle=ev=>{if(ev.target.isConnected)u.expanded=ev.target.open}
 el('plPane').querySelectorAll('.card input[type=number],#plParams,#plOrder').forEach(x=>x.oninput=()=>{sync();invalidate()})
 for(const [id,key] of [['plMethod','method'],['plField','field']])el(id).onchange=ev=>{sync();if(key==='method'&&ev.target.value==='snowball')c.ids=[];c[key]=ev.target.value;invalidate(true)}
 el('plPane').querySelectorAll('[data-filter]').forEach(x=>x.onchange=()=>{
   u.expanded=true
   c.filters[x.dataset.filter]=Array.from(el('plFilters').querySelectorAll(`[data-filter="${x.dataset.filter}"]:checked`),y=>y.value)
   c.ids=c.ids.filter(id=>eligible().some(r=>r.id===id));invalidate(true)
 })
 el('plClearFilters').onclick=()=>{c.filters={};invalidate(true)}
 el('plRandom').onclick=()=>{c.seed=crypto.getRandomValues(new Uint32Array(1))[0];el('plSeed').value=c.seed;invalidate()}
 el('plAll').onclick=()=>{if(!allowEdit())return;u.selection=null;Object.assign(c,{method:'census',filters:{},ids:[],n:200});u.params='';u.query='';u.only=false;u.page=0;profiles();el('plDraw').click()}
 el('plDraw').onclick=async()=>{
   try{
     sync()
     const cfg={...c,params:weighted?JSON.parse(u.params):{}}
     const current=u, serial=u.ticket=(u.ticket||0)+1
     const selected=await api('sample',cfg)
     if(current!==u||serial!==u.ticket||!el('plDraw'))return
     if(!allowEdit())return
     u.selection=selected;if(m!=='snowball')c.ids=selected.ids.slice();u.only=false;u.page=0;u.query='';render()
   }catch(err){error(err)}
 }
 el('plNext').onclick=()=>move(1)
 el('plSearch').oninput=ev=>{u.query=ev.target.value;u.page=0;cards()}
 el('plOnly').onchange=ev=>{u.only=ev.target.checked;u.page=0;cards()}
 function realized(){
   const x=u.selection
   el('plNext').disabled=!nReady()
   el('plShell').querySelector('[data-tab="0"] span').textContent=nReady()||''
   el('plRealized').textContent=!x?t('Apply to lock this draw. Ticking a card enables manual selection.','应用抽样后锁定名单。勾选角色可切换为手动指定。'):
   t(x.draws.length+' draws · '+nReady()+' distinct profiles. ',x.draws.length+' 次抽取 · '+nReady()+' 个独立角色。')+Object.entries(x.counts).map(([k,v])=>(names[k]||k)+' '+v).join(' · ')+(x.draws.length>nReady()?t(' · Duplicates are logged and answered once.',' · 重复抽取保留记录，每个角色仅作答一次。'):'')
 }
 function cards(){
   const picked=u.selection?.ids||c.ids
   const visible=rows.filter(r=>(!u.only||picked.includes(r.id))&&(!u.query||[...Object.values(r),names[r.region],names[r.setting],names[r.support]].join(' ').toLowerCase().includes(u.query.trim().toLowerCase())))
   const pages=Math.max(1,Math.ceil(visible.length/12));u.page=Math.min(pages-1,u.page)
   el('plMarked').textContent=(m==='snowball'?c.ids.length+t(' seeds · ',' 个种子 · '):'')+picked.length+t(' selected · ',' 已选 · ')+visible.length+t(' matches',' 条匹配')
   const start=u.page*12
   el('plCards').innerHTML=visible.slice(start,start+12).map((r,j)=>`<article class="pl-person">
   <div class="pl-byline"><span>${r.id}　·　${e(r.title)}</span><label class="pl-pick"><input type="checkbox" aria-label="${t('Select ','勾选 ')}${e(r.label)}" data-id="${r.id}" ${c.ids.includes(r.id)?'checked':''}><span>${m==='snowball'?(c.ids.includes(r.id)?t('Seed','种子'):u.selection?.ids.includes(r.id)?t('Referred','转介'):t('Seed','种子')):t('Select','选择')}</span></label></div>
   <button class="pl-read" data-read="${start+j}" aria-haspopup="dialog" aria-label="${t('Read profile · ','阅读人物档案 · ')}${e(r.label)}">
    <strong>${e(r.label)}</strong><small>${portraitMeta(r)}</small>
    <span class="pl-brief">${e(r.background)}</span>
    <span class="pl-tags"><span>${e(r.education)}</span><span>${e(r.relationship)}</span></span>
    <span class="pl-life-link">${t('Read full profile','阅读完整小传')}${i('arrow-up-right')}</span>
   </button></article>`).join('')
   for(const button of el('plCards').querySelectorAll('[data-read]')){
     button.onclick=()=>portrait(visible,Number(button.dataset.read),button)
   }
   el('plCards').querySelectorAll('[data-id]').forEach(x=>x.onchange=()=>{
     c.ids=x.checked?[...c.ids,x.dataset.id]:c.ids.filter(id=>id!==x.dataset.id)
     u.ticket=(u.ticket||0)+1;u.selection=null;u.plan=null
     if(!['manual','snowball'].includes(c.method)){c.method='manual';profiles()}else {realized();cards()}
   })
   el('plPager').innerHTML=`<button id="plPrev" ${!u.page?'disabled':''}>${t('Previous','上一页')}</button>${u.page+1} / ${pages}<button id="plMore" ${u.page+1>=pages?'disabled':''}>${t('Next','下一页')}</button>`
   for(const [id,delta] of [['plPrev',-1],['plMore',1]])el(id).onclick=()=>{u.page+=delta;cards();el('plSearch').scrollIntoView({block:'center'})}
 }
 realized();cards()
}
const kinds={single:t('Single choice','单选'),multi:t('Multiple choice','多选'),scale:t('Ordered scale','有序量表'),text:t('Free text','简答')}
function questionnaire(){
 const qs=u.questions
 el('plPane').innerHTML=`<section class="card stack"><h2>${t('Review a blank instrument','核对空白问卷')}</h2>
 <p>${t('Choose a blank .docx or .xlsx, up to 8 MiB. A table with Question, Type, Options works best. Separate options with |. Only the edited questions and directions go to the model.','选择不超过 8 MiB 的空白 .docx 或 .xlsx 文件。建议用“题目、题型、选项”三列表格，选项用 | 分隔。模型只接收核对后的题目与说明，以及角色和作答上下文。')}</p>
 <input type="file" id="plFile" accept=".docx,.xlsx">
 <div id="plFileInfo" role="status">${e(u.name||'')}</div>
 ${(u.warnings||[]).map(w=>`<p class="callout">${e(w)}</p>`).join('')}
 <p>${t('Check every extracted item, the order of choices, exclusions and routing. Remove identifying details. Add recall periods or skip rules below.','逐题检查提取内容、选项顺序、排除项与跳题逻辑。移除身份线索，在下方补充回忆时间窗或跳题规则。')}</p>
 ${field('plDirections',t('Shared directions · repeated in each block','共用说明 · 每段重申'),`<textarea id="plDirections" rows="2" maxlength="1000">${e(u.instructions)}</textarea>`)}
 <div class="between"><button id="plAdd" ${qs.length>=200?'disabled':''}>${i('plus')}${t('Add item','新增题目')}</button><div class="row">${!u.format?sel('plFormat',t('Output','导出格式'),{docx:'Word',xlsx:'Excel'},u.manualFormat||'docx'):''}<button class="primary" id="plReview" ${qs.length?'':'disabled'}>${t('Review batch','核对批次')} ${i('arrow-right')}</button></div></div></section>
 <div class="stack" id="plQuestions"></div>`
 if(el('plFormat'))el('plFormat').onchange=ev=>{u.manualFormat=ev.target.value}
 el('plAdd').onclick=()=>editQuestion(qs.length)
 el('plDirections').oninput=ev=>{u.instructions=ev.target.value;u.plan=null}
 el('plFile').onchange=async ev=>{
   const file=ev.target.files[0];if(!file)return
   const current=u,serial=u.importID=(u.importID||0)+1
   try{
     if(file.size>8388608)throw Error(t('File exceeds 8 MiB.','文件超过 8 MiB。'))
     const parsed=await api('parse',{name:file.name,file:await P.file64(file)})
     if(u!==current||u.importID!==serial||!el('plFile')||!allowEdit())return
     Object.assign(u,parsed,{name:file.name,instructions:''});render()
   }catch(err){error(err)}finally{ev.target.value=''}
 }
 el('plReview').onclick=()=>move(2)
 el('plQuestions').innerHTML=qs.map((q,j)=>`<article class="pl-q">
 <b>${q.id}</b><div><strong>${e(q.text)}</strong><p class="small">${kinds[q.type]} ${q.rotate?t('· Rotated','· 轮换'):''} ${e(q.construct||'')} ${q.reverse?t('· Reverse','· 反向'):''}</p>
 <p class="muted">${e(q.options.join(' · '))}</p></div><div class="row"><button data-edit="${j}">${t('Edit','编辑')}</button><button aria-label="${t('Remove','删除')} ${q.id}" data-remove="${j}">${i('trash-2')}</button></div></article>`).join('')
 el('plQuestions').querySelectorAll('[data-edit]').forEach(b=>b.onclick=()=>editQuestion(+b.dataset.edit))
 el('plQuestions').querySelectorAll('[data-remove]').forEach(b=>b.onclick=()=>{
   if(!allowEdit())return
   qs.splice(+b.dataset.remove,1);qs.forEach((q,j)=>q.id='Q'+(j+1));render()
 })
}
function editQuestion(j){
 const q=u.questions[j]||{id:'Q'+(j+1),type:'text',text:'',options:[]}
 const d=P.show(`<form id="plEditor" class="stack"><h2>${q.id}</h2>
 ${field('plText',t('Question','题目'),`<textarea id="plText" rows="3" maxlength="1200" required>${e(q.text)}</textarea>`)}
 ${sel('plKind',t('Type','题型'),kinds,q.type)}
 <div id="plChoices">${field('plOpts',t('Options in order · one per line','按顺序填写选项，每行一个'),`<textarea id="plOpts" rows="5" maxlength="12100">${e(q.options.join('\n'))}</textarea>`)}</div>
 <label id="plRotateField" class="pl-check"><input type="checkbox" id="plRotate" ${q.rotate?'checked':''}>${t('Balance option positions across profiles. Use only for unordered choices without position references.','在角色间均衡轮换选项位置。仅用于无顺序、无位置引用的选项。')}</label>
 <div id="plScale" class="stack">${field('plGroup',t('Construct · unassigned scales form one group','构念 · 未指定的量表题归入同一组'),`<input id="plGroup" maxlength="80" value="${e(q.construct||'')}">`)}
 <label class="pl-check"><input type="checkbox" id="plReverse" ${q.reverse?'checked':''}>${t('Reverse scoring','反向计分')}</label></div>
 <p role="alert" id="plEditMsg"></p><div class="row"><button type="button" data-cancel>${t('Cancel','取消')}</button><button class="primary">${t('Apply','应用')}</button></div></form>`)
 const kind=el('plKind')
 kind.onchange=()=>{el('plChoices').hidden=kind.value==='text';el('plScale').hidden=kind.value!=='scale';el('plRotateField').hidden=!['single','multi'].includes(kind.value)};kind.onchange()
 el('plEditor').onsubmit=ev=>{
   ev.preventDefault()
   const type=kind.value,text=el('plText').value.trim(),opts=type==='text'?[]:el('plOpts').value.split('\n').map(x=>x.trim()).filter(Boolean)
   if(!text||type!=='text'&&(opts.length<2||opts.length>50||new Set(opts).size!==opts.length||opts.some(x=>x.length>240))){
     el('plEditMsg').textContent=t('Check text and 2–50 unique options up to 240 characters each.','请检查题干和 2–50 个不同选项，每项最多 240 字符。');return
   }
   if(!allowEdit())return
   if(j===u.questions.length)u.questions.push(q)
   Object.assign(q,{type,text,options:opts,rotate:['single','multi'].includes(type)&&el('plRotate').checked,construct:type==='scale'?el('plGroup').value.trim():'',reverse:type==='scale'&&el('plReverse').checked})
   d.close();render()
 }
}
const form=()=>({questions:u.questions,format:u.format||u.manualFormat||'docx',sample:u.selection.config,budget:u.budget,instructions:u.instructions,generation:cx?.provider==='deepseek'?u.style:'standard'})
function review(){
 const ready=nReady()&&u.questions.length
 el('plPane').innerHTML=`<section class="card stack">
 <div class="between"><h2>${t('Preflight','发送前检查')}</h2><button id="plConnect" ${u.busy?'disabled':''}>${i('key-round')}${cx?t('Change or clear','更换或清除'):t('Connect API key','接入 API 密钥')}</button></div>
 <div class="pl-counts"><span>${nReady()} ${t('profiles','个角色')}</span><span>${u.questions.length} ${t('items','道题')}</span><span>${e((u.format||u.manualFormat||'docx').toUpperCase())}</span></div>
 <strong>${cx?e(cx.model)+' · '+e(cx.endpoint||P.vendors[cx.provider][2]):t('No connection selected','尚未接入模型')}</strong>
 ${ready?`<div class="pl-fields">${sel('plBudget',t('Context budget · conservative','上下文预算 · 保守估计'),{4096:'4K',8192:'8K',16384:'16K',32768:'32K'},u.budget)}${sel('plParallel',t('Concurrent profiles','并行角色上限'),{1:'1',2:'2',4:'4',8:'8',16:'16',24:'24',50:'50',100:'100',200:'200'},u.parallel)}</div>
 ${cx?.provider==='deepseek'?`<div class="stack">${sel('plStyle',t('DeepSeek · response variation','DeepSeek · 作答随机性'),{focused:t('Lower variation · temperature 0.35','较低随机性 · 温度 0.35'),standard:t('Provider default','服务商默认')},u.style)}<small>${t('Same biography in every block. Past runs are never supplied. Compare separate runs at the same setting.','每段使用同一人物档案，不读取上轮答案。跨轮比较请使用相同设置。')}</small></div>`:''}
 <p class="small">${t('Start with 4. Large batches can use substantial quota and memory. Use 50–200 only within the provider’s concurrency and spending limits.','建议从 4 开始。高并发会集中消耗配额与内存。使用 50–200 并发前请核实服务商限额与费用。')}</p>
 <p class="muted">${t('Every block carries the profile’s family circumstances, finances, education, relationship status and everyday routines and an example of a personal decision. A 4K budget or a long routing reference can call for a shorter biography. Recent answers and instructions stay separate. Earlier items named by ID are recalled. Check conditional answers in the results. Invalid or truncated blocks may split and incur up to 8 extra requests per profile.','每段都带上家庭、经济、教育、婚恋资料、日常习惯及个人取舍实例，并附上共用说明和近期作答。4K 或前题引用过长时会精简小传。按题号引用的前题会再次提示，请在结果中核对跳题。遇到截断或格式异常会拆分，每人最多增加 8 次调用。')}</p>
 <p class="small muted">${t('Up to 4 million answer characters per export. Use smaller batches for long free-text forms.','每次导出最多 400 万个作答字符，长篇开放问卷请分批测试。')}</p><div id="plPlan"></div>
 <div class="pl-auto"><strong>${i('shield-check')} ${t('Automatic checks and recovery','自动校验与补跑')}</strong><p>${t('The service checks IDs, item coverage, explicit routing and choice counts. Up to two lower-concurrency retries target unresolved items. An unexplained blank on an open branch may be checked once before the next block. Extra calls may incur fees. Skips, refusals and natural agreement are preserved.','核对角色编号、题目完整性、明确的跳题和选择数量。最多两轮降并发补跑，只处理未通过的部分。符合条件却未说明原因的空答可在下个题段前复核一次。额外请求可能产生费用。保留自主跳答、拒答和自然一致的回答。')}</p></div>
 <label class="pl-check"><input type="checkbox" id="plConsent">${t('I authorize this batch of fictional profiles, blank questions and simulated context to go to the displayed provider. I have checked for sensitive data and understand that charges may apply.','我已检查敏感信息，同意将本批虚构档案、空白题目和模拟上下文发往所示服务商，知悉可能产生费用。')}</label>
 <div class="row"><button class="primary" id="plRun" disabled>${i('play')}${t('Run pretest','开始预试')}</button><button id="plStop" ${u.busy?'':'disabled'}>${t('Stop','停止')}</button></div>`:`<button id="plMissing">${nReady()?t('Add questions','添加题目'):t('Choose profiles','选择角色')}</button>`}
 </section><div class="stack" id="plProgress" role="status"></div>`
 el('plConnect').onclick=connect
 if(!ready){el('plMissing').onclick=()=>move(nReady()?1:0);return}
 el('plParallel').disabled=u.busy;el('plParallel').onchange=ev=>{u.parallel=+ev.target.value;el('plConsent').checked=false;el('plRun').disabled=true}
 if(el('plStyle')){el('plStyle').disabled=u.busy;el('plStyle').onchange=ev=>{u.style=ev.target.value;review()}}
 el('plBudget').disabled=u.busy;el('plConsent').disabled=u.busy
 el('plStop').onclick=()=>{el('plStop').disabled=true;stop();progress()}
 el('plBudget').onchange=ev=>{u.budget=+ev.target.value;review()}
 const current=u,node=el('plPlan'),snapshot=form()
 const same=JSON.stringify(snapshot)===JSON.stringify(u.snapshot)
 const remaining=nReady()-(same?u.results.length:0)
 el('plConsent').onchange=()=>{el('plRun').disabled=!cx||!el('plConsent').checked||!u.plan||u.busy}
 u.plan=null
 api('plan',snapshot).then(x=>{
   if(current!==u||!node.isConnected)return
   node.innerHTML=`<div class="stack"><b>${(remaining||nReady())*x.blocks} ${t('base calls before recovery','次基础调用（未计断点与修复）')} · ${x.blocks} ${t('blocks per profile','段 / 角色')}</b>
   <details><summary>${t('Inspect first packet and instructions','查看首段内容与系统指令')}</summary><pre>${e(x.system+'\n\n'+JSON.stringify(JSON.parse(x.preview),null,2))}</pre></details></div>`
   u.plan=x;el('plConsent').onchange()
   if(same&&(u.results.length||Object.keys(u.resume).length)&&!u.busy)el('plRun').textContent=remaining?t('Run missing profiles','补跑未完成角色'):t('Run again','重新预试')
 }).catch(err=>node.textContent=err.message)
 progress()
}
function progress(){
 if(!el('plProgress'))return
 const count=u.results.length+u.failed.length
 el('plProgress').innerHTML=`${u.stats?`<div class="pl-counts"><span>${u.stats.phase>1?t('Retry ','补跑第 ')+(u.stats.phase-1)+t(' / 2',' 轮 / 2'):t('First pass','首轮')}</span>${u.stats.wait?`<span>${t('Retry in ','等待补跑 ')}${u.stats.wait} s</span>`:''}<span>${t('Active','当前调用')} ${u.stats.active}</span><span>${t('Peak active','峰值调用')} ${u.stats.peak}</span><span>${t('Calls this run','本轮调用')} ${u.stats.calls}</span><span>${t('Checkpoints','分段记录')} ${Object.keys(u.resume).length}</span></div>`:''}<progress max="${Math.max(1,nReady())}" value="${count}"></progress><strong>${u.busy&&!u.run?t('Stopping after the current request…','等待在途请求结束…'):''} ${u.results.length} ${t('completed','已完成')} · ${u.failed.length} ${t('failed','未完成')}</strong>
 ${u.failed.length?`<details open><summary>${t('Review errors','检查错误')}</summary>${u.failed.map(f=>`<p>${e(f.id+' · '+f.reason)}</p>`).join('')}</details>`:''}
 ${!u.busy&&u.results.length?`<button id="plSee">${t('Review completed results','查看已完成结果')}</button>`:''}`
 if(el('plSee'))el('plSee').onclick=()=>move(3)
}
async function run(){
 if(!cx||u.busy||!u.plan||!el('plConsent').checked)return
 const current=u,snapshot=form(),same=JSON.stringify(snapshot)===JSON.stringify(u.snapshot)
 if(cx.key&&cx.key.length>=8&&JSON.stringify(snapshot).includes(cx.key))throw Error(t('Remove credentials from the form.','请从问卷中移除密钥。'))
 if((!same||u.results.length===nReady())&&!allowEdit())return
 u.total=nReady();u.snapshot=structuredClone(snapshot);u.failed=[];u.summary=null;u.stats=null
 const ids=u.selection.ids.filter(k=>!u.results.some(r=>r.id===k))
 const token=u.run=P.uid(),ready=new Set(ids)
 const request={...snapshot,ids,run:token,retryRounds:2,parallel:u.parallel,approved:true,connection:cx,resumes:u.resume,route:u.results[0]?.route}
 let completed=false,offset=0,misses=0
 u.busy=true;keyBadge();render()
 try{
   await api('start',request)
   request.connection=null
   if(current!==u||u.run!==token)await api('stop',{run:token})
   if(current!==u)return
   cx=null;keyBadge()
   while(current===u){
     let a
     try{a=await api('progress',{run:token,offset});misses=0}
     catch(err){if(++misses>=4)throw err;await new Promise(ok=>setTimeout(ok,500*misses));continue}
     if(current!==u)return
     if(a.offset!==offset+a.records.length)throw Error(t('Unexpected response cursor.','批次响应位置异常。'))
     offset=a.offset
     for(const r of a.records){
       if(!ready.delete(r.id))throw Error(t('Unexpected or duplicate profile.','收到未知或重复角色。'))
       if(r.answers){u.results.push(r);delete u.resume[r.id]}
       else{if(r.checkpoint)u.resume[r.id]=r.checkpoint;u.failed.push(r)}
     }
     u.stats={active:a.active,peak:a.peak,calls:a.calls,phase:a.phase,wait:a.wait,rounds:a.rounds}
     progress()
     if(a.done){
       completed=true
       if(a.receipt)u.receipts.push(a.receipt)
       if(ready.size)toast(t('Batch paused. Reconnect to finish remaining forms.','批次已暂停，可重新接入并继续未完成的问卷。'),'error')
       break
     }
     if(a.offset===a.ready)await new Promise(ok=>setTimeout(ok,350))
   }
 }finally{
   request.connection=null
   api(completed?'release':'stop',{run:token}).catch(()=>{})
   if(current===u){
     u.busy=false;u.run='';cx=null;keyBadge()
     if(completed&&u.results.length)u.tab=3
     render()
   }
 }
}
document.addEventListener('click',ev=>{if(ev.target.closest?.('#plRun'))run().catch(error)})
function showTables(box,summary){
   box.innerHTML=`<div class="stack">${summary.notes.map(n=>`<p class="callout">${e(n)}</p>`).join('')}</div>`+summary.sections.map((section,j)=>`<details class="card" data-section="${j}"><summary>${e(section.title)} · ${section.rows.length}</summary><p>${e(section.note)}</p><div class="pl-table"></div></details>`).join('')
   box.querySelectorAll('[data-section]').forEach((d,j)=>{
     d.ontoggle=()=>{
       const {columns,rows}=summary.sections[j],table=d.querySelector('.pl-table')
       if(!d.open){table.innerHTML='';return}
       let page=0
       function fill(){
         table.innerHTML=`<table><thead><tr>${columns.map(v=>`<th>${e(v)}</th>`).join('')}</tr></thead><tbody>${rows.slice(page*50,page*50+50).map(r=>`<tr>${r.map(v=>`<td>${e(v)}</td>`).join('')}</tr>`).join('')}</tbody></table>`
         if(rows.length>50)for(const delta of [-1,1]){
           const btn=document.createElement('button');btn.textContent=delta<0?t('Previous','上一页'):t('Next','下一页')
           btn.disabled=delta<0?!page:(page+1)*50>=rows.length
           btn.onclick=()=>{page+=delta;fill();table.scrollIntoView({block:'start'})};table.append(btn)
         }
       }
       fill()
     };if(!j)d.open=true
   })
}
function repeat(){
 const pane=el('plPane'),here=u
 pane.innerHTML=`<div class="card stack">
 <div class="between"><h2>${t('Repeatability across survey runs','跨轮稳定性')}</h2>
 <span class="pill">${t('Local analysis · no API key','本机分析 · 无需 API 密钥')}</span></div>
 <p>${t('Extract SYNTHETIC-summary.json from each of two to five separate pretest ZIP files. Select together or add one at a time. Use the same questionnaire, profiles, order settings, prompt and model.','从同一问卷的 2 至 5 份独立预试压缩包中分别解压 SYNTHETIC-summary.json。可一次选择多份，或从不同文件夹逐份添加。各轮须使用相同角色、选项顺序设置、提示词和模型。')}</p>
 <div class="pl-fields">${field('plSummaries',t('Synthetic summaries · JSON','合成问卷汇总 · JSON'),'<input id="plSummaries" type="file" accept=".json,application/json" multiple>')}
 ${field('plPrefix',t('First N items · leave empty for all','比较前 N 道题 · 留空为全卷'),'<input id="plPrefix" type="number" min="1" max="200" step="1">')}</div>
 <div id="plFiles" class="stack"></div><div class="row">
 <button id="plCompare" class="primary" disabled>${t('Compare runs','比较各轮')}</button>
 <button id="plCompareClear">${t('Remove files','移除文件')}</button>
 <button id="plCompareDownload" hidden>${i('download')}${t('Save comparison','保存比较结果')}</button></div>
 <p id="plCompareMsg" role="status"></p></div><div id="plCompareStats" class="stack"></div>`
 const picker=el('plSummaries'),list=el('plFiles'),prefix=el('plPrefix'),run=el('plCompare'),
       save=el('plCompareDownload'),msg=el('plCompareMsg'),stats=el('plCompareStats'),clear=el('plCompareClear')
 let files=[],summary=null,serial=0
 function reset(){
   serial++;summary=null;save.hidden=true;msg.textContent='';stats.replaceChildren()
   run.disabled=files.length<2;clear.disabled=!files.length
 }
 function refresh(){
   reset();list.replaceChildren()
   files.forEach((file,n)=>{
     const row=document.createElement('div'),label=document.createElement('span'),remove=document.createElement('button')
     row.className='between'
     label.textContent=t('Run ','第 ')+(n+1)+t(' · ',' 轮 · ')+file.name+' · '+(file.size/1048576).toFixed(2)+' MiB'
     remove.textContent=t('Remove','移除');remove.onclick=()=>{files.splice(n,1);refresh()}
     row.append(label,remove);list.append(row)
   })
 }
 picker.onchange=()=>{
   const next=files.concat(Array.from(picker.files));picker.value=''
   if(next.length>5||next.reduce((n,f)=>n+f.size,0)>42*1048576||next.some(f=>!f.size||!/\.json$/i.test(f.name))){
     msg.textContent=t('Choose up to five non-empty JSON summaries, at most 42 MiB combined.','请添加不超过五份非空 JSON 汇总，总大小不超过 42 MiB。')
     return
   }
   files=next;refresh()
 }
 clear.onclick=()=>{files=[];prefix.value='';refresh()}
 prefix.oninput=reset
 run.onclick=async()=>{
   if(files.length<2||!prefix.reportValidity())return
   reset()
   const id=serial,chosen=files.slice(),limit=prefix.value?Number(prefix.value):0
   run.disabled=true;msg.textContent=t('Checking forms and matching profiles…','正在核对问卷和匹配角色…')
   try{
     const runs=[]
     for(const file of chosen){
       if(u!==here||id!==serial||!stats.isConnected)return
       const doc=JSON.parse(await file.text())
       if(!doc||doc.synthetic!==true||!doc.answerIndex||!Array.isArray(doc.questions))throw new SyntaxError()
       runs.push(doc)
     }
     if(u!==here||id!==serial||!stats.isConnected)return
     const value=await api('compare',{runs,prefix:limit})
     if(u!==here||id!==serial||!stats.isConnected)return
     summary=value;showTables(stats,summary);save.hidden=false
     msg.textContent=t('Comparison ready. Simulated answers only.','比较完成。结果仅反映模拟作答。')
   }catch(err){
     if(id===serial)msg.textContent=err instanceof SyntaxError?t('Use the original SYNTHETIC-summary.json files.','请使用原始 SYNTHETIC-summary.json 文件。'):err.message
   }finally{if(id===serial)run.disabled=false}
 }
 save.onclick=()=>{if(summary)P.download('ZCL-SYNTHETIC-repeatability.json',JSON.stringify(summary,null,2),'application/json')}
 refresh()
}
async function results(){
 const current=u,results=u.results
 if(!results.length){
   el('plPane').innerHTML=`<p>${t('No completed forms yet.','暂无已完成问卷。')}</p><button id="plGo">${t('Review batch','核对批次')}</button>`
   el('plGo').onclick=()=>move(2);return
 }
 const request={...u.snapshot,responses:results,receipts:u.receipts}
 const calls=u.receipts.reduce((total,r)=>total+r.calls,0)||results.reduce((total,r)=>total+r.calls,0)
 const first=u.receipts[0]?.rounds[0]?.passed??results.length
 const recovered=results.length-first
 const absent=u.receipts[0]?.requested.filter(id=>!results.some(r=>r.id===id))||[]
 el('plPane').innerHTML=`<div class="card stack"><div class="between"><h2>${t('Simulated responses','模拟回答')} · ${results.length} / ${u.total}</h2><button class="primary" id="plZip">${i('download')}${t('Download ZIP','下载压缩包')}</button></div>
 <div class="pl-counts"><span>${t('First pass','首轮通过')} ${first}</span><span>${t('Recovered','补跑恢复')} ${recovered}</span><span>${t('Unresolved','仍缺失')} ${absent.length}</span><span>${t('Total calls','累计调用')} ${calls}</span>${u.stats?`<span>${t('Peak active calls this run','本轮峰值调用')} ${u.stats.peak}</span>`:''}</div>
 ${absent.length?`<div class="callout">${t('Partial results. Unresolved profiles','部分结果，未完成编号')} · ${absent.map(e).join(', ')} <button id="plResume">${t('Review and reconnect','查看原因并重新接入')}</button></div>`:''}
 <p>${t('One same-format file per completed profile, a summary workbook and a JSON record. Individual forms follow a standard labelled layout. Download before closing this tab.','每个完成角色一份同格式的标准化标记答卷，另含汇总工作簿与 JSON 记录。关闭标签页前请下载。')}</p>
 <details><summary>${t('Inspect a synthetic form','查看单份模拟答卷')}</summary>
 ${sel('plPerson',t('Profile','角色'),Object.fromEntries(results.map(r=>[r.id,r.id+' · '+r.label])),results[0].id)}<button id="plReadResult" aria-haspopup="dialog">${t('Read full profile','阅读完整小传')}</button><div id="plAnswers"></div></details></div>
 <div id="plStats" class="stack">${t('Analysing…','正在分析…')}</div>`
 if(el('plResume'))el('plResume').onclick=()=>move(2)
 el('plReadResult').onclick=()=>{
   const persons=new Map(u.rows.map(p=>[p.id,p]))
   const list=results.map(r=>persons.get(r.id))
   portrait(list,list.findIndex(p=>p.id===el('plPerson').value),el('plReadResult'))
 }
 el('plPerson').onchange=()=>{
   const r=results.find(x=>x.id===el('plPerson').value)
   el('plAnswers').innerHTML=u.snapshot.questions.map(q=>`<p><b>${q.id} · ${e(q.text)}</b><br>${e([r.answers[q.id]].flat().join(' · ')||'—')}</p>`).join('')
 };el('plPerson').onchange()
 el('plZip').onclick=async ev=>{
   const b=ev.currentTarget;b.disabled=true
   try{const file=await api('export',request);if(current===u)P.download('ZCL-SYNTHETIC-'+results.length+'-'+request.format+'.zip',file)}
   catch(err){error(err)}finally{b.disabled=false}
 }
 const box=el('plStats')
 try{
   const summary=u.summary||await api('analyze',request)
   if(!box.isConnected||u!==current)return
   u.summary=summary
   showTables(box,summary)
 }catch(err){box.textContent=err.message}
}
})()
