/* Per-project context and per-request connection controls. Credentials never enter project state. */
(()=>{
const {el,esc:e,icon:i}=P
const vendors=P.vendors={
 ollama:['Ollama · local','','http://127.0.0.1:11434/api/chat'],
 local:['LM Studio · local','','http://127.0.0.1:1234/v1/chat/completions'],
 deepseek:['DeepSeek','deepseek-flash','https://api.deepseek.com/chat/completions'],
 openai:['OpenAI · Chat','','https://api.openai.com/v1/chat/completions'],
 responses:['OpenAI · Responses','','https://api.openai.com/v1/responses'],
 anthropic:['Anthropic · Claude','','https://api.anthropic.com/v1/messages'],
 gemini:['Google · Gemini','','https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'],
 custom:['Custom API','','']
}
const opts=(map,val)=>Object.entries(map).map(([k,n])=>`<option value="${k}" ${k===val?'selected':''}>${e(n)}</option>`).join('')
const defaults={wire:'chat',auth:'bearer',endpoint:'',header:'X-API-Key',template:'{\n  "model": "{model}",\n  "system": "{system}",\n  "prompt": "{message}"\n}',responsePath:'output.text'}
const sensitive=t=>/\b(?:sk-[\w-]{14,}|AIza[\w-]{28,}|Bearer\s+[\w.-]{12,})|[^\s@]+@[^\s@]+\.\w+/i.test(t)
P.sensitiveInput=sensitive
P.connection=(u,update,onPilot)=>{
 u.config??={...defaults}
 const custom=()=>u.provider==='custom'
 const endpoint=()=>custom()?u.config.endpoint:vendors[u.provider][2]
 const needs=()=>custom()?u.config.auth!=='none':!['ollama','local'].includes(u.provider)
 function draw(){
  const target=endpoint()
  el('aiKeyLabel').hidden=!needs()
  el('aiDest').textContent=target?'Destination · '+target.replaceAll('{model}',encodeURIComponent(u.model.trim())||'{model}'):'Select Add API key to configure your endpoint.'
  el('aiConnect').querySelector('span').textContent=el('aiKey').value?'Change API key':'Add API key'
  el('aiSecretState').textContent=el('aiKey').value?'Ready for one request':custom()&&!target?'Connection required':needs()?'Key required':'Local connection'
 }
 function open(useExternal){
  const initial=useExternal&&['ollama','local'].includes(u.provider)?'custom':u.provider
  const c=u.config
  const d=P.show(`<form id="connectionForm" class="stack" autocomplete="off">
   <div class="between"><h2>Connect a model</h2><span class="pill">One request</span></div>
   <div class="two"><label class="field">Provider<select id="cxProvider">${opts(Object.fromEntries(Object.entries(vendors).map(([k,v])=>[k,v[0]])),initial)}</select></label>
   <label class="field">Model ID<input id="cxModel" maxlength="120" required placeholder="Provider model ID" value="${e(initial===u.provider?u.model:vendors[initial][1])}"></label></div>
   <section class="stack" id="cxCustom">
    <label class="field">Full endpoint URL<input id="cxUrl" type="text" placeholder="https://host.example/v1/chat/completions" maxlength="1200" value="${e(c.endpoint)}" spellcheck="false"></label>
    <div class="two"><label class="field">Request format<select id="cxFormat">${opts({chat:'Chat Completions',responses:'Responses',anthropic:'Anthropic Messages',gemini:'Gemini generateContent',ollama:'Ollama Chat',json:'Custom JSON'},c.wire)}</select></label>
    <label class="field">Authentication<select id="cxAuth">${opts({bearer:'Authorization · Bearer','x-api-key':'x-api-key','api-key':'api-key','x-goog-api-key':'x-goog-api-key',header:'Custom X- header',none:'No key · loopback'},c.auth)}</select></label></div>
    <label class="field" id="cxHeaderLabel">Key header<input id="cxHeader" maxlength="72" value="${e(c.header)}"></label>
    <div class="stack" id="cxJson"><label class="field">Request JSON<textarea rows="6" id="cxBody" maxlength="12000" spellcheck="false">${e(c.template)}</textarea></label>
    <div class="small muted">Use {system} and {message} in string values. Include {model} if needed. Keep credentials out of the template.</div>
    <label class="field">Response text path<input id="cxPath" value="${e(c.responsePath)}" placeholder="choices.0.message.content"></label></div>
    <div class="small muted">Use HTTPS or a local loopback service. The URL may contain {model} in its path and an api-version query.</div>
   </section>
   <div id="cxTarget" class="callout"></div>
   <label class="field" id="cxKeyLabel">API key<input type="password" id="cxKey" maxlength="8000" autocomplete="off" spellcheck="false" placeholder="Paste your key for this request"></label>
   <p class="small muted">Apply prepares the connection in this tab. Only Run analysis sends a request. Your project does not store keys or endpoint settings.</p>
   <p role="alert" id="cxError"></p>
   <div class="row"><button type="button" data-cancel>Cancel</button><button class="primary" id="cxApply">Apply connection</button></div></form>`)
  const field=id=>el('cx'+id),val=id=>field(id).value.trim()
  const keyInput=field('Key')
  d.addEventListener('close',()=>{keyInput.value=''},{once:true})
  const target=()=>val('Provider')==='custom'?val('Url'):vendors[val('Provider')][2]
  function sync(reset=false){
   const v=val('Provider'),remote=v==='custom',auth=val('Auth')
   if(reset){field('Key').value='';field('Error').textContent=''}
   field('Custom').hidden=!remote;field('Json').hidden=val('Format')!=='json'
   field('HeaderLabel').hidden=auth!=='header'
   field('KeyLabel').hidden=remote?auth==='none':['local','ollama'].includes(v)
   field('Target').textContent=target().replaceAll('{model}',encodeURIComponent(val('Model'))||'{model}')||'Enter the full URL of a provider you trust.'
   if(remote&&/[\s@#]|[?&](?!api-version=)/.test(val('Url')))field('Target').textContent='Check the endpoint. Never put a credential in the URL.'
  }
  field('Provider').onchange=()=>{const v=val('Provider');field('Model').value=v===u.provider?u.model:vendors[v][1];sync(true)}
  for(const id of ['Auth','Format','Header','Url'])field(id).oninput=()=>sync(true)
  field('Model').oninput=()=>sync(target().includes('{model}'))
  sync()
  el('connectionForm').onsubmit=ev=>{
   ev.preventDefault()
   const v=val('Provider'),key=field('KeyLabel').hidden?'':val('Key')
   const fail=msg=>field('Error').textContent=msg
   const config=Object.fromEntries(Object.entries({endpoint:'Url',wire:'Format',auth:'Auth',header:'Header',template:'Body',responsePath:'Path'}).map(([k,n])=>[k,val(n)]))
   if(!val('Model'))return fail('Enter a model identifier.')
   if(!field('KeyLabel').hidden&&!key)return fail('Enter an API key for this request.')
   if(sensitive(val('Model'))||(key.length>=8&&val('Model').includes(key)))return fail('Enter the credential only in the key field.')
   if(v==='custom'){
    try{
     const url=new URL(config.endpoint),loop=['127.0.0.1','[::1]','localhost'].includes(url.hostname)
     if((url.protocol!=='https:'&&!(loop&&url.protocol==='http:'))||url.username||url.password||url.hash||url.pathname==='/'||(/\s|\\/.test(config.endpoint))||(url.search&&!/^\?api-version=[\w.-]+$/.test(url.search))||!loop&&config.auth==='none')throw Error()
    }catch{return fail('Enter a complete HTTPS endpoint without credentials. HTTP and key-free access require loopback.')}
    if(config.auth==='header'&&!/^X-[a-z0-9-]{1,70}$/i.test(config.header))return fail('Use an X- header name.')
    if(config.wire==='json'){
     try{const x=JSON.parse(config.template);if(!x||Array.isArray(x)||typeof x!=='object'||!config.template.includes('{system}')||!config.template.includes('{message}')||!config.responsePath)throw Error()}catch{return fail('Check the JSON object, both required placeholders and response path.')}
    }
    if(sensitive(JSON.stringify(config))||(key.length>=8&&JSON.stringify(config).includes(key)))return fail('Remove credentials or personal addresses from the configuration.')
    u.config=config
   }
   if(onPilot){const connection={provider:v,model:val('Model'),key,...(v==='custom'?config:{})};field('Key').value='';d.close();onPilot(connection);return}
   el('aiVendor').value=u.provider=v;el('aiModel').value=val('Model');el('aiKey').value=key
   field('Key').value='';d.close();update()
  }
 }
 if(onPilot){open(false);return}
 el('aiConnect').onclick=()=>open(true)
 el('aiSetup').onclick=()=>open(false)
 el('aiModel').addEventListener('input',()=>{if(endpoint().includes('{model}'))el('aiKey').value=''})
 el('aiVendor').onchange=ev=>{u.provider=ev.target.value;el('aiKey').value='';el('aiModel').value=vendors[u.provider][1];update();if(custom()&&!u.config.endpoint)open(false)}
 return {draw,extra:()=>custom()?{...u.config}:{},needs}
}
P.memoryPanel=(s,u,update,review)=>{
 const all=()=>s.memory||[]
 u.recent??=[];u.chosen??=[];u.depth??=0
 const root=el('aiMemory')
 const reset=()=>{review();draw();update()}
 const blocked=m=>m?.linked&&!u.origins.has(m.id)
 function edit(item=null,seed='',origin=null){
  const d=P.show(`<form class="stack" id="memForm"><h2>${item?'Edit memory':'New project memory'}</h2>
    <label class="field">Category<select name="kind">${opts({Terminology:'Terminology',Methods:'Methods',Writing:'Writing preference',Context:'Study context'},item?.kind||'Context')}</select></label>
    <label class="field">Name<input name="label" maxlength="90" required value="${e(item?.label||'')}" placeholder="Short name for this choice"></label>
    <label class="field">What should the assistant remember?<textarea name="body" rows="6" maxlength="3000" required placeholder="Describe the terminology, assumptions or reporting conventions to use.">${e(item?.body||seed.slice(0,3000))}</textarea></label>
    <p class="small muted">${seed.length>3000?'Only the first 3,000 characters are shown. ':''}Review for sensitive details and remove names and identifiers. Saved memories travel with this project. Select each memory before use.</p>
    ${blocked(item)?'<label><input type="checkbox" id="memReviewed" required> I reviewed the text against current evidence and approve it as a new, independent memory.</label>':''}
    <p id="memError" role="alert"></p><div class="row"><button type="button" data-cancel>Cancel</button><button class="primary">Save memory</button></div></form>`)
  el('memForm').onsubmit=ev=>{
   ev.preventDefault()
   const fields=Object.fromEntries(new FormData(ev.currentTarget))
   fields.label=fields.label.trim();fields.body=fields.body.trim()
   const text=fields.label+'\n'+fields.body,key=el('aiKey').value.trim()
   if(!fields.label||!fields.body||sensitive(text)||key.length>=8&&text.includes(key)){el('memError').textContent='Use a name and text without credentials or email addresses.';return}
   if(!item&&all().length>=80){el('memError').textContent='Review or remove a memory before adding another. Maximum 80 per project.';return}
   if(item){
    if(blocked(item)){
     if(!el('memReviewed')?.checked)return
     delete item.linked
    }
    Object.assign(item,fields);u.chosen=u.chosen.filter(x=>x!==item.id)
   }else{
    const m={...fields,id:P.uid()}
    if(origin&&(origin.evidence.length||origin.memories.length)){
     m.linked=true
     u.origins.set(m.id,origin)
    }
    ;(s.memory??=[]).push(m)
   }
   P.save(item?'Revised a project memory':'Added a project memory')
   d.close();reset()
  }
 }
 function draw(){
  root.innerHTML=`<div class="between"><h3>Project memory</h3><button id="memAdd">${i('plus')} Add memory</button></div>
   <p class="small muted">Choose saved preferences for this request. The preview shows exactly what will be sent.</p>
   ${all().map((m,j)=>`<div class="lab-memo"><label><input type="checkbox" data-memory="${j}" ${blocked(m)?'disabled':u.chosen.includes(m.id)?'checked':''}><strong>${e(m.label)}</strong></label><span class="pill">${e(m.kind)}</span><div class="row"><button class="ghost" data-medit="${j}">Edit</button><button class="ghost" data-mdelete="${j}">Remove</button></div><p>${e(m.body)}</p>${blocked(m)?'<p class="callout pw-note">Review required. The supporting context changed or the project was reopened. Choose Edit to review this memory before reuse.</p>':''}</div>`).join('')}
   <div class="between"><h4>Recent conversation</h4><span class="pill pink">This session · ${u.recent.length}</span></div>
   <select id="memDepth" aria-label="Use previous turns">${opts({'0':'Do not include previous turns','1':'Include last turn','3':'Include up to 3 turns','5':'Include up to 5 turns'},String(u.depth))}</select>
   ${u.recent.length?`<details><summary>Inspect previous turns</summary>${u.recent.slice().reverse().map(t=>'<div class="lab-turn"><b>'+e(t.model)+'</b><pre>'+e(t.question)+'\n\n'+e(t.answer)+'</pre></div>').join('')}</details>`:''}
   <div class="row">${u.recent.length||u.answer?'<button id="memClear">Clear conversation</button>':''}${all().length?'<button id="memForget">Remove all memories</button>':''}</div>`
  el('memAdd').onclick=()=>edit()
  el('memDepth').onchange=ev=>{u.depth=+ev.target.value;update()}
  for(const t of root.querySelectorAll('[data-memory]'))t.onchange=()=>{u.chosen=[...root.querySelectorAll('[data-memory]:checked')].map(x=>all()[+x.dataset.memory].id);update()}
  for(const t of root.querySelectorAll('[data-medit]'))t.onclick=()=>edit(all()[+t.dataset.medit])
  for(const t of root.querySelectorAll('[data-mdelete]'))t.onclick=()=>{
   if(!confirm('Remove this memory from the project?'))return
   const [removed]=s.memory.splice(+t.dataset.mdelete,1);u.chosen=u.chosen.filter(x=>x!==removed.id)
   P.save('Removed a project memory');reset()
  }
  if(el('memForget'))el('memForget').onclick=()=>{if(confirm('Remove all saved memories from this project?')){s.memory=[];u.chosen=[];P.save('Cleared project memories');reset()}}
  if(el('memClear'))el('memClear').onclick=()=>{
   if(u.busy)return P.toast('Wait for this request to complete before clearing the conversation.')
   if(!confirm('Clear recent turns and the current answer? Saved memories and findings stay in this project.'))return
   Object.assign(u,{depth:0,recent:[],answer:'',refs:[],request:'',context:null,invalid:false,incomplete:false,failed:false});el('aiResult').replaceChildren();el('aiResult').hidden=true;el('aiStatus').textContent='';reset()
  }
 }
 const context=()=>{
  const blocks=all().filter(m=>!blocked(m)&&u.chosen.includes(m.id)).map(m=>m.kind+' · '+m.label+'\n'+m.body)
  const prev=u.depth?u.recent.slice(-u.depth).map(t=>'Earlier request\n'+t.question+'\nEarlier response\n'+t.answer):[]
  return [blocks.length?'Project memory · context only\n'+blocks.join('\n\n'):'',prev.length?'Earlier conversation · context only. Source labels here belong to earlier requests.\n'+prev.join('\n\n'):''].filter(Boolean).join('\n\n')
 }
 draw()
 return {context,draw,edit}
}
})()

