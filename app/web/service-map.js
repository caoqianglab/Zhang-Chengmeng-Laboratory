/* Explicit mapping of published counts for a single service. No label inference. */
(()=>{
const {esc:e,icon:i}=P
P.serviceMap=(form,s,k)=>{
 if(!['care','omnibus'].includes(k))return
 const sources=s.library.filter(a=>a.status==='included').flatMap(a=>P.tableGroups(a).map(g=>({a,g})))
 if(!sources.length)return
 const box=document.createElement('details'),multi=k==='omnibus',text=form.elements.text
 box.className='callout sm-map'
 box.innerHTML=`<summary>Map four responses from an included article</summary>
 <div class="stack"><p>Choose one service with four mutually exclusive answers. Check the wording, order and recall window against the article. Use unweighted counts.</p>
 <label class="field">Source table<select id="smSource"><option value="">Choose a table</option>${sources.map(({a,g},j)=>`<option value="${j}">${e(g.pmcid)} · T${g.table} / G${g.grid} · ${e(g.caption||a.title)}</option>`).join('')}</select></label>
 <div id="smRows" class="stack"></div><div id="smGrid" class="stack"></div></div>`
 form.before(box)
 const $=q=>box.querySelector(q),grid=$('#smGrid'),rows=$('#smRows')
 let selected
 function update(){
  grid.replaceChildren()
  const {g,a}=selected,keys=[...rows.querySelectorAll('select')].map(x=>x.value)
  if(keys.includes(''))return
  if(new Set(keys).size!==4){grid.textContent='Choose four distinct rows.';return}
  const rr=keys.map(key=>g.rows.find(r=>r.row===+key))
  if(new Set(rr.map(r=>r.section||'')).size>1){grid.textContent='These rows belong to different sections. Choose a single service.';return}
  const cols=[]
  for(const h of rr[0].cells){
   let j=h.column, label=String(g.headers[j-1]||'Column '+j)
   if(j===1||/[%％]|\b(?:p[- ]?values?|percent(?:age)?s?|pct|proportions?|ratios?)\b/i.test(label))continue
   const cells=rr.map(r=>r.cells.find(c=>c.column===j))
   // XML text alone can join a count to a numeric note or an adjacent paragraph.
   if(!cells.every(c=>c&&c.rowspan===1&&c.colspan===1&&c.value===c.raw_text.trim()&&/^[0-9]{1,10}$/.test(c.value)&&+c.value<=1e9))continue
   const vals=cells.map(c=>+c.raw_text)
   const total=vals.reduce((x,y)=>x+y,0)
   const pooled=/(?:^|\s*\/\s*)(?:all|(?:grand\s+)?total|overall|combined)(?:$|\s|\/|\(|:)/i.test(label.trim())
   cols.push({j,label,vals,total,pooled})
  }
  if(!cols.length){grid.textContent='No complete columns of four integer counts were found. Review the original table.';return}
  grid.innerHTML=`<strong>${multi?'Select disjoint groups in source order':'Select one count column'}</strong>
  <div class="table-wrap"><table><thead><tr><th>Source column</th><th>Wanted, received</th><th>Wanted, unmet</th><th>Other, received</th><th>Other, neither</th><th>Answers</th></tr></thead>
  <tbody>${cols.map((c,j)=>`<tr><td><label><input type="${multi?'checkbox':'radio'}" name="smCol" value="${c.j}" ${multi&&c.pooled?'disabled':''}> ${e(c.label)} · C${c.j}</label></td>${[...c.vals,c.total].map(n=>'<td>'+n+'</td>').join('')}</tr>`).join('')}</tbody></table></div>
  <p class="small">${multi?'Compare unmet need among all who answered. Exclude totals and overlapping groups.':'The sum of the four counts is the base for all answers.'} Only complete integer columns are shown. Check column labels and item eligibility.</p>
  <label class="row"><input type="checkbox" id="smConfirm"> I checked the row meanings, counts and denominators.${multi?' These groups are disjoint.':''}</label>
  <div class="row"><button type="button" id="smUse" disabled>${i('arrow-down')} Use selected counts</button><span id="smHint" role="status" class="small"></span></div>`
  const choices=()=>cols.filter(c=>$('input[name=smCol][value="'+c.j+'"]').checked)
  for(const input of grid.querySelectorAll('input'))input.onchange=()=>{
   if(input.id!=='smConfirm')$('#smConfirm').checked=false
   const n=choices().length
   $('#smUse').disabled=!$('#smConfirm').checked||(multi?n<2||n>100:n!==1)
   $('#smHint').textContent=multi&&(n<2||n>100)?'Choose 2–100 groups.':''
  }
  $('#smUse').onclick=()=>{
   const picked=choices()
   if(!$('#smConfirm').checked||$('#smUse').disabled)return
   if(P.state()!==s||!s.library.includes(a)||a.status!=='included'||!P.tableGroups(a).includes(g)){
    grid.textContent='The source table changed. Reopen the calculator and select the current article.'
    return
   }
   const values=picked.map(c=>multi?[c.vals[1],c.total].join(','):c.vals.join(',')).join('\n')
   if(text.value.trim()&&text.value!==values&&!confirm('Replace the current calculator input with the selected counts?'))return
   text.value=values;text.dispatchEvent(new Event('input',{bubbles:true}))
   const where=g.pmcid+' · Table '+g.table+' · Grid '+g.grid+' · Rows '+keys.join(', ')+' · '+picked.map(c=>'C'+c.j+' '+c.label).join(' / ')
   form.mapped={source:'Methods toolkit · '+where,refs:[a.id],values}
   form.querySelector('#mFileNote').textContent='Linked to '+where+'. Editing the numbers removes this link.'
   box.open=false;text.focus()
  }
 }
 $('#smSource').onchange=ev=>{
  rows.replaceChildren();grid.replaceChildren()
  if(ev.target.value==='')return
  selected=sources[+ev.target.value]
  const opts=selected.g.rows.filter(r=>r.row_kind==='data').map(r=>`<option value="${r.row}">R${r.row} · ${e([r.section,r.row_label||r.cells[0].value].filter(Boolean).join(' / '))}</option>`).join('')
  rows.innerHTML=['Wanted and received','Wanted but unmet','Did not want, received','Did not want, did not receive'].map((name,j)=>`<label class="field">${name}<select id="smRow${j}"><option value="">Select a row</option>${opts}</select></label>`).join('')
  for(let selector of rows.querySelectorAll('select'))selector.onchange=update
 }
 text.addEventListener('input',()=>{delete form.mapped})
}
})()

