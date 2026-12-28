(()=>{
'use strict'
const {el,icon,esc:e}=P
const q=k=>el('du'+k)
const label=(k,t,tip,max=180,required=true)=>`<label class="field"><span>${e(t)}</span><input id="du${k}" placeholder="${e(tip)}" maxlength="${max}" autocomplete="off" ${required?'required':''}></label>`
const gate=(k,t)=>`<label class="pa-check"><input type="checkbox" required id="du${k}"><span>${t}</span></label>`
const service=i=>`<fieldset class="pa-group stack" id="duRow${i}"><legend>Service ${i?'B':'A'}</legend>
 ${label('Label'+i,'Service as named in the source','Survey item',90)}
 <div class="pa-fields">${label('Unmet'+i,'Wanted and not received (%)','Unmet demand',24)}${label('Total'+i,'Total demand (%)','Independent total',24)}</div>
 <div class="pa-fields" id="duParts${i}">${label('Receipt'+i,'Received (%)','All use or first category',24)}${label('Extra'+i,'Second receipt category (%)','If reported separately',24,false)}</div>
</fieldset>`
const form=()=>`<div class="stack" id="duPanel" hidden>
 <div class="pa-lead"><div><span class="kicker">Mutually exclusive answers</span><h2>Whose demand is being counted?</h2>
 <p>One survey item may put “wanted but not received” and “received” in separate categories. A percentage among all item responses can tell a different story from a percentage among those reporting demand.</p></div>
 <div aria-hidden="true" class="du-definition"><span>Item responses</span><div><b>Demand</b><div><span>Unmet</span><span>Received</span></div></div></div></div>
 <form id="duForm" class="stack" autocomplete="off">
  <section class="card stack"><h3>1. Read the response options</h3>
  <p>Use this view when the source defines total demand as receipt plus unmet demand. If people can report both experiences, choose the overlap view above.</p>
  <div class="pa-grid">
   ${label('Population','Who was eligible for each item?','Use the survey’s own terms')}
   ${label('Source','Source and location','Report and table or page')}
   ${label('Period','Survey and reference period','Give the time window in the source')}
   ${label('Weighting','Basis of the percentages','How were responses summarised?')}
   <label class="field">Services<select id="duSize"><option value="1">One service</option><option value="2">Compare two services</option></select></label>
   <label class="field">Reporting precision<select id="duPrecision" required><option value="">Choose the precision</option><option value="exact">Treat as exact</option>${[0,1,2,3,4].map(i=>`<option value="${i}">Rounded to ${i} decimal place${i===1?'':'s'}</option>`).join('')}</select></label>
  </div>
  <label class="field">Which figures can be used together?<select id="duBasis">
    <option value="total">Unmet demand and an independent total</option>
    <option value="components">Unmet demand and receipt categories</option>
    <option value="both">All categories and an independent total</option>
  </select></label>
  <p id="duHint" class="callout"></p></section>
  <section class="card stack"><h3>2. Enter public percentages</h3>
   <p>Within a service, use the same denominator for every entry. Enter percentages on a 0–100 scale without the percent sign. Do not paste individual responses or names.</p>
   <div class="pa-groups">${service(0)}${service(1)}</div>
   <p id="duBand" class="muted small">Use one reported receipt total or two separate, mutually exclusive categories. Keep a published limit such as &lt;1 exactly as printed. Leave the second box empty if the first covers all receipt.</p>
   ${gate('Defined','The unmet and receipt categories are mutually exclusive and exhaustive within demand. The percentages for each service have a common base.')}
   ${gate('Comparable','The two services use comparable eligibility rules, weighting and periods. Respondents can overlap across services.')}
   ${gate('Clearance','I have checked disclosure permissions for these aggregate values and their combinations.')}
   <div class="row"><button class="primary" id="duRun">${icon('scale')} Compare denominators</button><button id="duReset" type="reset">Clear</button></div>
   <p id="duError" role="alert"></p>
  </section>
 </form>
 <div id="duResults" tabindex="-1"></div></div>`
const basis={total:'Unmet and independently reported total',components:'Receipt categories and unmet demand',both:'All categories with independently reported total'}
const headings={all:'Unmet among item responses',demand:'Demand among item responses',among:'Unmet among those reporting demand'}
const order={same:'The order is the same on both bases.',reversed:'The order reverses across denominators.',undetermined:'The figures do not establish a strict order on both bases.',undefined:'Demand may be zero. The conditional comparison is unavailable.'}
const caution='These ranges describe the published percentages. They do not account for sampling error. A difference in reporting order does not set health care priorities.'
const rep=r=>r.precision==='exact'?'Exact inputs':'Rounding to '+r.precision+' decimal place'+(r.precision===1?'':'s')
const def='The survey defines unmet demand as wanting a service without having received it. Demand combines this category and receipt.'
function result(target,r,ran){
 const context=r.context
 const val=(v,unit='%')=>v?ran(v,unit):'Demand may be zero'
 const parts=k=>k.receipt.length?k.receipt.join('%, ')+'%':'Not used'
 const input=k=>`Unmet ${k.unmet}% · Receipt ${parts(k)} · Total ${k.demand?k.demand+'%':'From categories'}`
 const containsLimit=r.items.some(i=>i.receipt.some(v=>/^[<>]/.test(v)))
 const note=containsLimit?'For a published inequality, endpoints allow the limiting value. No exact receipt figure is inferred.':''
 const block=(name,d)=>`<section class="pa-compare stack"><span class="kicker">${name}</span><h3>${order[d.order]}</h3><div class="pa-grid">${['all','among'].map(k=>`<div><span>${headings[k]} · A minus B</span><div class="du-number">${val(d[k],'pp')}</div></div>`).join('')}</div></section>`
 const entries=r.items.map((k,i)=>`<article class="stack"><h3>${i?'B':'A'} · ${e(k.label)}</h3>
    <span class="small">${e(input(k))}</span>
    ${Object.entries(headings).map(([m,name])=>`<div><span>${name}</span><div class="du-number">${val(k.results[m])}</div></div>`).join('')}
    ${k.components?`<div class="du-foot">Without the printed total, unmet among demand is ${val(k.components.among)}.</div>`:''}
  </article>`).join('')
 target.innerHTML=`<div class="card stack pa-out"><div class="between"><h2>Unmet demand on two bases</h2><span class="kicker">${rep(r)}</span></div>
  <p>${e(context.population)} · ${e(context.period)}<br>${e(context.source)} · ${e(context.weighting)}</p>
  <p><b>${basis[r.basis]}</b><br>${def}</p>
  <div class="pa-result-cards">${entries}</div>
  ${r.comparison?block('Difference in percentage points',r.comparison):''}
  ${r.components?block('Check without the printed total',r.components):''}
  <p>${note} ${caution}</p>
  <div class="row"><button id="duSave" type="button" class="primary">${icon('notebook-pen')} Save draft finding</button>
    <button type="button" id="duText">${icon('file-text')} Text brief</button><button id="duCSV" type="button">${icon('download')} Summary CSV</button></div>
  <p class="muted small">A draft records these results and source details. Review the draft in Findings before sharing it.</p>
 </div>`
 const lines=['Unmet demand on two bases',context.population,context.period,context.source,context.weighting,basis[r.basis],rep(r),def]
 const rows=[['Scope','Calculation','Measure','Unit','Lower','Upper','Order','Group','Period','Source','Weighting','Precision','Inputs','Unmet','Receipt 1','Receipt 2','Demand','Definition','Interpretation']]
 const record=(who,run,k,unit,v,decision='',z=null)=>{
  lines.push((run==='Categories only'?'Without the printed total · ':'')+headings[k]+' · '+val(v,unit))
  rows.push([who,run,headings[k],unit,v?.lo??'undefined',v?.hi??'undefined',decision,context.population,context.period,context.source,context.weighting,rep(r),basis[r.basis],z?.unmet??'',z?.receipt?.[0]??'',z?.receipt?.[1]??'',z?.demand??'',def,note+' '+caution])
 }
 r.items.forEach((z,i)=>{
    const who=(i?'B':'A')+' · '+z.label
    lines.push('',who,input(z))
    for(let k in headings)record(who,'Selected inputs',k,'%',z.results[k],'',z)
    if(z.components)for(let k in headings)record(who,'Categories only',k,'%',z.components[k],'',{...z,demand:''})
 })
 for(let [run,z]of [['Selected inputs',r.comparison],['Categories only',r.components]])if(z){
   lines.push('','A minus B · '+run,order[z.order])
   for(let k of ['all','among'])record('A minus B',run,k,'pp',z[k],order[z.order])
 }
 lines.push('',note,caution)
 q('Text').onclick=()=>P.download('Demand by denominator.txt',lines.join('\n'))
 q('CSV').onclick=()=>P.download('Demand by denominator.csv','\uFEFF'+P.csv(rows),'text/csv;charset=utf-8')
 q('Save').onclick=()=>P.pin({title:'Unmet demand on two bases',source:context.source,body:lines.join('\n'),
     scope:context.population+' · '+context.period,basis:context.weighting+' · '+basis[r.basis],
     prompt:'How does the denominator change the interpretation of unmet demand for '+r.items.map(z=>z.label).join(' and ')+'?'})
}
function activate(root,state,ran){
 const form=q('Form')
 let revision=0
 const size=()=>Number(q('Size').value)
 const mode=()=>q('Basis').value
 function view(node,visible){
   node.hidden=!visible
   node.querySelectorAll('input,select').forEach(x=>x.disabled=!visible)
 }
 function layout(){
   const paired=size()===2,components=mode()!=='total'
   q('Hint').textContent=({total:'Use a total calculated from the underlying data. If the total is the sum of printed components, use the categories instead.',components:'Use each receipt category once. The workbench calculates demand from the components, allowing for rounding.',both:'Use the total only if the source calculated it before rounding. A second calculation will show what changes if the printed total is left out.'})[mode()]
   view(q('Comparable').parentElement,paired)
   view(q('Row1'),paired)
   view(q('Band'),components)
   for(let j=0;j<size();j++){
     view(q('Total'+j).parentElement,mode()!=='components')
     view(q('Parts'+j),components)
   }
 }
 function clear(){
   revision++
   q('Results').replaceChildren()
   q('Error').textContent=''
   q('Run').disabled=false
 }
 function resetGates(){for(let k of ['Defined','Comparable','Clearance'])q(k).checked=false}
 form.oninput=ev=>{clear();if(ev.target.type!=='checkbox')resetGates()}
 form.onchange=ev=>{
   if(['duSize','duBasis','duPrecision'].includes(ev.target.id)){
     clear();resetGates()
     if(ev.target.id==='duBasis')for(let j=0;j<2;j++){
       if(mode()==='components')q('Total'+j).value=''
       if(mode()==='total'){q('Receipt'+j).value='';q('Extra'+j).value=''}
     }
     if(size()===1)q('Row1').querySelectorAll('input').forEach(n=>n.value='')
     layout()
   }
 }
 form.onreset=()=>{clear();setTimeout(()=>{if(form.isConnected)layout()},0)}
 form.onsubmit=async ev=>{
   ev.preventDefault()
   clear()
   const ticket=revision
   const get=k=>q(k).value.trim()
   const live=()=>form.isConnected&&ticket===revision&&P.state()===state&&!q('Panel').hidden
   let req={precision:get('Precision')==='exact'?'exact':Number(get('Precision')),basis:mode(),exclusive:q('Defined').checked,comparable:q('Comparable').checked,cleared:q('Clearance').checked}
   for(let k of ['Source','Weighting','Population','Period'])req[k.toLowerCase()]=get(k)
   req.items=Array.from({length:size()},(_,j)=>({label:get('Label'+j),unmet:get('Unmet'+j),demand:mode()==='components'?'':get('Total'+j),
      receipt:mode()==='total'?[]:[get('Receipt'+j),...(get('Extra'+j)?[get('Extra'+j)]:[])]}))
   q('Run').disabled=true
   try{
     const response=await P.api('demand',req)
     if(live()){result(q('Results'),response,ran);q('Results').focus({preventScroll:true});q('Results').scrollIntoView({block:'start'})}
   }catch(error){if(live())q('Error').textContent=error.message}
   finally{if(live())q('Run').disabled=false}
 }
 layout()
 return ()=>{clear();resetGates()}
}
P.demand={form,activate}
})()
