(()=>{
'use strict'
const {register,el,esc:e,icon}=P
const label=(key,text,placeholder='',extra='')=>`<label class="field"><span>${e(text)}</span><input id="pa${key}" autocomplete="off" placeholder="${e(placeholder)}" ${extra}></label>`
const item=(k,title,help)=>label(k,title,help,'maxlength="180" required')
const header=n=>'replicate,u_a,r_a,h_a'+(n===2?',u_b,r_b,h_b':'')
const num=x=>{if(x===0)return '0.00';if(Math.abs(x)<.005)return x.toExponential(2).replace('-','−');return x.toFixed(2).replace('-','−')}
function ran(v,unit='%'){
 if(!v)return '分母可能为零'
 const w=unit==='%'?'%':' 个百分点'
 if(v.point)return num(v.lo)+w
 if(num(v.lo)===num(v.hi)){
  for(let d=3;d<=12;d++)if(v.lo.toFixed(d)!==v.hi.toFixed(d))return v.lo.toFixed(d)+' '+w.trim()+' 至 '+v.hi.toFixed(d)+' '+w.trim()
  return '≈ '+num(v.lo)+w+'（区间宽度非零）'
 }
 return num(v.lo)+w+' 至 '+num(v.hi)+w
}
const bound=(v,space='%')=>v?ran(v,space):'分母可能为零'
const sampling=(info,unit='%')=>info?`95% 区间 ${num(info.lower)} 至 ${num(info.upper)}${unit==='%'?'%':' 个百分点'} · 标准误 ${num(info.se)} 个百分点`:''
const gate=(key,txt)=>`<label class="pa-check"><input id="pa${key}" type="checkbox" required><span>${txt}</span></label>`
const group=(n,letter)=>`<fieldset class="pa-group stack" id="paGroup${n}"><legend>${letter}</legend>
 ${label('name'+n,'应答组','采用原始资料的表述','required maxlength="80"')}
 <div class="pa-fields" id="paEligible${n}">
  ${label('validU'+n,'障碍题有效回答数','人数','inputmode="numeric" required')}
  ${label('validR'+n,'服务接触题有效回答数','人数','inputmode="numeric" required')}
  ${label('pairedN'+n,'两题均有效的回答数','人数','inputmode="numeric" required')}
 </div>
 <div class="pa-fields" id="paFields${n}">
  ${label('n'+n,'配对回答数','总数','inputmode="numeric"')}
  ${label('u'+n,'遇到障碍（含两者皆有）','U','inputmode="decimal" required')}
  ${label('r'+n,'接触服务（含两者皆有）','R','inputmode="decimal" required')}
  ${label('h'+n,'两者皆有','如有报告','inputmode="decimal"')}
 </div>
 <div class="pa-fields" id="paLimits${n}">
  ${label('minU'+n,'障碍题权重保留率下限（%）','已核实的下限','inputmode="decimal" required')}
  ${label('minR'+n,'服务接触题权重保留率下限（%）','已核实的下限','inputmode="decimal" required')}
 </div></fieldset>`
const describe=v=>({positive:'A 较高',negative:'B 较高',tie:'相等',unresolved:'高低未定'})[v?.sign]||'无法比较'
function line(k,v,tag){
 if(!v)return ''
 const a=Math.max(0,Math.min(100,(v.lo+100)/2)),w=Math.max(0,Math.min(100,v.width/2))
 return `<div class="pa-line"><div><b>${e(k)}</b><span>${e(ran(v,'pp'))}</span></div>
 <div class="pa-track" aria-hidden="true"><i class="${tag} ${v.point?'pa-point':''}" style="left:${a}%;width:${w}%"></i></div>
 <span>${describe(v)}</span></div>`
}
function askPlan(z){
 const a=z?.priority
 if(!a)return ''
 if(a.worst_case){
  const values=[a.after_a,a.after_b],fmt=x=>Number(x.toPrecision(9)).toString()
  const choice=a.guaranteed===0?'两种选择均不能保证缩小范围。':a.choice==='tie'?'两种方案的宽度上限相同。':'以下选项的最大可能宽度更小：'+a.choice+'.'
  return '根据两组四舍五入后的边际值，差值范围的宽度约为 '+fmt(a.start)+' 个百分点。若按同一精度取得联合比例，索取 A 组数据后，剩余范围的最大宽度约为 '+fmt(values[0])+' 个百分点，索取 B 组数据后约为 '+fmt(values[1])+' 个百分点。'+choice+' 单次答复还可能进一步缩小范围。请比较权限相同、成本相当的选项，切勿索取因隐私保护而隐去的单元格。'
 }
 let who=a.choice==='tie'?'两种选择得到的宽度相同。':'获取 '+a.choice+' 组重叠数据后范围更窄。'
 return '仅有精确边际值时，范围宽度为 '+num(a.start)+' 个百分点。若再得到一项精确重叠值，索取 A 组数据后的宽度为 '+num(a.after_a)+' 个百分点，索取 B 组数据后为 '+num(a.after_b)+' 个百分点。'+who+' 请比较权限相同、成本相当的选项，切勿索取因隐私保护而隐去的单元格。'
}
function displayed(g){
 const a=g.inputs,unit=a.n?'':'%'
 return (a.n?'n = '+a.n+' · ':'')+'障碍 '+a.u+unit+' · 服务接触 '+a.r+unit+' · 两者皆有 '+(a.h!=null?a.h+unit:'未知')
}
const precisionText=result=>result.precision==null?'按原值计算':'四舍五入至小数点后 '+result.precision+' 位'
const floors=g=>g.limits?'配对记录的权重保留率 · 障碍题 ≥ '+g.limits.minU+'% · 服务接触题 ≥ '+g.limits.minR+'%':''
const basis=result=>result.base==='retained'?'使用已核实的权重保留率下限，将各题百分比映射到配对记录。':result.base==='separate'?'已在同一文件中核查符合条件的人数。':'分析人员已确认联合列联表。'
function summary(result,metric){
 let a=result.groups,c=result.context,z=result.comparisons?.[metric]
 const heading=result.metrics[metric]
 const lines=[heading,c.barrier+' · '+c.contact, c.population+' · '+c.period, c.weighting, precisionText(result),basis(result), '来源 · '+c.source]
 for(let g of a){
  lines.push('',g.label,displayed(g))
  if(g.limits)lines.push(floors(g))
  for(let [key,title] of Object.entries(result.metrics)){
   let v=g.range[key],ci=sampling(g.sampling?.[key])
   lines.push(title+' · '+bound(v)+(ci?' · '+ci:''))
  }
 }
 if(z){
  lines.push('','A 减 B · '+heading, '根据现有信息 · '+bound(z.range,'pp')+' · '+describe(z.range),
    '根据各自的边际值 · '+bound(z.margins,'pp'))
  if(z.priority)lines.push(askPlan(z))
  if(z.sampling)lines.push(sampling(z.sampling,'pp'))
 }
 lines.push('','范围表示与已知数据相容的列联表。若显示统计区间，则由 80 组调查重复权重计算。两种报告可以同时成立，但无法据此判断先后顺序或原因。')
 return lines.join('\n')
}
function present(target,result){
 const {groups,comparisons,context:c}=result
 const metrics=Object.entries(result.metrics)
 const precision=precisionText(result)
 target.innerHTML=`<div class="card stack pa-out"><div class="between"><span class="kicker">${result.base==='retained'?'配对回答的界限':'基于同一分母'}</span><span class="pill">${precision}</span></div>
 <h2>${e(c.barrier)} 与 ${e(c.contact)}</h2>
 <div class="pa-context"><div><b>纳入人群</b>${e(c.population)}</div><div><b>参考时段</b>${e(c.period)}</div><div><b>计算方式</b>${e(c.weighting)}</div><div><b>来源</b>${e(c.source)}</div></div>
 <p class="muted small">${result.base==='separate'?'各组的三项有效回答数均相等。':e(basis(result))}</p>
 <div class="pa-result-cards">${groups.map((g,j)=>`<article><div class="kicker">${j?'B':'A'} · ${e(g.label)}</div><strong>${bound(g.range.overlap)}</strong><b>报告障碍者中接触过服务的比例</b><p>${e(c.population)} · ${e(c.period)} · ${e(c.weighting)}</p>
 <p class="small">${e(displayed(g))}</p><p>${g.limits?e(floors(g)):g.sampling?.overlap?e(sampling(g.sampling.overlap)):g.joint?'已提供两者皆有的数据。':'未提供重叠数据。'}</p></article>`).join('')}</div>
 <p>一个人可能既遇到障碍，又接触过服务。回答无法确定两件事的先后顺序，也无法判断所获服务是否满足需求。</p>
 <label class="field">查看指标<select id="paMetric">${metrics.map(([k,title])=>`<option value="${k}" ${k==='either'?'selected':''}>${title}</option>`).join('')}</select></label>
 <div id="paDecision" class="stack" aria-live="polite"></div>
 <div class="table-wrap"><table id="paTable"><caption>占给定分母的百分比</caption><thead><tr><th>指标</th>${groups.map((g,j)=>`<th>${j?'B':'A'} · ${e(g.label)}</th>`).join('')}${comparisons?'<th>A − B（百分点）</th>':''}</tr></thead><tbody>${metrics.map(([k,title])=>`<tr><td>${title}</td>${groups.map(g=>`<td>${bound(g.range[k])}<small>${e(sampling(g.sampling?.[k]))}</small></td>`).join('')}${comparisons?`<td>${bound(comparisons[k].range,'pp')}<small>${e(sampling(comparisons[k].sampling,'pp'))}</small></td>`:''}</tr>`).join('')}</tbody></table></div>
 <p class="muted">范围覆盖与所填数值及其舍入界限相容的列联表，并非置信区间。若分母可能为零，则无法计算比值。“任一”包括报告障碍或接触服务的人，每人只计算一次。最后两行将其中报告障碍的人分为未接触和已接触服务两类。各行的舍入界限可能来自不同的列联表。${result.mode==='sdr'?'各自的 95% 正态区间使用 80 组对应的个人重复权重，端点未作截断。':''}</p>
 <div class="row"><button class="primary" id="paPin">${icon('notebook-pen')} 保存研究发现草稿</button><button id="paCSV">${icon('download')}汇总 CSV</button><button id="paCopy">${icon('file-text')} 文本简报</button></div>
 <p class="muted small">草稿保存这些摘要和标签的快照。报告前请在“研究发现”中核查。新分析不会改变已保存的快照。</p></div>`
 const metric=el('paMetric')
 function draw(){
  let k=metric.value,time='排序仅针对所显示的估计值。抽样不确定性须另行考虑。'
  if(!comparisons){
   const x=groups[0]
   el('paDecision').innerHTML=`<div class="callout"><b>根据各自的边际值</b> · ${bound(x.margins[k])}<br><b>根据现有信息</b> · ${bound(x.range[k])}</div>`
   return
  }
  let z=comparisons[k]
  const ok=z.range&&z.margins
  let slides=ok?line('各自的边际值',z.margins,'')+line('A 组重叠',z.first,'pa-pink')+line('B 组重叠',z.second,'pa-pink')+(z.first&&z.second?line('两组均有重叠数据',z.range,'pa-dark'):''):''
  el('paDecision').innerHTML=`<div class="pa-compare stack"><h3>${describe(z.range)} · ${bound(z.range,'pp')}</h3><p>${ok?e(time):'至少一个分母可能为零。请检查两组。'}</p>
   ${ok?`<div class="pa-axis"><span>−100 个百分点</span><span>0</span><span>+100 个百分点</span></div>${slides}`:''}
   ${z.priority?`<p class="callout"><b>补充一项重叠数据</b><br>${e(askPlan(z))}</p>`:''}
   ${z.sampling?`<p><b>抽样不确定性</b> · ${e(sampling(z.sampling,'pp'))}</p>`:''}</div>`
 }
 metric.onchange=draw;draw()
 el('paCSV').onclick=()=>{
   const rows=[['组别或差值','指标','单位','下限','上限','标准误','95% 下限','95% 上限','人群','时段','加权方式','来源','障碍','服务接触','输入类型','精度','符合条件的分母','原始汇总','权重保留率','按相同精度补充一项重叠数据']]
   for(let [k,title] of metrics){
    for(let [j,g] of [...groups,...(comparisons?[null]:[])].entries()){
     let v=g?g.range[k]:comparisons[k].range,ci=g?g.sampling?.[k]:comparisons[k].sampling
     rows.push([g?(j?'B · ':'A · ')+g.label:'A 减 B',title,g?'百分比':'百分点',v?.lo??'未定义',v?.hi??'未定义',ci?.se??'',ci?.lower??'',ci?.upper??'',c.population,c.period,c.weighting,c.source,c.barrier,c.contact,({percent:'百分比',counts:'未加权计数',sdr:'美国家庭脉搏调查重复权重'})[result.mode]||result.mode,precision,basis(result),g?displayed(g):'',g?floors(g):groups.map(floors).filter(Boolean).join(' / '),g?'':askPlan(comparisons[k])])
    }
   }
   P.download('配对回答.csv','\uFEFF'+P.csv(rows),'text/csv;charset=utf-8')
 }
 el('paCopy').onclick=()=>P.download('配对回答.txt',summary(result,metric.value))
 el('paPin').onclick=()=>{
   let k=metric.value
   P.pin({title:result.metrics[k],body:summary(result,k),source:c.source,
     scope:c.population+' · '+groups.map(g=>g.label).join(' / ')+' · '+c.period,
     basis:c.weighting+' · '+result.metrics[k],prompt:'如何解读关于'+c.barrier+'和'+c.contact+'的报告？'})
 }
}
register('paired',(root,s)=>{
 root.innerHTML=`<div class="stack pa-lab">
  <div class="du-switch" role="group" aria-label="调查设计">
   <button type="button" id="paOverlap" aria-pressed="true" aria-controls="paPanel">两种回答可以重叠</button>
   <button type="button" id="paDemand" aria-pressed="false" aria-controls="duPanel">未满足与已获得为互斥选项</button>
  </div>
  ${P.demand.form()}
  <div class="stack" id="paPanel">
  <div class="pa-lead"><div><span class="kicker">两个问题 · 同一参考时段</span><h2>两种回答有多少重叠？</h2>
   <p>请选择两题均可答“是”的问题。保留每位应答者对自身身份的表述。无需姓名、个人记录或联系方式。</p></div>
   <div class="pa-venn" aria-hidden="true"><span>障碍</span><b>两者皆有</b><span>服务接触</span></div></div>
  <form id="paForm" autocomplete="off" class="stack">
  <section class="card stack"><h3>1. 描述两个问题</h3><div class="pa-grid">
    ${item('barrier','障碍或未满足的需求','为第一项报告命名')}
    ${item('contact','服务接触','为第二项报告命名')}
    ${item('population','谁回答了这两个问题？','描述符合条件的调查应答者')}
    ${item('period','参考时段','采用调查原有的时间窗')}
    ${item('source','来源及位置','调查发布版本或表格')}
    <label class="field">组别<select id="paGroups"><option value="1">一个应答组</option><option value="2">比较两个互斥组</option></select></label>
  </div></section>
  <section class="card stack"><h3>2. 输入汇总值</h3>
    <div class="pa-grid"><label class="field">输入格式<select id="paMode"><option value="percent">百分比</option><option value="counts">未加权计数</option><option value="sdr">美国家庭脉搏调查重复权重</option></select></label>
    <label class="field">全部百分比的精度<select id="paPrecision" required><option value="">选择精度</option><option value="exact">视为精确值</option>${[0,1,2,3,4].map(i=>`<option value="${i}">四舍五入至小数点后 ${i} 位</option>`).join('')}</select></label>
    ${item('weighting','加权依据','说明百分比的计算方式')}
    </div>
    <label class="field">两项边际值来自哪些记录？<select id="paBase"><option value="joint">配对回答的同一张联合列联表</option><option value="separate">同一文件的独立汇总表 · 核查分母</option><option value="retained">分母不同 · 用权重保留率确定界限</option></select></label>
    <div id="paBaseNote" class="muted small" hidden>输入各题及两题均有效的未加权回答数。计数相同仍可能来自不同的应答者。若交集未知，请获取配对列联表。两题须使用相同权重。</div>
    <div id="paRetainNote" class="callout" hidden><b>各题分母不同时</b><p>逐题用配对记录权重除以该题全部有效回答的权重。将核实后的下限向下取整至所需精度，以百分比输入。例如，10,000 个权重单位中保留了 9,870 个，请输入 98.7 或已确认的更低数值。</p><p>使用同一源文件中的相同个人权重。人数无法确定权重占比。若占比未知，请索取配对表。</p></div>
    <div id="paHint" class="callout"></div>
    <div class="pa-groups">${group(0,'A 组')}${group(1,'B 组')}</div>
    <div id="paImport" class="stack"><p>请使用按个人权重计算的百分比（0–100）。第 0 行填写全样本估计值，第 1–80 行各组的重复权重顺序须一致。百分比不得四舍五入，且请勿附带应答者标识符。</p>
    <code id="paHeader"></code><label class="field">本地汇总 CSV<input type="file" id="paFile" accept=".csv,text/csv"></label>
    <label class="field">粘贴或核对汇总表<textarea id="paRep" maxlength="60000" rows="5" required spellcheck="false"></textarea></label></div>
    ${gate('same','各组内两题使用同一批有效应答者、相同参考时段及权重。')}
    ${gate('retained','两题使用同一文件、时段及个人权重。已逐组逐题核实配对权重的保留率下限。')}
    ${gate('disjoint','每人最多属于两个比较组中的一个。')}
    ${gate('cleared','数据来源允许分析这些汇总值及其组合。我已核查人数较少或可能被识别的群体。')}
    <div class="row"><button class="primary" id="paRun">${icon('intersect')}分析重叠</button><button id="paClear" type="reset">清空</button></div>
    <p class="small muted">离开或清空本页前，输入内容留在此处。草稿保存结果，不保存重复权重文件。分享前请再次核查汇总信息。</p>
    <p role="alert" id="paError"></p></section>
  </form>
  <div id="paResult" tabindex="-1"></div></div>
 </div>`
 const q=k=>el('pa'+k),n=()=>Number(q('Groups').value),mode=()=>q('Mode').value
 let rev=0,reading=0
 const hide=(node,x)=>{node.hidden=x;for(let a of node.querySelectorAll('input,textarea,select'))a.disabled=x}
 const rule=(k,x)=>hide(q(k).parentNode,x)
 function layout(){
  const pct=mode()==='percent',sdr=mode()==='sdr'
  const selector=q('Base').querySelector('option[value="retained"]')
  selector.disabled=!pct
  if(!pct&&q('Base').value==='retained')q('Base').value='joint'
  const retained=q('Base').value==='retained'
  q('RetainNote').hidden=!retained
  rule('same',retained);rule('retained',!retained)
  rule('Precision',!pct);rule('weighting',!pct)
  hide(q('Group1'),n()===1);q('BaseNote').hidden=q('Base').value!=='separate'
  for(let j=0;j<2;j++){
   hide(q('Eligible'+j),q('Base').value!=='separate'||j>=n())
   hide(q('Fields'+j),sdr||j>=n())
   hide(q('Limits'+j),!retained||j>=n())
   rule('h'+j,retained||sdr||j>=n())
   rule('n'+j,mode()!=='counts'||j>=n());q('n'+j).required=mode()==='counts'&&j<n()
  }
  hide(q('Import'),!sdr);q('Header').textContent=header(n());rule('disjoint',n()===1)
  q('Hint').textContent=retained?'按各题各自的有效回答分母输入原始百分比。范围描述配对应答者，不预设联合百分比。':sdr?'此选项使用 80 组连续差分重复权重及美国人口普查局的 4/80 系数。其他调查设计须采用相应的方差估计方法。':pct?'使用同一分母，输入 0–100 的百分比。未发表“两者皆有”数据时请留空。零为实际观测值。请按所选精度输入。':'各边际值均需计入报告两种事件的人。重叠值留空时将计算界限。联合列联表各格至少 5 份回答。'
 }
 const invalidate=()=>{rev++;q('Result').replaceChildren();q('Error').textContent='';q('Run').disabled=false}
 const form=q('Form')
 form.oninput=ev=>{
  invalidate()
  if(!['pasame','padisjoint','pacleared','paretained'].includes(ev.target.id)){
   for(let k of ['same','cleared','disjoint','retained'])q(k).checked=false
  }
  if(ev.target.id!=='paFile')reading++
 }
 form.onchange=ev=>{
  if(['paMode','paGroups','paPrecision','paBase'].includes(ev.target.id)){
   invalidate()
   if(ev.target.id==='paMode'||(ev.target.id==='paBase'&&(q('Base').value==='retained'||!q('RetainNote').hidden))){
    for(let k of ['n','u','r','h','minU','minR'])for(let j=0;j<2;j++)q(k+j).value=''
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
   if(f.size>60000)throw Error('请选择小于 60 kB 的汇总 CSV 文件。')
   let text=await f.text()
   if(id===reading&&root.isConnected){q('Rep').value=text;invalidate()}
  }catch(err){if(id===reading&&root.isConnected)q('Error').textContent=err.message}
 }
 form.onsubmit=async ev=>{
  ev.preventDefault();invalidate();const id=rev
  let args={mode:mode(),base:q('Base').value,paired:q('same').checked,retained:q('retained').checked,cleared:q('cleared').checked,distinct:q('disjoint').checked,
    groups:Array.from({length:n()},(_,j)=>({label:q('name'+j).value,validU:q('validU'+j).value,validR:q('validR'+j).value,pairedN:q('pairedN'+j).value,n:q('n'+j).value,u:q('u'+j).value,r:q('r'+j).value,h:q('h'+j).value,minU:q('minU'+j).value,minR:q('minR'+j).value}))}
  for(let k of ['population','period','source','barrier','contact','weighting'])args[k]=q(k).value.trim()
  if(mode()==='sdr')args.csv=q('Rep').value
  if(mode()==='percent')args.precision=q('Precision').value==='exact'?'exact':Number(q('Precision').value)
  const current=()=>root.isConnected&&form.isConnected&&id===rev&&P.state()===s&&!q('Panel').hidden
  q('Run').disabled=true
  try{
   const obj=await P.api('paired',args)
   if(current()){present(q('Result'),obj);q('Result').focus({preventScroll:true});q('Result').scrollIntoView({block:'start'})}
  }catch(err){if(current())q('Error').textContent=err.message}
  finally{if(current())q('Run').disabled=false}
 }
 const clearDemand=P.demand.activate(root,s,ran)
 function switchTo(demand){
  if(q('Panel').hidden===demand)return
  invalidate();clearDemand();reading++
  for(let k of ['same','cleared','disjoint','retained'])q(k).checked=false
  q('Panel').hidden=demand
  el('duPanel').hidden=!demand
  q('Demand').setAttribute('aria-pressed',String(demand))
  q('Overlap').setAttribute('aria-pressed',String(!demand))
 }
 q('Demand').onclick=()=>switchTo(true)
 q('Overlap').onclick=()=>switchTo(false)
 layout()
})
})()
