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
const toolbar = (tags,which) => `<nav class="v-tabs" aria-label="Section">${Object.entries(tags).map(([k,v])=>`<button data-v-act="tab" data-v-key="${k}"${which===k?' aria-current="page"':''}>${h(v)}</button>`).join('')}</nav>`;
const warn = msg => { P.toast(msg,'error'); };
const csv = (name,rows) => P.download(name+'.csv','\uFEFF'+P.csv(rows),'text/csv;charset=utf-8');
const read = (form,key) => text(new FormData(form).get(key)).trim();
const actions = (what,k) => `<div class="row">${b('edit-'+what,'Edit',k)}${b('remove-'+what,'Remove',k,'ghost')}</div>`;
const byId = (xs,k) => xs.find(v=>v.id===k);
const normalized = v => text(v).trim().normalize('NFC').toLowerCase();
const stages = {priorities:'Priorities',design:'Study design',recruitment:'Recruitment',analysis:'Interpretation',release:'Sharing results'};
const status = {open:'Open',agreed:'Agreed',deferred:'Deferred'};
const types = {multi:'Select all that apply',single:'Choose one',text:'Free text',scale:'1–5 rating'};
const plans = [
  ['partnership','Shared decisions','Which decisions can trans partners lead or veto? Describe how disagreement will be handled.'],
  ['impact','Community priorities','Who asked for this work, who may be missing, and which change would be useful locally?'],
  ['resources','Compensation & access','Plan payment, authorship, interpretation, disability access and safe participation.'],
  ['privacy','Permission & data stewardship','Who can see records? Cover optional questions, withdrawal, quote review and deletion.'],
  ['returnPlan','Return of findings','Specify audience, accessible format, languages, review date and a way to challenge conclusions.']
];
const snippets = [
  ['Name or identifier',/\b(?:real|legal|birth|previous|dead)\s*name\b|\u66fe\u7528\u540d|\u539f\u540d/i,'Consider a participant-generated code if linkage is essential.'],
  ['Fixed categories',/\b(?:both|opposite|two|either)\s+(?:gender|sex)(?:es|s)?\b|\u7537\u6216\u5973/i,'Check whether the available choices include everyone the study invites.'],
  ['Value judgment',/\b(?:normal|real|natural)\s+(?:men|women|male|female|gender|man|woman|people)\b|\u6b63\u5e38\u4eba/i,'Name the actual comparison group and the construct you need.'],
  ['Broad proxy',/\b(?:biological|genetic|natal)\s+(?:sex|male|female|men|women)\b|\u751f\u7406\u6027\u522b/i,'Ask for a specific relevant characteristic only when necessary. Separate it from identity.'],
  ['Transition assumptions',/\b(?:pre[- ]?op|post[- ]?op|sex change|completed transition|fully transitioned)\b|\u5b8c\u6210\u53d8\u6027/i,'Consider a specific optional experience, if relevant, without assuming a common pathway.'],
  ['Label as noun',/\b(?:transgenders|a transgender)\b(?!\s+(?:person|woman|man|participant|individual|youth|child|adult|student|patient)\b)/i,'Use the participant’s own term. In researcher text, check how the adjective is used.'],
  ['Compelled disclosure',/\b(?:must (?:answer|disclose|select)|mandatory|compulsory)\b|\u5fc5\u586b/i,'Explain how to skip an item without offering a reason.'],
  ['Sensitive history',/\b(?:assigned (?:at birth|male|female)|sex at birth|hormone|surgery|diagnosis)\b|\u51fa\u751f\u6307\u5b9a\u6027\u522b|\u6fc0\u7d20|\u624b\u672f/i,'Record the research purpose, access conditions and retention period.']
];
function scanLanguage(str){
  return snippets.filter(([,re])=>re.test(str)).map(([t,re,msg])=>[t,re.exec(str)[0],msg]);
}
function issuesHtml(str) {
  let found = scanLanguage(str);
  if(!str.trim()) return '';
  if(!found.length) return note('No prompts from the current word list. Invite community review of context and local usage.');
  return found.map(([t,a,v])=>`<article class="v-flag"><strong>${h(t)}</strong> <mark>${h(a)}</mark><p>${h(v)}</p></article>`).join('');
}
function questionnaire(s,d) {
  const prompts=d.items.map((q,i)=>{
    let mode=types[q.type]||types.text;
    let choices=q.type==='scale'?Array.from({length:5},(_,j)=>`○ ${j+1}${j===0||j===4?' · '+h(arr(q.choices)[j?1:0]):''}`):
      ['multi','single'].includes(q.type)?arr(q.choices).map(v=>(q.type==='multi'?'□ ':'○ ')+h(v)):[];
    if(q.allowWrite && ['multi','single'].includes(q.type)) choices.push((q.type==='multi'?'□ ':'○ ')+'I use my own words _______________________________');
    return `<section><h2>${i+1}. ${h(q.label)}</h2><p>${mode} · Optional</p>${choices.map(x=>`<div>${x}</div>`).join('')||'<div>__________________________________________________</div>'}<div>□ Prefer not to answer</div></section>`;
  }).join('');
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'"><title>${h(s.title)} · Questionnaire</title><style>body{max-width:42rem;margin:2rem auto;padding:0 1rem;font:1rem/1.55 'Segoe UI',sans-serif;color:#142e4e;overflow-wrap:anywhere}header{border-top:5px solid #94d8f8;border-bottom:4px solid #efbfd1}h1{font-family:Georgia,serif}h2{font-size:1.1rem;margin:.4rem 0}p{color:#465d75;margin:.5rem 0}section{padding:1em 0;break-inside:avoid;border-bottom:1px solid #ccdbe6}section div{padding:4px 0}footer{margin-top:1.5em;font-size:.8rem}</style></head><body><header><h1>${h(s.title)}</h1><p>Every question is optional. You may leave it blank or choose “Prefer not to answer” on its own. Please use your own terms. Do not include names or contact details.</p></header>${prompts}<footer>Zhang Chengmeng's Laboratory · Printable questionnaire for review · No online data collection</footer></body></html>`;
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
 const tabs={plan:'Partnership plan',decisions:'Decision record',items:'Survey builder',review:'Language review'};
 function plan(){
   return `<div class="v-duo"><section class="card v-stack">
   ${heading('Community partnership','Record commitments with the people shaping this work. Use roles in place of names.')}
   ${plans.map(([k,t,p],i)=>`<label class="field v-plan"><span><span class="v-number">0${i+1}</span>${t}</span>${area(k,d[k],p,3,'data-v-plan="1"')}</label>`).join('')}
   <div class="row">${b('tab','Record a decision','decisions','primary','arrow-right')}${b('plan','Download plan','','','download')}</div>
   </section><aside class="v-stack">
    <article class="card v-accent v-stack"><div class="v-kicker">PARTNER REVIEW</div><h3>Who can change the study?</h3><p>Bring a specific choice to a community partner before recruiting. Document what changed and where opinions differ.</p>
    <div class="v-progress"><span id="v-meter"></span></div><div id="v-progress-label" class="small" aria-live="polite"></div>
    ${b('tab','Open decision record','decisions','','arrow-right')}</article>
    <article class="card v-stack">${heading('Before you ask')}<p>Separate identity, pronouns and health experiences. Ask only what the research needs. Let people choose more than one term or use their own words.</p>${b('tab','Build survey','items','','plus')}${b('tab','Review wording','review')}</article>
   </aside></div>`;
 }
 function progress() {
  const count=plans.filter(([k])=>text(d[k]).trim()).length;
  root.querySelector('#v-meter').style.width=(100*count/plans.length)+'%';
  root.querySelector('#v-progress-label').textContent=`${count} of ${plans.length} topics documented · ${d.decisions.length} decisions`;
 }
 function decisions(){
   let e=state.decision;
   return `<div class="v-duo v-reverse"><form class="card v-stack" data-v-form="decision">
   ${heading(e.id?'Edit decision':'Record a decision','Use a paraphrase approved for the project.')}
   ${field('Stage',`<select name="stage">${opt(stages,e.stage)}</select>`)}
   ${field('Partner input',area('input',e.input,'Priority or concern',4,'required'))}
   ${field('Action or next step',area('action',e.action,'Response, responsibility and review date',3,'required'))}
   ${field('Status',`<select name="status">${opt(status,e.status)}</select>`)}
   <div class="row">${submit(e.id?'Save decision':'Add decision')}${e.id?b('cancel','Cancel'):''}</div></form>
   <section class="card v-stack">${heading('Decision record',`${d.decisions.length} entries · ${d.decisions.filter(v=>v.status==='open').length} open`,d.decisions.length?b('plan','Export record','','','download'):'')}
   ${d.decisions.map(e=>`<article class="v-block"><div class="between">${tag(stages[e.stage])}${tag(status[e.status],e.status==='open')}</div><p class="v-copy">${h(e.input)}</p><div class="v-response">${h(e.action)}</div>${actions('decision',e.id)}</article>`).join('')||empty('A record of decisions','Add a decision at any stage, from setting priorities to sharing findings. Unresolved choices can stay open.')}</section></div>`;
 }
 function items(){
   const q=state.item;
   return `<div class="v-duo v-reverse">
   <form data-v-form="item" class="card v-stack">
   ${heading(q.id?'Edit question':'Add a question','Every item can be skipped. “Prefer not to answer” is always distinct from a blank.')}
   ${field('Question',area('label',q.label,'Use plain, participant-facing language',3,'required'))}
   ${field('Response format',`<select name="type">${opt(types,q.type)}</select>`)}
   <div data-v-choices class="v-stack">
   ${field('<span id="v-choice-label">Choices</span>',area('choices',arr(q.choices).join('\n'),'One option per line',4))}
   <div data-v-write>${check('allowWrite','yes','Include a self-description line',q.allowWrite)}</div>
   </div>
   ${check('sensitive','yes','Sensitive or identifying information',q.sensitive)}
   ${field('Reason for asking',area('purpose',q.purpose,'Required for sensitive questions',2),'Included in the research codebook only.')}
   <div class="row">${submit(q.id?'Save question':'Add question')}${q.id?b('cancel','Cancel'):''}</div></form>
   <section class="card v-stack">
   ${heading('Instrument preview',`${d.items.length} questions · Printable draft`)}
   ${d.items.length?`<div class="row">${b('print','Survey HTML','','primary','download')}${b('codebook','Codebook CSV','','','download')}</div>`:''}
   ${d.items.map((v,i)=>`<article class="v-block">
   <div class="row">${tag(types[v.type]||types.text)}${v.sensitive?tag('Sensitive',true):''}</div><strong>${i+1}. ${h(v.label)}</strong>
   <div class="v-options">${v.type==='text'?'Your own words':v.type==='scale'?`1 · ${h(arr(v.choices)[0])} &nbsp; — &nbsp; 5 · ${h(arr(v.choices)[1])}`:arr(v.choices).map(v=>`<span>${h(v)}</span>`).join('')+(v.allowWrite?'<span>I use my own words</span>':'')}<span>Prefer not to answer</span></div>
   <div class="between">${actions('item',v.id)}<div class="row">${i?b('up','Move up',v.id,'ghost'):''}${i<d.items.length-1?b('down','Move down',v.id,'ghost'):''}</div></div>
   </article>`).join('')||empty('Start with an optional item','Choose a format, add the language your partners use and invite feedback before fielding.')}
   ${d.items.length?b('tab','Review wording','review','','arrow-right'):''}</section></div>`;
 }
 function showItemOptions(){
   const form=root.querySelector('[data-v-form="item"]'), type=read(form,'type');
   form.querySelector('[data-v-choices]').hidden=type==='text';
   form.querySelector('[data-v-write]').hidden=type==='scale';
   form.querySelector('#v-choice-label').textContent=type==='scale'?'Labels for 1 and 5, one per line':'Choices, one per line';
   form.elements.choices.required=type!=='text'; form.elements.purpose.required=form.elements.sensitive.checked;
 }
 function review(){
   const all=d.items.map(q=>[q,[q.label,...arr(q.choices)].join('\n')]).filter(([,s])=>scanLanguage(s).length);
   return `<div class="v-pair">
   <section class="card v-stack">${heading('Review a draft','Check researcher-authored language. Words used by participants belong to them.')}
   ${field('Study wording',area('prose',state.prose,'Paste a consent paragraph or recruitment text',7),'Local scratchpad. Excluded from the project file.')}
   <div class="v-stack" id="v-flags">${issuesHtml(state.prose)}</div>
   ${note('These prompts use a short fixed vocabulary, mainly in English. Context, translations and community preferences need human review.')}</section>
   <section class="card v-stack">${heading('Survey prompts',`${all.length} of ${d.items.length} questions matched a review term.`)}
   ${all.map(([q,t])=>`<article class="v-block"><strong>${h(q.label)}</strong>${issuesHtml(t)}${b('edit-item','Review question',q.id)}</article>`).join('')||empty('No prompts to review','Use the survey builder to add questions and choices.')}
   ${b('tab','Open builder','items','','arrow-right')}</section>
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
    if(!r('action')||!r('input'))return warn('Add partner input and an action.');
    const rec={id:state.decision.id||id(),input:r('input'),action:r('action'),stage:r('stage'),status:r('status')};
    if(state.decision.id)Object.assign(state.decision,rec);else d.decisions.unshift(rec);
    state.decision={};save('Updated partnership decision','Decision recorded.');
  }else if(type==='item'){
    const k=r('type'),choices=k==='text'?[]:r('choices').split(/\r?\n/).map(v=>v.trim()).filter(Boolean);
    if(!r('label'))return warn('Write a question.');
    if(k!=='text'&&choices.length<2)return warn('Provide at least two labels on separate lines.');
    if(k==='scale'&&choices.length!==2)return warn('Use exactly two labels for the scale endpoints.');
    const unique=new Set(choices.map(normalized));
    if(unique.size!==choices.length||unique.has('prefer not to answer')||unique.has('i use my own words'))return warn('Use distinct labels. Skip and self-description options are built in.');
    if(r('sensitive')&&!r('purpose'))return warn('Add a reason for asking this sensitive question.');
    const rec={id:state.item.id||id(),label:r('label'),type:k,choices,allowWrite:['multi','single'].includes(k)&&!!r('allowWrite'),sensitive:!!r('sensitive'),purpose:r('purpose')};
    if(state.item.id)Object.assign(state.item,rec);else d.items.push(rec);
    state.item={type:'multi',allowWrite:true};save('Updated survey instrument','Question saved.');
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
    if(!confirm('Remove this entry from the project?'))return;
    const which=act.slice(7);d[which+'s']=d[which+'s'].filter(v=>v.id!==k);
    state[which]=which==='item'?{type:'multi',allowWrite:true}:{};save('Removed '+which);return;
  }
  if(act==='up'||act==='down'){
   const at=d.items.findIndex(v=>v.id===k),to=at+(act==='up'?-1:1);
   if(d.items[to]){[d.items[at],d.items[to]]=[d.items[to],d.items[at]];save('Reordered survey questions');}return;
  }
  if(act==='plan'){
    if(!d.decisions.length&&!plans.some(([k])=>text(d[k]).trim()))return warn('Add a commitment or decision first.');
    if(!confirm('This download includes project details and all partner notes. Review permissions before sharing. Continue?'))return;
    const out=[s.title,s.question,...plans.map(([k,t])=>t+'\n'+(d[k]||'Unrecorded')),'Decision record',...d.decisions.map(v=>[stages[v.stage]+' · '+status[v.status],v.input,v.action].join('\n'))];
    return P.download('Partnership-plan.txt',out.join('\n\n'));
  }
  if(act==='print')return P.download('Survey-draft.html',questionnaire(s,d),'text/html;charset=utf-8');
  if(act==='codebook')return csv('Survey-codebook',[['order','item_id','prompt','format','choices_json','self_description','optional','decline_label','sensitive','purpose'],...d.items.map((v,i)=>[i+1,v.id,v.label,v.type,JSON.stringify(v.choices),v.type==='text'||v.allowWrite?'yes':'no','yes','Prefer not to answer',v.sensitive?'yes':'no',v.purpose])]);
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
  const name=text(c.theme).trim()||'Unassigned theme';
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
const rels={support:'Convergence',extend:'Complementarity',challenge:'Divergence',unclear:'Unresolved'};
const roles={a:'Coder A',b:'Coder B'};
function voices(root,s) {
 const v=setup(s,'voices'),state={tab:v.excerpts.length?'coding':'import',code:{},bridge:{},edit:{},role:'a',selected:v.excerpts[0]?.id,filter:'all',search:'',page:0};
 const tabs={import:'Excerpts',codes:'Codebook',coding:'Coding desk',audit:'Agreement',display:'Joint display'};
 const isPaired=e=>Array.isArray(e.a)&&Array.isArray(e.b);
 const differs=e=>isPaired(e)&&v.codes.some(c=>e.a.includes(c.id)!==e.b.includes(c.id));
 const reviewPos=()=>Math.max(0,Number(state.reviewPage)||0);
 const label=e=>text(e.source)||'Excerpt '+(v.excerpts.indexOf(e)+1);
 const save=(msg,toast)=>{P.save(msg);draw();if(toast)P.toast(toast);};
 const count=r=>v.excerpts.filter(e=>Array.isArray(e[r])).length;
 const link=k=>byId(valid(s.notes),k);
 const revision=n=>n?.updated||n?.created||'';
 const linkIssue=l=>{
   const n=link(l.finding);
   if(!n)return 'The original finding is unavailable.';
   if(arr(n.refs).some(ref=>!arr(s.library).some(a=>a.id===ref&&a.status==='included')))return 'A cited study is missing or no longer included.';
   if(!n.reviewed)return 'The finding is awaiting review in the notebook.';
   if(l.findingRevision!==undefined&&l.findingRevision!==revision(n))return 'The finding has changed. Check the interpretation and save the link again.';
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
 if(invalid){P.save('Withdrew invalid coding assignments');warn('Invalid or obsolete coding assignments were excluded. Review the pending excerpts.');}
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
    ${heading(e.id?'Edit excerpt':'Add excerpts','Use material authorized for this analysis. Remove names, locations and rare details before import.')}
    ${!e.id?`<div class="v-method">
      ${field('Input format',`<select name="format">${opt({single:'One excerpt',paste:'One excerpt per line',csv:'CSV or TSV file'},'single')}</select>`)}
      <div data-v-file hidden>${field('UTF-8 file','<input type="file" name="file" accept=".csv,.tsv,text/csv,text/tab-separated-values">','Use a text column and an optional source column for a neutral reference. Other columns are ignored.')}</div>
      </div>`:''}
    <div data-v-source>${field('Source code · optional',inp('source',e.source,'Neutral reference only','maxlength="120"'))}</div>
    <div data-v-text>${field('De-identified text',area('text',e.text,'Only the passage needed for analysis',6))}</div>
    <div data-v-permission>${field('Quotation permission',`<select name="permission">${opt({private:'Internal analysis only',quote:'Verbatim use explicitly authorized'},e.permission)}</select>`,'External quotation requires separate, specific permission. Verify this before export.')}</div>
    <div data-v-bulk hidden>${note('Bulk import sets every excerpt to internal use. Exact duplicates within a source are skipped. Up to 5,000 rows per project.')}</div>
    ${check('consent','yes','I have permission to analyze this material and have removed identifying details.')}
    <div class="row">${submit(e.id?'Save excerpt':'Add to project')}${e.id?b('cancel','Cancel'):b('template','CSV template','','ghost','download')}</div>
    </form>
    <aside class="v-stack"><section class="card v-accent v-stack">
    <div class="v-kicker">LOCAL QUALITATIVE WORK</div>
    <h3>${v.excerpts.length} excerpts</h3><p>${v.codes.length} codes · ${v.excerpts.filter(isPaired).length} reviewed by both coders</p>
    ${b('tab',v.codes.length?'Open coding desk':'Build a codebook',v.codes.length?'coding':'codes','primary','arrow-right')}
    </section><section class="card v-stack">
    ${heading('Quote permissions','Saved project files contain complete local text and memos. Keep them in protected storage.')}
    <div class="between">Internal only ${tag(v.excerpts.filter(e=>e.permission!=='quote').length)}</div>
    <div class="between">Authorized for quotation ${tag(v.excerpts.filter(e=>e.permission==='quote').length,true)}</div>
    ${v.excerpts.some(e=>e.permission==='quote')?b('quotes','Review & export quotes','','','download'):''}
    ${v.excerpts.length?b('tab','Find or edit an excerpt','coding','','arrow-right'):''}
    </section></aside></div>`;
 }
 function codes(){
  const e=state.code;
  return `<div class="v-duo v-reverse">
   <form class="card v-stack" data-v-form="code">
    ${heading(e.id?'Edit code':'Define a code','Use local terms with shared definitions.')}
    ${field('Code',inp('name',e.name,'Short label','required maxlength="120"'))}
    ${field('Theme',inp('theme',e.theme,'Broader idea','required list="v-themes" maxlength="120"'))}
    <datalist id="v-themes">${themes(v).map(g=>`<option value="${h(g.theme)}"></option>`).join('')}</datalist>
    ${field('Definition & boundaries',area('definition',e.definition,'When does this apply? What should be kept distinct?',4,'required'))}
    <div class="row">${submit(e.id?'Save code':'Add code')}${e.id?b('cancel','Cancel'):''}</div>
   </form>
   <section class="card v-stack">${heading('Shared codebook',`${v.codes.length} codes · ${themes(v).length} themes`,v.codes.length?b('export-codes','Codebook CSV','','','download'):'')}
    ${v.codes.length?note('Adding or revising a code marks prior reviews as drafts. Existing selections remain visible to the coder who made them.')+themes(v).map(g=>`<div class="v-group"><h3>${h(g.theme)}</h3>${g.codes.map(c=>`<article class="v-block"><strong>${h(c.name)}</strong><p class="v-copy">${h(c.definition)}</p>${actions('code',c.id)}</article>`).join('')}</div>`).join(''):empty('Start a shared vocabulary','Create codes before either reader starts. A theme may contain multiple codes.')}
    ${v.codes.length?b('tab','Open coding desk','coding','','arrow-right'):''}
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
  return !(count('a')+count('b'))||confirm('This changes the shared codebook. Both coders will need to confirm their selections again. Keep the current selections as drafts and continue?');
 }
 const filterKeys={all:'All excerpts',unread:'Pending for this coder',diff:'Different code sets',quote:'Quote permitted'};
 function matches(){
   const find=normalized(state.search);
   return v.excerpts.filter(e=>(!find||normalized(text(e.source)+' '+text(e.text)).includes(find))&&(state.filter==='all'||state.filter==='unread'&&!Array.isArray(e[state.role])||state.filter==='diff'&&differs(e)||state.filter==='quote'&&e.permission==='quote'));
 }
 function list(){
   let match=matches(),page=Math.min(Math.max(0,state.page),Math.max(0,Math.ceil(match.length/10)-1));
   state.page=page;
   return `<div class="between small muted"><span>${match.length} matching</span>${match.length>10?`<div class="row">${page>0?b('prev','Back','','ghost'):''}${page*10+10<match.length?b('next','More','','ghost'):''}</div>`:''}</div>
    <div class="v-list">${match.slice(page*10,page*10+10).map(e=>`<button data-v-act="select" data-v-key="${h(e.id)}" type="button"${e.id===state.selected?' aria-current="true"':''}><strong>${h(label(e))}</strong><span>${h(text(e.text).slice(0,100))}</span><small>${Array.isArray(e[state.role])?'Reviewed':'Pending'}</small></button>`).join('')||'<p class="muted">No matching excerpts.</p>'}</div>`;
 }
 function desk(){
   const e=byId(v.excerpts,state.selected);
   if(!e||!matches().includes(e))return empty('Choose an excerpt','Select a matching passage to review it.');
   const r=state.role, applied=Array.isArray(e[r])?e[r]:arr(e['draft'+r]);
   return `<article class="card v-stack">
    <div class="between">${tag(e.permission==='quote'?'Quote permitted':'Internal only',e.permission==='quote')}${actions('excerpt',e.id)}</div>
    <div class="v-block"><strong>${h(label(e))}</strong><div class="v-excerpt" dir="auto">${h(e.text)}</div></div>
    ${v.codes.length?`<form class="v-stack" data-v-form="assignment">
     ${heading(roles[r],Array.isArray(e[r])?'Review saved. Changes return this record to draft.':'Select all applicable codes or confirm that none apply.',b('tab','Manage codes','codes','ghost'))}
     <div class="v-tags">${v.codes.map(c=>check('code',c.id,`<strong>${h(c.name)}</strong><small>${h(c.theme)} · ${h(c.definition)}</small>`,applied.includes(c.id))).join('')}</div>
     ${field('Coder memo · internal',area('memo',e['memo'+r],'Context, counterexamples or uncertainty',3),'Memo edits are kept with this excerpt for the active coder.')}
     <div class="between"><span id="v-saved-status" class="small muted">${Array.isArray(e[r])?'Reviewed':'Draft'}</span><button type="button" data-v-act="undo"${Array.isArray(e['previous'+r])?'':' hidden'}>Undo selection changes</button><button type="submit" class="primary">${icon('circle-check')}Confirm review</button></div>
    </form>${isPaired(e)?`<details class="v-block"><summary>Shared interpretation memo</summary>${field('Interpretation memo',area('joint',e.memo,'Reflect on both readings. Keep both assignments intact.',3,`data-v-id="${h(e.id)}"`))}</details>`:''}`:`<div class="row">${b('tab','Add a code','codes','primary','plus')}</div>`}
   </article>`;
 }
 function coding(){
   if(!v.excerpts.length)return `<section class="card v-stack">${empty('Add your first excerpt','Import authorized, de-identified excerpts to start coding.')}<div class="row">${b('tab','Import excerpts','import','primary','plus')}</div></section>`;
   return `<div class="v-duo v-reverse"><section class="card v-stack">
   ${field('Active reviewer',`<select name="role">${opt(roles,state.role)}</select>`,'Other selections are hidden here. Roles share a project file.')}
   ${field('Filter',`<select name="filter">${opt(filterKeys,state.filter)}</select>`)}
   ${inp('find',state.search,'Find text or source','aria-label="Find text or source"')}
   <div id="v-list">${list()}</div></section><div id="v-desk">${desk()}</div></div>`;
 }
 function refreshList(){
   root.querySelector('#v-list').innerHTML=list();
   root.querySelector('#v-desk').innerHTML=desk();
 }
 function fmtK(k){return k===null?'Undefined':k.toFixed(3);}
 const agreeHeader=['Code','Both','A only','B only','Neither','Observed','κ'];
 function agreement(){
   const {both,rows}=kappas(v),diff=both.filter(differs);
   const page=Math.max(0,Math.min(reviewPos(),Math.ceil(diff.length/30)-1));state.reviewPage=page;
   return `<section class="card v-stack">${heading('Paired coding',`A reviewed ${count('a')} · B reviewed ${count('b')} · ${both.length} paired excerpts`,both.length?b('export-agreement','Agreement CSV','','','download'):'')}
   ${both.length?`<div class="v-statline">${tag((both.length-diff.length)+' identical sets')}${tag(diff.length+' different sets',true)}${tag((v.excerpts.length-both.length)+' incomplete')}</div>
   <div class="table-wrap"><table><thead><tr>${agreeHeader.map(k=>`<th>${k}</th>`).join('')}</tr></thead><tbody>${rows.map(x=>`<tr><td>${h(x.code.name)}</td><td>${x.yy}</td><td>${x.yn}</td><td>${x.ny}</td><td>${x.nn}</td><td>${(100*x.obs).toFixed(1)}%</td><td>${fmtK(x.k)}</td></tr>`).join('')}</tbody></table></div>
    <p class="v-help">Each code is assessed separately as present or absent. Cohen’s κ = (observed − expected) / (1 − expected), using the two coders’ marginal rates. It is undefined when chance agreement is 1. Pairing requires confirmation from both readers.</p>`:
   empty('Two confirmed reviews are needed','Confirm the same excerpt once as A and once as B. A confirmed empty code set counts as an explicit negative review.')}
   <div class="row">${b('tab','Return to coding','coding','','arrow-right')}</div>
   </section>
   ${diff.length?`<section class="card v-stack">${heading('Resolve or retain disagreements','Open a row to inspect both readings. Preserve differences that matter.')}
   ${diff.slice(page*30,page*30+30).map(e=>`<details class="v-block"><summary>${h(label(e))}</summary>${['a','b'].map(r=>`<p><strong>${roles[r]}</strong> · ${h(v.codes.filter(c=>e[r].includes(c.id)).map(c=>c.name).join(', ')||'No codes')}</p><p class="v-copy">${h(e['memo'+r])}</p>`).join('')}${field('Interpretation memo',area('joint',e.memo,'What explains these readings? Keep both assignments intact.',3,`data-v-id="${h(e.id)}"`))}${b('open','Revisit excerpt',e.id)}</details>`).join('')}
   ${diff.length>30?`<div class="between"><span>${page*30+1}–${Math.min(diff.length,(page+1)*30)} of ${diff.length} differences</span><div class="row">${page?b('earlier','Previous differences'):''}${diff.length>(page+1)*30?b('later','Next differences'):''}</div></div>`:''}
   </section>`:''}`;
 }
 function display(){
   const g=themes(v), e=state.bridge, notes=valid(s.notes);
   return `<section class="card v-stack">${heading('Theme map','Each excerpt counts once per theme, even when multiple codes apply.',g.length?b('export-themes','Theme CSV','','','download'):'')}
   ${g.length?`<div class="table-wrap"><table><thead><tr><th>Theme</th><th>Codes</th><th>A</th><th>B</th><th>Both</th><th>Either</th></tr></thead><tbody>
   ${g.map(x=>`<tr><td>${h(x.theme)}</td><td>${x.codes.length}</td><td>${x.a}</td><td>${x.b}</td><td>${x.both}</td><td>${x.union}</td></tr>`).join('')}</tbody></table></div>
   <p class="v-help">A and B count positive reviews. Either includes any confirmed positive, including singly reviewed excerpts. Counts describe excerpts, never people or population rates.</p>`:empty('Create a shared theme','Define a code with a theme, then confirm its use in an excerpt.')}</section>
   <div class="v-duo v-reverse"><section class="card v-stack">
    ${heading('Link a finding','Connect an observed theme to a quantitative or literature finding from your notebook.')}
    ${g.some(t=>t.union)&&notes.length?`<form data-v-form="bridge" class="v-stack">
    ${field('Observed theme',`<select name="theme" required>${e.id&&(e.detached||!g.some(t=>t.union&&t.theme===e.theme))?'<option value="" selected>Choose a current theme</option>':''}${g.filter(t=>t.union).map(t=>`<option value="${h(t.theme)}"${!e.detached&&e.theme===t.theme?' selected':''}>${h(t.theme)}</option>`).join('')}</select>`)}
    ${field('Finding',`<select name="finding" required>${e.id&&!link(e.finding)?'<option value="" selected>Choose a current finding</option>':''}${notes.map(n=>`<option value="${h(n.id)}"${e.finding===n.id?' selected':''}>${h(n.title)}</option>`).join('')}</select>`)}
    ${field('Relationship',`<select name="relation">${opt(rels,e.relation)}</select>`)}
    ${field('Interpretation',area('reflection',e.reflection,'Where do the accounts meet or diverge? Use an aggregate paraphrase.',4,'required'))}
    <div class="row">${submit(e.id?'Save link':'Link finding')}${e.id?b('cancel','Cancel'):''}</div></form>`:`<p class="muted">Confirm a coded excerpt and add a finding to the notebook to unlock linking.</p><div class="row">${b('tab','Coding desk','coding')}${b('notebook','Notebook')}</div>`}
   </section><section class="card v-stack">
   ${heading('Mixed-methods display','Each link is a researcher interpretation.',v.bridges.length?b('export-bridges','Joint CSV','','','download'):'')}
   ${v.bridges.map(l=>`<article class="v-block"><div class="between">${tag(rels[l.relation],l.relation==='challenge')}<strong>${h(l.theme)}</strong></div>
   <strong>${h(link(l.finding)?.title||'Finding unavailable')}</strong>
   ${link(l.finding)?`<details><summary>Finding details</summary><p class="v-copy">${h(link(l.finding).body)}</p></details>`:''}
   ${linkIssue(l)?note('Review link. '+linkIssue(l)):''}
   ${l.detached?note('Review link. The original theme was removed or merged. Select a current theme explicitly.'):g.some(t=>t.theme===l.theme&&t.union)?'':note('Review link. This theme has no confirmed positive excerpts.')}
   <p class="v-copy">${h(l.reflection)}</p>${actions('bridge',l.id)}</article>`).join('')||empty('Keep competing explanations visible','Add a link to record convergence, complexity or conflicting evidence.')}</section></div>`;
 }
 function draw(){
   root.innerHTML=`<div class="v-shell v-stack">${toolbar(tabs,state.tab)}${({import:importPage,codes,coding,audit:agreement,display})[state.tab]()}</div>`;
 }

 async function importExcerpts(f) {
   const r=k=>read(f,k);
   if(!r('consent'))return warn('Confirm permission and de-identification before adding excerpts.');
   const existing=state.edit,format=r('format')||'single',source=r('source');
   let entries=[];
   if(format==='csv'){
    const file=f.elements.file.files[0];
    if(!file)return warn('Choose a CSV or TSV file.');
    if(file.size>10000000)return warn('Use a UTF-8 file under 10 MB.');
    const raw=(await file.text()).replace(/^\uFEFF/,'');
    if(P.state()!==s||!root.isConnected||!root.contains(f))return;
    if(!r('consent')||r('format')!==format||f.elements.file.files[0]!==file)return warn('The import changed. Confirm the current file and permission again.');
    const delim=/\.tsv$/i.test(file.name)||raw.split(/[\n\r]/)[0].includes('\t')?'\t':',';
    const {header:headers,rows:body}=P.readSurvey(raw,delim);
    const names=arr(headers).map(normalized),tx=names.indexOf('text'),sr=names.indexOf('source');
    if(tx<0||new Set(names).size!==names.length)return warn('Use unique headers, including text and optionally source.');
    if(body.some(row=>row.some(cell=>text(cell).trim())&&row.length!==names.length))return warn('A row has the wrong number of fields. Quote text that contains delimiters or line breaks.');
    entries=body.map(row=>[text(row[tx]).trim(),sr===-1?'':text(row[sr]).trim()]);
   }else if(format==='paste')entries=r('text').split(/\r?\n/).map(a=>[a.trim(),source]);
   else entries=[[r('text'),source]];
   if(entries.some(([t,a])=>/[\u0000\uFFFD]/.test(t+a)||/[\n\r]/.test(a)))return warn('Use clean UTF-8 text and a single line for each source code.');
   if(entries.some(([t,a])=>t.length>40000||a.length>120))return warn('Limit each excerpt to 40,000 characters and each source code to 120.');
   const known=new Set(v.excerpts.filter(x=>x.id!==existing.id).map(x=>JSON.stringify([x.text,x.source])));
   const fresh=[];
   for(const [a,b] of entries){
    const key=JSON.stringify([a,b]);
    if(!a||known.has(key)) continue;
    known.add(key);
    fresh.push({id:id(),text:a,source:b,permission:format==='single'&&r('permission')==='quote'?'quote':'private',memo:'',a:null,b:null});
   }
   if(!fresh.length)return warn('No new text found. Check for blanks or exact duplicates.');
   if(existing.id){
    const changed=existing.text!==fresh[0].text||existing.source!==fresh[0].source;
    if(changed&&fresh[0].permission==='quote'&&!confirm('Does specific quotation permission cover this revised text and source? Cancel to review the permission.'))return;
    if(changed&&(existing.a||existing.b||existing.memo||existing.memoa||existing.memob||existing.drafta||existing.draftb)&&!confirm('Changing the text or source clears both coding reviews and all memos on this excerpt. Continue?'))return;
    if(changed)Object.assign(existing,fresh[0],{id:existing.id,drafta:null,draftb:null,previousa:null,previousb:null,memoa:'',memob:''});
    else existing.permission=fresh[0].permission;
    state.edit={};P.save('Revised excerpt or quotation permission');openExcerpt(existing.id);return;
   }
   if(v.excerpts.length+fresh.length>5000)return warn('A project can contain up to 5,000 excerpts.');
   v.excerpts.push(...fresh);state.selected=fresh[0].id;
   const skipped=entries.length-fresh.length;
   save('Added '+fresh.length+' excerpts',`Added ${fresh.length} · Skipped ${skipped} blank or duplicate rows.`);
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
     root.querySelector('#v-saved-status').textContent='Draft';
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
    catch(err){if(P.state()===s)warn(err.message||'Check your import file.');}
    finally{btn.disabled=false;}
   }
   if(kind==='code'){
    const name=r('name'),theme=r('theme'),definition=r('definition'),old=state.code;
    if(!name||!theme||!definition)return warn('Complete all three fields.');
    if(v.codes.some(c=>c.id!==old.id&&c.theme!==theme&&normalized(c.theme)===normalized(theme)))return warn('Use consistent capitalization for an existing theme. Choose it from the list.');
    if(v.codes.some(c=>c.id!==old.id&&normalized(c.name)===normalized(name)))return warn('Choose a unique code name.');
    if(name===old.name&&theme===old.theme&&definition===old.definition){state.code={};draw();return;}
    if(!okChange())return;
    reviseLinks(old,theme);
    if(old.id)Object.assign(old,{name,theme,definition});else v.codes.push({id:id(),name,theme,definition});
    clearReviews();state.code={};save('Changed qualitative codebook','Code saved.');
   }
   if(kind==='assignment'){
    const item=byId(v.excerpts,state.selected),r=state.role;
    if(!item)return;
    const keys=new FormData(f).getAll('code').filter(k=>byId(v.codes,k));
    if(!keys.length&&!confirm('Confirm that you reviewed this passage and no code applies?'))return;
    item[r]=keys;item['draft'+r]=null;item['previous'+r]=null;
    if(state.filter!=='all'&&!matches().includes(item))state.selected=matches()[0]?.id;
    save('Confirmed '+roles[r]+' review','Review confirmed.');
   }
   if(kind==='bridge'){
     if(!r('reflection')||!link(r('finding')))return warn('Choose a current finding and record your interpretation.');
     if(!themes(v).some(t=>t.union&&t.theme===r('theme')))return warn('Choose a current theme with confirmed positive excerpts.');
     const item={detached:false,findingRevision:revision(link(r('finding'))),theme:r('theme'),relation:r('relation'),reflection:r('reflection'),finding:r('finding')};
     if(state.bridge.id)Object.assign(state.bridge,item);else v.bridges.unshift({id:id(),...item});
     state.bridge={};save('Linked a theme to a finding','Interpretation recorded.');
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
    P.save('Restored confirmed coding selection');refreshList();return;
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
    if(!confirm('Remove this '+(kind==='bridge'?'link':kind)+' from the project?'))return;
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
    save('Removed qualitative '+kind);return;
   }
   if(act==='quotes'){
    if(state.edit.id)return warn('Save or cancel the current excerpt edit before exporting quotations.');
    const quotes=v.excerpts.filter(x=>x.permission==='quote');
    if(!quotes.length)return;
    if(!confirm(`Export ${quotes.length} verbatim excerpts as a plain CSV? Check that each permission covers this purpose. Source codes, memos and internal-only passages stay out.`))return;
    csv('Authorized-quotations',[['quotation'],...quotes.map(x=>[x.text])]);return;
   }
   if(act.startsWith('export-')){
    if(!confirm('Download a local CSV? Review sensitive labels, small counts and written notes before sharing.'))return;
    if(act==='export-codes')csv('Qualitative-codebook',[['code','theme','definition'],...v.codes.map(x=>[x.name,x.theme,x.definition])]);
    if(act==='export-agreement')csv('Coding-agreement',[['code','paired_n','both','a_only','b_only','neither','observed','kappa'],...kappas(v).rows.map(x=>[x.code.name,x.n,x.yy,x.yn,x.ny,x.nn,x.obs,x.k===null?'Undefined':x.k])]);
    if(act==='export-themes')csv('Theme-counts',[['theme','codes','a_positive','b_positive','both_positive','either_positive','a_reviewed','b_reviewed','total_excerpts'],...themes(v).map(g=>[g.theme,g.codes.length,g.a,g.b,g.both,g.union,count('a'),count('b'),v.excerpts.length])]);
    if(act==='export-bridges'){
     const groups=new Map(themes(v).map(g=>[g.theme,g.union]));
     csv('Joint-display',[['theme','positive_excerpts_either','finding_title','relationship','reflection','link_status'],...v.bridges.map(l=>{
       const n=l.detached?undefined:groups.get(l.theme);
       return [l.theme,n??'Unavailable',link(l.finding)?.title||'Unavailable',rels[l.relation],l.reflection,n&&!linkIssue(l)?'Linked':'Needs review'];
     })]);
    }
   }
 };
 draw();
}
P.register('design',design);
P.register('voices',voices);
})();
