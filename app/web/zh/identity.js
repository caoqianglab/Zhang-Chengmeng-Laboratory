/* Response audit. Exact self-reported responses, one row per respondent. */
(() => {
'use strict';
function readSurvey(input,separator=','){
 const str=String(input).replace(/^\uFEFF/,'');
 if(!str.trim()||str.length>10000000) throw Error('请选择非空且不超过 10 MB 的表格。');
 if(str.includes('\u0000')||str.includes('\uFFFD')) throw Error('请使用有效的 UTF-8 文本。');
 const rows=[];let row=[],part='',quoted=false,closed=false,touched=false,fields=0;
 const commit=()=>{row.push(part.trim());part='';closed=false;if(++fields>1500000)throw Error('请减少列数或行数。');};
 const line=(terminated=false)=>{if(!touched&&!(terminated&&rows[0]?.length===1))return;commit();rows.push(row);row=[];touched=false;if(rows.length>100001)throw Error('回答数量不可超过 100,000 条。');};
 for(let i=0;i<str.length;i++){
  const c=str[i];
  if(quoted){
   if(c==='"'){if(str[i+1]==='"'){part+='"';i++;}else{quoted=false;closed=true;}}
   else part+=c;
  }else if(c===separator){touched=true;commit();}
  else if(c==='\n'||c==='\r'){line(true);if(c==='\r'&&str[i+1]==='\n')i++;}
  else if(c==='"'&&!part&&!closed){touched=true;quoted=true;}
  else if(closed&&!/\s/.test(c)||c==='"'){throw Error('请检查 CSV 中用引号括起的字段。内部双引号须连续写两次。');}
  else{part+=c;touched=true;}
 }
 if(quoted)throw Error('带引号的字段缺少结束引号。');
 line();
 const header=rows.shift();
 if(!header||!rows.length||header.some(x=>!x||x.length>140)||new Set(header).size!==header.length)throw Error('首行列名须唯一，且至少提供一条回答。');
 if(rows.some(r=>r.length!==header.length))throw Error('各行长度不一，请检查分隔符和引号。');
 return {header,rows};
}
function calculate(values,settings) {
 const {sep,k}=settings;
 if(!sep?.trim()||sep.length>12)throw Error('请设置长度为 1–12 个字符的选项分隔符。');
 if(sep!==sep.trim())throw Error('请去掉分隔符首尾的空格，选项两侧的空格会自动去除。');
 if(!Number.isInteger(k)||k<5||k>500)throw Error('单元格最小计数须为 5–500 的整数。');
 const markers=new Map();
 for(const key of ['declined','blank','notAsked']){
  for(const v of (settings[key]||'').split(/\r?\n/).map(x=>x.trim()).filter(Boolean)){
   if(markers.has(v)||v.includes(sep))throw Error('请使用互不相同且不含选项分隔符的状态编码。');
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
  if(parts.some(x=>!x))throw Error('两个分隔符之间存在空选项，请先更正输入再分析。');
  if(parts.length>1&&parts.some(t=>markers.has(t)))throw Error('同一回答中同时出现状态编码和其他选项，请在源数据中核查后再计数。');
  if(markers.has(raw)){missing[markers.get(raw)]++;continue;}
  if(parts.some(x=>x.length>140||/[\n\r]/.test(x)))throw Error('请使用简短的选项标签。叙述性文本请保留在定性研究区。');
  const choices=[...new Set(parts)];
  if(choices.length>24)throw Error('同一回答包含超过 24 个选项，请检查分隔符。');
  if(parts.length!==choices.length)dup=true;
  answered++;multi+=Number(choices.length>1);total+=choices.length;
  const ids=[];
  for(const choice of choices){
   if(!counts.has(choice))counts.set(choice,{label:choice,n:0,id:counts.size,rows:[]});
   if(counts.size>120)throw Error('不同回答超过 120 种。请检查是否包含自由文本或可识别身份的字段。');
   const record=counts.get(choice);record.n++;record.rows.push(answered-1);
   for(const j of ids){const t=key(record.id,j);pairs.set(t,(pairs.get(t)||0)+1);}
   ids.push(record.id);
  }
 }
 if(answered<k)throw Error('已回答的行数不足，无法按当前最小计数显示核查结果。');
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
const pct=(n,d)=>d==null||n==null?'已隐去':(100*n/d).toFixed(1)+'%';
const val=x=>x==null?'已隐去':x.toLocaleString('en-US');
const button=(action,name,ic,cl='')=>`<button type="button" class="${cl}" data-ia="${action}">${ico(ic)}${h(name)}</button>`;
function brief(r){
 const lines=[`已回答 ${r.answered} 行。单元格最小计数为 ${r.k}。`];
 if(r.flow)lines.push(`符合条件的 ${r.eligible} 行中，${pct(r.answered,r.eligible)} 已回答。拒答 ${r.missing.declined}，空白 ${r.missing.blank}，未提问 ${r.missing.notAsked}。`);
 if(r.multi!==null)lines.push(`${r.multi} 位应答者（${pct(r.multi,r.answered)}）选择了多个选项。逐行去重后共计 ${r.total} 次选择。`);
 if(r.withheld||!r.flow||r.multi===null)lines.push('部分计数及关联边际合计已隐去。');
 return lines.join(' ');
}
function responseTable(r,reveal){
 return [['回答','应答者','占已回答者 %','占符合条件者 %',...(r.alternative?['占排除拒答后符合条件者 %']:[]),'占选择总次数 %'],
 ...r.labels.map(x=>[reveal?x.label:x.alias,x.n,pct(x.n,r.answered),pct(x.n,r.eligible),...(r.alternative?[pct(x.n,r.alternative)]:[]),pct(x.n,r.total)])];
}
function exportRows(r){
 const rows=[['指标','数值'],['单元格最小计数',r.k],['已回答',r.answered],['符合条件',r.eligible??'已隐去'],['选择总次数',r.total??'已隐去'],['多选',r.multi??'已隐去'],['多选者占已回答者比例',pct(r.multi,r.answered)]];
 if(r.flow)rows.push(['未提问',r.missing.notAsked],['空白',r.missing.blank],['拒答',r.missing.declined]);
 if(r.alternative)rows.push(['符合条件（排除拒答）',r.alternative]);
 if(r.labels.length)rows.push([], ...responseTable(r,false),[],['共同选择',...r.labels.map(x=>x.alias)],...r.cells.map((row,i)=>[r.labels[i].alias,...row]));
 return rows;
}
function output(r,reveal){
 const t=responseTable(r,reveal);
 return `<article class="card ia-stack">
  <div class="between"><div><span class="ia-kicker">回答分母</span><h2>哪些人计入分母？</h2></div><div class="row">${button('pin','固定摘要','pin')}${button('csv','汇总 CSV','download')}</div></div>
  <div class="ia-metrics">${[['符合条件的行数',val(r.eligible)],['已回答行数',val(r.answered)],['选择总次数',val(r.total)],['多选者占已回答者比例',pct(r.multi,r.answered)]].map(([l,v])=>`<div><span>${l}</span><strong>${v}</strong></div>`).join('')}</div>
  ${r.flow?`<div class="ia-flow"><span>收到 <b>${r.submitted}</b></span><span>未提问 <b>${r.missing.notAsked}</b></span><span>空白 <b>${r.missing.blank}</b></span><span>拒答 <b>${r.missing.declined}</b></span>${r.multi!==null?`<span>多选 <b>${r.multi}</b></span>`:''}${r.alternative?`<span>备选分母 <b>${r.alternative}</b></span>`:''}</div>`:'<p class="ia-warning">某类无应答计数低于最小值，相关总数与基于符合条件人数的百分比已一并隐去。</p>'}
  ${r.dup?'<p class="small muted">同一行内的重复选择只计一次，原始文件保持不变。</p>':''}
  ${r.withheld||r.total===null?`<p class="ia-warning">部分计数或相关边际合计因最低行数要求（${r.k} 行）而隐去。只要有标签被隐去，或单选、多选任一计数过小，选择总次数与多选率就会一并隐去。</p>`:''}
  <p class="small muted">符合条件的行不含未被提问者。已回答的行至少包含一个选项。别名仅用于本次结果。导出不含原始措辞、文件名或回答编码。</p>
 </article>
 ${r.labels.length?`<article class="card ia-stack">
 <div class="between"><h2>分母敏感性分析</h2>${button('reveal',reveal?'隐藏原文':'在本机显示原文',reveal?'eye-off':'eye')}</div>
 <p>每位应答者的每个选项只计一次。应答者百分比之和可超过 100%。${r.alternative?'备选分母保留空白，排除明确拒答。':''}</p>
 <div class="table-wrap"><table><thead><tr>${t[0].map(x=>`<th>${h(x)}</th>`).join('')}</tr></thead>
 <tbody>${t.slice(1).map((row,i)=>`<tr><th scope="row">${reveal?`<span class="pill">${r.labels[i].alias}</span> `:''}${h(row[0])}</th>${row.slice(1).map((x,j)=>`<td>${h(x)}${j>0&&x!=='已隐去'?`<div class="ia-track"><span style="width:${x}"></span></div>`:''}</td>`).join('')}</tr>`).join('')}</tbody></table></div>
 </article>
 <article class="card ia-stack"><h2>共同选择矩阵</h2>
 <p>非对角线单元格为同时选择两个选项的人数。对角线为各选项的总人数。各单元格之间存在重叠。</p>
 <div class="table-wrap"><table class="ia-matrix"><thead><tr><th>选项对</th>${r.labels.map(x=>`<th>${x.alias}</th>`).join('')}</tr></thead><tbody>
 ${r.cells.map((row,i)=>`<tr><th scope="row">${r.labels[i].alias}</th>${row.map((v,j)=>`<td class="${i===j?'ia-diag':''}" style="background-color:rgba(99,192,235,${(0.07+0.45*v/r.answered).toFixed(3)})">${v}</td>`).join('')}</tr>`).join('')}
 </tbody></table></div></article>`:`<article class="card">没有选项标签同时通过计数及其补集检查。请先评估研究设计，再分享细分结果。</article>`}
 <details class="card"><summary>隐去规则</summary><p>显示的每个选项及其补集均须达到最小计数。按频数从高到低依次检查，若某选项与已保留的任一选项组合后会暴露同时选择、仅选其一或均不选的较小计数，则隐去该选项。恰有两个选项时，已回答者中均不选的人数为结构性零。保留选项的每种已观测组合也须达到最小计数。隐去规则针对单次输出。分享前请评估多次提取及具体情境中的风险。</p></details>`;
}
P.register('identity',(root,s)=>{
 let data=null,result=null,reveal=false,busy=false;
 const mount=()=>{
 root.innerHTML=`<div class="ia-root ia-stack">
 <section class="card ia-stack">
 <div class="between"><h2>${data?'定义回答集':'每位应答者一行'}</h2>${data?button('clear','卸载表格','x'):`<span class="pill">${ico('lock')} 本地会话</span>`}</div>
 ${data?`<form class="ia-stack">
 <p>${data.header.length} 列已加载。请选择包含同一题全部选项的字段。保留标签拼写及大小写，去除首尾空格。</p>
 <div class="ia-fields">
 <label class="field">回答字段<select name="column" required><option value="">选择列</option>${data.header.map((x,i)=>`<option value="${i}">${h(x)}</option>`).join('')}</select></label>
 <label class="field">选项分隔符<input name="sep" value=";" maxlength="12" required><small>指定单一分隔符，例如分号或竖线</small></label>
 <label class="field">单元格最小计数<input type="number" name="k" value="5" min="5" max="500" required><small>适用于计数及其补集</small></label></div>
 <div class="ia-fields">${[['declined','拒答编码','明确拒绝回答'],['blank','空白编码','空单元格始终计为空白'],['notAsked','未提问编码','不在符合条件的分母内']].map(([name,title,hint])=>`<label class="field">${title}<textarea name="${name}" rows="2" placeholder="每行一个编码"></textarea><small>${hint}</small></label>`).join('')}</div>
 <label class="ia-check"><input type="checkbox" name="compare">比较排除明确拒答者的备选分母</label>
 <label class="ia-check"><input type="checkbox" name="reviewed" required>我已核查分隔符和所有无应答编码。每行对应不同的应答者。</label>
 <div class="row"><button type="submit" class="primary">${ico('play')} 运行核查</button><span class="small muted">所有未标记的取值均计为所选选项。</span></div>
 </form>`:
 `<div class="ia-intake">
 <div class="ia-stack">
 <p>请使用已去标识的 CSV 或 TSV，将多项回答放在同一列中。单列表中的空行视为空白回答。保留参与者的原始表述，先移除姓名、联系方式和可识别个人身份的自由文本。</p>
 <label class="field">列分隔符<select id="ia-sep"><option value=",">逗号 · CSV</option><option value="tab">制表符 · TSV</option><option value=";">分号</option></select></label>
 <div class="row">${button('choose','选择文件','upload','primary')}<input id="ia-file" hidden type="file" accept=".csv,.tsv,.txt">${button('template','空白 CSV','download')}</div>
 <label class="field">或粘贴表格<textarea id="ia-raw" rows="4" placeholder="包含一行表头"></textarea></label>
 <div class="row">${button('paste','读取粘贴的表格','clipboard')}</div></div>
 <aside class="ia-stack"><span class="ia-kicker">非互斥回答</span><h3>保留重叠</h3><p>一份回答可计入多个选项。比较不同分母，同时保留每位参与者选择的全部类别。</p>
 <ol><li>区分拒答、空白及未提问。</li><li>比较占应答人数的比例和占选择总次数的比例。</li><li>查看成对计数，同时隐去关联的低频单元格。</li></ol><p class="small">不推断身份认同。原始回答留在本页，离开时会清空核查结果。</p></aside>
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
    if(file.size>10000000)return status('请选择不超过 10 MB 的文件。');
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
    if(!f.reviewed||!f.column)throw Error('请选择字段并确认回答结构。');
    result=calculate(data.rows.map(r=>r[Number(f.column)]),{...f,k:Number(f.k)});
    q('#ia-results').innerHTML=output(result,false);
    q('#ia-results').scrollIntoView({block:'start'});
   }catch(err){status(err.message);}
 };
 root.onclick=e=>{
   const act=e.target.closest('[data-ia]')?.dataset.ia;
   if(!act||busy)return;
   if(act==='clear'){data=null;result=null;reveal=false;mount();return;}
   if(act==='template')return P.download('应答模板.csv',P.csv([['responses','context']]),'text/csv;charset=utf-8');
   if(act==='choose'){q('#ia-file').click();return;}
   if(act==='paste'){try{load(q('#ia-raw').value);}catch(err){status(err.message);}return;}
   if(!result)return;
   if(act==='reveal'){
    if(!reveal&&!confirm('在当前屏幕显示可报告选项的原文？请避免在共享屏幕上操作。'))return;
    reveal=!reveal;q('#ia-results').innerHTML=output(result,reveal);
   }
   if(act==='pin'&&confirm('固定不含选项标签的汇总摘要？该摘要可能纳入报告。'))P.pin({title:'回答分母核查',body:brief(result),source:'应答核查'});
   if(act==='csv'&&confirm('仅使用本地别名导出计数？分享或合并提取结果前请评估披露风险。'))P.download('应答核查.csv','\uFEFF'+P.csv(exportRows(result)),'text/csv;charset=utf-8');
 };
});
})();
