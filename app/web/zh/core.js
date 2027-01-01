'use strict';
window.P=(()=>{
const pages={},el=id=>document.getElementById(id),uid=()=>crypto.randomUUID(),esc=x=>String(x??'').replace(/[&<>"']/g,t=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[t]))
const icon=k=>{let node=lucide.icons[String(k).replace(/(^|-)([a-z0-9])/g,(_,a,b)=>b.toUpperCase())]||lucide.icons.Circle;return '<svg aria-hidden="true" class="ico" viewBox="0 0 24 24" stroke="currentColor" stroke-linecap="round" stroke-width="1.85" stroke-linejoin="round" fill="none">'+node[2].map(([t,o])=>'<'+t+' '+Object.entries(o).map(([a,b])=>a+'="'+esc(b)+'"').join(' ')+'/>').join('')+'</svg>'}
const blank=()=>({title:'未命名研究',question:'',area:'',library:[],quant:{},design:{},voices:{},notes:[],protocol:{},log:[],created:new Date().toISOString(),id:uid()})
let openRequest=0
let s=blank(),dirty=false,timer,live=true,active='home',system='',onchange=null
function toast(msg,kind){const t=el('toast');t.classList.toggle('bad',kind==='error');t.textContent=String(msg);clearTimeout(timer);timer=setTimeout(()=>t.textContent='',5100)}
function download(name,val,mime='text/plain'){const a=document.createElement('a'),url=URL.createObjectURL(val instanceof Blob?val:new Blob([val],{type:mime}));a.href=url;a.download=name.replace(/[\\/:*?"<>|]/g,'_');a.rel='noopener';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),30000)}
function csv(matrix){return matrix.map(r=>r.map(v=>{let x=String(v??'');if(/^\s*[=+@-]/.test(x)&&!Number.isFinite(Number(x)))x="'"+x;return '"'+x.replaceAll('"','""')+'"'}).join(',')).join('\r\n')}
function parse(text,sep=','){
 text=String(text).replace(/^\uFEFF/,'');let rows=[],r=[],v='',quotes=false
 for(let j=0;j<text.length;j++){const c=text[j];if(c==='"'&&(!v||quotes)){if(quotes&&text[j+1]==='"'){v+='"';j++}else quotes=!quotes}
 else if(!quotes&&c===sep){r.push(v);v=''}else if(!quotes&&(c==='\n'||c==='\r')){if(c==='\r'&&text[j+1]==='\n')j++;r.push(v);if(r.some(t=>t!==''))rows.push(r);r=[];v=''}else v+=c}
 if(quotes)throw Error('有字段缺少结束引号。');if(v||r.length)rows.push([...r,v]);return rows
}
function file64(file){return new Promise((ok,fail)=>{let r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=()=>fail(Error('无法读取此文件。'));r.readAsDataURL(file)})}
async function api(path,payload={}){let res;try{res=await fetch('/api/'+path,{method:'POST',keepalive:path==='pilot/stop',headers:{'Content-Type':'application/json','X-ZCL-Language':'zh-CN','X-Prism':document.querySelector('meta[name=prism]').content},body:JSON.stringify(payload)})}catch{throw Error('无法连接本地服务。请保存项目后重新启动张橙萌的实验室。')}
 if(res.ok&&(path==='report'||path==='pilot/export'))return res.blob()
 let obj=await res.json();if(!res.ok)throw Error(obj.error||'本地请求失败。');return obj}
function show(html){let d=el('dialog');if(d.open)d.close();d.innerHTML=html;d.showModal();d.querySelectorAll('[data-cancel]').forEach(b=>b.onclick=()=>d.close());return d}
function header(){el('project').innerHTML=icon('folder-open')+'<span>'+esc(s.title)+'</span>'+(dirty?'<b title="更改尚未保存" style="color:#bd4a7d">•</b>':'')+icon('chevron-down');el('local').innerHTML=icon(live?'shield-check':'wifi-off')+'<span class="lbl">'+(live?'本地会话':'连接已断开')+'</span>';el('local').classList.toggle('off',!live)}
function save(label){dirty=true;if(label)s.log.push({when:new Date().toISOString(),event:String(label).slice(0,360)});header()}
function pin(note){if(!note||!note.body)return toast('暂无可保存的内容。','error');s.notes.unshift({id:uid(),created:new Date().toISOString(),title:String(note.title||'研究发现'),body:String(note.body),...(note.rows?{rows:note.rows}:{}),...(note.analysis?{analysis:note.analysis}:{}),...(note.parents?.length?{parents:[...new Set(note.parents)]}:{}),source:String(note.source||active),scope:String(note.scope||''),basis:String(note.basis||''),prompt:String(note.prompt||''),context:'',refs:Array.isArray(note.refs)?note.refs.slice():[],reviewed:false});save('记录研究发现，来源：'+(info[active]?.[0]||active));toast('已保存至研究发现笔记。')}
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
// the next visit to 模型助手. Nothing from this map is serialized.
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
 ['home','工作区','layout-dashboard',''],
 '研究准备',['guide','研究指南','compass','选择研究主题，规划比较方案，并与社群伙伴共同斟酌用语。'],
 ['design','研究设计','clipboard-pen-line','共同确定研究重点，设计具有包容性的测量工具，记录社群决策。'],
 ['protocol','研究方案','book-marked','记录分析计划及其修订，比较不同阶段的研究决策。'],
 ['library','文献检索','book-open','跨学科检索研究，或导入参考文献与全文。'],
 ['screen','证据评阅','list-filter','筛选文献，逐项关联提取的研究发现与原始出处。'],
 '分析',['identity','应答核查','list-checks','保留多项自我描述，比较不同分母所纳入的回答。'],
 ['data','数据分析','chart-no-axes-combined','探索数据分布，比较结局，分析多种特征交叉形成的群体。'],
 ['pilot','问卷预试','list-checks','用 200 个虚构成年角色探索问卷题意、选项覆盖和作答差异。'],
 ['paired','配对应答','blend','研究可能同时发生的两种经历，判断已发表的百分比能支持哪些结论。'],
 ['synthesis','荟萃分析','chart-no-axes-column','合并可比较的效应量，并检验各项研究对合并估计的影响。'],
 ['voices','质性研究','messages-square','利用编码手册、独立编码和联合展示解读获准使用的摘录。'],
 ['tools','方法工具箱','blocks','规划研究，检验测量质量，评估不同分析选择对结果的影响。'],
 '综合与报告',['assistant','模型助手','sparkles','向语言模型发送前，请核对本次请求所含的全部证据。'],
 ['notebook','研究发现','notebook-pen','整理结果、记录不确定性，并将每项论断关联至相应证据。'],
 ['reports','报告与审计','files','生成可编辑的研究记录或面向社群的摘要。']]
const info=Object.fromEntries(nav.filter(Array.isArray).map(v=>[v[0],v.slice(1)]))
function refresh(){
 const page=location.hash.slice(1);active=Object.hasOwn(info,page)?page:'home'
 const [title,,caption]=info[active];document.title=title+' · 张橙萌的实验室';header()
 el('nav').querySelectorAll('a').forEach(a=>{a.classList.toggle('active',a.hash==='#'+active);if(a.hash==='#'+active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')})
 document.body.classList.remove('show-nav');let root=el('main');root.innerHTML=(active==='home'?'':'<div class="page-intro"><h1>'+esc(title)+'</h1><p>'+esc(caption)+'</p></div>')+'<div id="mount"></div>'
 if(pages[active]){pages[active](el('mount'),s);if(active==='home')P.pilotEntry?.(el('mount'))}
 else el('mount').textContent='组件不可用，请重新打开完整的应用程序。'
}
function go(page){if(page===active)refresh();else location.hash=page}
function project(fresh=false){
 let q=fresh?blank():s
 const d=show(`<form class="stack" id="projectForm"><h2>${fresh?'新建研究':'研究信息'}</h2>
 <label class="field">研究标题<input id="studyTitle" maxlength="150" required placeholder="为研究命名" value="${fresh?'':esc(q.title)}"></label>
 <label class="field">研究问题<textarea id="studyQuestion" maxlength="1200" placeholder="这项研究所服务的人群最关注什么结局？">${esc(q.question)}</textarea></label>
 <label class="field">研究领域<input id="studyArea" list="areas" placeholder="选择或自行填写" maxlength="120" value="${esc(q.area)}"><datalist id="areas">${['医疗服务可及性','心理健康与福祉','性别肯定医疗','性与生殖健康','家庭与人际关系','嗓音与沟通','公共卫生','社群韧性','政策与法律环境','伦理与参与'].map(x=>'<option value="'+esc(x)+'">').join('')}</datalist></label>
 <p class="muted small">研究名称请勿包含姓名或可识别身份的信息。保存项目文件之前，工作内容仅保存在内存中。</p>
 <div class="row">${fresh?'':'<button type="button" id="freshBtn">新建研究</button>'}<button type="button" data-cancel>取消</button><button class="primary">${fresh?'创建研究':'应用更改'}</button></div></form>`)
 if(!fresh)el('freshBtn').onclick=()=>project(true)
 d.querySelector('form').onsubmit=e=>{e.preventDefault();let t=el('studyTitle').value.trim();if(!t)return el('studyTitle').focus()
 if(fresh&&dirty&&!confirm('要替换本标签页中尚未保存的研究吗？如需保留，请先保存副本。'))return
 q.title=t;q.question=el('studyQuestion').value.trim();q.area=el('studyArea').value.trim()
 if(fresh){openRequest++;s=q;P.pilotReset?.();onchange?.()}save(fresh?'已创建研究':'已更新研究信息');d.close();go('home')}
}
const enc=new TextEncoder(),decode=new TextDecoder('utf-8',{fatal:true})
function keyOf(pass,salt){return crypto.subtle.importKey('raw',enc.encode(pass),'PBKDF2',false,['deriveKey']).then(k=>crypto.subtle.deriveKey({name:'PBKDF2',hash:'SHA-256',iterations:600000,salt},k,{name:'AES-GCM',length:256},false,['encrypt','decrypt']))}
const bytes=x=>Uint8Array.from(atob(x),c=>c.charCodeAt(0))
function saveAs(){
 let d=show(`<form class="stack"><h2>保存本地项目</h2><p>项目包括文献库、研究笔记、摘录、已保存的结果和项目记忆。项目文件不包含 API 密钥、近期对话和原始分析文件。</p>
 <label><input type="checkbox" id="secure" checked>使用口令加密</label><div id="passArea" class="stack"><label class="field">加密口令<input type="password" id="pass" required minlength="10" autocomplete="new-password"></label><label class="field">确认口令<input type="password" id="repeat" required autocomplete="new-password"></label><div class="muted small">至少 10 个字符。请单独妥善保管，遗失后无法找回。</div></div><div id="saveMsg" role="alert"></div><div class="row"><button type="button" data-cancel>取消</button><button class="primary" id="saveNow">下载项目</button></div></form>`)
 el('secure').onchange=()=>{el('passArea').hidden=!el('secure').checked;el('pass').disabled=el('repeat').disabled=!el('secure').checked;el('saveMsg').textContent=el('secure').checked?'':'文件未加密。任何持有副本的人均可读取全部内容。'}
 let out=el('saveMsg'),b=el('saveNow')
 d.querySelector('form').onsubmit=async e=>{e.preventDefault();let pass=el('pass').value,secure=el('secure').checked
 if(secure&&pass!==el('repeat').value){out.textContent='两次输入的口令不一致。';return}
 b.disabled=true;try{let data=JSON.stringify(s),obj={format:'prism-1'}
 if(enc.encode(data).length>180*1024**2)throw Error('项目超过 180 MB。请移除较长的全文后再保存。')
 if(secure){let salt=crypto.getRandomValues(new Uint8Array(16)),iv=crypto.getRandomValues(new Uint8Array(12))
 let ciphertext=await crypto.subtle.encrypt({name:'AES-GCM',iv},await keyOf(pass,salt),enc.encode(data));obj={...obj,salt:btoa(String.fromCharCode(...salt)),iv:btoa(String.fromCharCode(...iv)),ciphertext:await file64(new Blob([ciphertext]))}}
 else obj.project=s
 if(!d.open||!d.contains(b))return
 download('ZCL-'+new Date().toISOString().slice(0,10)+'.prism',JSON.stringify(obj),'application/json')
 if(data===JSON.stringify(s))dirty=false;header();d.close();toast('已开始下载。请确认文件保存成功后再关闭。')}catch(err){out.textContent=err.message}finally{b.disabled=false}}
}
function validate(q){let object=x=>x&&typeof x==='object'&&!Array.isArray(x)
 if(!object(q)||!['id','created','title','area','question'].every(k=>typeof q[k]==='string')||!['library','notes','log'].every(k=>Array.isArray(q[k])&&q[k].every(object))||!['quant','design','voices','protocol'].every(k=>object(q[k])))throw Error('项目结构无效。')
 for(let group of [q.library,q.notes])if(group.some(x=>typeof x.id!=='string'||!/^[A-Za-z0-9_.:-]+$/.test(x.id)||typeof x.title!=='string')||new Set(group.map(x=>x.id)).size!==group.length)throw Error('记录标识符无效或重复。')
 for(let [o,keys] of [[q.voices,['codes','excerpts','bridges']],[q.design,['items','decisions']],[q.protocol,['versions']],[q,['searchHistory']]])for(let k of keys)if(o[k]!==undefined&&(!Array.isArray(o[k])||!o[k].every(object)))throw Error('数据集合无效。')
 if(q.memory!==undefined&&(!Array.isArray(q.memory)||q.memory.length>80||q.memory.some(m=>!object(m)||typeof m.id!=='string'||!m.id||!['Terminology','Methods','Writing','Context'].includes(m.kind)||typeof m.label!=='string'||!m.label.trim()||m.label.length>90||typeof m.body!=='string'||!m.body.trim()||m.body.length>3000||(m.linked!==undefined&&typeof m.linked!=='boolean'))||new Set(q.memory.map(m=>m.id)).size!==q.memory.length))throw Error('项目记忆格式无效。')
 if(q.guide!==undefined&&(!Array.isArray(q.guide)||!q.guide.every(x=>object(x)&&['topic','decision','why','when','id'].every(k=>typeof x[k]==='string'))))throw Error('研究决策记录无效。')
 for(const group of [q.voices.codes,q.voices.excerpts,q.voices.bridges,q.design.decisions,q.design.items])if(group&&(group.some(x=>typeof x.id!=='string'||!x.id)||new Set(group.map(x=>x.id)).size!==group.length))throw Error('条目标识符无效或重复。')
 const strings=(obj,keys)=>keys.every(k=>obj[k]===undefined||typeof obj[k]==='string')
 const keys=['benefit','eligible','measure','denom','method','release']
 if(!strings(q.protocol,[...keys,'why']))throw Error('研究方案字段无效。')
 for(const x of q.protocol.versions||[])if(!object(x.values)||!['question',...keys].every(k=>typeof x.values[k]==='string')||!['when','why','hash'].every(k=>typeof x[k]==='string')||(x.previous!==null&&typeof x.previous!=='string'))throw Error('研究方案版本无效。')
 if(!strings(q.design,['partnership','resources','impact','privacy','returnPlan']))throw Error('研究设计格式无效。')
 for(const item of q.design.items||[])if(typeof item.label!=='string'||!Array.isArray(item.choices)||item.choices.some(x=>typeof x!=='string'))throw Error('问卷条目无效。')
 for(const item of q.voices.excerpts||[])if(typeof item.text!=='string'||!strings(item,['source','memo'])||!['quote','private'].includes(item.permission))throw Error('摘录或授权信息无效。')
 for(const n of q.notes)if(!strings(n,['source','context','plain','scope','basis','prompt','route','created','updated'])||(n.parents!==undefined&&(!Array.isArray(n.parents)||n.parents.some(id=>typeof id!=='string'))))throw Error('研究发现字段无效。')
 for(const a of q.library)if(!['pending','included','excluded','maybe'].includes(a.status)||!strings(a,['doi','pmid','pmcid','abstract','finding','reason','title','context','population','appraisal','outcome']))throw Error('文献字段或筛选决定无效。')
 const grid=g=>Array.isArray(g)&&g.length>0&&Array.isArray(g[0])&&g[0].length>0&&g.every(row=>Array.isArray(row)&&row.length===g[0].length&&row.every(x=>x===null||['string','number','boolean'].includes(typeof x)))
 for(const x of q.notes)if(typeof x.body!=='string'||(x.refs!==undefined&&(!Array.isArray(x.refs)||x.refs.some(id=>typeof id!=='string')))||(x.reviewed!==undefined&&typeof x.reviewed!=='boolean')||(x.rows!==undefined&&!grid(x.rows)))throw Error('研究发现记录无效。')
 for(const r of q.library)if(r.passages!==undefined&&(!Array.isArray(r.passages)||r.passages.some(v=>!object(v)||typeof v.text!=='string'||typeof v.label!=='string')))throw Error('原文段落无效。')
 for(const k of ['data','synthesis'])if(q.quant[k]){
  const y=q.quant[k]
  if(!object(y)||!grid(y.table)||!strings(y,['title','summary','methods','digest','run'])||(y.spec!=null&&(!object(y.spec)||(y.spec.predictors!=null&&!Array.isArray(y.spec.predictors))))||!Array.isArray(y.points)||!y.points.every(p=>Array.isArray(p)&&p.length>=4&&p.slice(1,4).every(Number.isFinite))||['sensitivity','contrast'].some(f=>y[f]!=null&&(!Array.isArray(y[f])||(y[f].length&&!grid(y[f]))))||(y.prediction!=null&&(!Array.isArray(y.prediction)||!y.prediction.every(Number.isFinite))))throw Error('统计结果无效。')
 }
 return q}
async function openFile(f){
 if(!f)return
 const token=++openRequest
 try{if(f.size>256*1024**2)throw Error('项目超过 256 MB。')
 let data
 try{data=decode.decode(await f.arrayBuffer())}catch{throw Error('项目编码无效，请选择完整的 UTF-8 项目文件。')}
 if(token!==openRequest)return
 let doc
 try{doc=JSON.parse(data,safe)}catch{throw Error('项目文件无效，请确认已完整下载。')}
 if(!doc||doc.format!=='prism-1')throw Error('请选择张橙萌的实验室创建的 .prism 项目文件。')
 function safe(k,v){return ['__proto__','constructor','prototype'].includes(k)?undefined:v}
 function load(q){if(token!==openRequest)return;validate(q);if(dirty&&!confirm('要替换本标签页中尚未保存的更改吗？'))return;if(el('dialog').open)el('dialog').close();s=q;dirty=false;P.pilotReset?.();onchange?.();go('home');toast('已打开项目。')}
 if(doc.ciphertext){let d=show('<form class="stack"><h2>解锁项目</h2><label class="field">加密口令<input type="password" required autofocus id="unlock" autocomplete="off"></label><p role="alert"></p><div class="row"><button type="button" data-cancel>取消</button><button class="primary">解锁</button></div></form>')
 d.querySelector('form').onsubmit=async e=>{e.preventDefault();let b=e.submitter;b.disabled=true;try{let k=await keyOf(el('unlock').value,bytes(doc.salt)),data=await crypto.subtle.decrypt({name:'AES-GCM',iv:bytes(doc.iv)},k,bytes(doc.ciphertext));if(d.open&&d.contains(b)){load(JSON.parse(decode.decode(data),safe));d.close()}}catch{if(d.open&&d.contains(b))d.querySelector('[role=alert]').textContent='请检查口令是否正确、文件是否完整。'}finally{b.disabled=false}}}
 else load(doc.project)}catch(err){if(token===openRequest)toast(err.message,'error')}
}
async function status(){try{const res=await api('status');system=res.system;live=true}catch{live=false;P.forgetKeys?.()}header()}
function init(){
 document.querySelector('.skip').onclick=e=>{e.preventDefault();el('main').focus({preventScroll:true});window.scrollTo(0,0)}
 el('nav').innerHTML=nav.map(x=>Array.isArray(x)?'<a href="#'+x[0]+'">'+icon(x[2])+x[1]+'</a>':'<div class="section">'+x+'</div>').join('')
 for(let [id,k,label] of [['help','circle-help','使用说明与方法'],['menu','menu',''],['open','folder-open','打开'],['save','download','保存项目']]){let b=el(id);b.innerHTML=icon(k)+(label?'<span class="lbl">'+label+'</span>':'');b.title=label||'菜单';b.setAttribute('aria-label',b.title)}
 el('open').onclick=()=>el('projectFile').click();el('projectFile').onchange=e=>{openFile(e.target.files[0]);e.target.value=''}
 el('save').onclick=saveAs;el('project').onclick=()=>project();el('menu').onclick=()=>document.body.classList.toggle('show-nav');el('cover').onclick=el('nav').onclick=()=>document.body.classList.remove('show-nav')
 el('local').onclick=()=>{let d=show(`<div class="stack"><h2>本地会话</h2><p>本标签页将项目保存在内存中。刷新或关闭前请先保存。项目文件可以加密，报告和电子表格未加密。</p><p>在线检索会发送你提交的检索词。调用模型时只发送你授权的内容。请移除可识别身份的信息，分享前确认已获许可。软件不收集使用数据，也不自动同步至云端。</p><p>关闭标签页即可结束当前工作。连续 30 分钟未收到心跳信号后，本地服务将退出。请在所有标签页完成工作后再手动停止服务。</p><div class="row"><button class="danger" id="stop">停止本地服务</button><button data-cancel>关闭</button></div></div>`)
 el('stop').onclick=async()=>{if(!confirm('要停止所有标签页的本地服务吗？关闭前请先下载尚未保存的项目。'))return;try{P.forgetKeys?.();await api('shutdown');d.close();live=false;header();toast('服务已停止，可以关闭本标签页。')}catch(err){toast(err.message,'error')}}}
 el('dialog').addEventListener('close',()=>{if(!el('dialog').open)el('dialog').replaceChildren()})
 window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=''}})
 window.addEventListener('hashchange',()=>{if(el('dialog').open)el('dialog').close();refresh();window.scrollTo(0,0);el('main').focus({preventScroll:true})})
 status();setInterval(status,60000);refresh()
}
return {invalidateChildren,invalidateSource,sourceRevision,register:(id,fn)=>pages[id]=fn,el,icon,esc,uid,api,file64,download,parse,csv,save,toast,show,go,pin,refresh,state:()=>s,project,saveAs,init,system:()=>system,onChange:fn=>onchange=fn,info}
})()

// Self-contained charts and forms can be read away from the local server.
;(() => {
  let face
  async function resource(path) {
    const response = await fetch('/' + path)
    if (!response.ok) throw Error('无法加载随附的仿宋字体。请检查软件是否完整解压。')
    return response
  }
  async function portableFace() {
    const [ttf, license] = await Promise.all([
      resource('ZhuqueFangsong-Regular.ttf').then(r=>r.blob()).then(P.file64),
      resource('Zhuque-OFL.txt').then(r=>r.text())
    ])
    return '/*\n'+license+'\n*/\n@font-face{font-family:FangSong;src:local("FangSong"),local("仿宋"),url(data:font/ttf;base64,'+ttf+') format("truetype")}*{font-family:FangSong,仿宋,fangsong,serif!important}'
  }
  P.withFangSong = async (source,svg=true) => {
    if (!face) face = portableFace().catch(error=>{face=null;throw error})
    const css = await face
    if (svg) return source.replace('<title>',()=>'<style type="text/css"><![CDATA['+css+']]></style><title>')
    return source.replace('</style>',()=>css+'</style>')
  }
  P.fontDownload = async (name,source,mime) => {
    try { P.download(name,await P.withFangSong(source,mime==='image/svg+xml'),mime) }
    catch (error) { P.toast(error.message,'error') }
  }
})()
