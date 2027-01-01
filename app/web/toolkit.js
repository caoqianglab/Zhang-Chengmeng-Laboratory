// Field names, valid choices and limits come from the local analysis registry.
(()=>{
const {methodCatalog:catalog,esc:e,icon:i}=P
const zh=document.documentElement.lang.startsWith('zh'),t=(a,b)=>zh?b:a,lang=+zh
const levels=[t('All levels','全部层级'),t('Basic','基础'),t('Intermediate','中级'),t('Advanced','高级'),t('Workspace','工作区')]
const icons=['chart-spline','scale','chart-no-axes-column','git-compare']
const events=el=>el.dispatchEvent(new Event('input',{bubbles:true}))
const button=(id,text,icon)=>`<button type="button" id="${id}">${icon?i(icon):''}${text}</button>`
const example=t('Synthetic example','模拟示例')
function extend(groups,tools){
 groups.push(t('General statistics','基础与多元统计'),t('Epidemiology','流行病学'),t('Meta-analysis','Meta 分析'),t('Clinical studies','临床研究'))
 for(const [k,d] of Object.entries(catalog))if(d.group)
  tools.push([k,d.group,icons[d.group-10],e(d.title[lang]),e(d.desc[lang]),[],e(d.hint[lang])])
}
function filters(root,state,refresh){
 const search=root.querySelector('#mSearch'),tabs=root.querySelector('#mTabs')
 for(const n of [13,12,11,10])tabs.children[0].after(tabs.querySelector(`[data-mtab="${n}"]`))
 search.parentElement.classList.add('tk-filters')
 search.insertAdjacentHTML('afterend',`<select id="mLevel" aria-label="${t('Analysis level','分析层级')}">${levels.map((v,j)=>`<option value="${j}" ${j===state.level?'selected':''}>${v}</option>`).join('')}</select>
 <label><input type="checkbox" id="mNew" ${state.fresh?'checked':''}> ${t('New in 1.9','1.9 版新增')}</label>`)
 root.querySelector('#mLevel').onchange=ev=>{state.level=+ev.target.value;refresh()}
 root.querySelector('#mNew').onchange=ev=>{state.fresh=ev.target.checked;refresh()}
 for(let tile of root.querySelectorAll('[data-tool]')){
  const d=catalog[tile.dataset.tool]
  tile.querySelector('.m-icon').insertAdjacentHTML('afterend',`<span class="tk-level tk-l${d?.level||4}">${levels[d?.level||4]}</span>`)
 }
}
function terms(k){
 const d=catalog[k]
 return [k.replaceAll('_',' '),d?.terms,...(d?.title||[]),...(d?.options||[]).flatMap(o=>Array.isArray(o[4][0])?o[4].flatMap(v=>v.slice(1)):[])].join(' ').toLowerCase()
}
function accept(k,state){
 const d=catalog[k]
 return (!state.level||(d?.level||4)===state.level)&&(!state.fresh||!!d?.group)
}
function option([name,en,cn,def,values]){
 const attr=`data-param="${name}" required`, choice=Array.isArray(values[0])
 return `<label class="field">${e(t(en,cn))}
 ${choice?`<select ${attr}>${values.map(([v,a,b])=>`<option value="${e(v)}" ${def===v?'selected':''}>${e(t(a,b))}</option>`).join('')}</select>`:
 `<input type="number" step="any" ${attr} min="${values[0]}" max="${values[1]}" value="${def}"><span class="small muted">${t('Range','范围')} ${values[0]} – ${values[1]}</span>`}</label>`
}
// The grid is an explicit edit, never a parallel source of input. Pasted text
// stays untouched on cancellation, validation errors or late file reads.
function grid(form,cols){
 const text=form.elements.text,original=text.value
 if(original.includes('"'))return P.toast(t('Edit quoted values in the text box to preserve quoting.','含引号的字段请直接在文本框中编辑，以保留引号。'))
 const lines=original.replace(/^\uFEFF/,'').split(/\r\n|\r|\n/).filter(s=>s.trim()||s.includes('\t'))
 const sep=lines[0]?.includes('\t')?'\t':','
 const rows=lines.map(s=>s.split(sep))
 let width=rows[0]?.length||cols.length
 if(rows.some(r=>r.length!==width)||width>64||rows.length>250||rows.length*width>1200)
  return P.toast(t('Use a rectangular table up to 250 rows, 64 columns and 1,200 cells in this editor. For larger tables use the text box or file import.','逐格录入须保证各行列数相同，最多 250 行、64 列、1200 格。大表请直接粘贴或导入。'))
 if(!rows.length)rows.push(Array(width).fill(''))
 const d=P.show(`<div class="stack tk-dialog"><h2>${t('Edit observations','逐格录入数据')}</h2><p>${t('Enter one complete row at a time. Labels indicate the expected order. Apply to replace the text box.','按表头顺序逐行填写。应用后将更新下方数据框。')}</p>
 <div class="table-wrap"><table><thead></thead><tbody></tbody></table></div>
 <div class="row">${button('mPlus',t('Add row','添加行'),'plus')}${button('mCol',t('Add column','添加列'))}${button('mLess',t('Remove last column','移除末列'))}</div>
 <span role="alert"></span><div class="between"><button type="button" data-cancel>${t('Cancel','取消')}</button>${button('mApply',t('Apply to input','应用到数据框'),'check')}</div></div>`)
 const get=s=>d.querySelector(s),warn=m=>get('[role=alert]').textContent=m
 const read=()=>[...get('tbody').rows].map(r=>[...r.querySelectorAll('input')].map(a=>a.value))
 const name=j=>cols[j]||t('Column ','列 ')+(j+1)
 function draw(values){
  width=values[0].length
  get('thead').innerHTML='<tr><th>#</th>'+values[0].map((_,j)=>'<th>'+e(name(j))+'</th>').join('')+'<th></th></tr>'
  get('tbody').innerHTML=values.map((r,n)=>`<tr><th>${n+1}</th>${r.map((v,j)=>`<td><input aria-label="${n+1} · ${e(name(j))}" value="${e(v)}"></td>`).join('')}<td><button type="button" aria-label="${t('Remove row','移除行')} ${n+1}">×</button></td></tr>`).join('')
  get('tbody').querySelectorAll('button').forEach((b,j)=>b.onclick=()=>{
   let v=read()
   if(v[j].some(Boolean)&&!confirm(t('Remove this observation?','移除此行数据？')))return
   v.splice(j,1);draw(v.length?v:[Array(width).fill('')])
  })
  get('#mPlus').disabled=values.length>=250||(values.length+1)*width>1200
  get('#mCol').disabled=width>=64||values.length*(width+1)>1200
  get('#mLess').disabled=width<=1
 }
 draw(rows)
 get('#mPlus').onclick=()=>{draw([...read(),Array(width).fill('')]);get('tbody tr:last-child input').focus()}
 get('#mCol').onclick=()=>{draw(read().map(r=>[...r,'']));get('tbody tr input:last-of-type').closest('tr').querySelector('td:nth-last-child(2) input').focus()}
 get('#mLess').onclick=()=>{
  const v=read()
  if(v.some(r=>r[width-1])&&!confirm(t('Remove the last column and its data?','移除最后一列及其数据？')))return
  draw(v.map(r=>r.slice(0,-1)))
 }
 get('#mApply').onclick=()=>{
  if(original!==text.value)return warn(t('Source changed. Close and reopen this editor.','原数据已改变，请关闭后重新打开。'))
  const values=read()
  if(values.some(r=>r.every(v=>!v.trim())))return warn(t('Remove or complete empty rows first.','请先删除空行或补填。'))
  if(values.some(r=>r.some(v=>/[\t,"\r\n]/.test(v))))return warn(t('Enter one value per cell, without commas, quotes or tabs.','每格只填一个值，不使用逗号、引号或制表符。'))
  const mapping=form.querySelector('#mColumns')
  const order=mapping.value
  text.value=values.map(r=>r.join(',')).join('\n');events(text);mapping.value=order;d.close()
 }
}
function mount(form,k){
 const spec=catalog[k],cols=spec.columns?.[lang].split(',')||[],settings=spec.options
 const fields=()=>[...form.querySelectorAll('[name]')]
 const start=fields().map(f=>f.value)
 let simulated=false
 const resetOptions=()=>settings.forEach(([key,,,value])=>form.querySelector(`[data-param="${key}"]`).value=value)
 const intro=document.createElement('div')
 intro.className='tk-intro stack'
 intro.innerHTML=`<div class="tk-guide"><div><h4>${t('When to use it','适用场景与研究设计')}</h4><p>${e(spec.guide[lang])}</p></div>
 <div><h4>${t('Reading the estimates','结果解读与注意事项')}</h4><p>${e(spec.guide[2+lang])}</p></div></div>
 <div class="between"><h3>${t('Study inputs','研究数据')}</h3><div class="row">
 ${button('mExample',t('Load example','载入示例'),'book-marked')}${cols.length?button('mGrid',t('Edit cells','逐格录入'),'columns-2'):''}
 ${button('mClear',t('Clear inputs','清空输入'))}</div></div>
 <p role="status" class="tk-source" hidden></p>
 ${cols.length?`<div class="tk-columns">${cols.map((v,n)=>`<span><b>${n+1}</b> ${e(v)}</span>`).join('')}</div><p class="small muted">${t('Column order for the example. Follow the rules below for variable-width tables. Paste data without headings.','上方为示例的列顺序。列数可变时请按下方说明调整。粘贴时不要包含表头。')}</p>`:''}`
 form.prepend(intro)
 const source=intro.querySelector('.tk-source')
 function mark(use){
  simulated=use;source.hidden=!use
  source.textContent=use?t('Synthetic example or edits to it. Clear inputs before entering study data.','正在使用模拟示例或其修改值。录入研究数据前请先清空输入。'):''
 }
 const changed=()=>fields().some((v,j)=>v.value!==start[j])
 intro.querySelector('#mExample').onclick=()=>{
  if(changed()&&!confirm(t('Replace the current input and settings with the synthetic example?','用模拟示例替换当前输入和参数？')))return
  fields().forEach((v,j)=>v.value=spec.sample[v.name]??start[j])
  resetOptions();events(form.elements.text||fields()[0]);mark(true)
 }
 intro.querySelector('#mClear').onclick=()=>{
  if(changed()&&!confirm(t('Clear current data and restore the initial settings?','清空当前数据并还原参数？')))return
  fields().forEach((v,j)=>v.value=start[j]);resetOptions();events(form.elements.text||fields()[0]);mark(false)
 }
 if(cols.length){
  intro.querySelector('#mGrid').onclick=()=>grid(form,cols)
  const input=form.elements.text
  input.closest('label').insertAdjacentHTML('afterend',`<label class="field tk-project">${t('Select or reorder columns (optional)','选列或重排列序（可选）')}<input id="mColumns" type="text" maxlength="1800" placeholder="${t('All columns in input order','默认使用原表所有列')}"><span class="small muted">${t('Use column numbers starting at 1. For example, 3,1 selects the third column then the first. No observations are removed. Clear this field to use all columns.','按所需顺序填写列号，从 1 开始。例如 3,1 表示依次取原表第三列和第一列。保留全部观测行，留空使用全部列。')}</span></label>`)
  form.addEventListener('input',ev=>{
   if(ev.target===input){
    if(!input.value)mark(false)
    if(!input.value||!ev.isTrusted)form.querySelector('#mColumns').value=''
   }
  })
 }
 if(settings.length){
  form.lastElementChild.insertAdjacentHTML('beforebegin',`<section class="tk-options stack">
  <div class="between"><h3>${t('Analysis settings','分析方法与参数')}</h3>${button('mDefaults',t('Restore defaults','恢复默认参数'))}</div>
  <p>${e(spec.choice[lang])}</p>
  <div class="tk-fields">${settings.map(option).join('')}</div>
  <p class="small muted">${t('Set these choices before interpreting the data. To assess sensitivity, keep a result below, change one setting and calculate again.','请根据研究设计预先选择参数。做敏感性分析时，先保留一次结果，再调整一个参数并重新计算。')}</p></section>`)
  form.querySelector('#mDefaults').onclick=()=>{resetOptions();events(form)}
 }
 form.parentElement.insertAdjacentHTML('afterend','<div id="mReference" hidden></div>')
 const ref=form.parentElement.nextElementSibling
 function collect(values){
  const columns=form.querySelector('#mColumns')?.value.trim()
  if(columns)values.columns=columns
  if(settings.length)values.options=Object.fromEntries([...form.querySelectorAll('[data-param]')].map(a=>[a.dataset.param,a.value]))
 }
 function label(r){
  const opts=settings.map(([name,a,b])=>{
   const f=form.querySelector(`[data-param="${name}"]`)
   return t(a,b)+' = '+(f.selectedOptions?.[0]?.textContent||f.value)
  }).join(' · ')
  if(opts&&!r.method.includes(opts)&&!spec.group&&settings.every(([key,,,v])=>{
   const val=form.querySelector(`[data-param="${key}"]`).value
   return typeof v==='number'?Number(val)===v:val===v
  }))r.method+='  '+opts
  if(r.columnOrder)r.method+='  '+t('Input columns ','原始列号 ')+r.columnOrder.join(' → ')
  if(simulated)r.title=example+' · '+r.title
 }
 function compare(out,hash,r,params){
  const head=out.querySelector('article .row')
  head.insertAdjacentHTML('afterbegin',button('mKeep',t('Keep for comparison','保留作对照'),'git-compare'))
  head.insertAdjacentHTML('beforeend',button('mSettings',t('Export settings','导出参数'),'sliders-horizontal'))
  out.querySelector('#mSettings').onclick=()=>{
   const settings={method:k,title:r.title,calculation:r.method,options:params.options||{},columns:r.columnOrder||[],inputSHA256:hash,exampleOrEditedExample:simulated}
   P.download('ZCL-'+k+'-settings.json',JSON.stringify(settings,null,2),'application/json')
  }
  out.querySelector('#mKeep').onclick=()=>{
   const clone=out.querySelector('article').cloneNode(true)
   clone.querySelector('.row').remove()
   clone.querySelector('.between').insertAdjacentHTML('afterend',`<p class="small muted">${t('Reference · inputs and settings','对照结果 · 数据与参数指纹')} ${hash.slice(0,12)} · ${t('Cleared when you leave this method.','离开本方法后清除。')}</p>`)
   clone.querySelector('.between').insertAdjacentHTML('beforeend',button('mForget',t('Remove reference','移除对照')))
   clone.querySelector('#mForget').onclick=()=>{ref.replaceChildren();ref.hidden=true}
   ref.replaceChildren(clone);ref.hidden=false
   ref.scrollIntoView({block:'nearest'})
  }
 }
 return {collect,label,compare,study:()=>mark(false)}
}
P.toolkit={extend,filters,terms,accept,mount}
})()
