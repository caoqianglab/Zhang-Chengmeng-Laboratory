(()=>{
const {esc:e,el,icon:i,download,toast,show}=P
const first=(root,k)=>root.querySelector(k), clicks=(root,k,fn)=>root.querySelectorAll(k).forEach(x=>x.onclick=()=>fn(x))
const short=(s,len=90)=>String(s||'').length>len?String(s).slice(0,len-1)+'…':String(s||'')
const date=x=>String(x||'').slice(0,10)
const list=v=>Array.isArray(v)?v:[]
const link=(page,label)=>`<a href="#${page}" class="pw-link">${e(label)} ${i('arrow-up-right')}</a>`
const trail=s=>[
 ['Define a question',!!s.question,'project'],
 ['Record community priorities',!!(s.design.partnership||s.design.impact||s.design.decisions?.length),'design'],
 ['Gather evidence or run an analysis',!!(s.library.length||s.voices.excerpts?.length||s.quant.data||s.quant.synthesis||s.notes.length),'library'],
 ['Review a finding',s.notes.some(n=>ready(s,n)),'notebook'],
 ['Plan how to return results',!!s.design.returnPlan,'design']]
function tcard(p,icon,title,desc,c){return `<a class="pw-tile" href="#${p}"><div class="between"><span class="pw-emblem ${c}">${i(icon)}</span>${i('arrow-up-right')}</div><strong>${title}</strong><span>${desc}</span></a>`}
function help(){
 const d=show(`<div class="stack"><div class="between"><h2>Working in Zhang Chengmeng\'s Laboratory</h2><button data-cancel aria-label="Close">${i('x')}</button></div>
 <p>A local workspace for research with trans, nonbinary and gender-diverse communities. Keep the language that people use for themselves. Document who decides what to measure, which interpretations to release and how to share results.</p>
 ${[
 ['Start or resume','Name the study in the top bar. Use Open to restore a .prism project. Save after each session, including before a refresh. Downloads go to the folder set by your browser. A saved file opens in a new session with the same application.'],
 ['Community & measurement','Use Study design for partnership decisions, a printable survey and a codebook. Record the reason for each sensitive item. Keep self-description optional. Include local language and distinguish an unanswered item from a decision to skip.'],
 ['Literature & appraisal','Build a search using concepts and synonyms. Use short search terms and Boolean operators for Europe PMC. Review the search log, deduplicate, and open the evidence review for eligibility decisions. Check the source passage for every claim.'],
 ['Data & synthesis','Use de-identified inputs and inspect headers. Choose outcomes explicitly. Set the privacy threshold with community partners. Verify effect scales, independence and comparable time windows before pooling studies. Methods toolkit offers separate design and sensitivity checks.'],
 ['Qualitative analysis','Import authorized excerpts, build a codebook and compare two passes. Store identifying information separately. Check the quotation permission and the risk of identification through context. Use a joint display to relate themes to quantitative findings.'],
 ['Models & findings','Use only non-identifying material with permission. The model tool supports local servers and remote providers. Choose project memories and prior turns explicitly. Use Add API key for a provider or custom endpoint. Inspect the packet before approving a request. Save verified findings, cite sources and provide a plain-language interpretation.'],
 ['Reports & privacy','Reports include exactly the sections in the preview. Review them for small cells, quoted text and identifying combinations before release. Encrypted project files protect stored content. CSV, Word and text exports are unencrypted. Keep files on trusted devices.'],
 ].map(([h,x])=>`<details><summary>${h}</summary>${x}</details>`).join('')}
 <p class="muted small">Zhang Chengmeng\'s Laboratory 1.8.0 · Research use. Clinical decisions require individual care and professional judgment.</p></div>`)
}
el('help').onclick=help
P.register('home',(root,s)=>{
 let done=trail(s).filter(x=>x[1]).length,started=s.title!=='Untitled study'||s.question||s.log.length>0||s.notes.length>0||s.library.length>0||Object.values(s.design).some(v=>v?.length)||Object.values(s.protocol).some(v=>v?.length)||s.voices.excerpts?.length||s.guide?.length||s.memory?.length
 let pathways=[
 ['library','book-open-text','Literature search','Search public indexes and organize references.',''],
 ['data','chart-no-axes-combined','Data analysis','Explore outcomes and compare groups.','blush'],
 ['voices','messages-square','Qualitative lab','Code narratives and connect themes.',''],
 ['assistant','sparkles','Model assistant','Examine selected evidence with a model.','blush']]
 root.innerHTML=`<section class="pw-hero"><div class="pw-copy">
 <div class="pw-brow"><span class="pw-flag" aria-hidden="true"></span>Transgender health research</div>
 <h1>${started?e(short(s.title,55)):'Research workspace'}</h1>
 <p>${e(s.question?short(s.question,156):'Bring community perspectives, research evidence and data analysis together in one study.')}</p>
 <div class="row"><button id="heroStart" class="primary">${i(started?'pen-line':'plus')} ${started?'Edit study':'New study'}</button><button id="heroSecond">${i(started?'clipboard-pen-line':'folder-open')} ${started?'Study design':'Open project'}</button></div></div></section>
 <div class="between pw-hline"><h2>Research pathways</h2>${link('tools','Explore all tools')}</div>
 <div class="pw-paths">${pathways.map(x=>tcard(...x)).join('')}</div>
 <div class="pw-columns">
 <section class="card pw-overview"><div class="between"><h2>Study overview</h2>${link('reports','View report')}</div>
 <div class="pw-counts">${[['library',s.library.length,'References'],['screen',s.library.filter(x=>x.status==='included').length,'Included'],['voices',s.voices.excerpts?.length||0,'Excerpts'],['notebook',s.notes.length,'Findings']].map(([p,n,l])=>`<a href="#${p}"><b>${n}</b>${l}</a>`).join('')}</div>
 <div class="between"><h4>Recent activity</h4>${s.log.length?link('reports','Audit log'):''}</div>
 ${s.log.length?s.log.slice(-3).reverse().map(x=>`<div class="pw-entry"><span>${e(x.event)}</span><time>${e(date(x.when))}</time></div>`).join(''):`<div class="pw-first">${i('history')}<div><b>Ready to begin</b><p>Your study actions will appear here as you work.</p></div></div>`}</section>
 <section class="card"><div class="between"><h2>Study checklist</h2><span class="pill">${done} of 5</span></div><div class="pw-meter"><span style="width:${20*done}%"></span></div>
 ${trail(s).map(([label,ok,p])=>`<button class="ghost pw-step ${ok?'done':''}" data-step="${p}">${i(ok?'circle-check':'circle')}<span>${label}</span>${i('chevron-right')}</button>`).join('')}</section></div>
 <div class="pw-foot">${i('heart-handshake')}<span>Participation is a choice. Keep self-description optional and return findings in a format partners can use.</span></div>`
 el('heroStart').onclick=()=>P.project(!started)
 el('heroSecond').onclick=()=>started?P.go('design'):el('open').click()
 clicks(root,'[data-step]',b=>b.dataset.step==='project'?P.project():P.go(b.dataset.step))
})
const addBtn=(ico,lab,id,cls='')=>`<button type="button" class="${cls}" id="${id}">${i(ico)} ${lab}</button>`
function noteEdit(s,n){
 let v=n||{id:P.uid(),title:'',body:'',refs:[],context:'',source:'Research team',plain:'',created:new Date().toISOString()},studies=s.library.filter(r=>r.status==='included'||list(v.refs).includes(r.id))
 for(let id of list(v.refs))if(!studies.some(x=>x.id===id))studies.push({id,title:'Removed source',status:'missing'})
 let d=show(`<form class="stack"><h2>${n?'Review finding':'New finding'}</h2><label class="field">Finding title<input id="nTitle" required value="${e(v.title)}" maxlength="180"></label><label class="field">Observation or result<textarea id="nBody" required rows="5">${e(v.body)}</textarea></label>
 <label class="field">Source or method<input id="nSource" value="${e(v.source)}"></label>
 <label class="field">Context, uncertainty or disagreement<textarea id="nContext">${e(v.context)}</textarea></label>
 <details class="pa-share" open><summary>Share a finding with community readers</summary>
 <div class="stack"><p>Complete all five fields and review the finding to include it in a community report. Research notes can remain private. Use inclusive terms chosen by respondents. Avoid identifying contact or participant information.</p>
 <label class="field">What question does this result answer?<textarea id="nPrompt" maxlength="600" rows="2" placeholder="Describe this estimate or comparison">${e(v.prompt)}</textarea></label>
 <label class="field">Who is included and when?<textarea id="nScope" maxlength="900" rows="2" placeholder="Eligibility, setting and time window">${e(v.scope)}</textarea></label>
 <label class="field">What was counted or weighted?<textarea id="nBasis" maxlength="900" rows="2" placeholder="Name the base of each figure, weights or other method">${e(v.basis)}</textarea></label>
 <label class="field">Plain-language interpretation for community partners<textarea id="nPlain" rows="3">${e(v.plain)}</textarea></label>
 <label class="field">How can a reader question this privately?<textarea id="nRoute" maxlength="900" rows="2" placeholder="Choose a private route and say who can respond and when">${e(v.route)}</textarea></label>
 <p class="muted small" id="nStatus" role="status"></p></div></details>
 ${studies.length?`<details><summary>Link evidence (${studies.length} available)</summary><div class="stack" style="max-height:220px;overflow:auto">${studies.map(r=>`<label><input type="checkbox" name="cite" value="${e(r.id)}" ${list(v.refs).includes(r.id)?'checked':''}>${e(r.title)}${r.status!=='included'?' · unavailable for reporting':''}</label>`).join('')}</div></details>`:'<p class="muted small">Include records in Evidence review to link them to this finding.</p>'}
 ${v.parentChanged?'<p class="callout">A contributing finding was revised or removed. Recheck this interpretation and its evidence before approving it again.</p>':''}
 <label><input type="checkbox" id="nReady" ${v.reviewed?'checked':''}>I checked the original evidence and approved this finding for reporting.</label>
 <div class="row"><button type="button" data-cancel>Cancel</button><button class="primary">Save finding</button></div></form>`)
 const form=d.querySelector('form')
 const publicFields=()=>Object.fromEntries(['prompt','scope','basis','plain','route'].map(k=>[k,el('n'+k[0].toUpperCase()+k.slice(1)).value.trim()]))
 function shareStatus(){let fields=publicFields(),total=Object.values(fields).filter(Boolean).length
  el('nStatus').textContent=total===5?(el('nReady').checked?'Complete for community reporting after saving.':'Review and approve this finding to share it.'):'Research record only. '+(5-total)+' of 5 community fields are still blank.'}
 form.addEventListener('input',x=>{if(x.target.id!=='nReady')el('nReady').checked=false;shareStatus()});shareStatus()
 form.onsubmit=x=>{x.preventDefault()
 if(!el('nTitle').value.trim()||!el('nBody').value.trim())return
 let refs=new FormData(form).getAll('cite')
 if(el('nReady').checked&&refs.some(id=>!s.library.some(r=>r.id===id&&r.status==='included'))){
  const detail=form.querySelector('details');if(detail)detail.open=true
  el('nReady').checked=false
  let hint=form.querySelector('#nAlert')
  if(!hint){hint=document.createElement('p');hint.id='nAlert';hint.setAttribute('role','alert');hint.className='callout';form.insertBefore(hint,el('nReady').parentElement)}
  hint.textContent='Check unavailable links. Include the source again or explicitly remove the link after reviewing the finding.'
  return
 }
 const edits={title:el('nTitle').value.trim(),body:el('nBody').value.trim(),source:el('nSource').value,context:el('nContext').value,...publicFields(),reviewed:el('nReady').checked}
 const sameLinks=refs.length===list(v.refs).length&&refs.every(id=>list(v.refs).includes(id))
 if(n&&sameLinks&&Object.entries(edits).every(([k,t])=>(v[k]??(k==='reviewed'?false:''))===t)){d.close();return}
 if(v.rows&&v.body!==edits.body){delete v.rows;delete v.analysis}
 Object.assign(v,edits,{refs,updated:new Date().toISOString()})
 if(v.reviewed)delete v.parentChanged
 if(!n)s.notes.unshift(v);else P.invalidateChildren(v.id)
 P.save(v.reviewed?'Reviewed a finding':'Saved a draft finding');d.close();P.refresh()}
}
const broken=(s,n)=>list(n.refs).some(id=>!s.library.find(r=>r.id===id&&r.status==='included'))
const ready=(s,n)=>n.reviewed&&!n.parentChanged&&!broken(s,n)
const canShare=n=>['prompt','scope','basis','plain','route'].every(k=>typeof n[k]==='string'&&n[k].trim())
const publicText=n=>[n.prompt,'Who is included — '+n.scope,'How to read the figures — '+n.basis,n.plain,'Questions and corrections — '+n.route].join('\n\n')
P.register('notebook',(root,s)=>{
 function render(q=''){
 let notes=s.notes.filter(n=>[n.title,n.source,n.body,n.context].join(' ').toLowerCase().includes(q.toLowerCase()))
 el('notes').innerHTML=notes.length?notes.map(n=>`<article class="card stack"><div class="between"><span class="pill ${ready(s,n)?'':'pink'}">${broken(s,n)||n.parentChanged?'Recheck source':ready(s,n)?'Reviewed':'Draft'}</span><small class="muted">${e(date(n.updated||n.created))}</small></div><h3>${e(n.title)}</h3><pre style="max-height:260px;overflow:auto">${e(n.body)}</pre>${n.context?`<p class="callout">${e(n.context)}</p>`:''}
 ${list(n.refs).map(id=>`<small>${i('link')} ${e(s.library.find(r=>r.id===id)?.title||'Source unavailable')}</small>`).join('')}<div class="between"><span class="small muted">${e(n.source)}</span><div class="row"><button data-note="${e(n.id)}">Review</button><button class="ghost" aria-label="Delete finding" data-delete="${e(n.id)}">${i('trash-2')}</button></div></div></article>`).join(''):`<div class="card stack"><h3>${s.notes.length?'No matches':'Collect your first finding'}</h3><p class="muted">Write a note or capture an estimate, extracted result or theme from another workspace.</p></div>`
 clicks(root,'[data-note]',b=>noteEdit(s,s.notes.find(n=>n.id===b.dataset.note)))
 clicks(root,'[data-delete]',b=>{if(confirm('Delete this finding from the project?')){P.invalidateChildren(b.dataset.delete);s.notes=s.notes.filter(n=>n.id!==b.dataset.delete);P.save('Removed a finding');P.refresh()}})
 }
 root.innerHTML=`<div class="stack"><div class="between"><input id="noteSearch" aria-label="Search findings" style="max-width:400px" placeholder="Search findings">${addBtn('plus','New finding','addNote','primary')}</div><div id="notes" class="stack"></div></div>`
 el('addNote').onclick=()=>noteEdit(s);el('noteSearch').oninput=x=>render(x.target.value);render()
})
const cite=r=>[short(r.authors,400),r.year&&'('+r.year+')',r.title,r.journal,r.doi?'https://doi.org/'+r.doi:''].filter(Boolean).join(' ')
const pretty=r=>[r.summary,r.methods,r.digest?'Source SHA-256 '+r.digest:''].filter(Boolean).join('\n')
async function wordSections(selected){
 return Promise.all(selected.map(async({chart,heading,text,rows})=>{
 const section={heading,text,rows};if(!chart)return section
 const url=URL.createObjectURL(new Blob([chart],{type:'image/svg+xml;charset=utf-8'}))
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
 if(!community)put('question','Research question',[s.question,s.area].filter(Boolean).join('\n'))
 if(community){
  notes.filter(canShare).forEach((n,j)=>put('plain'+j,'What we learned · '+(j+1),publicText(n)))
  if(out.length)put('slip','A private way to respond','You may leave this section blank. Use the route next to the finding you want to discuss. No name or identity information is needed.\n\nWhich statement would you like to discuss?\n\n________________________________________________\n\nWhat would you like changed or explained?\n\n________________________________________________\n\n________________________________________________\n\nYou can request a private conversation or share this note yourself. Check the document properties before sharing a file. The software sends nothing to the study team.')
  put('reply','Sharing results and inviting feedback',d.returnPlan,null,false)
  put('impact','What matters to the community',d.impact,null,false)
  return out
 }
 const plan=list(s.protocol.versions).at(-1)
 if(plan)put('protocol','Recorded protocol · version '+s.protocol.versions.length,[plan.when,plan.why,...Object.entries(plan.values).map(([k,v])=>({question:'Research question',benefit:'Community benefit',eligible:'Population and context',measure:'Primary outcome or interpretive aim',denom:'Denominator and participation',method:'Analysis and alternative explanations',release:'Release and return plan'}[k]||k)+'\n'+v),'SHA-256 '+plan.hash].join('\n\n'),null,false)
 put('plan','Participation and study decisions',[['Shared decisions',d.partnership],['Community priorities',d.impact],['Resources',d.resources],['Data stewardship',d.privacy],['Return of results',d.returnPlan]].filter(a=>a[1]).map(a=>a.join('\n')).join('\n\n'),null,false)
 if(s.guide?.length)put('guide','Research decisions','Recorded by the research team. Each entry describes a design or reporting choice.',[['Area','Decision','Reason','Recorded'],...s.guide.map(r=>[r.topic,r.decision,r.why,date(r.when)])],false)
 put('review','Evidence selection',s.library.length?'Current library decisions, counting each retained record once.':'',s.library.length?[['Decision','Records'],...['pending','included','excluded','maybe'].map(k=>[k,s.library.filter(a=>a.status===k).length])]:[])
 put('search','Search history','',[['Date','Source','Query','Added','Merged'],...list(s.searchHistory).map(x=>[date(x.when),x.provider,x.query,x.added,x.duplicates])],false)
 const plain=[]
 for(let [j,n] of notes.entries()){
  let rows=list(n.rows),valid=rows.length>1&&rows.length<=41&&rows.every(a=>Array.isArray(a)&&a.length>0&&a.length<=8&&a.length===rows[0].length)
  const tableText=valid?rows.map(a=>a.join(' | ')).join('\n'):''
  const structured=tableText&&n.body.includes(tableText)
  let content=[structured?(n.body.startsWith(n.title+'\n\n')?n.body.slice(n.title.length+2):n.body).replace(tableText,'').replace(/\n{3,}/g,'\n\n'):n.body,n.context,n.source,list(n.refs).map(id=>{let r=refs.find(a=>a.id===id);return r.doi?'https://doi.org/'+r.doi:r.title}).join('\n')].filter(Boolean).join('\n')
  if(structured)put('method'+j,n.title,content,rows)
  else plain.push(n.title+'\n'+content)
 }
 put('find','Reviewed findings',plain.join('\n\n'))
 for(let [k,name] of [['data','Quantitative analysis'],['synthesis','Evidence synthesis']]){
  let r=s.quant[k];if(!r)continue
  const rounded=cell=>typeof cell==='number'&&!Number.isInteger(cell)&&Math.abs(cell)<1e6&&Math.abs(cell-Math.round(cell))>1e-6?Number(cell.toPrecision(8)):cell
  let tab=r.table.map(row=>row.map(rounded)),wide=tab[0]?.length>8
  let table=tab.slice(0,121),extra=null
  if(wide){
   let first=tab[0].indexOf('Valid n'),group=Math.max(1,first)
   extra=table.map(row=>[...row.slice(0,group),...row.slice(8)])
   table=table.map(row=>row.slice(0,8))
  }
  put(k,name,pretty(r)+(tab.length>121?'\nFirst 120 rows. See the full CSV export.':''),table,false)
  if(r.points?.length&&r.points.length<=20&&out.at(-1)?.key===k)out.at(-1).chart=P.forest(r)
  if(extra)put(k+'extra','Distribution details','',extra,false)
  for (const [col,heading] of [['contrast','Group contrasts'],['sensitivity','Leave-one-out analysis']])if(r[col]?.length>1)put(k+col,heading,r[col].length>121?'First 120 rows. See complete CSV export.':'',r[col].slice(0,121).map(row=>row.map(rounded)),false)
 }
 put('voice','Qualitative material',v.excerpts?.length?`${v.excerpts.length} excerpts in the project, ${v.codes?.length||0} codes and ${v.bridges?.length||0} links to quantitative findings. No quotations included.`:'',null,false)
 put('matrix','Extracted evidence','',[['Source','Population','Setting','Outcome / theme','Finding','Appraisal'],...refs.filter(r=>r.finding||r.outcome||r.appraisal).map(r=>[r.doi||r.title,r.population||'',r.context||'',r.outcome||'',r.finding||'',r.appraisal||''])],false)
 put('refs','Included references',refs.map((r,j)=>'['+(j+1)+'] '+cite(r)).join('\n\n'))
 put('log','Project activity','',[['UTC time','Action'],...s.log.map(v=>[v.when,v.event])],false)
 return out
}
P.register('reports',(root,s)=>{
 let community=false,opts=[],selected=[]
 function render(){
 opts=sections(s,community)
 root.innerHTML=`<div class="stack"><div class="row"><button id="research" class="${community?'':'primary'}">Research record</button><button id="public" class="${community?'primary':''}">Community summary</button></div>
 <div class="pw-report"><div class="stack"><div class="card stack"><h3>Report sections</h3>${opts.map((r,j)=>`<label><input type="checkbox" name="sec" value="${j}" ${r.checked?'checked':''}> ${e(r.heading)}</label>`).join('')||'<p class="muted">Start with a study question or add a reviewed finding.</p>'}
 <div class="muted small">${community?'Each reviewed statement travels with its own question, population, method and private response route.':'Draft findings and raw qualitative excerpts are excluded. Review numbers and references before sharing.'}</div>
 ${community?`<div class="pa-review"><em>${s.notes.filter(n=>ready(s,n)&&n.plain&&!canShare(n)).length} reviewed statements need context.</em> Complete the community fields in <a href="#notebook">Findings</a>. Details stay local until you share an export.</div>`:''}${addBtn('file-text','Export Word','docx','primary')}${addBtn('download','Export text','txt')}</div>
 <div class="card stack"><h3>Audit trail</h3><span class="muted small">${s.log.length} project events. Action labels and timestamps are stored within your project.</span>${addBtn('list','Export activity CSV','audit')}${addBtn('fingerprint','Analysis metadata','manifest')}</div></div>
 <section class="card stack"><div class="between"><span class="kicker">Print preview</span><span class="pill pink">Unencrypted export</span></div><h2>${e(s.title)}</h2><div id="pwPreview" class="stack"></div></section></div></div>`
 el('research').onclick=()=>{community=false;render()};el('public').onclick=()=>{community=true;render()}
 let revision=0,exporting=false
 function refresh(){
 revision++
 selected=[...root.querySelectorAll('[name=sec]:checked')].map(a=>opts[+a.value])
 if(community&&!selected.some(x=>x.key.startsWith('plain')))selected=selected.filter(x=>x.key!=='slip')
 el('pwPreview').innerHTML=selected.map(r=>`<div class="stack"><h3>${e(r.heading)}</h3>${r.text?'<pre>'+e(r.text)+'</pre>':''}${r.chart?`<div class="pw-plot">${r.chart}</div>`:''}${r.rows?`<div class="table-wrap" style="max-height:380px"><table>${r.rows.map((a,j)=>'<tr>'+a.map(c=>j?'<td>'+e(c)+'</td>':'<th>'+e(c)+'</th>').join('')+'</tr>').join('')}</table></div>`:''}</div>`).join('')||'<p class="callout">Choose at least one section. Add reviewed notes and approved sources to build the report.</p>'
 el('txt').disabled=!selected.length;el('docx').disabled=exporting||!selected.length
 }
 root.querySelectorAll('[name=sec]').forEach(a=>a.onchange=refresh);refresh()
 let kind=community?'Community summary':'Research record'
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
    if(version!==revision)toast('Report selection changed. Export again to use the current preview.')
   }
  }
 }
 el('txt').onclick=()=>download(kind+'.txt',[s.title,...selected.map(r=>[r.heading,r.text,...(r.rows||[]).map(a=>a.join('\t'))].filter(Boolean).join('\n'))].join('\n\n'))
 el('audit').onclick=()=>download('Activity.csv','\uFEFF'+P.csv([['Time UTC','Action'],...s.log.map(x=>[x.when,x.event])]),'text/csv')
 el('manifest').onclick=()=>download('Analysis.json',JSON.stringify({version:'1.8.0',project:s.id,analyses:Object.values(s.quant).filter(x=>x&&x.digest).map(({digest,spec,sheet,delimiter,run,methods})=>({digest,spec,sheet,delimiter,run,methods})),toolkit:s.notes.filter(n=>n.analysis&&n.rows).map(n=>({finding:n.id,reviewed:ready(s,n),sources:n.refs,method:n.analysis.method,run:n.analysis.run,inputSHA256:n.analysis.inputSHA256}))},null,2),'application/json')
 }
 render()
})
})()
