(()=>{
const {esc:e,el,icon:i}=P
const pieces=[
 ['benefit','Priority and community benefit','Who proposed this question, who can change it and what would count as a useful result?'],
 ['eligible','Population and context','Describe eligibility, setting and period. State how participants define their own identities.'],
 ['measure','Primary outcome or interpretive aim','Define the construct, unit, time point, and meaningful change or thematic focus.'],
 ['denom','Denominator and participation','Specify how to count people, visits and multiple selections. Separate declined, skipped and unasked items.'],
 ['method','Analysis and alternative explanations','Name the planned comparison, covariates, synthesis criteria, sensitivity checks or coding approach.'],
 ['release','Release and return plan','Record reporting thresholds, permission for quotations, partner review and accessible formats.']]
const digest=async value=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(value)))),x=>x.toString(16).padStart(2,'0')).join('')
const fields=[['question','Research question'],...pieces]
P.register('protocol',(root,s)=>{
 let p=s.protocol;p.versions??=[]
 const selected=()=>Object.fromEntries(fields.map(([k])=>[k,k==='question'?s.question||'':p[k]||'']))
 let latest=p.versions.at(-1)
 root.innerHTML=`<div class="pw-columns" style="margin-top:0;align-items:start"><form class="stack card" id="protoForm">
 <div class="between"><h2>Analysis plan</h2><span class="pill" id="protoCount"></span></div>
 <label class="field">Research question<textarea name="question" maxlength="1200" required>${e(s.question)}</textarea></label>
 ${pieces.map(([k,title,hint])=>`<label class="field">${title}<textarea maxlength="5000" name="${k}" required placeholder="${e(hint)}">${e(p[k])}</textarea></label>`).join('')}
 <label class="field">${latest?'Reason for amendment':'Review status or decision context'}<textarea name="why" maxlength="1200" required placeholder="Identify the decision and its timing relative to analysis.">${e(p.why)}</textarea></label>
 <div class="row"><button class="primary">${i('bookmark-check')} Record version</button><button type="button" id="protoDraft">${i('download')} Draft text</button></div>
 <div id="protoMsg" role="alert"></div></form>
 <div class="stack"><section class="card stack"><h3>Version history</h3><p class="muted">Save the plan before analysis and explain amendments. Each version includes a SHA-256 fingerprint. A local timestamp is not a public registration.</p>
 <div id="protoTimeline" class="stack"></div>${latest?'<button id="protoExport">Download history</button>':''}</section>
 <section class="card stack"><h3>Changes since a version</h3>${latest?`<select id="protoCompare" aria-label="Reference version">${p.versions.map((v,j)=>`<option value="${j}" ${v===latest?'selected':''}>Version ${j+1}</option>`).join('')}</select>`:''}<div id="protoDiff" class="stack"></div></section></div></div>`
 let form=el('protoForm')
 function status(){
 let cur=selected(),v=p.versions[Number(el('protoCompare')?.value)]
 el('protoCount').textContent=Object.values(cur).filter(x=>x.trim()).length+' / 7 fields'
 el('protoDiff').innerHTML=v?fields.filter(([k])=>cur[k]!==v.values[k]).map(([k,title])=>`<div><h4>${title}</h4><p class="muted small">Saved</p><pre>${e(v.values[k])}</pre><p class="muted small">Current</p><pre>${e(cur[k])}</pre></div>`).join('')||'No changes since this version.':'Record an initial plan to compare later decisions.'
 }
 if(latest){
 el('protoCompare').onchange=status
 el('protoExport').onclick=()=>P.download('Protocol-versions.json',JSON.stringify(p.versions,null,2),'application/json')
 }
 const timeline=el('protoTimeline')
 Promise.all(p.versions.map(async(v,j)=>{
 const {hash,...payload}=v,matched=hash===await digest(payload)&&v.previous===(j?p.versions[j-1].hash:null)
 return `<details><summary>Version ${j+1} · ${e(String(v.when).slice(0,10))}</summary><p>${e(v.why)}</p><p class="small muted">${matched?'Fingerprint matches':'Fingerprint or previous link differs'} · ${e(hash)}</p>${fields.map(([k,h])=>`<p><b>${h}</b><br>${e(v.values[k])}</p>`).join('')}</details>`
 })).then(html=>timeline.innerHTML=html.join('')||'<span class="small muted">No versions recorded</span>')
 form.oninput=ev=>{let a=ev.target;if(a.name==='question')s.question=a.value;else p[a.name]=a.value;P.save();status()}
 el('protoDraft').onclick=()=>P.download('Study-plan.txt',fields.map(([k,h])=>h+'\n'+selected()[k]).join('\n\n'))
 form.onsubmit=async ev=>{ev.preventDefault();let values=selected()
 if(Object.values(values).some(x=>!x.trim())||!p.why?.trim()){el('protoMsg').textContent='Complete all fields and document the decision.';return}
 if(latest&&fields.every(([k])=>values[k]===latest.values[k])){el('protoMsg').textContent='The plan matches the previous version.';return}
 const button=form.querySelector('button.primary')
 if(button.disabled)return
 button.disabled=true
 const obj={when:new Date().toISOString(),values,why:p.why,previous:latest?.hash||null}
 try{
  obj.hash=await digest(obj)
  if(!form.isConnected||P.state()!==s)return
  if(p.versions.at(-1)!==latest||p.why!==obj.why||fields.some(([k])=>selected()[k]!==values[k])){
   el('protoMsg').textContent='The plan changed during recording. Review the current draft and record it again.';return
  }
  p.versions.push(obj);p.why='';P.save('Recorded protocol version '+p.versions.length);P.refresh();P.toast('Version recorded in this project. Save a local copy.')
 }catch{if(form.isConnected)el('protoMsg').textContent='Could not record this version. Your draft is unchanged.'}
 finally{button.disabled=false}
 }
 status()
})
})()
