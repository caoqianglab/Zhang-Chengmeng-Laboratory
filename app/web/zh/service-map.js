/* Explicit mapping of published counts for a single service. No label inference. */
(()=>{
const {esc:e,icon:i}=P
P.serviceMap=(form,s,k)=>{
 if(!['care','omnibus'].includes(k))return
 const sources=s.library.filter(a=>a.status==='included').flatMap(a=>P.tableGroups(a).map(g=>({a,g})))
 if(!sources.length)return
 const box=document.createElement('details'),multi=k==='omnibus',text=form.elements.text
 box.className='callout sm-map'
 box.innerHTML=`<summary>映射已纳入文献的四类回答</summary>
 <div class="stack"><p>选择一项有四种互斥回答的服务。请对照文献核查原文、顺序和回忆时段，并使用未加权计数。</p>
 <label class="field">来源表格<select id="smSource"><option value="">选择表格</option>${sources.map(({a,g},j)=>`<option value="${j}">${e(g.pmcid)} · 表 ${g.table} / 数据表 ${g.grid} · ${e(g.caption||a.title)}</option>`).join('')}</select></label>
 <div id="smRows" class="stack"></div><div id="smGrid" class="stack"></div></div>`
 form.before(box)
 const $=q=>box.querySelector(q),grid=$('#smGrid'),rows=$('#smRows')
 let selected
 function update(){
  grid.replaceChildren()
  const {g,a}=selected,keys=[...rows.querySelectorAll('select')].map(x=>x.value)
  if(keys.includes(''))return
  if(new Set(keys).size!==4){grid.textContent='请选择 4 个不同的行。';return}
  const rr=keys.map(key=>g.rows.find(r=>r.row===+key))
  if(new Set(rr.map(r=>r.section||'')).size>1){grid.textContent='所选行属于不同部分，请选择同一项服务。';return}
  const cols=[]
  for(const h of rr[0].cells){
   let j=h.column, label=String(g.headers[j-1]||'列 '+j)
   if(j===1||/[%％]|\b(?:p[- ]?values?|percent(?:age)?s?|pct|proportions?|ratios?)\b/i.test(label))continue
   const cells=rr.map(r=>r.cells.find(c=>c.column===j))
   // XML text alone can join a count to a numeric note or an adjacent paragraph.
   if(!cells.every(c=>c&&c.rowspan===1&&c.colspan===1&&c.value===c.raw_text.trim()&&/^[0-9]{1,10}$/.test(c.value)&&+c.value<=1e9))continue
   const vals=cells.map(c=>+c.raw_text)
   const total=vals.reduce((x,y)=>x+y,0)
   const pooled=/(?:^|\s*\/\s*)(?:all|(?:grand\s+)?total|overall|combined)(?:$|\s|\/|\(|:)/i.test(label.trim())
   cols.push({j,label,vals,total,pooled})
  }
  if(!cols.length){grid.textContent='未找到完整包含 4 个整数计数的列。请核对原表。';return}
  grid.innerHTML=`<strong>${multi?'按来源顺序选择互斥组':'选择一个计数列'}</strong>
  <div class="table-wrap"><table><thead><tr><th>来源列</th><th>希望，已获得</th><th>希望，未获得</th><th>其他，已获得</th><th>其他，两者均无</th><th>回答</th></tr></thead>
  <tbody>${cols.map((c,j)=>`<tr><td><label><input type="${multi?'checkbox':'radio'}" name="smCol" value="${c.j}" ${multi&&c.pooled?'disabled':''}> ${e(c.label)} · 第 ${c.j} 列</label></td>${[...c.vals,c.total].map(n=>'<td>'+n+'</td>').join('')}</tr>`).join('')}</tbody></table></div>
  <p class="small">${multi?'比较所有回答者中需求未满足的比例。请排除合计和重叠分组。':'四项计数之和为全部回答的分母。'} 仅显示含完整整数计数的列。请检查列标签和该题的作答资格。</p>
  <label class="row"><input type="checkbox" id="smConfirm">我已核查行含义、计数和分母。${multi?' 各组互不重叠。':''}</label>
  <div class="row"><button type="button" id="smUse" disabled>${i('arrow-down')} 使用所选计数</button><span id="smHint" role="status" class="small"></span></div>`
  const choices=()=>cols.filter(c=>$('input[name=smCol][value="'+c.j+'"]').checked)
  for(const input of grid.querySelectorAll('input'))input.onchange=()=>{
   if(input.id!=='smConfirm')$('#smConfirm').checked=false
   const n=choices().length
   $('#smUse').disabled=!$('#smConfirm').checked||(multi?n<2||n>100:n!==1)
   $('#smHint').textContent=multi&&(n<2||n>100)?'请选择 2–100 个组。':''
  }
  $('#smUse').onclick=()=>{
   const picked=choices()
   if(!$('#smConfirm').checked||$('#smUse').disabled)return
   if(P.state()!==s||!s.library.includes(a)||a.status!=='included'||!P.tableGroups(a).includes(g)){
    grid.textContent='来源表格已更改。请重新打开计算器并选择当前文献。'
    return
   }
   const values=picked.map(c=>multi?[c.vals[1],c.total].join(','):c.vals.join(',')).join('\n')
   if(text.value.trim()&&text.value!==values&&!confirm('使用所选计数替换当前计算器输入？'))return
   text.value=values;text.dispatchEvent(new Event('input',{bubbles:true}))
   const where=g.pmcid+' · 表 '+g.table+' · 数据表 '+g.grid+' · 行 '+keys.join(', ')+' · '+picked.map(c=>'第 '+c.j+' 列 '+c.label).join(' / ')
   form.mapped={source:'统计方法工具箱 · '+where,refs:[a.id],values}
   form.querySelector('#mFileNote').textContent='已关联 '+where+'。修改数值后将解除此关联。'
   box.open=false;text.focus()
  }
 }
 $('#smSource').onchange=ev=>{
  rows.replaceChildren();grid.replaceChildren()
  if(ev.target.value==='')return
  selected=sources[+ev.target.value]
  const opts=selected.g.rows.filter(r=>r.row_kind==='data').map(r=>`<option value="${r.row}">第 ${r.row} 行 · ${e([r.section,r.row_label||r.cells[0].value].filter(Boolean).join(' / '))}</option>`).join('')
  rows.innerHTML=['希望且已获得','希望但未获得','不希望获得，但已获得','不希望获得，且未获得'].map((name,j)=>`<label class="field">${name}<select id="smRow${j}"><option value="">选择行</option>${opts}</select></label>`).join('')
  for(let selector of rows.querySelectorAll('select'))selector.onchange=update
 }
 text.addEventListener('input',()=>{delete form.mapped})
}
})()
