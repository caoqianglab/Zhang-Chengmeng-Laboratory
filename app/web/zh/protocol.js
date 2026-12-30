(()=>{
const {esc:e,el,icon:i}=P
const pieces=[
 ['benefit','优先事项与社群获益','谁提出这个问题？谁有权修改？什么结果对社群有用？'],
 ['eligible','研究人群与情境','说明纳入条件、研究场景及时间。描述参与者如何界定自身身份。'],
 ['measure','主要结局或解读目标','明确测量构念、单位、时间点及有实际意义的变化，或拟关注的主题。'],
 ['denom','分母与参与情况','明确人数、访视次数及多选的计数方式，区分拒答、跳过和未提问。'],
 ['method','分析与其他可能解释','列明计划开展的比较、协变量、证据综合标准、敏感性分析或编码方法。'],
 ['release','发布与结果反馈计划','记录报告阈值、引述许可、伙伴审阅及无障碍呈现形式。']]
const digest=async value=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(JSON.stringify(value)))),x=>x.toString(16).padStart(2,'0')).join('')
const fields=[['question','研究问题'],...pieces]
P.register('protocol',(root,s)=>{
 let p=s.protocol;p.versions??=[]
 const selected=()=>Object.fromEntries(fields.map(([k])=>[k,k==='question'?s.question||'':p[k]||'']))
 let latest=p.versions.at(-1)
 root.innerHTML=`<div class="pw-columns" style="margin-top:0;align-items:start"><form class="stack card" id="protoForm">
 <div class="between"><h2>分析计划</h2><span class="pill" id="protoCount"></span></div>
 <label class="field">研究问题<textarea name="question" maxlength="1200" required>${e(s.question)}</textarea></label>
 ${pieces.map(([k,title,hint])=>`<label class="field">${title}<textarea maxlength="5000" name="${k}" required placeholder="${e(hint)}">${e(p[k])}</textarea></label>`).join('')}
 <label class="field">${latest?'修订原因':'审阅状态或决策背景'}<textarea name="why" maxlength="1200" required placeholder="说明所作决定及其与分析时间的先后关系。">${e(p.why)}</textarea></label>
 <div class="row"><button class="primary">${i('bookmark-check')} 记录版本</button><button type="button" id="protoDraft">${i('download')}草稿文本</button></div>
 <div id="protoMsg" role="alert"></div></form>
 <div class="stack"><section class="card stack"><h3>版本历史</h3><p class="muted">在分析前保存方案，并说明各项修订。每个版本均包含 SHA-256 指纹。本地时间戳不等同于公开注册。</p>
 <div id="protoTimeline" class="stack"></div>${latest?'<button id="protoExport">下载历史记录</button>':''}</section>
 <section class="card stack"><h3>与所选版本的差异</h3>${latest?`<select id="protoCompare" aria-label="参照版本">${p.versions.map((v,j)=>`<option value="${j}" ${v===latest?'selected':''}>版本 ${j+1}</option>`).join('')}</select>`:''}<div id="protoDiff" class="stack"></div></section></div></div>`
 let form=el('protoForm')
 function status(){
 let cur=selected(),v=p.versions[Number(el('protoCompare')?.value)]
 el('protoCount').textContent=Object.values(cur).filter(x=>x.trim()).length+' / 7 个字段'
 el('protoDiff').innerHTML=v?fields.filter(([k])=>cur[k]!==v.values[k]).map(([k,title])=>`<div><h4>${title}</h4><p class="muted small">已保存</p><pre>${e(v.values[k])}</pre><p class="muted small">当前</p><pre>${e(cur[k])}</pre></div>`).join('')||'自此版本以来没有变更。':'先记录初始方案，以便日后比较决策。'
 }
 if(latest){
 el('protoCompare').onchange=status
 el('protoExport').onclick=()=>P.download('研究方案版本.json',JSON.stringify(p.versions,null,2),'application/json')
 }
 const timeline=el('protoTimeline')
 Promise.all(p.versions.map(async(v,j)=>{
 const {hash,...payload}=v,matched=hash===await digest(payload)&&v.previous===(j?p.versions[j-1].hash:null)
 return `<details><summary>版本 ${j+1} · ${e(String(v.when).slice(0,10))}</summary><p>${e(v.why)}</p><p class="small muted">${matched?'指纹相符':'指纹或上一版本链接不符'} · ${e(hash)}</p>${fields.map(([k,h])=>`<p><b>${h}</b><br>${e(v.values[k])}</p>`).join('')}</details>`
 })).then(html=>timeline.innerHTML=html.join('')||'<span class="small muted">暂无版本记录</span>')
 form.oninput=ev=>{let a=ev.target;if(a.name==='question')s.question=a.value;else p[a.name]=a.value;P.save();status()}
 el('protoDraft').onclick=()=>P.download('研究计划.txt',fields.map(([k,h])=>h+'\n'+selected()[k]).join('\n\n'))
 form.onsubmit=async ev=>{ev.preventDefault();let values=selected()
 if(Object.values(values).some(x=>!x.trim())||!p.why?.trim()){el('protoMsg').textContent='请填完所有字段并记录决策。';return}
 if(latest&&fields.every(([k])=>values[k]===latest.values[k])){el('protoMsg').textContent='当前方案与上一版本相同。';return}
 const button=form.querySelector('button.primary')
 if(button.disabled)return
 button.disabled=true
 const obj={when:new Date().toISOString(),values,why:p.why,previous:latest?.hash||null}
 try{
  obj.hash=await digest(obj)
  if(!form.isConnected||P.state()!==s)return
  if(p.versions.at(-1)!==latest||p.why!==obj.why||fields.some(([k])=>selected()[k]!==values[k])){
   el('protoMsg').textContent='记录期间方案发生变更。请核对当前草稿并重新记录。';return
  }
  p.versions.push(obj);p.why='';P.save('已记录方案版本 '+p.versions.length);P.refresh();P.toast('版本已记录至当前项目。请保存一份本地副本。')
 }catch{if(form.isConnected)el('protoMsg').textContent='无法记录此版本，草稿未改变。'}
 finally{button.disabled=false}
 }
 status()
})
})()
