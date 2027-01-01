/* Per-project context and per-request connection controls. Credentials never enter project state. */
(()=>{
const {el,esc:e,icon:i}=P
const vendors=P.vendors={
 ollama:['Ollama · 本地','','http://127.0.0.1:11434/api/chat'],
 local:['LM Studio · 本地','','http://127.0.0.1:1234/v1/chat/completions'],
 deepseek:['DeepSeek','deepseek-flash','https://api.deepseek.com/chat/completions'],
 openai:['OpenAI · Chat','','https://api.openai.com/v1/chat/completions'],
 responses:['OpenAI · Responses','','https://api.openai.com/v1/responses'],
 anthropic:['Anthropic · Claude','','https://api.anthropic.com/v1/messages'],
 gemini:['Google · Gemini','','https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent'],
 custom:['自定义 API','','']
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
  el('aiDest').textContent=target?'发送至 ·'+target.replaceAll('{model}',encodeURIComponent(u.model.trim())||'{model}'):'选择“添加 API 密钥”以配置接口地址。'
  el('aiConnect').querySelector('span').textContent=el('aiKey').value?'更换 API 密钥':'添加 API 密钥'
  el('aiSecretState').textContent=el('aiKey').value?'可供本次请求使用':custom()&&!target?'待配置连接':needs()?'需要密钥':'本地连接'
 }
 function open(useExternal){
  const initial=useExternal&&['ollama','local'].includes(u.provider)?'custom':u.provider
  const c=u.config
  const d=P.show(`<form id="connectionForm" class="stack" autocomplete="off">
   <div class="between"><h2>连接模型</h2><span class="pill">单次请求</span></div>
   <div class="two"><label class="field">服务商<select id="cxProvider">${opts(Object.fromEntries(Object.entries(vendors).map(([k,v])=>[k,v[0]])),initial)}</select></label>
   <label class="field">模型 ID<input id="cxModel" maxlength="120" required placeholder="服务商提供的模型 ID" value="${e(initial===u.provider?u.model:vendors[initial][1])}"></label></div>
   <section class="stack" id="cxCustom">
    <label class="field">完整接口地址<input id="cxUrl" type="text" placeholder="https://host.example/v1/chat/completions" maxlength="1200" value="${e(c.endpoint)}" spellcheck="false"></label>
    <div class="two"><label class="field">请求格式<select id="cxFormat">${opts({chat:'Chat Completions',responses:'Responses',anthropic:'Anthropic Messages',gemini:'Gemini generateContent',ollama:'Ollama Chat',json:'自定义 JSON'},c.wire)}</select></label>
    <label class="field">身份验证<select id="cxAuth">${opts({bearer:'Authorization · Bearer','x-api-key':'x-api-key','api-key':'api-key','x-goog-api-key':'x-goog-api-key',header:'自定义 X- 请求头',none:'无密钥 · 本地环回'},c.auth)}</select></label></div>
    <label class="field" id="cxHeaderLabel">密钥请求头<input id="cxHeader" maxlength="72" value="${e(c.header)}"></label>
    <div class="stack" id="cxJson"><label class="field">请求 JSON<textarea rows="6" id="cxBody" maxlength="12000" spellcheck="false">${e(c.template)}</textarea></label>
    <div class="small muted">在字符串值中使用 {system} 和 {message}，按需加入 {model}。请勿在模板中填写密钥。</div>
    <label class="field">回答文本路径<input id="cxPath" value="${e(c.responsePath)}" placeholder="choices.0.message.content"></label></div>
    <div class="small muted">请使用 HTTPS 或本地环回服务。网址路径可包含 {model}，并可带有 api-version 查询参数。</div>
   </section>
   <div id="cxTarget" class="callout"></div>
   <label class="field" id="cxKeyLabel">API 密钥<input type="password" id="cxKey" maxlength="8000" autocomplete="off" spellcheck="false" placeholder="粘贴本次请求的密钥"></label>
   <p class="small muted">应用连接后，可在本标签页使用该配置。选择“运行分析”才会发送请求。项目不保存密钥或接口设置。</p>
   <p role="alert" id="cxError"></p>
   <div class="row"><button type="button" data-cancel>取消</button><button class="primary" id="cxApply">应用连接</button></div></form>`)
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
   field('Target').textContent=target().replaceAll('{model}',encodeURIComponent(val('Model'))||'{model}')||'请输入可信服务商的完整接口地址。'
   if(remote&&/[\s@#]|[?&](?!api-version=)/.test(val('Url')))field('Target').textContent='请核对接口地址。切勿将密钥写入网址。'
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
   if(!val('Model'))return fail('请输入模型标识符。')
   if(!field('KeyLabel').hidden&&!key)return fail('请输入本次请求的 API 密钥。')
   if(sensitive(val('Model'))||(key.length>=8&&val('Model').includes(key)))return fail('请仅在密钥栏输入密钥。')
   if(v==='custom'){
    try{
     const url=new URL(config.endpoint),loop=['127.0.0.1','[::1]','localhost'].includes(url.hostname)
     if((url.protocol!=='https:'&&!(loop&&url.protocol==='http:'))||url.username||url.password||url.hash||url.pathname==='/'||(/\s|\\/.test(config.endpoint))||(url.search&&!/^\?api-version=[\w.-]+$/.test(url.search))||!loop&&config.auth==='none')throw Error()
    }catch{return fail('请输入不包含密钥的完整 HTTPS 地址。仅本地环回服务可使用 HTTP 或免密钥访问。')}
    if(config.auth==='header'&&!/^X-[a-z0-9-]{1,70}$/i.test(config.header))return fail('请求头名称须以 X- 开头。')
    if(config.wire==='json'){
     try{const x=JSON.parse(config.template);if(!x||Array.isArray(x)||typeof x!=='object'||!config.template.includes('{system}')||!config.template.includes('{message}')||!config.responsePath)throw Error()}catch{return fail('请检查 JSON 对象、两个必需的占位符以及回答文本路径。')}
    }
    if(sensitive(JSON.stringify(config))||(key.length>=8&&JSON.stringify(config).includes(key)))return fail('请从配置中移除密钥或个人邮箱地址。')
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
 const all=()=>s.memory||[],kindName=k=>({Terminology:'术语',Methods:'方法',Writing:'写作偏好',Context:'研究背景'})[k]||k
 u.recent??=[];u.chosen??=[];u.depth??=0
 const root=el('aiMemory')
 const reset=()=>{review();draw();update()}
 const blocked=m=>m?.linked&&!u.origins.has(m.id)
 function edit(item=null,seed='',origin=null){
  const d=P.show(`<form class="stack" id="memForm"><h2>${item?'编辑记忆':'新增项目记忆'}</h2>
    <label class="field">类别<select name="kind">${opts({Terminology:'术语',Methods:'方法',Writing:'写作偏好',Context:'研究背景'},item?.kind||'Context')}</select></label>
    <label class="field">名称<input name="label" maxlength="90" required value="${e(item?.label||'')}" placeholder="为此项选择简短名称"></label>
    <label class="field">希望助手记住什么？<textarea name="body" rows="6" maxlength="3000" required placeholder="请说明要使用的术语、假设或报告规范。">${e(item?.body||seed.slice(0,3000))}</textarea></label>
    <p class="small muted">${seed.length>3000?'仅显示前 3,000 个字符。':''}请检查敏感信息，删除姓名和身份标识。记忆保存在本项目中，使用前需逐项选择。</p>
    ${blocked(item)?'<label><input type="checkbox" id="memReviewed" required> 我已对照当前证据核查文本，同意将其作为一条新的独立记忆。</label>':''}
    <p id="memError" role="alert"></p><div class="row"><button type="button" data-cancel>取消</button><button class="primary">保存记忆</button></div></form>`)
  el('memForm').onsubmit=ev=>{
   ev.preventDefault()
   const fields=Object.fromEntries(new FormData(ev.currentTarget))
   fields.label=fields.label.trim();fields.body=fields.body.trim()
   const text=fields.label+'\n'+fields.body,key=el('aiKey').value.trim()
   if(!fields.label||!fields.body||sensitive(text)||key.length>=8&&text.includes(key)){el('memError').textContent='名称和内容中请勿包含密钥或电子邮箱地址。';return}
   if(!item&&all().length>=80){el('memError').textContent='每个项目最多保存 80 条记忆。请先检查或移除现有记忆。';return}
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
   P.save(item?'已修订一条项目记忆':'已添加一条项目记忆')
   d.close();reset()
  }
 }
 function draw(){
  root.innerHTML=`<div class="between"><h3>项目记忆</h3><button id="memAdd">${i('plus')} 添加记忆</button></div>
   <p class="small muted">为本次请求选择已保存的偏好。预览将显示实际发送的完整内容。</p>
   ${all().map((m,j)=>`<div class="lab-memo"><label><input type="checkbox" data-memory="${j}" ${blocked(m)?'disabled':u.chosen.includes(m.id)?'checked':''}><strong>${e(m.label)}</strong></label><span class="pill">${e(kindName(m.kind))}</span><div class="row"><button class="ghost" data-medit="${j}">编辑</button><button class="ghost" data-mdelete="${j}">移除</button></div><p>${e(m.body)}</p>${blocked(m)?'<p class="callout pw-note">需要复核。相关背景已更改或项目已重新打开。再次使用前，请选择“编辑”核查此条记忆。</p>':''}</div>`).join('')}
   <div class="between"><h4>近期对话</h4><span class="pill pink">本次会话 · ${u.recent.length}</span></div>
   <select id="memDepth" aria-label="使用历史对话">${opts({'0':'不附加历史对话','1':'附加上一轮对话','3':'最多附加最近 3 轮','5':'最多附加最近 5 轮'},String(u.depth))}</select>
   ${u.recent.length?`<details><summary>查看历史对话</summary>${u.recent.slice().reverse().map(t=>'<div class="lab-turn"><b>'+e(t.model)+'</b><pre>'+e(t.question)+'\n\n'+e(t.answer)+'</pre></div>').join('')}</details>`:''}
   <div class="row">${u.recent.length||u.answer?'<button id="memClear">清空对话</button>':''}${all().length?'<button id="memForget">移除全部记忆</button>':''}</div>`
  el('memAdd').onclick=()=>edit()
  el('memDepth').onchange=ev=>{u.depth=+ev.target.value;update()}
  for(const t of root.querySelectorAll('[data-memory]'))t.onchange=()=>{u.chosen=[...root.querySelectorAll('[data-memory]:checked')].map(x=>all()[+x.dataset.memory].id);update()}
  for(const t of root.querySelectorAll('[data-medit]'))t.onclick=()=>edit(all()[+t.dataset.medit])
  for(const t of root.querySelectorAll('[data-mdelete]'))t.onclick=()=>{
   if(!confirm('要从项目中移除此条记忆吗？'))return
   const [removed]=s.memory.splice(+t.dataset.mdelete,1);u.chosen=u.chosen.filter(x=>x!==removed.id)
   P.save('已移除一条项目记忆');reset()
  }
  if(el('memForget'))el('memForget').onclick=()=>{if(confirm('要从项目中移除全部已保存的记忆吗？')){s.memory=[];u.chosen=[];P.save('已清空项目记忆');reset()}}
  if(el('memClear'))el('memClear').onclick=()=>{
   if(u.busy)return P.toast('请等待本次请求完成后再清空对话。')
   if(!confirm('要清空近期对话和当前回答吗？已保存的记忆和研究发现仍会保留在项目中。'))return
   Object.assign(u,{depth:0,recent:[],answer:'',refs:[],request:'',context:null,invalid:false,incomplete:false,failed:false});el('aiResult').replaceChildren();el('aiResult').hidden=true;el('aiStatus').textContent='';reset()
  }
 }
 const context=()=>{
  const blocks=all().filter(m=>!blocked(m)&&u.chosen.includes(m.id)).map(m=>kindName(m.kind)+' · '+m.label+'\n'+m.body)
  const prev=u.depth?u.recent.slice(-u.depth).map(t=>'先前请求\n'+t.question+'\n先前回答\n'+t.answer):[]
  return [blocks.length?'项目记忆 · 仅供参考\n'+blocks.join('\n\n'):'',prev.length?'历史对话 · 仅供参考。以下来源编号属于先前请求。\n'+prev.join('\n\n'):''].filter(Boolean).join('\n\n')
 }
 draw()
 return {context,draw,edit}
}
})()
