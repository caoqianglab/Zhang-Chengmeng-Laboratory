(()=>{
const {el,esc:e,icon:i,toast,download}=P
const tasks=[
 ['Compare findings','Compare the selected studies by population, setting, outcome, and follow-up. Explain agreement, differences and gaps. Cite each source using its bracketed ID.'],
 ['Audit the methods','Check the stated design, estimand, uncertainty, missing responses and sensitivity checks. Identify which conclusions the supplied evidence can support.'],
 ['Review inclusivity','Review wording and decisions for voluntary self-description, language access, participant agency, privacy and power sharing. Suggest questions for community partners.'],
 ['Explain results','Write a plain-language summary of what the supplied results show, who contributed, what remains uncertain and what partners could discuss. Preserve denominators.'],
 ['Check policy claims','Distinguish the legal text, implementation, healthcare access and reported outcomes. Identify missing jurisdiction, dates and comparison groups. Avoid causal or legal advice.'],
 ...P.guideTasks,['Custom request','']]
const vendors=P.vendors
let draft=new WeakMap()
P.preparePrompt=prompt=>{
 const s=P.state(),u=draft.get(s)||{provider:'ollama',model:'',task:0,ids:[],instruction:tasks[0][1],answer:''}
 if(u.busy)return toast('Wait for the current request to finish.','error')
 if(u.instruction.trim()&&u.instruction!==tasks[u.task][1]&&!confirm('Replace your edited instructions with this research task?'))return
 u.task=tasks.findIndex(t=>t[1]===prompt);if(u.task<0)u.task=tasks.length-1
 u.instruction=prompt;u.depth=0;u.chosen=[];u.ids=[];u.picks=[];draft.set(s,u);P.go('assistant')
}
P.register('assistant',(root,s)=>{
 let u=draft.get(s)??{provider:'ollama',model:'',task:0,ids:[],instruction:tasks[0][1],answer:''};draft.set(s,u)
 const records=s.library.filter(x=>x.status==='included')
 const same=(a,b)=>a.id===b.id&&a.body===b.body&&a.label===b.label&&a.revision===b.revision&&JSON.stringify(a.refs)===JSON.stringify(b.refs)
 let sources=[...records.map((r,j)=>({id:'reference:'+r.id,revision:P.sourceRevision(s,r.id),refs:[r.id],key:'R'+(j+1),label:r.title,body:[r.title,r.year,r.doi,r.design,r.context,r.population,r.outcome,r.finding,r.appraisal].filter(Boolean).join('\n')})),
 ...['data','synthesis'].filter(k=>s.quant[k]).map(k=>({id:'output:'+k,revision:s.quant[k].run,key:k==='data'?'D1':'M1',label:s.quant[k].title,body:[s.quant[k].summary,s.quant[k].methods,s.quant[k].table.slice(0,41).map(v=>v.join(' | ')).join('\n')].join('\n')})),
 ...s.notes.filter(n=>n.reviewed&&(!n.refs||n.refs.every(id=>records.some(r=>r.id===id)))).map((n,j)=>({id:'note:'+n.id,parent:n.id,revision:JSON.stringify([n.updated,...(n.refs||[]).map(id=>P.sourceRevision(s,id))]),refs:[...(n.refs||[])],key:'N'+(j+1),label:n.title,body:n.title+'\n'+n.body+'\n'+(n.context||'')}))]
 const oldPicks=new Map((u.picks||[]).map(x=>[x.id,x]))
 const bySource=new Map(sources.map(x=>[x.id,x]))
 const attached=x=>oldPicks.has(x.id)&&same(x,oldPicks.get(x.id))
 const changed=x=>!bySource.has(x.id)||!same(x,bySource.get(x.id))
 // A follow-up inherits the supporting evidence and memory versions of every
 // included turn, even if the user detaches its original sources.
 const invalid=context=>context && (context.evidence.some(changed)||context.memories.some(m=>
  !(s.memory||[]).some(n=>n.id===m.id&&n.label===m.label&&n.kind===m.kind&&n.body===m.body)))
 // Derived memories retain support in this session. Only a review flag
 // travels with the project, without duplicating the source text.
 u.origins??=new Map()
 function prune(){
  const current=new Map((s.memory||[]).map(m=>[m.id,m]))
  for(const [id,origin] of u.origins){
   if(!current.get(id)?.linked||invalid(origin))u.origins.delete(id)
  }
  u.chosen=(u.chosen||[]).filter(id=>current.has(id)&&(!current.get(id).linked||u.origins.has(id)))
  const turns=u.recent||[]
  u.recent=turns.filter(t=>!invalid(t.context))
  if(u.recent.length!==turns.length)u.depth=0
  if(invalid(u.context))u.invalid=true
 }
 function snapshot(refs){
  const past=u.depth?u.recent.slice(-u.depth):[]
  const unique=items=>[...new Map(items.map(x=>[x.id,x])).values()]
  const selected=(s.memory||[]).filter(m=>u.chosen.includes(m.id))
  const support=[...past.map(t=>t.context),...selected.map(m=>u.origins.get(m.id)).filter(Boolean)]
  return {evidence:unique([...refs,...support.flatMap(c=>c.evidence)]),
   memories:unique([...selected.map(m=>({...m})),...support.flatMap(c=>c.memories)])}
 }
 prune()
 root.innerHTML=`<div class="stack"><section class="lab-connect"><div><span class="kicker">Model connection</span><div class="row"><strong id="aiProviderTitle"></strong><span id="aiSecretState" class="pill"></span></div></div><div class="row"><button id="aiSetup">${i('settings-2')} Connection settings</button><button id="aiConnect" class="primary">${i('key-round')} <span>Add API key</span></button></div></section>
 <div class="two lab-panes" style="align-items:start"><div class="stack"><div class="card stack"><h2>Prepare a request</h2><label class="field">Research task<select id="aiTask">${tasks.map(([x],j)=>`<option value="${j}" ${u.task===j?'selected':''}>${e(x)}</option>`).join('')}</select></label>
 <label class="field">Instructions and context<textarea id="aiInstruction" rows="6" maxlength="15000">${e(u.instruction)}</textarea></label>
 <div class="between"><h4>Evidence to attach</h4><span class="pill" id="aiCount"></span></div>
 <div id="aiList">${sources.map((a,j)=>`<label><input type="checkbox" name="attach" value="${j}" ${attached(a)?'checked':''}><span>[${a.key}] ${e(a.label)}</span></label>`).join('')||'<p class="muted small">Include a study, run an analysis or review a finding to make it available here. You can also type a standalone request above.</p>'}</div>
 <span class="small muted">Selected literature contributes titles, year, DOI and extracted fields. Analysis tables include the first 40 results at most.</span>
 </div><section class="card stack" id="aiMemory"></section></div><div class="card stack"><h2>Review & send</h2><div class="two"><label class="field">Provider<select id="aiVendor">${Object.entries(vendors).map(([k,v])=>`<option value="${k}" ${u.provider===k?'selected':''}>${v[0]}</option>`).join('')}</select></label><label class="field">Model ID<input autocomplete="off" id="aiModel" placeholder="Installed or hosted ID" value="${e(u.model)}"></label></div>
 <div id="aiDest" class="small muted"></div><label class="field" id="aiKeyLabel">API key for this request<input type="password" id="aiKey" autocomplete="off" spellcheck="false"></label>
 <details><summary>System instructions</summary><p class="small" id="aiSystem">${e(P.system())}</p></details>
 <label class="field">Exact user message<textarea rows="6" readonly id="aiPreview"></textarea></label>
 <span id="aiLength" class="muted small"></span><label><input type="checkbox" id="aiOK">I have permission to send this text to the selected provider. I have removed identifying details.</label>
 <div class="row"><button id="aiSend" class="primary">${i('send')} Run analysis</button><button id="aiExport">${i('download')} Save prompt</button></div>
 <div role="status" id="aiStatus" class="muted small"></div>
 </div></div><div class="card stack" id="aiResult" hidden></div></div>`
 const connection=P.connection(u,update),memory=P.memoryPanel(s,u,update,()=>{prune();show()})
 const selected=()=>Array.from(root.querySelectorAll('[name=attach]:checked')).map(a=>sources[+a.value])
 function update(){
 u.picks=selected();u.ids=u.picks.map(a=>a.id);u.instruction=el('aiInstruction').value;u.model=el('aiModel').value
 el('aiOK').checked=false;el('aiCount').textContent=u.ids.length+' selected'
 connection.draw();el('aiProviderTitle').textContent=vendors[u.provider][0]
 el('aiPreview').value=[u.instruction.trim(),memory.context(),...selected().map(a=>'['+a.key+'] '+a.body)].filter(Boolean).join('\n\n').trim()
 const count=el('aiPreview').value.length
 el('aiLength').textContent=count.toLocaleString('en-US')+' / 40,000 characters · Check for identifying details before sending.'
 el('aiSend').disabled=!!u.busy
 el('aiConnect').disabled=el('aiSetup').disabled=!!u.busy
 }
 function show(){
 let r=el('aiResult');if(!u.answer)return
 r.hidden=false
 const stale=!!u.invalid,evidence=u.context.evidence
 const groups=[...u.answer.matchAll(/\[([^\[\]\n]{1,400})\]/g)].map(m=>m[1])
 const ids=groups.flatMap(g=>g.split(/[,;，、\s]+/)).filter(v=>/^[a-z]+\d+$/i.test(v))
 const used=[...new Set(ids.map(v=>'['+v+']'))],bad=used.filter(k=>!u.refs.some(a=>'['+a.key+']'===k))
 const uncertain=groups.some(g=>/[a-z]\d/i.test(g)&&!/^\s*[a-z]+\d+(?:[\s,;，、]+[a-z]+\d+)*\s*$/i.test(g))
 r.innerHTML=`<div class="between"><h2>Response for review</h2><span class="pill pink">${e(u.retModel)}</span></div>
 <p class="small muted">${e(u.stamp)} · ${e(u.refs.length)} sources ${u.tokens?'· '+e(u.tokens)+' tokens':''}</p>
 <p class="small muted">${e(u.label)}</p>${stale?'<p class="callout pw-note" id="aiStale">A source or memory changed or is no longer available. Related turns have been removed from follow-up requests. Review the current evidence and run a new analysis before adding a finding.</p>':''}
 ${u.incomplete?'<p class="callout pw-note" id="aiIncomplete">The provider returned a partial response. It was excluded from conversation history. Shorten the request or try again before saving a finding.</p>':''}
 ${u.failed?'<p class="callout pw-note">The last request failed. This answer belongs to an earlier request.</p>':''}<pre>${e(u.answer)}</pre>
 <p class="callout ${bad.length?'pw-note':''}">${bad.length?'Unknown source IDs: '+e(bad.join(', ')):uncertain?'Check compound or ranged IDs against the original request.':used.length?'All detected source IDs occur in the request. Check the actual claims against the original sources.':'No bracketed source IDs detected. Verify every interpretation against your records.'}</p>
 <details><summary>Request used for this response</summary><pre>${e(u.request)}</pre></details><div class="row"><button id="aiPin">${i('notebook-pen')} Add as draft finding</button><button id="aiRemember">${i('bookmark')} Save to memory</button><button id="aiRecord">${i('download')} Export run record</button></div>`
 el('aiPin').disabled=stale||u.incomplete||!!u.busy
 el('aiPin').onclick=()=>P.pin({title:u.label,parents:evidence.map(x=>x.parent).filter(Boolean),refs:[...new Set(evidence.flatMap(r=>r.refs||[]))],body:[u.answer,u.refs.map(x=>'['+x.key+'] '+x.label).join('\n')].filter(Boolean).join('\n\n'),source:u.retModel+' · '+u.stamp})
 el('aiRemember').disabled=stale||u.incomplete||!!u.busy
 el('aiRemember').onclick=()=>memory.edit(null,u.answer,u.context)
 el('aiRecord').onclick=()=>download('Model-run.json',JSON.stringify({provider:u.retVendor,model:u.retModel,when:u.stamp,request:u.request,response:u.answer,tokens:u.tokens,unknownIDs:bad,incomplete:u.incomplete,stale},null,2),'application/json')
 }
 el('aiTask').onchange=x=>{u.task=+x.target.value;el('aiInstruction').value=tasks[u.task][1];update()}
 for(let x of root.querySelectorAll('[name=attach],#aiInstruction,#aiKey,#aiModel'))x.oninput=update
 el('aiExport').onclick=()=>{
  const key=el('aiKey').value.trim(),text=el('aiPreview').value
  if(P.sensitiveInput(text)||key.length>=8&&text.includes(key))return toast('Remove possible credentials or email addresses before exporting.','error')
  download('Model-prompt.txt',(P.system()||el('aiSystem').textContent)+'\n\n'+text)
 }
 el('aiSend').onclick=async()=>{
 const stat=el('aiStatus'),message=el('aiPreview').value,key=el('aiKey').value,provider=u.provider,model=u.model.trim(),refs=selected(),label=tasks[u.task][0]
 const extra=connection.extra(),question=u.instruction.trim(),endpointModel=model,context=snapshot(refs)
 if(u.busy)return
 if(provider==='custom'&&!extra.endpoint){stat.textContent='Choose Connection settings to enter the endpoint.';return}
 if(!model||!message.trim()||(connection.needs()&&!key.trim())){stat.textContent='Enter a model ID, a message and any required credential.';return}
 if(!el('aiOK').checked){stat.textContent='Review the user message and confirm permission first.';return}
 if(message.length>40000){stat.textContent='Reduce the packet to 40,000 characters.';return}
 if(P.sensitiveInput(message)||P.sensitiveInput(model)||key.trim().length>=8&&[message,model].some(v=>v.includes(key.trim()))){stat.textContent='Remove possible credentials or email addresses from the message.';return}
 el('aiKey').value='';el('aiOK').checked=false;u.busy=true;update();if(el('aiPin'))el('aiPin').disabled=el('aiRemember').disabled=true;stat.textContent='Waiting for the selected model…'
 try{
 let instruction=P.system()||el('aiSystem').textContent
 if(!instruction)throw Error('Wait for the system instructions to load, then try again.')
 let res=await P.api('model',{message,provider,key:connection.needs()?key:'',model,approved:true,...extra})
 if(s!==P.state())return
 const incomplete=res.incomplete===true
 if(!incomplete)u.recent.push({question:question||'(Attached context only)',answer:res.answer,model:res.model||endpointModel,context})
 u.recent=u.recent.slice(-5)
 Object.assign(u,{answer:res.answer,retModel:res.model,retVendor:provider,tokens:res.usage,refs,label,stamp:new Date().toISOString(),request:instruction+'\n\n'+message,context,incomplete,failed:false,invalid:false})
 prune()
 P.save(incomplete?'Received a partial model response':'Received a model response for review')
 if(stat.isConnected){stat.textContent='Response received. Review it below.';memory.draw();update();show();el('aiResult').scrollIntoView({block:'start'})}else toast('Model response available in Model assistant.')
 }catch(err){if(s===P.state()){u.failed=true;if(stat.isConnected)stat.textContent=err.message;else toast(err.message,'error')}}
 finally{u.busy=false;if(stat.isConnected){update();show()}else if(el('aiSend')&&s===P.state())P.refresh()}
 }
 if(!P.system())P.api('status').then(x=>{if(root.isConnected)el('aiSystem').textContent=x.system}).catch(()=>{})
 update();show()
 if([...oldPicks.values()].some(changed))el('aiStatus').textContent='Changed or unavailable sources were deselected. Review the current packet.'
})
})()
