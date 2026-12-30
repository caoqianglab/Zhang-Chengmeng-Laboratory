/* Zhang Chengmeng's Laboratory — participation, measurement and qualitative analysis. */
(() => {
'use strict';
const P = window.P, h = x => P.esc(String(x ?? '')), id = () => P.uid();
const text = x => typeof x === 'string' ? x : '';
const arr = x => Array.isArray(x) ? x : [];
const valid = x => arr(x).filter(v => v && typeof v === 'object' && typeof v.id === 'string');
const checked = yes => yes ? ' checked' : '';
const opt = (map,current) => Object.entries(map).map(([k,v]) => `<option value="${h(k)}"${k===current?' selected':''}>${h(v)}</option>`).join('');
const icon = n => n ? P.icon(n)+' ' : '';
const b = (act,label,k='',cl='',ic='') => `<button type="button" class="${cl}" data-v-act="${act}" data-v-key="${h(k)}">${icon(ic)}${h(label)}</button>`;
const field = (label,el,help='') => `<label class="field"><span>${label}</span>${el}${help?`<span class="v-help">${help}</span>`:''}</label>`;
const area = (key,val,placeholder,lines=3,extras='') => `<textarea rows="${lines}" name="${key}" placeholder="${h(placeholder)}" ${extras}>${h(val)}</textarea>`;
const inp = (key,val,ph='',extra='') => `<input type="text" name="${key}" value="${h(val)}" placeholder="${h(ph)}" ${extra}>`;
const check = (key,value,label,yes=false) => `<label class="v-check"><input type="checkbox" name="${key}" value="${h(value)}"${checked(yes)}><span>${label}</span></label>`;
const submit = label => `<button type="submit" class="primary">${icon('plus')}${h(label)}</button>`;
const heading = (title,desc='',actions='') => `<div class="between"><div class="v-title"><h2>${title}</h2>${desc?`<p>${desc}</p>`:''}</div>${actions?`<div class="row">${actions}</div>`:''}</div>`;
const tag = (v,pink=false) => `<span class="pill${pink?' pink':''}">${h(v)}</span>`;
const empty = (title,copy) => `<div class="v-empty"><strong>${h(title)}</strong><p>${h(copy)}</p></div>`;
const note = msg => `<div class="v-notice">${msg}</div>`;
const toolbar = (tags,which) => `<nav class="v-tabs" aria-label="分区">${Object.entries(tags).map(([k,v])=>`<button data-v-act="tab" data-v-key="${k}"${which===k?' aria-current="page"':''}>${h(v)}</button>`).join('')}</nav>`;
const warn = msg => { P.toast(msg,'error'); };
const csv = (name,rows) => P.download(name+'.csv','\uFEFF'+P.csv(rows),'text/csv;charset=utf-8');
const read = (form,key) => text(new FormData(form).get(key)).trim();
const actions = (what,k) => `<div class="row">${b('edit-'+what,'编辑',k)}${b('remove-'+what,'删除',k,'ghost')}</div>`;
const byId = (xs,k) => xs.find(v=>v.id===k);
const normalized = v => text(v).trim().normalize('NFC').toLowerCase();
const stages = {priorities:'优先事项',design:'研究设计',recruitment:'招募',analysis:'解读',release:'分享研究结果'};
const status = {open:'待议',agreed:'已达成共识',deferred:'暂缓'};
const types = {multi:'可多选，请选出所有符合的选项',single:'请选择一项',text:'自由填写',scale:'1 至 5 分评分'};
const plans = [
  ['partnership','共同决策','跨性别社群伙伴可以主导或否决哪些决定？请说明如何处理分歧。'],
  ['impact','社群优先事项','谁提出了这项研究？谁可能被遗漏？哪些改变能在当地产生实效？'],
  ['resources','报酬与参与条件','规划报酬、署名、口译、无障碍支持和安全参与方式。'],
  ['privacy','许可与数据管理','谁可查阅记录？请说明选答、退出、引文审阅和数据删除安排。'],
  ['returnPlan','研究结果反馈','说明受众、无障碍形式、语言、审阅日期及对研究结论提出异议的渠道。']
];
const snippets = [
  ['姓名或标识符',/\b(?:real|legal|birth|previous|dead)\s*name\b|\u66fe\u7528\u540d|\u539f\u540d/i,'若必须关联记录，可考虑由参与者自行生成编码。'],
  ['固定分类',/\b(?:both|opposite|two|either)\s+(?:gender|sex)(?:es|s)?\b|\u7537\u6216\u5973/i,'请检查提供的选项是否涵盖所有受邀参与者。'],
  ['价值判断',/\b(?:normal|real|natural)\s+(?:men|women|male|female|gender|man|woman|people)\b|\u6b63\u5e38\u4eba/i,'请明确实际比较组以及需要测量的概念。'],
  ['宽泛的替代指标',/\b(?:biological|genetic|natal)\s+(?:sex|male|female|men|women)\b|\u751f\u7406\u6027\u522b/i,'仅在必要时询问与研究相关的具体特征，并将其与身份认同区分开。'],
  ['对性别过渡经历的预设',/\b(?:pre[- ]?op|post[- ]?op|sex change|completed transition|fully transitioned)\b|\u5b8c\u6210\u53d8\u6027/i,'如与研究相关，可让参与者自愿说明某项具体经历，不预设所有人都经历相同过程。'],
  ['将身份标签用作名词',/\b(?:transgenders|a transgender)\b(?!\s+(?:person|woman|man|participant|individual|youth|child|adult|student|patient)\b)/i,'沿用参与者自选的称谓。检查研究人员撰写的文字中，身份相关形容词的用法是否恰当。'],
  ['强制披露',/\b(?:must (?:answer|disclose|select)|mandatory|compulsory)\b|\u5fc5\u586b/i,'说明如何跳过问题，无需给出理由。'],
  ['敏感经历',/\b(?:assigned (?:at birth|male|female)|sex at birth|hormone|surgery|diagnosis)\b|\u51fa\u751f\u6307\u5b9a\u6027\u522b|\u6fc0\u7d20|\u624b\u672f/i,'记录研究目的、查阅条件和资料保留期限。']
];
function scanLanguage(str){
  return snippets.filter(([,re])=>re.test(str)).map(([t,re,msg])=>[t,re.exec(str)[0],msg]);
}
function issuesHtml(str) {
  let found = scanLanguage(str);
  if(!str.trim()) return '';
  if(!found.length) return note('当前词表未发现需提示的用语。请邀请社群伙伴结合语境和当地用法审阅。');
  return found.map(([t,a,v])=>`<article class="v-flag"><strong>${h(t)}</strong> <mark>${h(a)}</mark><p>${h(v)}</p></article>`).join('');
}
function questionnaire(s,d) {
  const prompts=d.items.map((q,i)=>{
    let mode=types[q.type]||types.text;
    let choices=q.type==='scale'?Array.from({length:5},(_,j)=>`○ ${j+1}${j===0||j===4?' · '+h(arr(q.choices)[j?1:0]):''}`):
      ['multi','single'].includes(q.type)?arr(q.choices).map(v=>(q.type==='multi'?'□ ':'○ ')+h(v)):[];
    if(q.allowWrite && ['multi','single'].includes(q.type)) choices.push((q.type==='multi'?'□ ':'○ ')+'我想用自己的话描述 _______________________________');
    return `<section><h2>${i+1}. ${h(q.label)}</h2><p>${mode} · 选答</p>${choices.map(x=>`<div>${x}</div>`).join('')||'<div>__________________________________________________</div>'}<div>□ 不愿回答</div></section>`;
  }).join('');
  return `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'"><title>${h(s.title)} · 问卷</title><style>body{max-width:42rem;margin:2rem auto;padding:0 1rem;font:1rem/1.55 'Segoe UI',sans-serif;color:#142e4e;overflow-wrap:anywhere}header{border-top:5px solid #94d8f8;border-bottom:4px solid #efbfd1}h1{font-family:Georgia,serif}h2{font-size:1.1rem;margin:.4rem 0}p{color:#465d75;margin:.5rem 0}section{padding:1em 0;break-inside:avoid;border-bottom:1px solid #ccdbe6}section div{padding:4px 0}footer{margin-top:1.5em;font-size:.8rem}</style></head><body><header><h1>${h(s.title)}</h1><p>所有问题均可选答。您可以留空，也可以单独选择“不愿回答”。请使用自己习惯的表述，不要填写姓名或联系方式。</p></header>${prompts}<footer>张橙萌的实验室 · 问卷审阅打印稿 · 不在线收集数据</footer></body></html>`;
}
function setup(s,key) {
  if (!s[key] || typeof s[key]!=='object'||Array.isArray(s[key])) s[key]={};
  const data=s[key];
  for(const name of key==='design'?['decisions','items']:['excerpts','codes','bridges']) data[name]=valid(data[name]);
  return data;
}
function design(root,s) {
 const d=setup(s,'design'), state={tab:'plan',decision:{},item:{type:'multi',allowWrite:true},prose:''};
 const save=(msg,toast)=>{P.save(msg);draw();if(toast)P.toast(toast);};
 const tabs={plan:'合作计划',decisions:'决策记录',items:'问卷设计',review:'用语审查'};
 function plan(){
   return `<div class="v-duo"><section class="card v-stack">
   ${heading('社群合作','与共同筹划研究的伙伴一起记录承诺。请用角色代替姓名。')}
   ${plans.map(([k,t,p],i)=>`<label class="field v-plan"><span><span class="v-number">0${i+1}</span>${t}</span>${area(k,d[k],p,3,'data-v-plan="1"')}</label>`).join('')}
   <div class="row">${b('tab','记录决策','decisions','primary','arrow-right')}${b('plan','下载计划','','','download')}</div>
   </section><aside class="v-stack">
    <article class="card v-accent v-stack"><div class="v-kicker">伙伴审阅</div><h3>谁可以调整研究方案？</h3><p>请在招募前就一项具体决策征求社群伙伴的意见，记录由此做出的调整及保留的分歧。</p>
    <div class="v-progress"><span id="v-meter"></span></div><div id="v-progress-label" class="small" aria-live="polite"></div>
    ${b('tab','查看决策记录','decisions','','arrow-right')}</article>
    <article class="card v-stack">${heading('提问前的准备')}<p>请将身份认同、人称代词和健康经历分开询问，仅收集研究所需信息。允许多选或自行描述。</p>${b('tab','设计问卷','items','','plus')}${b('tab','审查用语','review')}</article>
   </aside></div>`;
 }
 function progress() {
  const count=plans.filter(([k])=>text(d[k]).trim()).length;
  root.querySelector('#v-meter').style.width=(100*count/plans.length)+'%';
  root.querySelector('#v-progress-label').textContent=`已记录 ${count}/${plans.length} 个主题 · ${d.decisions.length} 项决策`;
 }
 function decisions(){
   let e=state.decision;
   return `<div class="v-duo v-reverse"><form class="card v-stack" data-v-form="decision">
   ${heading(e.id?'编辑决策':'记录决策','请使用经项目同意的转述文字。')}
   ${field('研究阶段',`<select name="stage">${opt(stages,e.stage)}</select>`)}
   ${field('伙伴意见',area('input',e.input,'优先事项或顾虑',4,'required'))}
   ${field('行动或下一步计划',area('action',e.action,'回应、责任分工及审阅日期',3,'required'))}
   ${field('状态',`<select name="status">${opt(status,e.status)}</select>`)}
   <div class="row">${submit(e.id?'保存决策':'添加决策')}${e.id?b('cancel','取消'):''}</div></form>
   <section class="card v-stack">${heading('决策记录',`${d.decisions.length} 条记录 · ${d.decisions.filter(v=>v.status==='open').length} 条待议`,d.decisions.length?b('plan','导出记录','','','download'):'')}
   ${d.decisions.map(e=>`<article class="v-block"><div class="between">${tag(stages[e.stage])}${tag(status[e.status],e.status==='open')}</div><p class="v-copy">${h(e.input)}</p><div class="v-response">${h(e.action)}</div>${actions('decision',e.id)}</article>`).join('')||empty('记录共同决策','从确定优先事项到分享研究结果，各阶段均可记录决策。尚未解决的问题可标为待议。')}</section></div>`;
 }
 function items(){
   const q=state.item;
   return `<div class="v-duo v-reverse">
   <form data-v-form="item" class="card v-stack">
   ${heading(q.id?'编辑问题':'添加问题','每道题均可跳过。“不愿回答”与留空分别记录。')}
   ${field('问题',area('label',q.label,'请使用参与者容易理解的语言',3,'required'))}
   ${field('作答形式',`<select name="type">${opt(types,q.type)}</select>`)}
   <div data-v-choices class="v-stack">
   ${field('<span id="v-choice-label">选项</span>',area('choices',arr(q.choices).join('\n'),'每行一个选项',4))}
   <div data-v-write>${check('allowWrite','yes','提供自行描述栏',q.allowWrite)}</div>
   </div>
   ${check('sensitive','yes','涉及敏感或可识别个人身份的信息',q.sensitive)}
   ${field('提问原因',area('purpose',q.purpose,'敏感问题须填写',2),'仅收录在研究编码手册中。')}
   <div class="row">${submit(q.id?'保存问题':'添加问题')}${q.id?b('cancel','取消'):''}</div></form>
   <section class="card v-stack">
   ${heading('问卷预览',`${d.items.length} 道题 · 可打印草稿`)}
   ${d.items.length?`<div class="row">${b('print','问卷 HTML','','primary','download')}${b('codebook','编码手册 CSV','','','download')}</div>`:''}
   ${d.items.map((v,i)=>`<article class="v-block">
   <div class="row">${tag(types[v.type]||types.text)}${v.sensitive?tag('敏感',true):''}</div><strong>${i+1}. ${h(v.label)}</strong>
   <div class="v-options">${v.type==='text'?'用自己的话描述':v.type==='scale'?`1 · ${h(arr(v.choices)[0])} &nbsp; — &nbsp; 5 · ${h(arr(v.choices)[1])}`:arr(v.choices).map(v=>`<span>${h(v)}</span>`).join('')+(v.allowWrite?'<span>我想用自己的话描述</span>':'')}<span>不愿回答</span></div>
   <div class="between">${actions('item',v.id)}<div class="row">${i?b('up','上移',v.id,'ghost'):''}${i<d.items.length-1?b('down','下移',v.id,'ghost'):''}</div></div>
   </article>`).join('')||empty('先添加一道选答题','选择作答形式，使用社群伙伴惯用的表述，并在发放前征求意见。')}
   ${d.items.length?b('tab','审查用语','review','','arrow-right'):''}</section></div>`;
 }
 function showItemOptions(){
   const form=root.querySelector('[data-v-form="item"]'), type=read(form,'type');
   form.querySelector('[data-v-choices]').hidden=type==='text';
   form.querySelector('[data-v-write]').hidden=type==='scale';
   form.querySelector('#v-choice-label').textContent=type==='scale'?'请输入 1 分和 5 分对应的说明，每行一项':'备选答案，每行一项';
   form.elements.choices.required=type!=='text'; form.elements.purpose.required=form.elements.sensitive.checked;
 }
 function review(){
   const all=d.items.map(q=>[q,[q.label,...arr(q.choices)].join('\n')]).filter(([,s])=>scanLanguage(s).length);
   return `<div class="v-pair">
   <section class="card v-stack">${heading('审阅草稿','检查研究人员撰写的文字，尊重参与者自己的表述。')}
   ${field('研究材料用语',area('prose',state.prose,'粘贴知情同意书段落或招募文案',7),'本地草稿，不写入项目文件。')}
   <div class="v-stack" id="v-flags">${issuesHtml(state.prose)}</div>
   ${note('提示依据一份以英语为主的简短固定词表生成。语境、翻译与社群偏好仍需人工审阅。')}</section>
   <section class="card v-stack">${heading('问卷用语提示',`${d.items.length} 道题中，有 ${all.length} 道包含需要审查的用语。`)}
   ${all.map(([q,t])=>`<article class="v-block"><strong>${h(q.label)}</strong>${issuesHtml(t)}${b('edit-item','审阅问题',q.id)}</article>`).join('')||empty('暂无待审阅的用语提示','请在问卷设计中添加问题和选项。')}
   ${b('tab','打开问卷设计','items','','arrow-right')}</section>
   </div>`;
 }
 function draw(){
   root.innerHTML=`<div class="v-shell v-stack">${toolbar(tabs,state.tab)}${({plan,items,decisions,review})[state.tab]()}</div>`;
   if(state.tab==='plan')progress();
   if(state.tab==='items')showItemOptions();
 }
 root.oninput=({target:t})=>{
   if(t.dataset.vPlan){d[t.name]=t.value;P.save();progress();}
   if(t.name==='prose'){state.prose=t.value;root.querySelector('#v-flags').innerHTML=issuesHtml(t.value);}
   if(t.name==='type'||t.name==='sensitive')showItemOptions();
 };
 root.onsubmit=e=>{
  e.preventDefault();const f=e.target,r=k=>read(f,k),type=f.dataset.vForm;
  if(type==='decision'){
    if(!r('action')||!r('input'))return warn('请填写伙伴意见与行动方案。');
    const rec={id:state.decision.id||id(),input:r('input'),action:r('action'),stage:r('stage'),status:r('status')};
    if(state.decision.id)Object.assign(state.decision,rec);else d.decisions.unshift(rec);
    state.decision={};save('已更新合作决策','决策已记录。');
  }else if(type==='item'){
    const k=r('type'),choices=k==='text'?[]:r('choices').split(/\r?\n/).map(v=>v.trim()).filter(Boolean);
    if(!r('label'))return warn('请填写问题。');
    if(k!=='text'&&choices.length<2)return warn('请至少填写两个选项，每行一项。');
    if(k==='scale'&&choices.length!==2)return warn('请仅填写量表两端的两项说明。');
    const unique=new Set(choices.map(normalized));
    if(unique.size!==choices.length||unique.has('prefer not to answer')||unique.has('i use my own words')||unique.has('不愿回答')||unique.has('我想用自己的话描述'))return warn('请使用互不重复的选项。问卷已提供跳过与自行描述的选项。');
    if(r('sensitive')&&!r('purpose'))return warn('请说明提出此敏感问题的原因。');
    const rec={id:state.item.id||id(),label:r('label'),type:k,choices,allowWrite:['multi','single'].includes(k)&&!!r('allowWrite'),sensitive:!!r('sensitive'),purpose:r('purpose')};
    if(state.item.id)Object.assign(state.item,rec);else d.items.push(rec);
    state.item={type:'multi',allowWrite:true};save('已更新问卷','问题已保存。');
  }
 };
 root.onclick=e=>{
  const t=e.target.closest('[data-v-act]');if(!t)return;
  const {vAct:act,vKey:k}=t.dataset;
  if(act==='tab'||act==='cancel'){
    if(act==='tab')state.tab=k;
    state.item={type:'multi',allowWrite:true};state.decision={};draw();return;
  }
  if(act==='edit-item'||act==='edit-decision'){
   const which=act.slice(5);state.tab=which+'s';state[which]=byId(d[state.tab],k);draw();root.querySelector('form textarea').focus();return;
  }
  if(act==='remove-item'||act==='remove-decision'){
    if(!confirm('要从项目中删除此条目吗？'))return;
    const which=act.slice(7);d[which+'s']=d[which+'s'].filter(v=>v.id!==k);
    state[which]=which==='item'?{type:'multi',allowWrite:true}:{};save(which==='decision'?'已删除决策':'已删除问题');return;
  }
  if(act==='up'||act==='down'){
   const at=d.items.findIndex(v=>v.id===k),to=at+(act==='up'?-1:1);
   if(d.items[to]){[d.items[at],d.items[to]]=[d.items[to],d.items[at]];save('已调整问卷题目顺序');}return;
  }
  if(act==='plan'){
    if(!d.decisions.length&&!plans.some(([k])=>text(d[k]).trim()))return warn('请先添加一项承诺或决策。');
    if(!confirm('下载内容包括项目详情和所有伙伴意见。分享前请核实许可。是否继续？'))return;
    const out=[s.title,s.question,...plans.map(([k,t])=>t+'\n'+(d[k]||'未记录')),'决策记录',...d.decisions.map(v=>[stages[v.stage]+' · '+status[v.status],v.input,v.action].join('\n'))];
    return P.download('Partnership-plan.txt',out.join('\n\n'));
  }
  if(act==='print')return P.download('Survey-draft.html',questionnaire(s,d),'text/html;charset=utf-8');
  if(act==='codebook')return csv('Survey-codebook',[['顺序','题目编号','题干','题型','选项（JSON）','允许自行描述','可选答','拒答选项','敏感问题','提问目的'],...d.items.map((v,i)=>[i+1,v.id,v.label,types[v.type]||types.text,JSON.stringify(v.choices),v.type==='text'||v.allowWrite?'是':'否','是','不愿回答',v.sensitive?'是':'否',v.purpose])]);
 };
 draw();
}

// Coding is multi-label. A null review is distinct from an explicit empty set.
function kappas(v) {
 const both=v.excerpts.filter(e=>Array.isArray(e.a)&&Array.isArray(e.b));
 const rows=v.codes.map(code=>{
   let yy=0,yn=0,ny=0,nn=0;
   for(const e of both){
     const a=e.a.includes(code.id),b=e.b.includes(code.id);
     if(a&&b)yy++;else if(a)yn++;else if(b)ny++;else nn++;
   }
   const n=both.length,obs=n?(yy+nn)/n:null;
   const expected=(yy+yn)*(yy+ny)+(ny+nn)*(yn+nn),den=n*n-expected;
   const k=den?(n*(yy+nn)-expected)/den:null;
   return {code,n,yy,yn,ny,nn,obs,k};
 });
 return {both,rows};
}
function themes(v){
 const groups=new Map();
 for(const c of v.codes){
  const name=text(c.theme).trim()||'未分配主题';
  if(!groups.has(name)) groups.set(name,[]);
  groups.get(name).push(c);
 }
 return Array.from(groups,([theme,codes])=>{
  const keys=codes.map(c=>c.id),has=(e,r)=>keys.some(k=>arr(e[r]).includes(k));
  const a=v.excerpts.filter(e=>has(e,'a')).length,b=v.excerpts.filter(e=>has(e,'b')).length,
    both=v.excerpts.filter(e=>has(e,'a')&&has(e,'b')).length;
  return {theme,codes,a,b,both,union:a+b-both};
 });
}
const rels={support:'相互印证',extend:'相互补充',challenge:'存在分歧',unclear:'尚未解决'};
const roles={a:'编码员 A',b:'编码员 B'};
function voices(root,s) {
 const v=setup(s,'voices'),state={tab:v.excerpts.length?'coding':'import',code:{},bridge:{},edit:{},role:'a',selected:v.excerpts[0]?.id,filter:'all',search:'',page:0};
 const tabs={import:'文本摘录',codes:'编码手册',coding:'编码工作区',audit:'一致性分析',display:'联合展示'};
 const isPaired=e=>Array.isArray(e.a)&&Array.isArray(e.b);
 const differs=e=>isPaired(e)&&v.codes.some(c=>e.a.includes(c.id)!==e.b.includes(c.id));
 const reviewPos=()=>Math.max(0,Number(state.reviewPage)||0);
 const label=e=>text(e.source)||'摘录 '+(v.excerpts.indexOf(e)+1);
 const save=(msg,toast)=>{P.save(msg);draw();if(toast)P.toast(toast);};
 const count=r=>v.excerpts.filter(e=>Array.isArray(e[r])).length;
 const link=k=>byId(valid(s.notes),k);
 const revision=n=>n?.updated||n?.created||'';
 const linkIssue=l=>{
   const n=link(l.finding);
   if(!n)return '原研究发现不可用。';
   if(arr(n.refs).some(ref=>!arr(s.library).some(a=>a.id===ref&&a.status==='included')))return '引用的研究已缺失或不再纳入。';
   if(!n.reviewed)return '研究发现正在笔记本中等待审阅。';
   if(l.findingRevision!==undefined&&l.findingRevision!==revision(n))return '研究发现已更改。请核实解读并重新保存关联。';
   return '';
 };
 // A stale or malformed assignment must never contribute a confirmed negative.
 const codeIds=new Set(v.codes.map(c=>c.id));
 let invalid=false;
 for(const e of v.excerpts)for(const key of ['a','b','previousa','previousb']){
   const a=e[key];
   if(a!=null&&(!Array.isArray(a)||a.some(k=>!codeIds.has(k))||new Set(a).size!==a.length)){
     e[key]=null;invalid=true;
   }
 }
 if(invalid){P.save('已撤回无效编码');warn('已排除无效或过时的编码。请审阅待处理的摘录。');}
 function reviseLinks(code,next){
   if(!code.id||code.theme===next||v.codes.some(c=>c.id!==code.id&&c.theme===code.theme))return;
   // Only a one-to-one rename continues a theme. A merge or removal needs review.
   const rename=next&&!v.codes.some(c=>c.theme===next);
   for(const l of v.bridges)if(!l.detached&&l.theme===code.theme){
     if(rename)l.theme=next;
     else l.detached=true;
   }
 }
 function openExcerpt(k){
   state.tab='coding';state.filter='all';state.search='';state.page=0;
   state.selected=k||v.excerpts[0]?.id;draw();
 }
 function importPage(){
  const e=state.edit;
  return `<div class="v-duo">
    <form class="card v-stack" data-v-form="excerpt">
    ${heading(e.id?'编辑摘录':'添加摘录','请使用已获准用于本次分析的材料。导入前移除姓名、地点以及可能暴露身份的罕见细节。')}
    ${!e.id?`<div class="v-method">
      ${field('输入格式',`<select name="format">${opt({single:'单条摘录',paste:'每行一条摘录',csv:'CSV 或 TSV 文件'},'single')}</select>`)}
      <div data-v-file hidden>${field('UTF-8 文件','<input type="file" name="file" accept=".csv,.tsv,text/csv,text/tab-separated-values">','Use a text column and an optional source column for a neutral reference. Other columns are ignored.')}</div>
      </div>`:''}
    <div data-v-source>${field('来源代号 · 选填',inp('source',e.source,'仅使用中性代号','maxlength="120"'))}</div>
    <div data-v-text>${field('去标识化文本',area('text',e.text,'仅填写分析所需的段落',6))}</div>
    <div data-v-permission>${field('引文使用许可',`<select name="permission">${opt({private:'仅供内部分析',quote:'已明确授权逐字引用'},e.permission)}</select>`,'对外引用须另行取得针对本次用途的明确许可。请在导出前确认。')}</div>
    <div data-v-bulk hidden>${note('批量导入的摘录均设为仅供内部使用。将跳过同一来源中完全相同的摘录。每个项目最多 5,000 行。')}</div>
    ${check('consent','yes','我已获准分析这些材料，并已移除可识别个人身份的细节。')}
    <div class="row">${submit(e.id?'保存摘录':'添加到项目')}${e.id?b('cancel','取消'):b('template','CSV 模板','','ghost','download')}</div>
    </form>
    <aside class="v-stack"><section class="card v-accent v-stack">
    <div class="v-kicker">本地质性研究</div>
    <h3>${v.excerpts.length} 条摘录</h3><p>${v.codes.length} 项编码 · ${v.excerpts.filter(isPaired).length} 条已由双方审阅</p>
    ${b('tab',v.codes.length?'打开编码工作区':'建立编码手册',v.codes.length?'coding':'codes','primary','arrow-right')}
    </section><section class="card v-stack">
    ${heading('引用权限','保存的项目文件包含完整的本地文本和备忘录，请妥善保管。')}
    <div class="between">仅限内部使用 ${tag(v.excerpts.filter(e=>e.permission!=='quote').length)}</div>
    <div class="between">已获引用授权 ${tag(v.excerpts.filter(e=>e.permission==='quote').length,true)}</div>
    ${v.excerpts.some(e=>e.permission==='quote')?b('quotes','审阅并导出引文','','','download'):''}
    ${v.excerpts.length?b('tab','查找或编辑摘录','coding','','arrow-right'):''}
    </section></aside></div>`;
 }
 function codes(){
  const e=state.code;
  return `<div class="v-duo v-reverse">
   <form class="card v-stack" data-v-form="code">
    ${heading(e.id?'编辑编码':'定义编码','使用当地惯用语，并统一定义。')}
    ${field('编码',inp('name',e.name,'简短标签','required maxlength="120"'))}
    ${field('主题',inp('theme',e.theme,'上位概念','required list="v-themes" maxlength="120"'))}
    <datalist id="v-themes">${themes(v).map(g=>`<option value="${h(g.theme)}"></option>`).join('')}</datalist>
    ${field('定义与适用范围',area('definition',e.definition,'何时适用？哪些情况需另作区分？',4,'required'))}
    <div class="row">${submit(e.id?'保存编码':'添加编码')}${e.id?b('cancel','取消'):''}</div>
   </form>
   <section class="card v-stack">${heading('共享编码手册',`${v.codes.length} 项编码 · ${themes(v).length} 个主题`,v.codes.length?b('export-codes','编码手册 CSV','','','download'):'')}
    ${v.codes.length?note('新增或修改编码后，既往审阅将转为草稿。编码员仍可看到自己此前的选择。')+themes(v).map(g=>`<div class="v-group"><h3>${h(g.theme)}</h3>${g.codes.map(c=>`<article class="v-block"><strong>${h(c.name)}</strong><p class="v-copy">${h(c.definition)}</p>${actions('code',c.id)}</article>`).join('')}</div>`).join(''):empty('建立共同词汇表','请在两名编码员开始工作前定义编码。一个主题可包含多个编码。')}
    ${v.codes.length?b('tab','打开编码工作区','coding','','arrow-right'):''}
   </section>
  </div>`;
 }
 function clearReviews(){
   for(const e of v.excerpts)for(const r of ['a','b']){
    if(Array.isArray(e[r]))e['draft'+r]=e[r];e['previous'+r]=null;
    e[r]=null;
   }
 }
 function okChange(){
  return !(count('a')+count('b'))||confirm('此操作会更改共享编码手册。两名编码员均需重新确认其选择。是否将当前选择保留为草稿并继续？');
 }
 const filterKeys={all:'全部摘录',unread:'当前编码员待审阅',diff:'编码集合不一致',quote:'允许引用'};
 function matches(){
   const find=normalized(state.search);
   return v.excerpts.filter(e=>(!find||normalized(text(e.source)+' '+text(e.text)).includes(find))&&(state.filter==='all'||state.filter==='unread'&&!Array.isArray(e[state.role])||state.filter==='diff'&&differs(e)||state.filter==='quote'&&e.permission==='quote'));
 }
 function list(){
   let match=matches(),page=Math.min(Math.max(0,state.page),Math.max(0,Math.ceil(match.length/10)-1));
   state.page=page;
   return `<div class="between small muted"><span>${match.length} 条匹配</span>${match.length>10?`<div class="row">${page>0?b('prev','上一页','','ghost'):''}${page*10+10<match.length?b('next','下一页','','ghost'):''}</div>`:''}</div>
    <div class="v-list">${match.slice(page*10,page*10+10).map(e=>`<button data-v-act="select" data-v-key="${h(e.id)}" type="button"${e.id===state.selected?' aria-current="true"':''}><strong>${h(label(e))}</strong><span>${h(text(e.text).slice(0,100))}</span><small>${Array.isArray(e[state.role])?'已审阅':'待审阅'}</small></button>`).join('')||'<p class="muted">没有符合条件的摘录。</p>'}</div>`;
 }
 function desk(){
   const e=byId(v.excerpts,state.selected);
   if(!e||!matches().includes(e))return empty('选择摘录','请选择符合条件的段落进行审阅。');
   const r=state.role, applied=Array.isArray(e[r])?e[r]:arr(e['draft'+r]);
   return `<article class="card v-stack">
    <div class="between">${tag(e.permission==='quote'?'允许引用':'仅限内部使用',e.permission==='quote')}${actions('excerpt',e.id)}</div>
    <div class="v-block"><strong>${h(label(e))}</strong><div class="v-excerpt" dir="auto">${h(e.text)}</div></div>
    ${v.codes.length?`<form class="v-stack" data-v-form="assignment">
     ${heading(roles[r],Array.isArray(e[r])?'已保存审阅结果。修改后本条记录将转为草稿。':'请选择所有适用的编码，或确认没有适用编码。',b('tab','管理编码','codes','ghost'))}
     <div class="v-tags">${v.codes.map(c=>check('code',c.id,`<strong>${h(c.name)}</strong><small>${h(c.theme)} · ${h(c.definition)}</small>`,applied.includes(c.id))).join('')}</div>
     ${field('编码备忘录 · 内部',area('memo',e['memo'+r],'背景、反例或不确定性',3),'修改后的备忘录随本条摘录保存在当前编码员名下。')}
     <div class="between"><span id="v-saved-status" class="small muted">${Array.isArray(e[r])?'已审阅':'草稿'}</span><button type="button" data-v-act="undo"${Array.isArray(e['previous'+r])?'':' hidden'}>撤销选项更改</button><button type="submit" class="primary">${icon('circle-check')}确认审阅</button></div>
    </form>${isPaired(e)?`<details class="v-block"><summary>共享解读备忘录</summary>${field('解读备忘录',area('joint',e.memo,'综合考虑两种解读，并保留双方原有的编码结果。',3,`data-v-id="${h(e.id)}"`))}</details>`:''}`:`<div class="row">${b('tab','添加编码','codes','primary','plus')}</div>`}
   </article>`;
 }
 function coding(){
   if(!v.excerpts.length)return `<section class="card v-stack">${empty('添加第一条摘录','导入已获授权并去除身份信息的摘录后即可开始编码。')}<div class="row">${b('tab','导入摘录','import','primary','plus')}</div></section>`;
   return `<div class="v-duo v-reverse"><section class="card v-stack">
   ${field('当前编码员',`<select name="role">${opt(roles,state.role)}</select>`,'此处不显示另一名编码员的选择。两名编码员共用一个项目文件。')}
   ${field('筛选',`<select name="filter">${opt(filterKeys,state.filter)}</select>`)}
   ${inp('find',state.search,'查找文本或来源','aria-label="查找文本或来源"')}
   <div id="v-list">${list()}</div></section><div id="v-desk">${desk()}</div></div>`;
 }
 function refreshList(){
   root.querySelector('#v-list').innerHTML=list();
   root.querySelector('#v-desk').innerHTML=desk();
 }
 function fmtK(k){return k===null?'未定义':k.toFixed(3);}
 const agreeHeader=['编码','双方均选','仅 A 选','仅 B 选','双方均未选','观察一致率','κ'];
 function agreement(){
   const {both,rows}=kappas(v),diff=both.filter(differs);
   const page=Math.max(0,Math.min(reviewPos(),Math.ceil(diff.length/30)-1));state.reviewPage=page;
   return `<section class="card v-stack">${heading('配对编码',`A 已审阅 ${count('a')} · B 已审阅 ${count('b')} · ${both.length} 条配对摘录`,both.length?b('export-agreement','一致性 CSV','','','download'):'')}
   ${both.length?`<div class="v-statline">${tag((both.length-diff.length)+' 组编码一致')}${tag(diff.length+' 组编码不同',true)}${tag((v.excerpts.length-both.length)+' 条尚未完成配对')}</div>
   <div class="table-wrap"><table><thead><tr>${agreeHeader.map(k=>`<th>${k}</th>`).join('')}</tr></thead><tbody>${rows.map(x=>`<tr><td>${h(x.code.name)}</td><td>${x.yy}</td><td>${x.yn}</td><td>${x.ny}</td><td>${x.nn}</td><td>${(100*x.obs).toFixed(1)}%</td><td>${fmtK(x.k)}</td></tr>`).join('')}</tbody></table></div>
    <p class="v-help">分别判断每项编码是否出现。Cohen’s κ =（实际一致率 − 期望一致率）/（1 − 期望一致率），其中期望一致率根据两名编码员的边际比例计算。当期望一致率为 1 时，κ 无定义。双方均确认后方可配对。</p>`:
   empty('需双方确认审阅','请分别以 A 和 B 的身份对同一条摘录确认审阅。若确认未选任何编码，则记录为明确的阴性判断。')}
   <div class="row">${b('tab','返回编码工作区','coding','','arrow-right')}</div>
   </section>
   ${diff.length?`<section class="card v-stack">${heading('处理或保留分歧','展开各行可查看双方解读。请保留有意义的差异。')}
   ${diff.slice(page*30,page*30+30).map(e=>`<details class="v-block"><summary>${h(label(e))}</summary>${['a','b'].map(r=>`<p><strong>${roles[r]}</strong> · ${h(v.codes.filter(c=>e[r].includes(c.id)).map(c=>c.name).join(', ')||'未选择编码')}</p><p class="v-copy">${h(e['memo'+r])}</p>`).join('')}${field('解读备忘录',area('joint',e.memo,'如何解释这些解读？请保留双方原有的编码结果。',3,`data-v-id="${h(e.id)}"`))}${b('open','重新审阅摘录',e.id)}</details>`).join('')}
   ${diff.length>30?`<div class="between"><span>${page*30+1}–${Math.min(diff.length,(page+1)*30)}，共 ${diff.length} 处分歧</span><div class="row">${page?b('earlier','查看上一组分歧'):''}${diff.length>(page+1)*30?b('later','查看下一组分歧'):''}</div></div>`:''}
   </section>`:''}`;
 }
 function display(){
   const g=themes(v), e=state.bridge, notes=valid(s.notes);
   return `<section class="card v-stack">${heading('主题图谱','即使一条摘录对应多个编码，每个主题也只计入一次。',g.length?b('export-themes','主题 CSV','','','download'):'')}
   ${g.length?`<div class="table-wrap"><table><thead><tr><th>主题</th><th>编码数</th><th>A</th><th>B</th><th>双方</th><th>至少一方</th></tr></thead><tbody>
   ${g.map(x=>`<tr><td>${h(x.theme)}</td><td>${x.codes.length}</td><td>${x.a}</td><td>${x.b}</td><td>${x.both}</td><td>${x.union}</td></tr>`).join('')}</tbody></table></div>
   <p class="v-help">A、B 分别统计相应编码员确认该主题出现的摘录数。“至少一方”包括只有一名编码员审阅并确认出现的摘录。以上为摘录数，不代表人数或人群比例。</p>`:empty('建立共享主题','定义一项带主题的编码，再在一条摘录中确认使用该编码。')}</section>
   <div class="v-duo v-reverse"><section class="card v-stack">
    ${heading('关联研究发现','将观察到的主题与笔记本中的定量研究或文献发现相关联。')}
    ${g.some(t=>t.union)&&notes.length?`<form data-v-form="bridge" class="v-stack">
    ${field('已观察到的主题',`<select name="theme" required>${e.id&&(e.detached||!g.some(t=>t.union&&t.theme===e.theme))?'<option value="" selected>选择现有主题</option>':''}${g.filter(t=>t.union).map(t=>`<option value="${h(t.theme)}"${!e.detached&&e.theme===t.theme?' selected':''}>${h(t.theme)}</option>`).join('')}</select>`)}
    ${field('研究发现',`<select name="finding" required>${e.id&&!link(e.finding)?'<option value="" selected>选择现有研究发现</option>':''}${notes.map(n=>`<option value="${h(n.id)}"${e.finding===n.id?' selected':''}>${h(n.title)}</option>`).join('')}</select>`)}
    ${field('关联类型',`<select name="relation">${opt(rels,e.relation)}</select>`)}
    ${field('解读',area('reflection',e.reflection,'这些叙述有哪些共识与分歧？请概括转述。',4,'required'))}
    <div class="row">${submit(e.id?'保存关联':'关联研究发现')}${e.id?b('cancel','取消'):''}</div></form>`:`<p class="muted">确认一条已编码的摘录并在笔记本中添加一项研究发现，即可建立关联。</p><div class="row">${b('tab','编码工作区','coding')}${b('notebook','研究笔记本')}</div>`}
   </section><section class="card v-stack">
   ${heading('混合方法联合展示','每项关联均体现研究者的解读。',v.bridges.length?b('export-bridges','联合展示 CSV','','','download'):'')}
   ${v.bridges.map(l=>`<article class="v-block"><div class="between">${tag(rels[l.relation],l.relation==='challenge')}<strong>${h(l.theme)}</strong></div>
   <strong>${h(link(l.finding)?.title||'研究发现不可用')}</strong>
   ${link(l.finding)?`<details><summary>研究发现详情</summary><p class="v-copy">${h(link(l.finding).body)}</p></details>`:''}
   ${linkIssue(l)?note('请复核关联。'+linkIssue(l)):''}
   ${l.detached?note('请复核关联。原主题已被删除或合并，请手动选择现有主题。'):g.some(t=>t.theme===l.theme&&t.union)?'':note('请复核关联。该主题下暂无经确认符合主题的摘录。')}
   <p class="v-copy">${h(l.reflection)}</p>${actions('bridge',l.id)}</article>`).join('')||empty('保留不同的解释','添加关联，记录相互印证、复杂关系或相互矛盾的证据。')}</section></div>`;
 }
 function draw(){
   root.innerHTML=`<div class="v-shell v-stack">${toolbar(tabs,state.tab)}${({import:importPage,codes,coding,audit:agreement,display})[state.tab]()}</div>`;
 }

 async function importExcerpts(f) {
   const r=k=>read(f,k);
   if(!r('consent'))return warn('添加摘录前请确认许可和去标识化处理。');
   const existing=state.edit,format=r('format')||'single',source=r('source');
   let entries=[];
   if(format==='csv'){
    const file=f.elements.file.files[0];
    if(!file)return warn('请选择 CSV 或 TSV 文件。');
    if(file.size>10000000)return warn('请选择不超过 10 MB 的 UTF-8 文件。');
    const raw=(await file.text()).replace(/^\uFEFF/,'');
    if(P.state()!==s||!root.isConnected||!root.contains(f))return;
    if(!r('consent')||r('format')!==format||f.elements.file.files[0]!==file)return warn('导入内容已更改，请重新确认当前文件和许可。');
    const delim=/\.tsv$/i.test(file.name)||raw.split(/[\n\r]/)[0].includes('\t')?'\t':',';
    const {header:headers,rows:body}=P.readSurvey(raw,delim);
    const names=arr(headers).map(normalized),tx=names.indexOf('text'),sr=names.indexOf('source');
    if(tx<0||new Set(names).size!==names.length)return warn('请使用不重复的列名，须包括 text，可另设 source。');
    if(body.some(row=>row.some(cell=>text(cell).trim())&&row.length!==names.length))return warn('某行的字段数不正确。请用双引号括起含分隔符或换行的文本。');
    entries=body.map(row=>[text(row[tx]).trim(),sr===-1?'':text(row[sr]).trim()]);
   }else if(format==='paste')entries=r('text').split(/\r?\n/).map(a=>[a.trim(),source]);
   else entries=[[r('text'),source]];
   if(entries.some(([t,a])=>/[\u0000\uFFFD]/.test(t+a)||/[\n\r]/.test(a)))return warn('请使用有效的 UTF-8 文本，每个来源代号须在一行内。');
   if(entries.some(([t,a])=>t.length>40000||a.length>120))return warn('每条摘录最多 40,000 个字符，每个来源代号最多 120 个字符。');
   const known=new Set(v.excerpts.filter(x=>x.id!==existing.id).map(x=>JSON.stringify([x.text,x.source])));
   const fresh=[];
   for(const [a,b] of entries){
    const key=JSON.stringify([a,b]);
    if(!a||known.has(key)) continue;
    known.add(key);
    fresh.push({id:id(),text:a,source:b,permission:format==='single'&&r('permission')==='quote'?'quote':'private',memo:'',a:null,b:null});
   }
   if(!fresh.length)return warn('未发现新文本。请检查是否为空或与已有内容完全相同。');
   if(existing.id){
    const changed=existing.text!==fresh[0].text||existing.source!==fresh[0].source;
    if(changed&&fresh[0].permission==='quote'&&!confirm('现有引用许可是否涵盖修改后的文本和来源？如需复核许可，请选择取消。'))return;
    if(changed&&(existing.a||existing.b||existing.memo||existing.memoa||existing.memob||existing.drafta||existing.draftb)&&!confirm('修改文本或来源将清除双方对本摘录的审阅结果及全部备忘录。是否继续？'))return;
    if(changed)Object.assign(existing,fresh[0],{id:existing.id,drafta:null,draftb:null,previousa:null,previousb:null,memoa:'',memob:''});
    else existing.permission=fresh[0].permission;
    state.edit={};P.save('已修改摘录或引用权限');openExcerpt(existing.id);return;
   }
   if(v.excerpts.length+fresh.length>5000)return warn('一个项目最多可包含 5,000 条摘录。');
   v.excerpts.push(...fresh);state.selected=fresh[0].id;
   const skipped=entries.length-fresh.length;
   save('已添加 '+fresh.length+' 条摘录',`已添加 ${fresh.length} 条，跳过 ${skipped} 行空白或重复内容。`);
 }
 root.oninput=({target:t})=>{
   if(t.form?.dataset.vForm==='excerpt'&&t.name!=='consent'){
     t.form.elements.consent.checked=false;
     if(['format','text','source','file'].includes(t.name))t.form.elements.permission.value='private';
   }
   if(t.name==='find'){
    state.search=t.value;state.page=0;
    if(!matches().some(v=>v.id===state.selected))state.selected=matches()[0]?.id;
    refreshList();
   }
   if(t.name==='memo'||t.name==='code'){
    const e=byId(v.excerpts,state.selected),r=state.role;
    if(!e)return;
    if(t.name==='memo')e['memo'+r]=t.value;
    else {
     if(Array.isArray(e[r]))e['previous'+r]=e[r];
     e['draft'+r]=new FormData(t.form).getAll('code');e[r]=null;
     t.form.querySelector('[data-v-act="undo"]').hidden=!Array.isArray(e['previous'+r]);
     root.querySelector('#v-desk details')?.remove();
     root.querySelector('#v-saved-status').textContent='草稿';
     root.querySelector('#v-list').innerHTML=list();
    }
    P.save();
   }
   if(t.name==='joint'){
    const entry=byId(v.excerpts,t.dataset.vId);
    if(entry){entry.memo=t.value;P.save();}
   }
 };
 root.onchange=({target:t})=>{
   if(t.name==='format'){
    root.querySelector('[data-v-file]').hidden=t.value!=='csv';
    root.querySelector('[data-v-text]').hidden=t.value==='csv';
    root.querySelector('[data-v-source]').hidden=t.value==='csv';
    root.querySelector('[data-v-permission]').hidden=t.value!=='single';
    root.querySelector('[data-v-bulk]').hidden=t.value==='single';
   }
   if(t.name==='role'||t.name==='filter'){
    state[t.name]=t.value;state.page=0;
    if(t.name==='filter'||!matches().some(v=>v.id===state.selected))state.selected=matches()[0]?.id;
    refreshList();
   }
 };
 root.onsubmit=async e=>{
   e.preventDefault();const f=e.target,r=k=>read(f,k),kind=f.dataset.vForm;
   if(kind==='excerpt'){
    const btn=f.querySelector('button[type="submit"]');btn.disabled=true;
    try{await importExcerpts(f);}
    catch(err){if(P.state()===s)warn(err.message||'请检查导入文件。');}
    finally{btn.disabled=false;}
   }
   if(kind==='code'){
    const name=r('name'),theme=r('theme'),definition=r('definition'),old=state.code;
    if(!name||!theme||!definition)return warn('请填写全部三个字段。');
    if(v.codes.some(c=>c.id!==old.id&&c.theme!==theme&&normalized(c.theme)===normalized(theme)))return warn('请从列表中选择已有主题，保持大小写一致。');
    if(v.codes.some(c=>c.id!==old.id&&normalized(c.name)===normalized(name)))return warn('请使用不重复的编码名称。');
    if(name===old.name&&theme===old.theme&&definition===old.definition){state.code={};draw();return;}
    if(!okChange())return;
    reviseLinks(old,theme);
    if(old.id)Object.assign(old,{name,theme,definition});else v.codes.push({id:id(),name,theme,definition});
    clearReviews();state.code={};save('已修改质性编码手册','编码已保存。');
   }
   if(kind==='assignment'){
    const item=byId(v.excerpts,state.selected),r=state.role;
    if(!item)return;
    const keys=new FormData(f).getAll('code').filter(k=>byId(v.codes,k));
    if(!keys.length&&!confirm('确定已审阅本段且没有适用的编码吗？'))return;
    item[r]=keys;item['draft'+r]=null;item['previous'+r]=null;
    if(state.filter!=='all'&&!matches().includes(item))state.selected=matches()[0]?.id;
    save('已确认 '+roles[r]+' 的审阅结果','已确认审阅结果。');
   }
   if(kind==='bridge'){
     if(!r('reflection')||!link(r('finding')))return warn('请选择现有研究发现并记录解读。');
     if(!themes(v).some(t=>t.union&&t.theme===r('theme')))return warn('请选择具有已确认匹配摘录的现有主题。');
     const item={detached:false,findingRevision:revision(link(r('finding'))),theme:r('theme'),relation:r('relation'),reflection:r('reflection'),finding:r('finding')};
     if(state.bridge.id)Object.assign(state.bridge,item);else v.bridges.unshift({id:id(),...item});
     state.bridge={};save('已将主题与研究发现关联','已记录解读。');
   }
 };
 root.onclick=e=>{
   const btn=e.target.closest('[data-v-act]');if(!btn)return;
   const {vAct:act,vKey:k}=btn.dataset;
   if(act==='tab'||act==='cancel'){
    if(act==='tab')state.tab=k;
    state.edit={};state.code={};state.bridge={};draw();return;
   }
   if(act==='undo'){
    const e=byId(v.excerpts,state.selected),r=state.role;
    if(!e||!Array.isArray(e['previous'+r]))return;
    e[r]=e['previous'+r];e['draft'+r]=null;e['previous'+r]=null;
    P.save('已恢复已确认的编码选择');refreshList();return;
   }
   if(act==='earlier'||act==='later'){state.reviewPage=reviewPos()+(act==='later'?1:-1);draw();root.querySelector('.v-shell>section:last-child')?.scrollIntoView({block:'start'});return;}
   if(act==='template')return csv('Excerpt-template',[['text','source']]);
   if(act==='notebook')return P.go('notebook');
   if(act==='prev'||act==='next'){
    state.page+=act==='prev'?-1:1;
    root.querySelector('#v-list').innerHTML=list();return;
   }
   if(act==='select'){
    state.selected=k;refreshList();
    if(matchMedia('(max-width:850px)').matches)root.querySelector('#v-desk').scrollIntoView({block:'nearest'});
    return;
   }
   if(act==='open')return openExcerpt(k);
   if(act.startsWith('edit-')||act.startsWith('remove-')){
    const [op,kind]=act.split('-'),key=kind==='excerpt'?'edit':kind,group=kind+'s';
    const item=byId(v[group],k);if(!item)return;
    if(op==='edit'){
     state[key]=item;
     state.tab=kind==='excerpt'?'import':kind==='code'?'codes':'display';
     draw();root.querySelector('form :is(input,textarea,select)')?.focus();return;
    }
    if(!confirm('要从项目中删除这项'+({bridge:'关联',code:'编码',excerpt:'摘录'}[kind]||'记录')+'吗？'))return;
    if(kind==='code'){
     if(!okChange())return;
     reviseLinks(item,null);
     clearReviews();
     for(const x of v.excerpts) for(const r of ['a','b']){
      const draft=x['draft'+r];if(Array.isArray(draft))x['draft'+r]=draft.filter(a=>a!==k);
     }
    }
    v[group]=v[group].filter(x=>x.id!==k);state[key]={};
    if(kind==='excerpt')state.selected=matches()[0]?.id;
    save('已删除'+({bridge:'关联',code:'编码',excerpt:'摘录'}[kind]||'条目'));return;
   }
   if(act==='quotes'){
    if(state.edit.id)return warn('导出引文前，请保存或取消当前的摘录编辑。');
    const quotes=v.excerpts.filter(x=>x.permission==='quote');
    if(!quotes.length)return;
    if(!confirm(`要将 ${quotes.length} 条摘录原文导出为纯文本 CSV 吗？请逐一确认授权范围。导出文件不含来源代号、备忘录或仅限内部使用的段落。`))return;
    csv('Authorized-quotations',[['引文'],...quotes.map(x=>[x.text])]);return;
   }
   if(act.startsWith('export-')){
    if(!confirm('是否在本地下载 CSV？分享前请检查敏感标签、小样本计数及书面记录。'))return;
    if(act==='export-codes')csv('Qualitative-codebook',[['编码','主题','定义'],...v.codes.map(x=>[x.name,x.theme,x.definition])]);
    if(act==='export-agreement')csv('Coding-agreement',[['编码','配对数','双方选中','仅 A 选中','仅 B 选中','均未选中','实际一致率','κ'],...kappas(v).rows.map(x=>[x.code.name,x.n,x.yy,x.yn,x.ny,x.nn,x.obs,x.k===null?'未定义':x.k])]);
    if(act==='export-themes')csv('Theme-counts',[['主题','编码数','A 确认出现','B 确认出现','双方确认出现','至少一方确认出现','A 已审阅','B 已审阅','摘录总数'],...themes(v).map(g=>[g.theme,g.codes.length,g.a,g.b,g.both,g.union,count('a'),count('b'),v.excerpts.length])]);
    if(act==='export-bridges'){
     const groups=new Map(themes(v).map(g=>[g.theme,g.union]));
     csv('Joint-display',[['主题','至少一方确认出现的摘录数','研究发现标题','关联类型','解读','关联状态'],...v.bridges.map(l=>{
       const n=l.detached?undefined:groups.get(l.theme);
       return [l.theme,n??'不可用',link(l.finding)?.title||'不可用',rels[l.relation],l.reflection,n&&!linkIssue(l)?'已关联':'待复核'];
     })]);
    }
   }
 };
 draw();
}
P.register('design',design);
P.register('voices',voices);
})();
