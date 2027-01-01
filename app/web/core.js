'use strict';
window.P=(()=>{
const pages={},el=id=>document.getElementById(id),uid=()=>crypto.randomUUID(),esc=x=>String(x??'').replace(/[&<>"']/g,t=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[t]))
const icon=k=>{let node=lucide.icons[String(k).replace(/(^|-)([a-z0-9])/g,(_,a,b)=>b.toUpperCase())]||lucide.icons.Circle;return '<svg aria-hidden="true" class="ico" viewBox="0 0 24 24" stroke="currentColor" stroke-linecap="round" stroke-width="1.85" stroke-linejoin="round" fill="none">'+node[2].map(([t,o])=>'<'+t+' '+Object.entries(o).map(([a,b])=>a+'="'+esc(b)+'"').join(' ')+'/>').join('')+'</svg>'}
const blank=()=>({title:'Untitled study',question:'',area:'',library:[],quant:{},design:{},voices:{},notes:[],protocol:{},log:[],created:new Date().toISOString(),id:uid()})
let openRequest=0
let s=blank(),dirty=false,timer,live=true,active='home',system='',onchange=null
function toast(msg,kind){const t=el('toast');t.classList.toggle('bad',kind==='error');t.textContent=String(msg);clearTimeout(timer);timer=setTimeout(()=>t.textContent='',5100)}
function download(name,val,mime='text/plain'){const a=document.createElement('a'),url=URL.createObjectURL(val instanceof Blob?val:new Blob([val],{type:mime}));a.href=url;a.download=name.replace(/[\\/:*?"<>|]/g,'_');a.rel='noopener';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000)}
function csv(matrix){return matrix.map(r=>r.map(v=>{let x=String(v??'');if(/^\s*[=+@-]/.test(x)&&!Number.isFinite(Number(x)))x="'"+x;return '"'+x.replaceAll('"','""')+'"'}).join(',')).join('\r\n')}
function parse(text,sep=','){
 text=String(text).replace(/^\uFEFF/,'');let rows=[],r=[],v='',quotes=false
 for(let j=0;j<text.length;j++){const c=text[j];if(c==='"'&&(!v||quotes)){if(quotes&&text[j+1]==='"'){v+='"';j++}else quotes=!quotes}
 else if(!quotes&&c===sep){r.push(v);v=''}else if(!quotes&&(c==='\n'||c==='\r')){if(c==='\r'&&text[j+1]==='\n')j++;r.push(v);if(r.some(t=>t!==''))rows.push(r);r=[];v=''}else v+=c}
 if(quotes)throw Error('A quoted field is unfinished.');if(v||r.length)rows.push([...r,v]);return rows
}
function file64(file){return new Promise((ok,fail)=>{let r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=()=>fail(Error('Could not read this file.'));r.readAsDataURL(file)})}
async function api(path,payload={}){let res;try{res=await fetch('/api/'+path,{method:'POST',keepalive:path==='pilot/stop',headers:{'Content-Type':'application/json','X-Prism':document.querySelector('meta[name=prism]').content},body:JSON.stringify(payload)})}catch{throw Error('Local session unreachable. Save your project and relaunch Zhang Chengmeng\'s Laboratory.')}
 if(res.ok&&(path==='report'||path==='pilot/export'))return res.blob()
 let obj=await res.json();if(!res.ok)throw Error(obj.error||'Local request failed.');return obj}
function show(html){let d=el('dialog');if(d.open)d.close();d.innerHTML=html;d.showModal();d.querySelectorAll('[data-cancel]').forEach(b=>b.onclick=()=>d.close());return d}
function header(){el('project').innerHTML=icon('folder-open')+'<span>'+esc(s.title)+'</span>'+(dirty?'<b title="Unsaved changes" style="color:#bd4a7d">•</b>':'')+icon('chevron-down');el('local').innerHTML=icon(live?'shield-check':'wifi-off')+'<span class="lbl">'+(live?'Local session':'Disconnected')+'</span>';el('local').classList.toggle('off',!live)}
function save(label){dirty=true;if(label)s.log.push({when:new Date().toISOString(),event:String(label).slice(0,360)});header()}
function pin(note){if(!note||!note.body)return toast('Nothing to capture.','error');s.notes.unshift({id:uid(),created:new Date().toISOString(),title:String(note.title||'Finding'),body:String(note.body),...(note.rows?{rows:note.rows}:{}),...(note.analysis?{analysis:note.analysis}:{}),...(note.parents?.length?{parents:[...new Set(note.parents)]}:{}),source:String(note.source||active),scope:String(note.scope||''),basis:String(note.basis||''),prompt:String(note.prompt||''),context:'',refs:Array.isArray(note.refs)?note.refs.slice():[],reviewed:false});save('Captured a finding from '+active);toast('Saved to the findings notebook.')}
function invalidateDependents(notes,ids){
 const affected=new Set(ids),next=new Map()
 for(const child of notes)for(const id of child.parents||[]){
  if(!next.has(id))next.set(id,[])
  next.get(id).push(child)
 }
 for(const parent of affected)for(const child of next.get(parent)||[])if(!affected.has(child.id)){
  child.reviewed=false;child.parentChanged=true;affected.add(child.id)
 }
}
function invalidateChildren(id){invalidateDependents(s.notes,[id])}
// Session revisions also cover withdrawal followed by re-inclusion before
// the next visit to Model assistant. Nothing from this map is serialized.
const revisions=new WeakMap()
function sourceRevision(study,id){return revisions.get(study)?.get(id)||0}
function invalidateSource(study,id){
 if(!revisions.has(study))revisions.set(study,new Map())
 revisions.get(study).set(id,sourceRevision(study,id)+1)
 const notes=study.notes||[],direct=notes.filter(n=>n.refs?.includes(id))
 if(!direct.length)return
 for(const n of direct)n.reviewed=false
 invalidateDependents(notes,direct.map(n=>n.id))
}
const nav=[
 ['home','Workspace','layout-dashboard',''],
 'Study',['guide','Research guide','compass','Choose a study topic, plan the comparison and adapt language with community partners.'],
 ['design','Study design','clipboard-pen-line','Set shared priorities, design inclusive measures and document community decisions.'],
 ['protocol','Protocol','book-marked','Record the analytic plan, document amendments and compare decisions over time.'],
 ['library','Literature','book-open','Find research across disciplines or import references and full texts.'],
 ['screen','Evidence review','list-filter','Screen records and connect each extracted finding to its source.'],
 'Analyze',['identity','Response audit','list-checks','Preserve multiple self-descriptions and compare which responses enter each denominator.'],
 ['data','Data analysis','chart-no-axes-combined','Explore distributions, compare outcomes and examine intersecting groups.'],
 ['pilot','Survey pilot','list-checks','Explore how 200 fictional adults might interpret a questionnaire.'],
 ['paired','Paired reports','blend','Study two experiences that can coexist. Check what can be learned from the published percentages.'],
 ['synthesis','Meta-analysis','chart-no-axes-column','Synthesize comparable effects and check how each study affects the estimate.'],
 ['voices','Qualitative lab','messages-square','Interpret authorized excerpts with a codebook, independent coding and joint displays.'],
 ['tools','Methods toolkit','blocks','Plan a study, check measurement quality and test how analytic choices affect the result.'],
 'Synthesize',['assistant','Model assistant','sparkles','Review the exact evidence packet before sharing it with a language model.'],
 ['notebook','Findings','notebook-pen','Organize results, document uncertainty and link claims to the evidence.'],
 ['reports','Reports & audit','files','Prepare an editable research record or a community summary.']]
const info=Object.fromEntries(nav.filter(Array.isArray).map(v=>[v[0],v.slice(1)]))
function refresh(){
 const page=location.hash.slice(1);active=Object.hasOwn(info,page)?page:'home'
 const [title,,caption]=info[active];document.title=title+' · Zhang Chengmeng\'s Laboratory';header()
 el('nav').querySelectorAll('a').forEach(a=>{a.classList.toggle('active',a.hash==='#'+active);if(a.hash==='#'+active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')})
 document.body.classList.remove('show-nav');let root=el('main');root.innerHTML=(active==='home'?'':'<div class="page-intro"><h1>'+esc(title)+'</h1><p>'+esc(caption)+'</p></div>')+'<div id="mount"></div>'
 if(pages[active]){pages[active](el('mount'),s);if(active==='home')P.pilotEntry?.(el('mount'))}
 else el('mount').textContent='Component unavailable. Reopen the full application.'
}
function go(page){if(page===active)refresh();else location.hash=page}
function project(fresh=false){
 let q=fresh?blank():s
 const d=show(`<form class="stack" id="projectForm"><h2>${fresh?'Start a study':'Study details'}</h2>
 <label class="field">Study title<input id="studyTitle" maxlength="150" required placeholder="Name this study" value="${fresh?'':esc(q.title)}"></label>
 <label class="field">Research question<textarea id="studyQuestion" maxlength="1200" placeholder="Which outcome matters to the people this research serves?">${esc(q.question)}</textarea></label>
 <label class="field">Focus area<input id="studyArea" list="areas" placeholder="Select or write your own" maxlength="120" value="${esc(q.area)}"><datalist id="areas">${['Access to care','Mental health & well-being','Gender-affirming care','Sexual & reproductive health','Family & relationships','Voice & communication','Public health','Community resilience','Policy & legal context','Ethics & participation'].map(x=>'<option value="'+esc(x)+'">').join('')}</datalist></label>
 <p class="muted small">Use a study label without names or identifying details. This workspace stays in memory until you save a project file.</p>
 <div class="row">${fresh?'':'<button type="button" id="freshBtn">New study</button>'}<button type="button" data-cancel>Cancel</button><button class="primary">${fresh?'Create study':'Apply changes'}</button></div></form>`)
 if(!fresh)el('freshBtn').onclick=()=>project(true)
 d.querySelector('form').onsubmit=e=>{e.preventDefault();let t=el('studyTitle').value.trim();if(!t)return el('studyTitle').focus()
 if(fresh&&dirty&&!confirm('Replace the unsaved study in this tab? Save a copy first if you want to keep it.'))return
 q.title=t;q.question=el('studyQuestion').value.trim();q.area=el('studyArea').value.trim()
 if(fresh){openRequest++;s=q;P.pilotReset?.();onchange?.()}save(fresh?'Study created':'Study details updated');d.close();go('home')}
}
const enc=new TextEncoder(),decode=new TextDecoder('utf-8',{fatal:true})
function keyOf(pass,salt){return crypto.subtle.importKey('raw',enc.encode(pass),'PBKDF2',false,['deriveKey']).then(k=>crypto.subtle.deriveKey({name:'PBKDF2',hash:'SHA-256',iterations:600000,salt},k,{name:'AES-GCM',length:256},false,['encrypt','decrypt']))}
const bytes=x=>Uint8Array.from(atob(x),c=>c.charCodeAt(0))
function saveAs(){
 let d=show(`<form class="stack"><h2>Save a local project</h2><p>Includes the library, study notes, excerpts, saved outputs and project memories. API keys, recent conversation and raw analysis files stay out of the project.</p>
 <label><input type="checkbox" id="secure" checked>Protect with a passphrase</label><div id="passArea" class="stack"><label class="field">Passphrase<input type="password" id="pass" required minlength="10" autocomplete="new-password"></label><label class="field">Confirm passphrase<input type="password" id="repeat" required autocomplete="new-password"></label><div class="muted small">At least 10 characters. Keep it separately. There is no recovery service.</div></div><div id="saveMsg" role="alert"></div><div class="row"><button type="button" data-cancel>Cancel</button><button class="primary" id="saveNow">Download project</button></div></form>`)
 el('secure').onchange=()=>{el('passArea').hidden=!el('secure').checked;el('pass').disabled=el('repeat').disabled=!el('secure').checked;el('saveMsg').textContent=el('secure').checked?'':'Unencrypted file. Everyone with a copy can read all its contents.'}
 let out=el('saveMsg'),b=el('saveNow')
 d.querySelector('form').onsubmit=async e=>{e.preventDefault();let pass=el('pass').value,secure=el('secure').checked
 if(secure&&pass!==el('repeat').value){out.textContent='Passphrases do not match.';return}
 b.disabled=true;try{let data=JSON.stringify(s),obj={format:'prism-1'}
 if(enc.encode(data).length>180*1024**2)throw Error('This project exceeds 180 MB. Remove long full texts before saving.')
 if(secure){let salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12))
 let ciphertext=await crypto.subtle.encrypt({name:'AES-GCM',iv},await keyOf(pass,salt),enc.encode(data));obj={...obj,salt:btoa(String.fromCharCode(...salt)),iv:btoa(String.fromCharCode(...iv)),ciphertext:await file64(new Blob([ciphertext]))}}
 else obj.project=s
 if(!d.open||!d.contains(b))return
 download('ZCL-'+new Date().toISOString().slice(0,10)+'.prism',JSON.stringify(obj),'application/json')
 if(data===JSON.stringify(s))dirty=false;header();d.close();toast('Download started. Check the file before closing.')}catch(err){out.textContent=err.message}finally{b.disabled=false}}
}
function validate(q){let object=x=>x&&typeof x==='object'&&!Array.isArray(x)
 if(!object(q)||!['id','created','title','area','question'].every(k=>typeof q[k]==='string')||!['library','notes','log'].every(k=>Array.isArray(q[k])&&q[k].every(object))||!['quant','design','voices','protocol'].every(k=>object(q[k])))throw Error('Invalid project structure.')
 for(let group of [q.library,q.notes])if(group.some(x=>typeof x.id!=='string'||!/^[A-Za-z0-9_.:-]+$/.test(x.id)||typeof x.title!=='string')||new Set(group.map(x=>x.id)).size!==group.length)throw Error('Invalid or repeated record identifiers.')
 for(let [o,keys] of [[q.voices,['codes','excerpts','bridges']],[q.design,['items','decisions']],[q.protocol,['versions']],[q,['searchHistory']]])for(let k of keys)if(o[k]!==undefined&&(!Array.isArray(o[k])||!o[k].every(object)))throw Error('Invalid collection.')
 if(q.memory!==undefined&&(!Array.isArray(q.memory)||q.memory.length>80||q.memory.some(m=>!object(m)||typeof m.id!=='string'||!m.id||!['Terminology','Methods','Writing','Context'].includes(m.kind)||typeof m.label!=='string'||!m.label.trim()||m.label.length>90||typeof m.body!=='string'||!m.body.trim()||m.body.length>3000||(m.linked!==undefined&&typeof m.linked!=='boolean'))||new Set(q.memory.map(m=>m.id)).size!==q.memory.length))throw Error('Invalid project memories.')
 if(q.guide!==undefined&&(!Array.isArray(q.guide)||!q.guide.every(x=>object(x)&&['topic','decision','why','when','id'].every(k=>typeof x[k]==='string'))))throw Error('Invalid research decisions.')
 for(const group of [q.voices.codes,q.voices.excerpts,q.voices.bridges,q.design.decisions,q.design.items])if(group&&(group.some(x=>typeof x.id!=='string'||!x.id)||new Set(group.map(x=>x.id)).size!==group.length))throw Error('Invalid or duplicate item identifiers.')
 const strings=(obj,keys)=>keys.every(k=>obj[k]===undefined||typeof obj[k]==='string')
 const keys=['benefit','eligible','measure','denom','method','release']
 if(!strings(q.protocol,[...keys,'why']))throw Error('Invalid protocol fields.')
 for(const x of q.protocol.versions||[])if(!object(x.values)||!['question',...keys].every(k=>typeof x.values[k]==='string')||!['when','why','hash'].every(k=>typeof x[k]==='string')||(x.previous!==null&&typeof x.previous!=='string'))throw Error('Invalid protocol version.')
 if(!strings(q.design,['partnership','resources','impact','privacy','returnPlan']))throw Error('Invalid study design.')
 for(const item of q.design.items||[])if(typeof item.label!=='string'||!Array.isArray(item.choices)||item.choices.some(x=>typeof x!=='string'))throw Error('Invalid survey item.')
 for(const item of q.voices.excerpts||[])if(typeof item.text!=='string'||!strings(item,['source','memo'])||!['quote','private'].includes(item.permission))throw Error('Invalid excerpt or permission.')
 for(const n of q.notes)if(!strings(n,['source','context','plain','scope','basis','prompt','route','created','updated'])||(n.parents!==undefined&&(!Array.isArray(n.parents)||n.parents.some(id=>typeof id!=='string'))))throw Error('Invalid finding fields.')
 for(const a of q.library)if(!['pending','included','excluded','maybe'].includes(a.status)||!strings(a,['doi','pmid','pmcid','abstract','finding','reason','title','context','population','appraisal','outcome']))throw Error('Invalid source fields or decision.')
 const grid=g=>Array.isArray(g)&&g.length>0&&Array.isArray(g[0])&&g[0].length>0&&g.every(row=>Array.isArray(row)&&row.length===g[0].length&&row.every(x=>x===null||['string','number','boolean'].includes(typeof x)))
 for(const x of q.notes)if(typeof x.body!=='string'||(x.refs!==undefined&&(!Array.isArray(x.refs)||x.refs.some(id=>typeof id!=='string')))||(x.reviewed!==undefined&&typeof x.reviewed!=='boolean')||(x.rows!==undefined&&!grid(x.rows)))throw Error('Invalid finding.')
 for(const r of q.library)if(r.passages!==undefined&&(!Array.isArray(r.passages)||r.passages.some(v=>!object(v)||typeof v.text!=='string'||typeof v.label!=='string')))throw Error('Invalid source passages.')
 for(const k of ['data','synthesis'])if(q.quant[k]){
  const y=q.quant[k]
  if(!object(y)||!grid(y.table)||!strings(y,['title','summary','methods','digest','run'])||(y.spec!=null&&(!object(y.spec)||(y.spec.predictors!=null&&!Array.isArray(y.spec.predictors))))||!Array.isArray(y.points)||!y.points.every(p=>Array.isArray(p)&&p.length>=4&&p.slice(1,4).every(Number.isFinite))||['sensitivity','contrast'].some(f=>y[f]!=null&&(!Array.isArray(y[f])||(y[f].length&&!grid(y[f]))))||(y.prediction!=null&&(!Array.isArray(y.prediction)||!y.prediction.every(Number.isFinite))))throw Error('Invalid statistical output.')
 }
 return q}
async function openFile(f){
 if(!f)return
 const token=++openRequest
 try{if(f.size>256*1024**2)throw Error('Project exceeds 256 MB.')
 let data
 try{data=decode.decode(await f.arrayBuffer())}catch{throw Error('Invalid project encoding. Select an intact UTF-8 project file.')}
 if(token!==openRequest)return
 let doc
 try{doc=JSON.parse(data,safe)}catch{throw Error('Invalid project file. Check that the download finished.')}
 if(!doc||doc.format!=='prism-1')throw Error('Select a .prism project from Zhang Chengmeng\'s Laboratory.')
 function safe(k,v){return ['__proto__','constructor','prototype'].includes(k)?undefined:v}
 function load(q){if(token!==openRequest)return;validate(q);if(dirty&&!confirm('Replace unsaved changes in this tab?'))return;if(el('dialog').open)el('dialog').close();s=q;dirty=false;P.pilotReset?.();onchange?.();go('home');toast('Project opened.')}
 if(doc.ciphertext){let d=show('<form class="stack"><h2>Unlock project</h2><label class="field">Passphrase<input type="password" required autofocus id="unlock" autocomplete="off"></label><p role="alert"></p><div class="row"><button type="button" data-cancel>Cancel</button><button class="primary">Unlock</button></div></form>')
 d.querySelector('form').onsubmit=async e=>{e.preventDefault();let b=e.submitter;b.disabled=true;try{let k=await keyOf(el('unlock').value,bytes(doc.salt)),data=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes(doc.iv)},k,bytes(doc.ciphertext));if(d.open&&d.contains(b)){load(JSON.parse(decode.decode(data),safe));d.close()}}catch{if(d.open&&d.contains(b))d.querySelector('[role=alert]').textContent='Check the passphrase and the integrity of the file.'}finally{b.disabled=false}}}
 else load(doc.project)}catch(err){if(token===openRequest)toast(err.message,'error')}
}
async function status(){try{const res=await api('status');system=res.system;live=true}catch{live=false;P.forgetKeys?.()}header()}
function init(){
 document.querySelector('.skip').onclick=e=>{e.preventDefault();el('main').focus({preventScroll:true});window.scrollTo(0,0)}
 el('nav').innerHTML=nav.map(x=>Array.isArray(x)?'<a href="#'+x[0]+'">'+icon(x[2])+x[1]+'</a>':'<div class="section">'+x+'</div>').join('')
 for(let [id,k,label] of [['help','circle-help','Guide & methods'],['menu','menu',''],['open','folder-open','Open'],['save','download','Save project']]){let b=el(id);b.innerHTML=icon(k)+(label?'<span class="lbl">'+label+'</span>':'');b.title=label||'Menu';b.setAttribute('aria-label',b.title)}
 el('open').onclick=()=>el('projectFile').click();el('projectFile').onchange=e=>{openFile(e.target.files[0]);e.target.value=''}
 el('save').onclick=saveAs;el('project').onclick=()=>project();el('menu').onclick=()=>document.body.classList.toggle('show-nav');el('cover').onclick=el('nav').onclick=()=>document.body.classList.remove('show-nav')
 el('local').onclick=()=>{let d=show(`<div class="stack"><h2>Local session</h2><p>This tab holds your project in memory. Save before refreshing or closing. You can encrypt the project file. Reports and spreadsheets are unencrypted.</p><p>Online searches send the terms you submit. Model calls send the packet you authorize. Avoid identifiable records and confirm permissions before sharing any text. No analytics or cloud sync.</p><p>Close the tab to end work. The local service exits after 30 minutes without a heartbeat. Stop it immediately only if you are done in every tab.</p><div class="row"><button class="danger" id="stop">Stop local service</button><button data-cancel>Close</button></div></div>`)
 el('stop').onclick=async()=>{if(!confirm('Stop service for all tabs? Download unsaved projects before closing.'))return;try{P.forgetKeys?.();await api('shutdown');d.close();live=false;header();toast('Service stopped. Close this tab when ready.')}catch(err){toast(err.message,'error')}}}
 el('dialog').addEventListener('close',()=>{if(!el('dialog').open)el('dialog').replaceChildren()})
 window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=''}})
 window.addEventListener('hashchange',()=>{if(el('dialog').open)el('dialog').close();refresh();window.scrollTo(0,0);el('main').focus({preventScroll:true})})
 status();setInterval(status,60000);refresh()
}
return {invalidateChildren,invalidateSource,sourceRevision,register:(id,fn)=>pages[id]=fn,el,icon,esc,uid,api,file64,download,parse,csv,save,toast,show,go,pin,refresh,state:()=>s,project,saveAs,init,system:()=>system,onChange:fn=>onchange=fn,info}
})()
