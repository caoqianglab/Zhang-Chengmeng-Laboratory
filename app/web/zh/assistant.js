(()=>{
const {el,esc:e,icon:i,toast,download}=P
const tasks=[
 ['比较研究发现','按研究人群、场景、结局与随访情况比较选定研究，说明一致之处、差异及证据空白。请用方括号内的编号标注每项来源。'],
 ['核查研究方法','核查研究设计、目标估计量、不确定性、缺失应答和敏感性分析，指出现有证据能支持哪些结论。'],
 ['审视包容性','围绕自愿自我描述、语言可及性、参与者自主权、隐私和权力共享审视措辞和决策。提出可与社群伙伴讨论的问题。'],
 ['解读结果','用通俗语言概括所给结果、贡献者、尚存的不确定性及可与伙伴讨论的内容。保留每项估计的分母。'],
 ['核查政策相关论断','区分法律文本、实施情况、医疗服务可及性和报告的结局。指出缺失的司法管辖区、日期和对照组信息。避免推断因果关系或提供法律建议。'],
 ...P.guideTasks,['自定义请求','']]
const vendors=P.vendors
let draft=new WeakMap()
P.preparePrompt=prompt=>{
 const s=P.state(),u=draft.get(s)||{provider:'ollama',model:'',task:0,ids:[],instruction:tasks[0][1],answer:''}
 if(u.busy)return toast('请等待当前请求完成。','error')
 if(u.instruction.trim()&&u.instruction!==tasks[u.task][1]&&!confirm('要用此研究任务替换已编辑的指令吗？'))return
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
 root.innerHTML=`<div class="stack"><section class="lab-connect"><div><span class="kicker">模型连接</span><div class="row"><strong id="aiProviderTitle"></strong><span id="aiSecretState" class="pill"></span></div></div><div class="row"><button id="aiSetup">${i('settings-2')} 连接设置</button><button id="aiConnect" class="primary">${i('key-round')} <span>添加 API 密钥</span></button></div></section>
 <div class="two lab-panes" style="align-items:start"><div class="stack"><div class="card stack"><h2>准备请求</h2><label class="field">研究任务<select id="aiTask">${tasks.map(([x],j)=>`<option value="${j}" ${u.task===j?'selected':''}>${e(x)}</option>`).join('')}</select></label>
 <label class="field">指令与背景<textarea id="aiInstruction" rows="6" maxlength="15000">${e(u.instruction)}</textarea></label>
 <div class="between"><h4>随附证据</h4><span class="pill" id="aiCount"></span></div>
 <div id="aiList">${sources.map((a,j)=>`<label><input type="checkbox" name="attach" value="${j}" ${attached(a)?'checked':''}><span>[${a.key}] ${e(a.label)}</span></label>`).join('')||'<p class="muted small">纳入文献、运行分析或审核研究发现后，即可在此选择。也可在上方直接输入独立请求。</p>'}</div>
 <span class="small muted">所选文献将提供标题、年份、DOI 和已提取字段。每个分析表最多附上前 40 条结果。</span>
 </div><section class="card stack" id="aiMemory"></section></div><div class="card stack"><h2>核对并发送</h2><div class="two"><label class="field">服务商<select id="aiVendor">${Object.entries(vendors).map(([k,v])=>`<option value="${k}" ${u.provider===k?'selected':''}>${v[0]}</option>`).join('')}</select></label><label class="field">模型 ID<input autocomplete="off" id="aiModel" placeholder="本地或托管模型的标识符" value="${e(u.model)}"></label></div>
 <div id="aiDest" class="small muted"></div><label class="field" id="aiKeyLabel">本次请求的 API 密钥<input type="password" id="aiKey" autocomplete="off" spellcheck="false"></label>
 <details><summary>系统指令</summary><p class="small" id="aiSystem">${e(P.system())}</p></details>
 <label class="field">将发送的完整用户消息<textarea rows="6" readonly id="aiPreview"></textarea></label>
 <span id="aiLength" class="muted small"></span><label><input type="checkbox" id="aiOK">我已获准向所选服务商发送这些内容，并已移除可识别身份的信息。</label>
 <div class="row"><button id="aiSend" class="primary">${i('send')} 运行分析</button><button id="aiExport">${i('download')} 保存提示词</button></div>
 <div role="status" id="aiStatus" class="muted small"></div>
 </div></div><div class="card stack" id="aiResult" hidden></div></div>`
 const connection=P.connection(u,update),memory=P.memoryPanel(s,u,update,()=>{prune();show()})
 const selected=()=>Array.from(root.querySelectorAll('[name=attach]:checked')).map(a=>sources[+a.value])
 function update(){
 u.picks=selected();u.ids=u.picks.map(a=>a.id);u.instruction=el('aiInstruction').value;u.model=el('aiModel').value
 el('aiOK').checked=false;el('aiCount').textContent=u.ids.length+' 项已选'
 connection.draw();el('aiProviderTitle').textContent=vendors[u.provider][0]
 el('aiPreview').value=[u.instruction.trim(),memory.context(),...selected().map(a=>'['+a.key+'] '+a.body)].filter(Boolean).join('\n\n').trim()
 const count=el('aiPreview').value.length
 el('aiLength').textContent=count.toLocaleString('zh-CN')+' / 40,000 字符 · 发送前请检查是否包含可识别身份的信息。'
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
 r.innerHTML=`<div class="between"><h2>待审核的回答</h2><span class="pill pink">${e(u.retModel)}</span></div>
 <p class="small muted">${e(u.stamp)} · ${e(u.refs.length)} 项来源${u.tokens?'· '+e(u.tokens)+' 个词元':''}</p>
 <p class="small muted">${e(u.label)}</p>${stale?'<p class="callout pw-note" id="aiStale">来源或记忆已更改或不可用。后续请求已移除相关对话。请核查现有证据并重新分析，再添加研究发现。</p>':''}
 ${u.incomplete?'<p class="callout pw-note" id="aiIncomplete">服务商仅返回部分回答，未计入对话历史。请精简请求或重试后再保存研究发现。</p>':''}
 ${u.failed?'<p class="callout pw-note">上次请求失败。此处显示的是更早一次请求的回答。</p>':''}<pre>${e(u.answer)}</pre>
 <p class="callout ${bad.length?'pw-note':''}">${bad.length?'未知来源编号：'+e(bad.join(', ')):uncertain?'请对照原始请求核查组合编号或编号范围。':used.length?'检测到的全部来源编号均出现在请求中。请对照原始来源逐项核实论断。':'未检测到方括号标注的来源编号。请对照研究记录核实各项解读。'}</p>
 <details><summary>生成此回答的请求</summary><pre>${e(u.request)}</pre></details><div class="row"><button id="aiPin">${i('notebook-pen')} 添加为研究发现草稿</button><button id="aiRemember">${i('bookmark')} 保存至记忆</button><button id="aiRecord">${i('download')} 导出运行记录</button></div>`
 el('aiPin').disabled=stale||u.incomplete||!!u.busy
 el('aiPin').onclick=()=>P.pin({title:u.label,parents:evidence.map(x=>x.parent).filter(Boolean),refs:[...new Set(evidence.flatMap(r=>r.refs||[]))],body:[u.answer,u.refs.map(x=>'['+x.key+'] '+x.label).join('\n')].filter(Boolean).join('\n\n'),source:u.retModel+' · '+u.stamp})
 el('aiRemember').disabled=stale||u.incomplete||!!u.busy
 el('aiRemember').onclick=()=>memory.edit(null,u.answer,u.context)
 el('aiRecord').onclick=()=>download('模型运行记录.json',JSON.stringify({provider:u.retVendor,model:u.retModel,when:u.stamp,request:u.request,response:u.answer,tokens:u.tokens,unknownIDs:bad,incomplete:u.incomplete,stale},null,2),'application/json')
 }
 el('aiTask').onchange=x=>{u.task=+x.target.value;el('aiInstruction').value=tasks[u.task][1];update()}
 for(let x of root.querySelectorAll('[name=attach],#aiInstruction,#aiKey,#aiModel'))x.oninput=update
 el('aiExport').onclick=()=>{
  const key=el('aiKey').value.trim(),text=el('aiPreview').value
  if(P.sensitiveInput(text)||key.length>=8&&text.includes(key))return toast('导出前请移除可能的密钥或电子邮箱地址。','error')
  download('模型提示词.txt',(P.system()||el('aiSystem').textContent)+'\n\n'+text)
 }
 el('aiSend').onclick=async()=>{
 const stat=el('aiStatus'),message=el('aiPreview').value,key=el('aiKey').value,provider=u.provider,model=u.model.trim(),refs=selected(),label=tasks[u.task][0]
 const extra=connection.extra(),question=u.instruction.trim(),endpointModel=model,context=snapshot(refs)
 if(u.busy)return
 if(provider==='custom'&&!extra.endpoint){stat.textContent='请在“连接设置”中填写接口地址。';return}
 if(!model||!message.trim()||(connection.needs()&&!key.trim())){stat.textContent='请填写模型 ID、消息及所需密钥。';return}
 if(!el('aiOK').checked){stat.textContent='请先核对用户消息并确认已获授权。';return}
 if(message.length>40000){stat.textContent='请将请求内容缩短至 40,000 个字符以内。';return}
 if(P.sensitiveInput(message)||P.sensitiveInput(model)||key.trim().length>=8&&[message,model].some(v=>v.includes(key.trim()))){stat.textContent='请从消息中移除可能的密钥或电子邮箱地址。';return}
 el('aiKey').value='';el('aiOK').checked=false;u.busy=true;update();if(el('aiPin'))el('aiPin').disabled=el('aiRemember').disabled=true;stat.textContent='正在等待所选模型返回结果…'
 try{
 let instruction=P.system()||el('aiSystem').textContent
 if(!instruction)throw Error('请等待系统指令加载完成后重试。')
 let res=await P.api('model',{message,provider,key:connection.needs()?key:'',model,approved:true,...extra})
 if(s!==P.state())return
 const incomplete=res.incomplete===true
 if(!incomplete)u.recent.push({question:question||'（仅附加背景信息）',answer:res.answer,model:res.model||endpointModel,context})
 u.recent=u.recent.slice(-5)
 Object.assign(u,{answer:res.answer,retModel:res.model,retVendor:provider,tokens:res.usage,refs,label,stamp:new Date().toISOString(),request:instruction+'\n\n'+message,context,incomplete,failed:false,invalid:false})
 prune()
 P.save(incomplete?'收到不完整的模型回答':'收到待审核的模型回答')
 if(stat.isConnected){stat.textContent='已收到回答，请在下方审核。';memory.draw();update();show();el('aiResult').scrollIntoView({block:'start'})}else toast('模型回答已返回，请在“模型助手”中查看。')
 }catch(err){if(s===P.state()){u.failed=true;if(stat.isConnected)stat.textContent=err.message;else toast(err.message,'error')}}
 finally{u.busy=false;if(stat.isConnected){update();show()}else if(el('aiSend')&&s===P.state())P.refresh()}
 }
 if(!P.system())P.api('status').then(x=>{if(root.isConnected)el('aiSystem').textContent=x.system}).catch(()=>{})
 update();show()
 if([...oldPicks.values()].some(changed))el('aiStatus').textContent='已取消选择发生变化或无法使用的来源。请核查当前请求内容。'
})
})()
