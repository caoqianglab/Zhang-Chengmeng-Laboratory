(()=>{
'use strict'
const {el,icon,esc:e}=P
const q=k=>el('du'+k)
const label=(k,t,tip,max=180,required=true)=>`<label class="field"><span>${e(t)}</span><input id="du${k}" placeholder="${e(tip)}" maxlength="${max}" autocomplete="off" ${required?'required':''}></label>`
const gate=(k,t)=>`<label class="pa-check"><input type="checkbox" required id="du${k}"><span>${t}</span></label>`
const service=i=>`<fieldset class="pa-group stack" id="duRow${i}"><legend>服务 ${i?'B':'A'}</legend>
 ${label('Label'+i,'按来源原文填写服务名称','调查题目',90)}
 <div class="pa-fields">${label('Unmet'+i,'希望获得但未获得（%）','未满足的需求',24)}${label('Total'+i,'总需求（%）','独立计算的总数',24)}</div>
 <div class="pa-fields" id="duParts${i}">${label('Receipt'+i,'已获得（%）','全部使用情况或第一类',24)}${label('Extra'+i,'第二类已获服务（%）','如有单独报告',24,false)}</div>
</fieldset>`
const form=()=>`<div class="stack" id="duPanel" hidden>
 <div class="pa-lead"><div><span class="kicker">互斥回答</span><h2>计算的是哪些人的需求？</h2>
 <p>同一调查题可将“希望获得但未获得”与“已获得”列为互斥选项。以该题全部回答或有需求者为分母，所得百分比的含义可能不同。</p></div>
 <div aria-hidden="true" class="du-definition"><span>该题回答</span><div><b>需求</b><div><span>未满足</span><span>已获得</span></div></div></div></div>
 <form id="duForm" class="stack" autocomplete="off">
  <section class="card stack"><h3>1. 阅读回答选项</h3>
  <p>若来源将总需求定义为已获得与未满足之和，请使用本页。若两种经历可以并存，请选择上方的重叠分析。</p>
  <div class="pa-grid">
   ${label('Population','每道题的作答对象是谁？','采用调查原文的表述')}
   ${label('Source','来源及位置','报告及表号或页码')}
   ${label('Period','调查及参考时段','填写来源中的时间窗')}
   ${label('Weighting','百分比的计算依据','回答如何汇总？')}
   <label class="field">服务<select id="duSize"><option value="1">一项服务</option><option value="2">比较两项服务</option></select></label>
   <label class="field">报告精度<select id="duPrecision" required><option value="">选择精度</option><option value="exact">视为精确值</option>${[0,1,2,3,4].map(i=>`<option value="${i}">四舍五入至小数点后 ${i} 位</option>`).join('')}</select></label>
  </div>
  <label class="field">哪些数值可以合并使用？<select id="duBasis">
    <option value="total">未满足的需求与独立计算的总需求</option>
    <option value="components">未满足的需求与各类已获服务</option>
    <option value="both">全部类别与独立计算的总需求</option>
  </select></label>
  <p id="duHint" class="callout"></p></section>
  <section class="card stack"><h3>2. 输入公开的百分比</h3>
   <p>同一服务的各项输入须使用相同分母。输入 0–100 的数值，不含百分号。请勿粘贴个人回答或姓名。</p>
   <div class="pa-groups">${service(0)}${service(1)}</div>
   <p id="duBand" class="muted small">填写已获服务的报告总数，或分别填写两项互斥类别。请原样保留 &lt;1 等已发表的界限。若第一框包含全部已获服务，第二框留空。</p>
   ${gate('Defined','未满足和已获得两个类别互斥，合计涵盖全部需求。每项服务的百分比均使用同一分母。')}
   ${gate('Comparable','两项服务的纳入条件、加权方法及时段可比。不同服务间的应答者可重叠。')}
   ${gate('Clearance','我已核查这些汇总值及其组合的披露权限。')}
   <div class="row"><button class="primary" id="duRun">${icon('scale')} 比较分母</button><button id="duReset" type="reset">清空</button></div>
   <p id="duError" role="alert"></p>
  </section>
 </form>
 <div id="duResults" tabindex="-1"></div></div>`
const basis={total:'未满足与独立报告的总需求',components:'各类已获服务与未满足的需求',both:'全部类别与独立报告的总需求'}
const headings={all:'该题回答中需求未满足的比例',demand:'该题回答中有需求的比例',among:'有需求者中需求未满足的比例'}
const order={same:'两种分母下的排序一致。',reversed:'更换分母后排序反转。',undetermined:'现有数据无法在两种分母下均确定严格排序。',undefined:'需求可能为零，无法进行条件比较。'}
const caution='范围描述已发表的百分比，未计入抽样误差。报告结果的排序差异不能决定医疗服务的优先次序。'
const rep=r=>r.precision==='exact'?'精确输入值':'四舍五入至小数点后 '+r.precision+' 位'
const def='调查将未满足的需求定义为希望获得某项服务但尚未获得。总需求为这一类别与已获得之和。'
function result(target,r,ran){
 const context=r.context
 const val=(v,unit='%')=>v?ran(v,unit):'需求可能为零'
 const parts=k=>k.receipt.length?k.receipt.join('%, ')+'%':'未使用'
 const input=k=>`未满足 ${k.unmet}% · 已获得 ${parts(k)} · 总需求 ${k.demand?k.demand+'%':'由各类别计算'}`
 const containsLimit=r.items.some(i=>i.receipt.some(v=>/^[<>]/.test(v)))
 const note=containsLimit?'对于以不等式发表的数值，端点纳入极限值。未推断精确的已获服务数值。':''
 const block=(name,d)=>`<section class="pa-compare stack"><span class="kicker">${name}</span><h3>${order[d.order]}</h3><div class="pa-grid">${['all','among'].map(k=>`<div><span>${headings[k]} · A 减 B</span><div class="du-number">${val(d[k],'pp')}</div></div>`).join('')}</div></section>`
 const entries=r.items.map((k,i)=>`<article class="stack"><h3>${i?'B':'A'} · ${e(k.label)}</h3>
    <span class="small">${e(input(k))}</span>
    ${Object.entries(headings).map(([m,name])=>`<div><span>${name}</span><div class="du-number">${val(k.results[m])}</div></div>`).join('')}
    ${k.components?`<div class="du-foot">不使用公布的总需求时，有需求者中需求未满足的比例为 ${val(k.components.among)}.</div>`:''}
  </article>`).join('')
 target.innerHTML=`<div class="card stack pa-out"><div class="between"><h2>两种分母下的未满足需求</h2><span class="kicker">${rep(r)}</span></div>
  <p>${e(context.population)} · ${e(context.period)}<br>${e(context.source)} · ${e(context.weighting)}</p>
  <p><b>${basis[r.basis]}</b><br>${def}</p>
  <div class="pa-result-cards">${entries}</div>
  ${r.comparison?block('差值（百分点）',r.comparison):''}
  ${r.components?block('不使用公布的总需求进行核查',r.components):''}
  <p>${note} ${caution}</p>
  <div class="row"><button id="duSave" type="button" class="primary">${icon('notebook-pen')} 保存研究发现草稿</button>
    <button type="button" id="duText">${icon('file-text')} 文本简报</button><button id="duCSV" type="button">${icon('download')} 汇总 CSV</button></div>
  <p class="muted small">草稿将保存这些结果与来源详情。分享前请在“研究发现”中核查。</p>
 </div>`
 const lines=['两种分母下的未满足需求',context.population,context.period,context.source,context.weighting,basis[r.basis],rep(r),def]
 const rows=[['范围','计算方式','指标','单位','下限','上限','排序','组别','时段','来源','加权方式','精度','输入值','未满足','已获得 1','已获得 2','需求','定义','解读']]
 const record=(who,run,k,unit,v,decision='',z=null)=>{
  lines.push((run==='仅使用分类数据'?'不使用公布的总需求 · ':'')+headings[k]+' · '+val(v,unit))
  rows.push([who,run,headings[k],unit==='pp'?'百分点':unit,v?.lo??'未定义',v?.hi??'未定义',decision,context.population,context.period,context.source,context.weighting,rep(r),basis[r.basis],z?.unmet??'',z?.receipt?.[0]??'',z?.receipt?.[1]??'',z?.demand??'',def,note+' '+caution])
 }
 r.items.forEach((z,i)=>{
    const who=(i?'B':'A')+' · '+z.label
    lines.push('',who,input(z))
    for(let k in headings)record(who,'所选输入',k,'%',z.results[k],'',z)
    if(z.components)for(let k in headings)record(who,'仅使用分类数据',k,'%',z.components[k],'',{...z,demand:''})
 })
 for(let [run,z]of [['所选输入',r.comparison],['仅使用分类数据',r.components]])if(z){
   lines.push('','A 减 B · '+run,order[z.order])
   for(let k of ['all','among'])record('A 减 B',run,k,'pp',z[k],order[z.order])
 }
 lines.push('',note,caution)
 q('Text').onclick=()=>P.download('不同分母下的需求.txt',lines.join('\n'))
 q('CSV').onclick=()=>P.download('不同分母下的需求.csv','\uFEFF'+P.csv(rows),'text/csv;charset=utf-8')
 q('Save').onclick=()=>P.pin({title:'两种分母下的未满足需求',source:context.source,body:lines.join('\n'),
     scope:context.population+' · '+context.period,basis:context.weighting+' · '+basis[r.basis],
     prompt:'更换分母如何影响对'+r.items.map(z=>z.label).join('和')+'的未满足需求的解读？'})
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
   q('Hint').textContent=({total:'请使用基于底层数据计算的总需求。若总需求由已公布的分项数值相加而得，请改用分类数据。',components:'每个已获服务类别仅使用一次。工作台将根据各分项计算总需求，并考虑舍入误差。',both:'仅在来源于舍入前计算了总需求时使用该值。第二次计算将显示去除已公布总需求后的变化。'})[mode()]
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
