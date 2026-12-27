/* Response audit. Exact self-reported responses, one row per respondent. */
(() => {
'use strict';
function readSurvey(input,separator=','){
 const str=String(input).replace(/^\uFEFF/,'');
 if(!str.trim()||str.length>10000000) throw Error('Choose a non-empty table up to 10 MB.');
 if(str.includes('\u0000')||str.includes('\uFFFD')) throw Error('Use clean UTF-8 text.');
 const rows=[];let row=[],part='',quoted=false,closed=false,touched=false,fields=0;
 const commit=()=>{row.push(part.trim());part='';closed=false;if(++fields>1500000)throw Error('Use fewer columns or rows.');};
 const line=(terminated=false)=>{if(!touched&&!(terminated&&rows[0]?.length===1))return;commit();rows.push(row);row=[];touched=false;if(rows.length>100001)throw Error('Use at most 100,000 responses.');};
 for(let i=0;i<str.length;i++){
  const c=str[i];
  if(quoted){
   if(c==='"'){if(str[i+1]==='"'){part+='"';i++;}else{quoted=false;closed=true;}}
   else part+=c;
  }else if(c===separator){touched=true;commit();}
  else if(c==='\n'||c==='\r'){line(true);if(c==='\r'&&str[i+1]==='\n')i++;}
  else if(c==='"'&&!part&&!closed){touched=true;quoted=true;}
  else if(closed&&!/\s/.test(c)||c==='"'){throw Error('Check the quoted CSV fields. Double any internal quotation marks.');}
  else{part+=c;touched=true;}
 }
 if(quoted)throw Error('A quoted field is unfinished.');
 line();
 const header=rows.shift();
 if(!header||!rows.length||header.some(x=>!x||x.length>140)||new Set(header).size!==header.length)throw Error('Use a first row of unique column names and at least one response.');
 if(rows.some(r=>r.length!==header.length))throw Error('Rows have different lengths. Check the column separator and quoting.');
 return {header,rows};
}
function calculate(values,settings) {
 const {sep,k}=settings;
 if(!sep?.trim()||sep.length>12)throw Error('Set a response separator of 1 to 12 characters.');
 if(sep!==sep.trim())throw Error('Remove leading and trailing spaces from the separator. Spaces around choices are trimmed automatically.');
 if(!Number.isInteger(k)||k<5||k>500)throw Error('Use an integer cell minimum from 5 through 500.');
 const markers=new Map();
 for(const key of ['declined','blank','notAsked']){
  for(const v of (settings[key]||'').split(/\r?\n/).map(x=>x.trim()).filter(Boolean)){
   if(markers.has(v)||v.includes(sep))throw Error('Use distinct status codes without the response separator.');
   markers.set(v,key);
  }
 }
 const missing={declined:0,blank:0,notAsked:0},counts=new Map(),pairs=new Map();
 let answered=0,multi=0,total=0,dup=false;
 const key=(a,b)=>Math.max(a,b)*1024+Math.min(a,b);
 for(const v of values){
  const raw=v.trim();
  if(!raw){missing.blank++;continue;}
  const parts=raw.split(sep).map(x=>x.trim());
  if(parts.some(x=>!x))throw Error('Empty choice between separators. Correct the input before analysis.');
  if(parts.length>1&&parts.some(t=>markers.has(t)))throw Error('A status code appears with other selections. Resolve that response at the source before counting.');
  if(markers.has(raw)){missing[markers.get(raw)]++;continue;}
  if(parts.some(x=>x.length>140||/[\n\r]/.test(x)))throw Error('Choose short response labels. Keep narrative text in the qualitative workspace.');
  const choices=[...new Set(parts)];
  if(choices.length>24)throw Error('Over 24 choices in one response. Check the delimiter.');
  if(parts.length!==choices.length)dup=true;
  answered++;multi+=Number(choices.length>1);total+=choices.length;
  const ids=[];
  for(const choice of choices){
   if(!counts.has(choice))counts.set(choice,{label:choice,n:0,id:counts.size,rows:[]});
   if(counts.size>120)throw Error('More than 120 distinct responses. Review the input for free text or identifying fields.');
   const record=counts.get(choice);record.n++;record.rows.push(answered-1);
   for(const j of ids){const t=key(record.id,j);pairs.set(t,(pairs.get(t)||0)+1);}
   ids.push(record.id);
  }
 }
 if(answered<k)throw Error('There are too few answered rows to display the audit at this minimum.');
 const eligible=values.length-missing.notAsked,flow=Object.values(missing).every(n=>n===0||n>=k);
 // Track response patterns across the complete set of released labels. With
 // three options, inclusion-exclusion can expose a tiny triple even when
 // every one- and two-option count and complement passes the threshold.
 const shown=[],groups=new Int32Array(answered),sizes=[answered];
 let withheld=false;
 // A hidden intersection must not be recoverable from two displayed margins.
 for(const c of [...counts.values()].sort((a,b)=>b.n-a.n||a.id-b.id)){
  if(Math.min(c.n,answered-c.n)<k){withheld=true;continue;}
  const safe=shown.every(p=>{
   const both=pairs.get(key(c.id,p.id))||0;
   const neither=answered-c.n-p.n+both;
   // With exactly two labels the neither cell is zero by definition among responders.
   return Math.min(both,p.n-both,c.n-both)>=k&&(neither>=k||(counts.size===2&&neither===0));
  });
  if(!safe){withheld=true;continue;}
  const splits=new Map();
  for(const row of c.rows){const group=groups[row];splits.set(group,(splits.get(group)||0)+1);}
  if([...splits].some(([g,n])=>n<k||(sizes[g]>n&&sizes[g]-n<k))){withheld=true;continue;}
  for(const [g,n] of splits){
   if(n===sizes[g])splits.set(g,g);
   else{sizes[g]-=n;splits.set(g,sizes.length);sizes.push(n);}
  }
  for(const row of c.rows)groups[row]=splits.get(groups[row]);
  shown.push(c);
 }
 const safeTotals=!withheld&&Math.min(multi,answered-multi)>=k;
 const cells=shown.map(c=>shown.map(p=>p===c?c.n:pairs.get(key(c.id,p.id))));
 const labels=shown.map((c,i)=>({alias:'R'+String(i+1).padStart(2,'0'),label:c.label,n:c.n}));
 return {answered,labels,cells,k,withheld,dup,flow,eligible:flow?eligible:null,
  submitted:flow?values.length:null,missing:flow?missing:null,
  alternative:flow&&settings.compare?eligible-missing.declined:null,
  multi:safeTotals?multi:null,total:safeTotals?total:null};
}
if(typeof module!=='undefined'&&module.exports){module.exports={readSurvey,calculate};return;}
const P=window.P,h=x=>P.esc(String(x??'')),ico=P.icon;
// Both workspaces use the same strict reader for de-identified tables.
P.readSurvey=readSurvey;
const pct=(n,d)=>d==null||n==null?'Withheld':(100*n/d).toFixed(1)+'%';
const val=x=>x==null?'Withheld':x.toLocaleString('en-US');
const button=(action,name,ic,cl='')=>`<button type="button" class="${cl}" data-ia="${action}">${ico(ic)}${h(name)}</button>`;
function brief(r){
 const lines=[`Answered rows: ${r.answered}. Minimum cell size: ${r.k}.`];
 if(r.flow)lines.push(`Of ${r.eligible} eligible rows, ${pct(r.answered,r.eligible)} answered. Declined: ${r.missing.declined}. Blank: ${r.missing.blank}. Not asked: ${r.missing.notAsked}.`);
 if(r.multi!==null)lines.push(`${r.multi} respondents (${pct(r.multi,r.answered)}) selected multiple options. ${r.total} selections after within-row deduplication.`);
 if(r.withheld||!r.flow||r.multi===null)lines.push('Some counts and linked margins were withheld.');
 return lines.join(' ');
}
function responseTable(r,reveal){
 return [['Response','Respondents','% answered','% eligible',...(r.alternative?['% eligible excluding declined']:[]),'% selections'],
 ...r.labels.map(x=>[reveal?x.label:x.alias,x.n,pct(x.n,r.answered),pct(x.n,r.eligible),...(r.alternative?[pct(x.n,r.alternative)]:[]),pct(x.n,r.total)])];
}
function exportRows(r){
 const rows=[['Measure','Value'],['Minimum cell size',r.k],['Answered',r.answered],['Eligible',r.eligible??'Withheld'],['Selections',r.total??'Withheld'],['Multiple',r.multi??'Withheld'],['Multiple / answered',pct(r.multi,r.answered)]];
 if(r.flow)rows.push(['Not asked',r.missing.notAsked],['Blank',r.missing.blank],['Declined',r.missing.declined]);
 if(r.alternative)rows.push(['Eligible excluding declined',r.alternative]);
 if(r.labels.length)rows.push([], ...responseTable(r,false),[],['Co-selection',...r.labels.map(x=>x.alias)],...r.cells.map((row,i)=>[r.labels[i].alias,...row]));
 return rows;
}
function output(r,reveal){
 const t=responseTable(r,reveal);
 return `<article class="card ia-stack">
  <div class="between"><div><span class="ia-kicker">RESPONSE BASES</span><h2>Who is counted?</h2></div><div class="row">${button('pin','Pin summary','pin')}${button('csv','Aggregate CSV','download')}</div></div>
  <div class="ia-metrics">${[['Eligible rows',val(r.eligible)],['Answered rows',val(r.answered)],['Selections',val(r.total)],['Multiple / answered',pct(r.multi,r.answered)]].map(([l,v])=>`<div><span>${l}</span><strong>${v}</strong></div>`).join('')}</div>
  ${r.flow?`<div class="ia-flow"><span>Received <b>${r.submitted}</b></span><span>Not asked <b>${r.missing.notAsked}</b></span><span>Blank <b>${r.missing.blank}</b></span><span>Declined <b>${r.missing.declined}</b></span>${r.multi!==null?`<span>Multiple <b>${r.multi}</b></span>`:''}${r.alternative?`<span>Alternative base <b>${r.alternative}</b></span>`:''}</div>`:'<p class="ia-warning">A nonresponse count is below the minimum. Related totals and eligible percentages are withheld together.</p>'}
  ${r.dup?'<p class="small muted">Repeated selections within a row count once. The original file stays unchanged.</p>':''}
  ${r.withheld||r.total===null?`<p class="ia-warning">Some counts or related margins are withheld at the ${r.k}-row minimum. Selection totals and the multiple-response rate are withheld together if any label is hidden or a single/multiple count is small.</p>`:''}
  <p class="small muted">Eligible rows exclude those not asked. Answered rows contain at least one selection. Aliases are local to this result. Exports omit wording, file names and response codes.</p>
 </article>
 ${r.labels.length?`<article class="card ia-stack">
 <div class="between"><h2>Denominator sensitivity</h2>${button('reveal',reveal?'Hide wording':'Show wording locally',reveal?'eye-off':'eye')}</div>
 <p>Each option counts once per respondent. Percentages of respondents can sum to more than 100%. ${r.alternative?'The alternative base keeps blanks and removes explicit declines.':''}</p>
 <div class="table-wrap"><table><thead><tr>${t[0].map(x=>`<th>${h(x)}</th>`).join('')}</tr></thead>
 <tbody>${t.slice(1).map((row,i)=>`<tr><th scope="row">${reveal?`<span class="pill">${r.labels[i].alias}</span> `:''}${h(row[0])}</th>${row.slice(1).map((x,j)=>`<td>${h(x)}${j>0&&x!=='Withheld'?`<div class="ia-track"><span style="width:${x}"></span></div>`:''}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
 </article>
 <article class="card ia-stack"><h2>Co-selection matrix</h2>
 <p>Each off-diagonal cell counts respondents selecting both options. The diagonal gives the full count for each option. The cells overlap.</p>
 <div class="table-wrap"><table class="ia-matrix"><thead><tr><th>Pair</th>${r.labels.map(x=>`<th>${x.alias}</th>`).join('')}</tr></thead><tbody>
 ${r.cells.map((row,i)=>`<tr><th scope="row">${r.labels[i].alias}</th>${row.map((v,j)=>`<td class="${i===j?'ia-diag':''}" style="background-color:rgba(99,192,235,${(0.07+0.45*v/r.answered).toFixed(3)})">${v}</td>`).join('')}</tr>`).join('')}
 </tbody></table></div></article>`:`<article class="card">No response labels pass the count and complement checks. Review the study design before sharing any breakdown.</article>`}
 <details class="card"><summary>How suppression works</summary><p>Each displayed option and its complement must reach the minimum. In order of descending frequency, an option is withheld if combining it with any retained option would expose a small count for both, either alone or neither. With exactly two choices, neither is structurally zero among answered rows. Each observed combination of retained options must also meet the minimum. Suppression covers a single output. Review repeated extracts and contextual risks before sharing.</p></details>`;
}
P.register('identity',(root,s)=>{
 let data=null,result=null,reveal=false,busy=false;
 const mount=()=>{
 root.innerHTML=`<div class="ia-root ia-stack">
 <section class="card ia-stack">
 <div class="between"><h2>${data?'Define the response set':'One row per respondent'}</h2>${data?button('clear','Detach table','x'):`<span class="pill">${ico('lock')} Local session</span>`}</div>
 ${data?`<form class="ia-stack">
 <p>${data.header.length} columns loaded. Choose the field containing all selections for one item. Labels retain their spelling and case. Outer spaces are trimmed.</p>
 <div class="ia-fields">
 <label class="field">Response field<select name="column" required><option value="">Choose a column</option>${data.header.map((x,i)=>`<option value="${i}">${h(x)}</option>`).join('')}</select></label>
 <label class="field">Between selections<input name="sep" value=";" maxlength="12" required><small>One exact separator, such as ; or |</small></label>
 <label class="field">Minimum cell size<input type="number" name="k" value="5" min="5" max="500" required><small>Applies to counts and complements</small></label></div>
 <div class="ia-fields">${[['declined','Declined codes','Explicitly declined'],['blank','Blank codes','Empty cells always count as blank'],['notAsked','Not asked codes','Outside the eligible base']].map(([name,title,hint])=>`<label class="field">${title}<textarea name="${name}" rows="2" placeholder="One code per line"></textarea><small>${hint}</small></label>`).join('')}</div>
 <label class="ia-check"><input type="checkbox" name="compare">Compare an alternative base excluding explicit declines</label>
 <label class="ia-check"><input type="checkbox" name="reviewed" required>I checked the delimiter and all nonresponse codes. Each row represents a different respondent.</label>
 <div class="row"><button type="submit" class="primary">${ico('play')} Run audit</button><span class="small muted">All unmarked values count as selections.</span></div>
 </form>`:
 `<div class="ia-intake">
 <div class="ia-stack">
 <p>Use a de-identified CSV or TSV with one column containing multiple responses. In single-column tables, empty lines count as blank responses. Keep participants’ own terms intact. Remove names, contact information and identifying free text first.</p>
 <label class="field">Column separator<select id="ia-sep"><option value=",">Comma · CSV</option><option value="tab">Tab · TSV</option><option value=";">Semicolon</option></select></label>
 <div class="row">${button('choose','Choose file','upload','primary')}<input id="ia-file" hidden type="file" accept=".csv,.tsv,.txt">${button('template','Blank CSV','download')}</div>
 <label class="field">Or paste a table<textarea id="ia-raw" rows="4" placeholder="Include one header row"></textarea></label>
 <div class="row">${button('paste','Read pasted table','clipboard')}</div></div>
 <aside class="ia-stack"><span class="ia-kicker">NON-EXCLUSIVE RESPONSES</span><h3>Keep the overlap</h3><p>A single response can contribute to several options. Compare denominators without collapsing anyone into a single category.</p>
 <ol><li>Separate declines from blanks and items never asked.</li><li>Compare the share of respondents and the share of selections.</li><li>Review pair counts with linked small cells withheld.</li></ol><p class="small">No identity inference. Raw responses stay in this view. Navigating away clears the audit.</p></aside>
 </div>`}
 <div class="ia-warning" id="ia-status" role="alert" hidden></div>
 </section><div id="ia-results" class="ia-stack"></div></div>`;
 };
 mount();
 const q=selector=>root.querySelector(selector);
 function status(msg){q('#ia-status').textContent=msg;q('#ia-status').hidden=!msg;}
 function clear(){result=null;reveal=false;q('#ia-results').innerHTML='';status('');}
 function load(raw){
  const delimiter=q('#ia-sep').value;
  data=readSurvey(raw,delimiter==='tab'?'\t':delimiter);mount();
  q('select').focus();
 }
 root.oninput=e=>{
   if(e.target.form){
    if(e.target.name!=='reviewed'&&e.target.name!=='compare')q('[name=reviewed]').checked=false;
    clear();
   }
 };
 root.onchange=async e=>{
   const t=e.target;
   if(t.id==='ia-file'&&t.files?.[0]&&!busy){
    const file=t.files[0];t.value='';
    if(file.size>10000000)return status('Choose a file up to 10 MB.');
    const sep=q('#ia-sep'),paste=q('#ia-raw');sep.disabled=true;paste.disabled=true;t.disabled=true;
    busy=true;try{const raw=await file.text();if(root.isConnected&&P.state()===s&&root.contains(t))load(raw);}
    catch(err){if(root.contains(t))status(err.message);}
    finally{busy=false;sep.disabled=false;paste.disabled=false;t.disabled=false;}
   }
 };
 root.onsubmit=e=>{
   e.preventDefault();clear();
   try{
    const f=Object.fromEntries(new FormData(e.target).entries());
    if(!f.reviewed||!f.column)throw Error('Choose a field and confirm the response structure.');
    result=calculate(data.rows.map(r=>r[Number(f.column)]),{...f,k:Number(f.k)});
    q('#ia-results').innerHTML=output(result,false);
    q('#ia-results').scrollIntoView({block:'start'});
   }catch(err){status(err.message);}
 };
 root.onclick=e=>{
   const act=e.target.closest('[data-ia]')?.dataset.ia;
   if(!act||busy)return;
   if(act==='clear'){data=null;result=null;reveal=false;mount();return;}
   if(act==='template')return P.download('response-template.csv',P.csv([['responses','context']]),'text/csv;charset=utf-8');
   if(act==='choose'){q('#ia-file').click();return;}
   if(act==='paste'){try{load(q('#ia-raw').value);}catch(err){status(err.message);}return;}
   if(!result)return;
   if(act==='reveal'){
    if(!reveal&&!confirm('Show the original wording of reportable options on this screen? Avoid shared displays.'))return;
    reveal=!reveal;q('#ia-results').innerHTML=output(result,reveal);
   }
   if(act==='pin'&&confirm('Pin the aggregate summary without option labels? It may be included in reports.'))P.pin({title:'Response denominator audit',body:brief(result),source:'Response audit'});
   if(act==='csv'&&confirm('Export counts using local aliases only? Review disclosure risk before sharing or combining extracts.'))P.download('response-audit.csv','\uFEFF'+P.csv(exportRows(result)),'text/csv;charset=utf-8');
 };
});
})();
