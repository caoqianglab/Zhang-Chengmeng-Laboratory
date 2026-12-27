(()=>{
'use strict'
const {register,el,esc:e,icon}=P
const label=(key,text,placeholder='',extra='')=>`<label class="field"><span>${e(text)}</span><input id="pa${key}" autocomplete="off" placeholder="${e(placeholder)}" ${extra}></label>`
const item=(k,title,help)=>label(k,title,help,'maxlength="180" required')
const header=n=>'replicate,u_a,r_a,h_a'+(n===2?',u_b,r_b,h_b':'')
const num=x=>{if(x===0)return '0.00';if(Math.abs(x)<.005)return x.toExponential(2).replace('-','−');return x.toFixed(2).replace('-','−')}
function ran(v,unit='%'){
 if(!v)return 'Base may be empty'
 const w=unit==='%'?'%':' pp'
 if(v.point)return num(v.lo)+w
 return num(v.lo)+w+' to '+num(v.hi)+w
}
const bound=(v,space='%')=>v?ran(v,space):'Base may be empty'
const sampling=(info,unit='%')=>info?`95% interval ${num(info.lower)} to ${num(info.upper)}${unit==='%'?'%':' pp'} · SE ${num(info.se)} pp`:''
const gate=(key,txt)=>`<label class="pa-check"><input id="pa${key}" type="checkbox" required><span>${txt}</span></label>`
const group=(n,letter)=>`<fieldset class="pa-group stack" id="paGroup${n}"><legend>${letter}</legend>
 ${label('name'+n,'Response group','Use the wording in the source','required maxlength="80"')}
 <div class="pa-fields" id="paEligible${n}">
  ${label('validU'+n,'Valid barrier answers','People','inputmode="numeric" required')}
  ${label('validR'+n,'Valid contact answers','People','inputmode="numeric" required')}
  ${label('pairedN'+n,'Valid answers to both','People','inputmode="numeric" required')}
 </div>
 <div class="pa-fields" id="paFields${n}">
  ${label('n'+n,'Paired answers','Total','inputmode="numeric"')}
  ${label('u'+n,'Barrier, including both','U','inputmode="decimal" required')}
  ${label('r'+n,'Contact, including both','R','inputmode="decimal" required')}
  ${label('h'+n,'Both events','If reported','inputmode="decimal"')}
 </div></fieldset>`
const describe=v=>({positive:'A is higher',negative:'B is higher',tie:'Equal',unresolved:'Order undetermined'})[v?.sign]||'No comparison'
function line(k,v,tag){
 if(!v)return ''
 const a=Math.max(0,Math.min(100,(v.lo+100)/2)),w=Math.max(0,Math.min(100,v.width/2))
 return `<div class="pa-line"><div><b>${e(k)}</b><span>${e(ran(v,'pp'))}</span></div>
 <div class="pa-track" aria-hidden="true"><i class="${tag} ${v.point?'pa-point':''}" style="left:${a}%;width:${w}%"></i></div>
 <span>${describe(v)}</span></div>`
}
function summary(result,metric){
 let a=result.groups,c=result.context,z=result.comparisons?.[metric]
 const heading=result.metrics[metric]
 const lines=[heading,c.barrier+' · '+c.contact, c.population+' · '+c.period, c.weighting, result.base==='separate'?'Eligibility counts checked on a common file.':'Joint tabulation confirmed by analyst.', 'Source · '+c.source]
 for(let g of a){
  lines.push('',g.label)
  for(let [key,title] of Object.entries(result.metrics)){
   let v=g.range[key],ci=sampling(g.sampling?.[key])
   lines.push(title+' · '+bound(v)+(ci?' · '+ci:''))
  }
 }
 if(z){
  lines.push('','A minus B · '+heading, 'With the available information · '+bound(z.range,'pp')+' · '+describe(z.range),
    'From the separate margins · '+bound(z.margins,'pp'))
  if(z.sampling)lines.push(sampling(z.sampling,'pp'))
 }
 lines.push('','Ranges describe compatible tables. Statistical intervals, where shown, use the 80 survey replicates. Two reports can coexist. Their order and the reason for each report are unknown.')
 return lines.join('\n')
}
function present(target,result){
 const {groups,comparisons,context:c}=result
 const metrics=Object.entries(result.metrics)
 const precision=result.precision==null?'Values as entered':'Rounding to '+result.precision+' decimal places'
 target.innerHTML=`<div class="card stack pa-out"><div class="between"><span class="kicker">On the same base</span><span class="pill">${precision}</span></div>
 <h2>${e(c.barrier)} &amp; ${e(c.contact)}</h2>
 <div class="pa-context"><div><b>Who is included</b>${e(c.population)}</div><div><b>Reference period</b>${e(c.period)}</div><div><b>Calculation</b>${e(c.weighting)}</div><div><b>Source</b>${e(c.source)}</div></div>
 <p class="muted small">${result.base==='separate'?'All three valid-answer counts agree in each group.':'Joint tabulation confirmed by the analyst.'}</p>
 <div class="pa-result-cards">${groups.map((g,j)=>`<article><div class="kicker">${j?'B':'A'} · ${e(g.label)}</div><strong>${bound(g.range.overlap)}</strong><b>Contact among barrier reports</b><p>${e(c.population)} · ${e(c.period)} · ${e(c.weighting)}</p>
 <p>${g.sampling?.overlap?e(sampling(g.sampling.overlap)):g.joint?'Both events were supplied.':'Overlap has not been supplied.'}</p></article>`).join('')}</div>
 <p>People may report a barrier and still have had contact. The answers establish neither which event came first nor whether the contact met their needs.</p>
 <label class="field">Examine a measure<select id="paMetric">${metrics.map(([k,title])=>`<option value="${k}" ${k==='either'?'selected':''}>${title}</option>`).join('')}</select></label>
 <div id="paDecision" class="stack" aria-live="polite"></div>
 <div class="table-wrap"><table id="paTable"><caption>Percent of the stated base</caption><thead><tr><th>Measure</th>${groups.map((g,j)=>`<th>${j?'B':'A'} · ${e(g.label)}</th>`).join('')}${comparisons?'<th>A − B, percentage points</th>':''}</tr></thead><tbody>${metrics.map(([k,title])=>`<tr><td>${title}</td>${groups.map(g=>`<td>${bound(g.range[k])}<small>${e(sampling(g.sampling?.[k]))}</small></td>`).join('')}${comparisons?`<td>${bound(comparisons[k].range,'pp')}<small>${e(sampling(comparisons[k].sampling,'pp'))}</small></td>`:''}</tr>`).join('')}</tbody></table></div>
 <p class="muted">A range covers tables compatible with the supplied figures, including rounding limits. It is not a confidence interval. An empty possible denominator prevents a ratio. “Either” includes everyone who reports a barrier or contact, counting each person once. ${result.mode==='sdr'?'The separate 95% normal intervals use 80 corresponding person-weight replicates. Endpoints are shown without clipping.':''}</p>
 <div class="row"><button class="primary" id="paPin">${icon('notebook-pen')} Save draft finding</button><button id="paCSV">${icon('download')} Summary CSV</button><button id="paCopy">${icon('file-text')} Text brief</button></div>
 <p class="muted small">A draft stores a snapshot of these summaries and labels. Review it in Findings before reporting. New analyses leave saved snapshots unchanged.</p></div>`
 const metric=el('paMetric')
 function draw(){
  let k=metric.value,time='The order applies to the displayed estimates. Sampling uncertainty is a separate question.'
  if(!comparisons){
   const x=groups[0]
   el('paDecision').innerHTML=`<div class="callout"><b>From separate margins</b> · ${bound(x.margins[k])}<br><b>With the available information</b> · ${bound(x.range[k])}</div>`
   return
  }
  let z=comparisons[k]
  const ok=z.range&&z.margins
  let slides=ok?line('Separate margins',z.margins,'')+line('Overlap in A',z.first,'pa-pink')+line('Overlap in B',z.second,'pa-pink')+(z.first&&z.second?line('Overlap in both groups',z.range,'pa-dark'):''):''
  el('paDecision').innerHTML=`<div class="pa-compare stack"><h3>${describe(z.range)} · ${bound(z.range,'pp')}</h3><p>${ok?e(time):'At least one denominator can be empty. Check both groups.'}</p>
   ${ok?`<div class="pa-axis"><span>−100 pp</span><span>0</span><span>+100 pp</span></div>${slides}`:''}
   ${z.sampling?`<p><b>Sampling uncertainty</b> · ${e(sampling(z.sampling,'pp'))}</p>`:''}</div>`
 }
 metric.onchange=draw;draw()
 el('paCSV').onclick=()=>{
   const rows=[['Group or difference','Measure','Unit','Lower limit','Upper limit','SE','95% low','95% high','Population','Period','Weighting','Source','Barrier','Contact','Type of input','Precision']]
   for(let [k,title] of metrics){
    for(let [j,g] of [...groups,...(comparisons?[null]:[])].entries()){
     let v=g?g.range[k]:comparisons[k].range,ci=g?g.sampling?.[k]:comparisons[k].sampling
     rows.push([g?(j?'B · ':'A · ')+g.label:'A minus B',title,g?'percent':'pp',v?.lo??'undefined',v?.hi??'undefined',ci?.se??'',ci?.lower??'',ci?.upper??'',c.population,c.period,c.weighting,c.source,c.barrier,c.contact,result.mode,precision])
    }
   }
   P.download('Paired reports.csv','\uFEFF'+P.csv(rows),'text/csv;charset=utf-8')
 }
 el('paCopy').onclick=()=>P.download('Paired reports.txt',summary(result,metric.value))
 el('paPin').onclick=()=>{
   let k=metric.value
   P.pin({title:result.metrics[k],body:summary(result,k),source:c.source,
     scope:c.population+' · '+groups.map(g=>g.label).join(' / ')+' · '+c.period,
     basis:c.weighting+' · '+result.metrics[k],prompt:'How should we read these reports of '+c.barrier+' and '+c.contact+'?'})
 }
}
register('paired',(root,s)=>{
 root.innerHTML=`<div class="stack pa-lab">
  <div class="pa-lead"><div><span class="kicker">Two questions · One reference period</span><h2>Where do the answers overlap?</h2>
   <p>Use questions that allow both answers to be yes. Keep each respondent’s own terms for their identity. No names, personal records or contact details are needed.</p></div>
   <div class="pa-venn" aria-hidden="true"><span>Barrier</span><b>Both</b><span>Contact</span></div></div>
  <form id="paForm" autocomplete="off" class="stack">
  <section class="card stack"><h3>1. Describe the two questions</h3><div class="pa-grid">
    ${item('barrier','Barrier or unmet need','Name the first report')}
    ${item('contact','Service contact','Name the second report')}
    ${item('population','Who answered both questions?','Describe the eligible survey respondents')}
    ${item('period','Reference period','Use the survey’s own time window')}
    ${item('source','Source and location','Survey release or table')}
    <label class="field">Groups<select id="paGroups"><option value="1">One response group</option><option value="2">Compare two separate groups</option></select></label>
  </div></section>
  <section class="card stack"><h3>2. Enter aggregate values</h3>
    <div class="pa-grid"><label class="field">Input format<select id="paMode"><option value="percent">Percentages</option><option value="counts">Unweighted counts</option><option value="sdr">Household Pulse Survey replicates</option></select></label>
    <label class="field">Precision of all percentages<select id="paPrecision" required><option value="">Choose the precision</option><option value="exact">Treat as exact</option>${[0,1,2,3,4].map(i=>`<option value="${i}">Rounded to ${i} decimal place${i===1?'':'s'}</option>`).join('')}</select></label>
    ${item('weighting','Weighting basis','State how the percentages were calculated')}
    </div>
    <label class="field">Which records supplied the two margins?<select id="paBase"><option value="joint">One joint table of paired answers</option><option value="separate">Separate tabulations from one file · check denominators</option></select></label>
    <div id="paBaseNote" class="muted small" hidden>Enter the unweighted number of valid answers to each item and to both. Equal item counts can conceal different respondents. Obtain a paired tabulation if the intersection is unknown. Use identical weights for both items.</div>
    <div id="paHint" class="callout"></div>
    <div class="pa-groups">${group(0,'Group A')}${group(1,'Group B')}</div>
    <div id="paImport" class="stack"><p>Use person-weighted percentages (0 to 100). Row 0 contains the full estimate. Rows 1–80 must use the same replicate ordering across groups. Use the unrounded percentages and include no respondent identifiers.</p>
    <code id="paHeader"></code><label class="field">Local aggregate CSV<input type="file" id="paFile" accept=".csv,text/csv"></label>
    <label class="field">Paste or check the summary table<textarea id="paRep" maxlength="60000" rows="5" required spellcheck="false"></textarea></label></div>
    ${gate('same','Both questions use the same people with valid answers, reference period and weights within each group.')}
    ${gate('disjoint','Each person belongs to at most one of the two comparison groups.')}
    ${gate('cleared','The source allows these aggregate values and their combinations to be analysed. I have checked for small or potentially identifiable groups.')}
    <div class="row"><button class="primary" id="paRun">${icon('intersect')} Examine overlap</button><button id="paClear" type="reset">Clear</button></div>
    <p class="small muted">Input stays in this view until you leave or clear it. A saved draft contains the results, not the replicate file. Check the summary again before sharing it.</p>
    <p role="alert" id="paError"></p></section>
  </form>
  <div id="paResult" tabindex="-1"></div>
 </div>`
 const q=k=>el('pa'+k),n=()=>Number(q('Groups').value),mode=()=>q('Mode').value
 let rev=0,reading=0
 const hide=(node,x)=>{node.hidden=x;for(let a of node.querySelectorAll('input,textarea,select'))a.disabled=x}
 const rule=(k,x)=>hide(q(k).parentNode,x)
 function layout(){
  const pct=mode()==='percent',sdr=mode()==='sdr'
  rule('Precision',!pct);rule('weighting',!pct)
  hide(q('Group1'),n()===1);q('BaseNote').hidden=q('Base').value!=='separate'
  for(let j=0;j<2;j++){
   hide(q('Eligible'+j),q('Base').value!=='separate'||j>=n())
   hide(q('Fields'+j),sdr||j>=n())
   rule('n'+j,mode()!=='counts'||j>=n());q('n'+j).required=mode()==='counts'&&j<n()
  }
  hide(q('Import'),!sdr);q('Header').textContent=header(n());rule('disjoint',n()===1)
  q('Hint').textContent=sdr?'This option uses 80 successive difference replicates with the Census factor 4/80. Other survey designs require their own variance method.':pct?'Enter 0–100 percentages on a common base. Leave “Both events” blank if unpublished. Zero is an observed value. Only enter figures at the selected precision.':'Include people reporting both events in each margin. A blank overlap requests bounds. A joint table requires at least five responses in each cell.'
 }
 const invalidate=()=>{rev++;q('Result').replaceChildren();q('Error').textContent='';q('Run').disabled=false}
 const form=q('Form')
 form.oninput=ev=>{
  invalidate()
  if(!['pasame','padisjoint','pacleared'].includes(ev.target.id)){
   for(let k of ['same','cleared','disjoint'])q(k).checked=false
  }
  if(ev.target.id!=='paFile')reading++
 }
 form.onchange=ev=>{
  if(['paMode','paGroups','paPrecision','paBase'].includes(ev.target.id)){
   invalidate()
   if(ev.target.id==='paMode'){
    for(let k of ['n','u','r','h'])for(let j=0;j<2;j++)q(k+j).value=''
    q('Precision').value=''
   }
   if(['paMode','paGroups'].includes(ev.target.id)){q('Rep').value='';q('File').value=''}
   layout()
  }
 }
 form.onreset=()=>{reading++;invalidate();setTimeout(()=>{if(root.isConnected)layout()},0)}
 q('File').onchange=async()=>{
  const f=q('File').files[0],id=++reading
  invalidate();q('Rep').value=''
  if(!f)return
  try{
   if(f.size>60000)throw Error('Select a CSV summary smaller than 60 kB.')
   let text=await f.text()
   if(id===reading&&root.isConnected){q('Rep').value=text;invalidate()}
  }catch(err){if(id===reading&&root.isConnected)q('Error').textContent=err.message}
 }
 form.onsubmit=async ev=>{
  ev.preventDefault();invalidate();const id=rev
  let args={mode:mode(),base:q('Base').value,paired:q('same').checked,cleared:q('cleared').checked,distinct:q('disjoint').checked,
    groups:Array.from({length:n()},(_,j)=>({label:q('name'+j).value,validU:q('validU'+j).value,validR:q('validR'+j).value,pairedN:q('pairedN'+j).value,n:q('n'+j).value,u:q('u'+j).value,r:q('r'+j).value,h:q('h'+j).value}))}
  for(let k of ['population','period','source','barrier','contact','weighting'])args[k]=q(k).value.trim()
  if(mode()==='sdr')args.csv=q('Rep').value
  if(mode()==='percent')args.precision=q('Precision').value==='exact'?'exact':Number(q('Precision').value)
  const current=()=>root.isConnected&&id===rev&&P.state()===s
  q('Run').disabled=true
  try{
   const obj=await P.api('paired',args)
   if(current()){present(q('Result'),obj);q('Result').focus({preventScroll:true});q('Result').scrollIntoView({block:'start'})}
  }catch(err){if(current())q('Error').textContent=err.message}
  finally{if(current())q('Run').disabled=false}
 }
 layout()
})
})()
