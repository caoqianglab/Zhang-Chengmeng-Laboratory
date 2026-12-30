/* Private working tables live in this tab. Only derived estimates enter the project. */
(() => {
'use strict';
const {esc, icon} = window.P;
const tables = new WeakMap();
const text = x => esc(String(x ?? ''));
const f = v => Number.isFinite(v) ? (Number.isSafeInteger(v)?String(v):v && (Math.abs(v)<0.001 || Math.abs(v)>=1e6) ? v.toExponential(4) : Number(v.toFixed(5)).toString()) : String(v ?? '');
function distinctLabels(values){
  // Keep different ordered ticks and narrow intervals visibly distinct.
  let labels=values.map(f)
  const count=new Set(values).size
  for(let digits=6;new Set(labels).size<count&&digits<=17;digits++){
    labels=values.map(v=>Number(v.toPrecision(digits)).toString())
  }
  return labels
}
const option = (v,n,sel) => `<option value="${text(v)}" ${v===sel?'selected':''}>${text(n)}</option>`;
const button = (tag,key,label,cls='')=>`<button type="button" data-q="${tag}" class="${cls}">${key?icon(key):''}${text(label)}</button>`;
function grid(mat){
  if (!Array.isArray(mat)||!mat.length) return '';
  return `<div class="table-wrap q-table" tabindex="0"><table><thead><tr>${mat[0].map(x=>`<th scope="col">${text(x)}</th>`).join('')}</tr></thead><tbody>${mat.slice(1).map(r=>{
    const numeric=distinctLabels(r.filter(Number.isFinite));let j=0;
    return `<tr>${r.map(x=>`<td title="${text(x)}">${text(Number.isFinite(x)?numeric[j++]:x)}</td>`).join('')}</tr>`
  }).join('')}</tbody></table></div>`;
}
function chart(r, omit=false) {
  if(!Array.isArray(r?.points)||!r.points.length||r.points.length>251)return '';
  if(omit&&(!Array.isArray(r.sensitivity)||!r.sensitivity.every(Array.isArray)))return '';
  const pts=omit?r.sensitivity.slice(1).map(row=>row.slice(0,4)):r.points;
  if(!pts?.length||!pts.every(p=>Array.isArray(p)&&p.slice(1,4).length===3&&p.slice(1,4).every(x=>Number.isFinite(x)&&(!r.ratio||x>0)))) return '';
  const tf=x=>r.ratio ? Math.log(x):x;
  const limits=pts.flatMap(p=>p.slice(2,4).map(tf));
  const ref=omit?r.points.at(-1)[1]:r.zero;
  if(r.ratio&&Number.isFinite(ref)&&ref<=0)return '';
  if(Number.isFinite(ref)) limits.push(tf(ref));
  if(r.axis==='Proportion') limits.push(0,1);
  let left=Math.min(...limits),right=Math.max(...limits);
  if(left===right){const pad=Math.max(.5,Math.abs(left)*.05);left-=pad;right+=pad;}
  const width=860,height=pts.length*33+137;
  const X=x=>267+(tf(x)-left)/(right-left)*321;
  const axis=height-53;
  const clean=x=>text(String(x??'').replace(/[\x00-\x1F]/g,' '));
  const tr=(x,y,str,len,b=false,color='#233d57',align='start')=>`<text x="${x}" y="${y}" fill="${color}" font-size="14" font-weight="${b?650:400}" text-anchor="${align}" ${len?`textLength="${len}" lengthAdjust="spacingAndGlyphs"`:''}>${clean(str)}</text>`;
  let svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${clean(r.title)}" font-family="Segoe UI, Arial, Microsoft YaHei, Noto Sans CJK SC, sans-serif"><title>${clean(r.title)} · ${omit?'逐项剔除':'区间估计'}</title><rect width="100%" height="100%" fill="white"/>`;
  const line=(x,y,a,b,c='#d5e2ed',w=1,dash='')=>`<line x1="${x}" y1="${y}" x2="${a}" y2="${b}" stroke="${c}" stroke-width="${w}" ${dash?'stroke-dasharray="'+dash+'"':''}/>`;
  const headline=Array.from(String(r.title)).slice(0,54).join("")+(Array.from(String(r.title)).length>54?'…':'');
  svg+=tr(12,22,headline,0,true)+tr(12,52,omit?'剔除的研究':r.meta?'研究':r.axis==='Coefficient'?'模型项':'分层',0,true)+tr(619,52,'估计值 [95% 区间]',0,true);
  if(r.meta&&!omit)svg+=tr(848,52,'权重',0,true,'#334c62','end');
  svg+=line(9,61,850,61,'#69839c');
  for(let i=0;i<pts.length;i++){
    const y=80+i*33;
    const pooled=r.meta&&!omit&&i===pts.length-1;
    if(pooled||i%2)svg+=`<rect x="9" y="${y-15}" width="841" height="31" fill="${pooled?'#fff0f5':'#f5f9fc'}"/>`;
  }
  if(Number.isFinite(ref))svg+=line(X(ref),63,X(ref),axis,'#a25977',1.2,'4 4');
  const abbreviated=pts.map(([label])=>{
    const chars=Array.from(String(label));
    return chars.length>25?chars.slice(0,17).join('')+'…'+chars.slice(-7).join(''):String(label)
  });
  const addIndex=new Set(abbreviated).size!==abbreviated.length;
  for(let i=0;i<pts.length;i++){
    const [label,y,lo,hi,wt]=pts[i];
    const pooled=r.meta&&!omit&&i===pts.length-1;
    const row=80+i*33, hue=pooled?'#a6376c':'#196695';
    let shown=(addIndex?(i+1)+' · ':'')+abbreviated[i];
    const [point,lower,upper]=distinctLabels([y,lo,hi]);
    const val=`${point} [${lower}, ${upper}]`;
    const units=[...String(shown)].reduce((n,x)=>n+(x.charCodeAt(0)>255?2:1),0);
    svg+=`<g><title>${clean(label)} · ${clean(val)}</title>`+tr(12,row+5,shown,units>=23?225:0,!!pooled);
    if(pooled) svg+=`<polygon points="${X(lo)},${row} ${X(y)},${row-8} ${X(hi)},${row} ${X(y)},${row+8}" fill="${hue}"/>`;
    else {
      svg+=line(X(lo),row,X(hi),row,hue,1.7)+line(X(lo),row-4,X(lo),row+4,hue)+line(X(hi),row-4,X(hi),row+4,hue);
      if(r.meta&&!omit){
        const side=Math.min(17,Math.max(4,Math.sqrt(wt)*1.9));
        svg+=`<rect x="${X(y)-side/2}" y="${row-side/2}" width="${side}" height="${side}" fill="#44799d"/>`+tr(848,row+5,Number(wt).toFixed(1)+'%',0,false,'#334c62','end');
      } else svg+=`<circle cx="${X(y)}" cy="${row}" r="4.8" fill="${hue}"/>`;
    }
    svg+=tr(619,row+5,val,val.length>21?173:0,!!pooled,hue)+'</g>';
  }
  svg+=line(254,axis,600,axis,'#8ea5b8');
  const ticks=Array.from({length:5},(_,i)=>{
    const v=i===4?right:left+(right-left)*(i/4);
    return r.ratio?Math.exp(v):v
  });
  const tickText=distinctLabels(ticks);
  for(let i=0;i<5;i++){
    if(i>0&&ticks[i]===ticks[i-1])continue;
    const x=267+321*i/4, label=tickText[i];
    svg+=line(x,axis,x,axis+5,'#8ea5b8')+tr(x,axis+20,label,label.length>=8?64:0,false,'#3c5873','middle');
  }
  svg+=tr(427,axis+43,({Proportion:'比例',Coefficient:'回归系数',Mean:'均值','Mean change':'平均变化量',Difference:'差值',Ratio:'比值'}[r.axis]||String(r.axis))+(r.ratio?' · 对数轴':'')+(omit?' · 虚线表示全样本估计值':''),0,false,'#3d586d','middle');
  return svg+'</svg>';
}
P.forest=chart;
function downloadCSV(name,table){
  P.download(name,'\uFEFF'+P.csv(table.map(row=>row.map(x=>typeof x==='string' && /^[\s]*[=+@-]/.test(x)?"'"+x:x))),'text/csv;charset=utf-8');
}
function output(el,s,mode,r){
  const model=r.meta;
  const figure=chart(r);
  const chips=model?`<div class="q-chips">${[['Cochran Q',f(r.q)+' · 自由度 '+r.df],['Q 检验 p 值',r.p===0?'<1e-300':f(r.p)],['I²',f(r.i2)+'%'],['τ²',f(r.tau)],...(r.prediction?[['95% 预测区间',r.prediction.map(f).join(' 至 ')]]:[])].map(([k,v])=>`<div><span>${text(k)}</span><strong>${text(v)}</strong></div>`).join('')}</div>`:'';
  el.innerHTML=`<div class="card stack q-result">
   <div class="between"><div><span class="q-eyebrow">已保存的估计结果</span><h3>${text(r.title)}</h3></div><div class="row">${button('pin','pin','固定摘要')}${button('remove','trash2','移除','ghost')}</div></div>
   <div class="q-result-lead">${text(r.summary)}</div>${chips}
   ${figure?`<div class="q-scroll" tabindex="0">${figure}</div>`:''}
   <div class="row">${figure?button('svg','download','矢量图'):''}${button('csv','table','估计值 CSV')}${button('record','file-text','分析 JSON')}</div>
   <p class="muted small">${text(r.methods)}</p>
   ${grid(r.table)}
   ${r.contrast?.length?`<div class="between"><h4>独立组对比</h4>${button('contrasts','download','对比结果 CSV')}</div>${grid(r.contrast)}`:''}
   ${r.sensitivity?.length?`<details class="q-expand"><summary>逐项剔除研究 · ${r.sensitivity.length-1} 次重新拟合</summary><div class="stack">
    <p class="muted small">虚线代表全样本估计值。偏移量为重新拟合后的估计值减去全样本估计值，均使用图示尺度。</p>
    <div class="q-scroll" tabindex="0">${chart(r,true)}</div><div class="row">${button('omission','download','影响分析图')}${button('infcsv','download','重新拟合 CSV')}</div>${grid(r.sensitivity)}
   </div></details>`:''}
   <details class="q-expand"><summary>复现记录</summary><p class="small muted">重新载入相同源文件并使用这些设置即可复现估计结果。请自行管理源表的访问权限。</p>
   <pre>${text(JSON.stringify({sha256:r.digest,sheet:r.sheet,delimiter:r.delimiter,spec:r.spec,run:r.run},null,2))}</pre></details>
  </div>`;
  const click=(id,fn)=>el.querySelector(`[data-q="${id}"]`)?.addEventListener('click',fn);
  click('remove',()=>{if(confirm('移除此估计结果？已固定的摘要将单独保留。')){
    delete s.quant[mode];P.save('已移除定量分析结果');P.refresh();
  }});
  click('pin',()=>P.pin({title:r.title,body:[r.summary,r.methods,'源文件 SHA-256 '+String(r.digest)].join('\n'),source:model?'证据综合':'数据分析'}));
  click('svg',()=>P.download(mode+'-intervals.svg',chart(r),'image/svg+xml'));
  click('omission',()=>P.download(mode+'-influence.svg',chart(r,true),'image/svg+xml'));
  click('csv',()=>downloadCSV(mode+'-estimates.csv',r.table));
  click('contrasts',()=>downloadCSV(mode+'-contrasts.csv',r.contrast));
  click('infcsv',()=>downloadCSV(mode+'-refits.csv',r.sensitivity));
  click('record',()=>P.download(mode+'-analysis.json',JSON.stringify(r,null,2),'application/json'));
}


function register(mode){
 const meta=mode==='synthesis';
 P.register(mode,(root,s)=>{
  s.quant??={};
  if(!tables.has(s))tables.set(s,{});
  const local=tables.get(s);
  const m=local[mode]??={};
  let existing=s.quant[mode];
  const included=(s.library||[]).filter(r=>r.status==='included');
  const $=sel=>root.querySelector(sel);
  const q=id=>$(`[data-q="${id}"]`);
  const on=(id,event,fn)=>q(id)?.addEventListener(event,fn);
  root.innerHTML=`<div class="q-view stack">
   <div class="q-desk card stack">
    <div class="between"><h3>${meta?'研究估计值':'研究观测数据'}</h3><span class="pill">${icon('shield-check')} 本地计算</span></div>
    <p>${meta?'每项研究提供一个独立估计值。合并证据前请确认人群、指标、方向和随访时段一致。':'每位参与者一行，已发表的计数则每组一行。保留参与者的原始自我描述。'}</p>
    <div data-q="source"></div>
    <div role="alert" data-q="notice" class="q-alert" hidden></div>
    <div data-q="profile"></div>
   </div>
   <div data-q="analysis"></div>
   <div data-q="output"></div>
  </div>`;
  const fail=e=>{const n=q('notice');if(n){n.hidden=false;n.textContent=e.message||String(e);n.scrollIntoView({block:'nearest'})}};
  function guide(){
    const concepts=meta?[['sigma','合并估计值','比较共同效应模型与 Paule–Mandel 随机效应模型。'],['chart-no-axes-combined','检查变异','综合解读 Q、I²、τ² 与预测界限。'],['scan-search','检验影响','逐项剔除研究并重新拟合，导出矢量图。']]:
      [['chart-column','描述结局','估计平均得分或事件比例及其 95% 区间。'],['layers','探索交叉分组','按情境比较自我描述的群体，隐藏低频单元格。'],['git-compare','研究变化','配对访视记录，或采用稳健标准误拟合线性模型。']];
    return `<div class="q-guide">${concepts.map(([sym,label,body])=>`<div>${icon(sym)}<h4>${label}</h4><p>${body}</p></div>`).join('')}</div>`;
  }
  function source(){
    const profile=m.profile;
    if(profile){
      q('source').innerHTML=`<div class="q-loaded"><div class="between"><div><strong>${text(m.name)}</strong><div class="small muted">${profile.n.toLocaleString()} 行 · ${profile.fields.length} 列 · SHA-256 ${profile.digest.slice(0,12)}…</div></div>${button('clear','x','卸载表格')}</div>
       ${profile.sheets.length>1?`<label class="field">工作表<select data-q="sheet">${profile.sheets.map(k=>option(k,k,profile.sheet)).join('')}</select></label>`:''}
       <div class="small muted">源数据保存在此标签页。卸载源表后，已保存的估计结果仍会保留。</div></div>`;
      on('clear','click',()=>{local[mode]={};P.refresh()});
      on('sheet','change',e=>attach({...m.input,sheet:e.target.value},m.name));
      if(profile.issue){q('profile').innerHTML='';return;}
      q('profile').innerHTML=`<details class="q-expand"><summary>字段概况 · ${profile.fields.length} 列</summary>
       <p class="small muted">此处计数仅供本地核查。缺失指空白单元格，其他缺失编码在分析时生效。</p>
       ${grid([['字段','有值','空白','不同取值数','数值型'],...profile.fields.map(t=>[t.name,t.n,t.missing,t.distinct,t.numeric])])}</details>`;
      return;
    }
    q('source').innerHTML=`<div class="stack">
     <div class="q-drop" data-q="zone"><div class="q-fileicon">${icon(meta?'chart-scatter':'table2')}</div>
     <div><h4>拖放表格至此</h4><p>CSV、TSV 或 XLSX · 最大 16 MB</p></div>
     <div class="row">${button('file-open','upload','选择文件','primary')}${button('paste-open','clipboard','粘贴表格')}</div>
     <input data-q="file" type="file" accept=".csv,.tsv,.xlsx,.txt" hidden></div>
     <div class="q-paste stack" data-q="paste-area" hidden>
       <label class="field">${meta?'每项研究一行':'已去标识的记录'}<textarea rows="6" data-q="paste" placeholder="首行为表头。使用制表符、逗号或分号分隔。" spellcheck="false" autocomplete="off"></textarea></label>
       <div class="row">${button('read','table','读取表格','primary')}${button('cancel','x','取消','ghost')}</div>
     </div>
     <div class="between">
     <label class="q-delimiter">文本分隔符<select data-q="delim"><option value="auto">自动</option><option value=",">逗号</option><option value="tab">制表符</option><option value=";">分号</option></select></label>
     <div class="row">${meta?button('library','book-open','使用已纳入的研究 ('+included.length+')','ghost'):''}${button('template','download','空白 CSV','ghost')}</div>
     </div>
     <p class="small muted">${meta?'必填列为研究标签、估计值和标准误。队列编号有助于标记重复使用的样本。':'请使用已去标识的副本，移除姓名、联系方式及其他标识符。分析不会根据其他字段推断性别。'} ${'源文件保留在本机。项目文件仅保存设置和结果。'}</p>
    </div>`;
    if(!existing)q('profile').innerHTML=guide();
    const openPaste=()=>{q('paste-area').hidden=false;q('paste').focus()};
    on('file-open','click',()=>q('file').click());
    on('paste-open','click',openPaste);
    on('read','click',()=>attach({text:q('paste').value},'粘贴的表格'));
    const cancelLoad=()=>{task++;q('source').removeAttribute('aria-busy');q('notice').hidden=true;};
    on('cancel','click',()=>{cancelLoad();q('paste').value='';q('paste-area').hidden=true;});
    on('paste','input',cancelLoad);on('delim','change',cancelLoad);
    on('template','click',()=>downloadCSV(meta?'estimates.csv':'observations.csv',[meta?['study','estimate','se','cohort']:['context','wave_1','wave_2','access_outcome']]));
    on('library','click',()=>{
      if(!included.length){P.toast('请先在筛选中纳入研究，以便生成研究表。');return;}
      if(q('paste').value&&!confirm('用已纳入研究的标签替换粘贴的表格？'))return;
      cancelLoad();
      q('delim').value='tab';
      q('paste').value=['study\testimate\tse',...included.map((r,i)=>String(r.doi||r.title||'研究 '+(i+1)).replace(/[\t\r\n"]/g,' ').slice(0,145)+'\t\t')].join('\n');
      openPaste();P.toast('请填写各独立队列的估计值和标准误。');
    });
    on('file','change',e=>file(e.target.files[0]));
    for(const t of ['dragover','dragleave','drop'])on('zone',t,e=>{
      e.preventDefault();
      q('zone').classList.toggle('q-over',t==='dragover');
      if(t==='drop')file(e.dataTransfer.files[0]);
    });
    async function file(f){
      if(!f)return;
      q('file').value='';cancelLoad();
      if(f.size>16777216){fail('请选择不超过 16 MB 的文件。');return;}
      const ticket=++task;
      try{
        const b64=await P.file64(f);
        if(ticket===task&&P.state()===s&&q('source')?.isConnected)await attach({name:f.name,b64},f.name);
      }catch(e){if(ticket===task)fail(e)}
    }
  }
  let task=0;
  async function attach(input,name){
    const ticket=++task;
    if(q('run'))q('run').disabled=true;
    const sep=q('delim')?.value;
    if(sep)input.delimiter=sep==='tab'?'\t':sep;
    q('notice').hidden=true;
    q('source').setAttribute('aria-busy','true');
    try{
      const profile=await P.api('quant/profile',input);
      if(P.state()!==s||ticket!==task||!q('source')?.isConnected||local[mode]!==m)return;
      const same=existing?.digest===profile.digest&&existing?.sheet===profile.sheet&&existing?.delimiter===profile.delimiter;
      Object.assign(m,{input,profile,name,spec:same?existing.spec:{}});
      q('notice').hidden=true;
      source();configure();
      q('analysis').scrollIntoView({block:'nearest'});
    }catch(e){
      if(ticket===task&&P.state()===s){
        if(q('sheet'))q('sheet').value=m.profile.sheet;
        fail(e);
      }
    }finally{if(ticket===task){q('source')?.removeAttribute('aria-busy');if(q('run'))q('run').disabled=false;}}
  }
  function configure(){
    if(m.profile.issue){
      q('analysis').innerHTML=existing?'<div class="q-saved small" data-q="source-check">下方为先前工作表的分析结果。</div>':'';
      fail(Error('请选择其他工作表。'+m.profile.issue));return;
    }
    const {fields, digest}=m.profile;
    const names=fields.map(a=>a.name);
    const levels=n=>fields.find(t=>t.name===n)?.levels||[];
    const spec={...(m.spec||{})};
    const field=(id,label,values,def='',prompt='选择字段')=>`<label class="field">${text(label)}<select name="${id}" data-q="${id}">${prompt?option('',prompt,''):''}${values.map(item=>Array.isArray(item)?option(item[0],item[1],spec[id]??def):option(item,item,spec[id]??def)).join('')}</select></label>`;
    const find=names=>names.map(n=>fields.find(t=>t.name.toLowerCase()===n)?.name).find(Boolean)||'';
    const check=existing?`<div class="q-saved small" data-q="source-check">${existing.digest===digest&&existing.sheet===m.profile.sheet&&existing.delimiter===m.profile.delimiter?'源数据与已保存的估计结果一致。':'下方为先前数据源的分析结果。'} 再次运行将替换已保存的估计结果。如需保留独立副本，请先下载或固定。</div>`:'';
    const body=meta?`<div class="q-form">
      ${field('study','研究标签',names,find(['study','label','author','doi','研究','研究标签','标签','作者']))}
      ${field('cohort','队列核查',names,'','无队列字段')}
      ${field('estimate','估计值',names,find(['estimate','effect','yi','beta','估计值','效应值','效应']))}
      ${field('se','标准误',names,find(['se','sei','standard error','stderr','标准误']))}
      ${field('scale','输入尺度',[['difference','加性效应'],['ratio','比值及其对数尺度标准误'],['log','对数比值及其对数尺度标准误']],'difference','')}
      ${field('model','合并模型',[['random','随机效应 · PM + 修正 KH'],['fixed','共同效应 · 逆方差法']],'random','')}
     </div>
     <label class="field">结局与时间窗<input data-q="label" name="label" maxlength="90" placeholder="采用统一的指标和时间窗" value="${text(spec.label)}"></label>
     <p class="muted small" data-q="meta-guide"></p>
     <label class="q-ack"><input type="checkbox" required> 我已核实每行均为独立样本，且效应可比。</label>`:
     `<div class="q-form">
     ${field('kind','分析',[['mean','数值分布'],['binary','事件比例'],['counts','分组事件计数'],['change','配对变化'],['ols','线性回归 · HC3']],'mean','')}
     ${field('outcome','结局',names)}
     <div data-q="den">${field('total','总数',names,find(['total','denominator','n','总数','分母']))}</div>
     <div data-q="pair">${field('baseline','基线测量值',names)}</div>
     <div data-q="event-field"></div>
     <div data-q="by">${field('group','第一分组字段',names,'','全部行 · 合并估计值')}</div>
     <div data-q="cross">${field('second','交叉分组字段',names,'','无第二分组字段')}</div>
     <div data-q="compare"></div>
     <label class="field">单元格最小计数<input name="threshold" type="number" value="${text(spec.threshold??5)}" min="3" max="500" step="1" required></label>
     <label class="field" data-q="codes">缺失编码<input name="missing" maxlength="1024" value="${text(spec.missing)}" placeholder="默认为空白，可添加以逗号分隔的编码"></label>
     </div>
     <div data-q="model" class="stack"><h4>数值型预测变量</h4><div class="q-predict">${names.map(n=>`<label class="q-ack"><input name="predictors" type="checkbox" value="${text(n)}" ${spec.predictors?.includes(n)?'checked':''}>${text(n)}</label>`).join('')}</div></div>
     <p class="muted small" data-q="hint"></p>`;
    q('analysis').innerHTML=`<form class="card stack" data-q="form">
      <div class="between"><h3>${meta?'设置综合分析':'选择目标估计量'}</h3><span class="pill pink">${meta?'独立研究':'完整观测'}</span></div>
      ${check}${body}
      <div class="q-saved small">${meta?'研究标签、估计值和设置将保存在项目中。':'输出仅显示可报告的分组。组别标签和分析设置仍可能包含敏感信息，请在分享前核查。'}</div>
      <div role="alert" data-q="invalid" class="q-alert" hidden></div>
      <div class="row"><button data-q="run" type="submit" class="primary">${icon('play')}${meta?'合并研究':'运行分析'}</button></div>
    </form>`;
    function dynamic(e){
      if(meta){
        if(e)q('form').querySelector('.q-ack input[required]').checked=false;
        q('meta-guide').textContent=q('scale').value==='difference'?'标准误与对应的估计值须使用相同单位。每项研究提供一个独立估计值。':'请提供自然对数比值的标准误。估计值及区间将以比值形式绘于对数轴上。';
        return;
      }
      const kind=q('kind').value, reg=kind==='ols', counts=kind==='counts';
      q('den').hidden=!counts;q('codes').hidden=counts;
      q('outcome').parentElement.firstChild.textContent=counts?'事件数':'结局';
      q('group').parentElement.firstChild.textContent=counts?'组别标签 · 留空可合并所有行':'第一分组字段';
      const group=q('group').value;
      q('model').hidden=!reg;q('pair').hidden=kind!=='change';q('event-field').hidden=kind!=='binary';
      q('by').hidden=reg;q('cross').hidden=reg||counts||!group;
      q('compare').hidden=reg||counts||!group||!levels(group).length;
      const previous=e?.target===q('outcome')?'':q('event')?.value;
      const ref=e?.target===q('group')?'':q('reference')?.value;
      q('event-field').innerHTML=field('event','事件取值',levels(q('outcome').value),'','选择回答');
      q('compare').innerHTML=field('reference','减去参照组',levels(group),'','不进行对比');
      if(e?.target===q('outcome'))q('event').value='';else if(previous!==undefined)q('event').value=levels(q('outcome').value).includes(previous)?previous:'';
      if(e?.target===q('group'))q('reference').value='';else if(ref!==undefined)q('reference').value=levels(group).includes(ref)?ref:'';
      for(const v of root.querySelectorAll('input[name="predictors"]')){
        v.disabled=(v.value===q('outcome').value);if(v.disabled)v.checked=false;
      }
      q('hint').textContent=({
       counts:'每个互斥组一行，输入整数事件数、总数及唯一组别标签。组别字段留空可跨行合并计数。事件数和非事件数均须达到最小计数。区间采用 Wilson 得分法。',
       mean:'给出均值、四分位数和 95% t 区间。选择参照组后，在第二分组字段的每个水平内进行独立样本 Welch 对比。',
       binary:'使用二分类结局。事件和非事件计数均须达到单元格最小计数。估计值采用 Wilson 区间，对比采用 Newcombe 区间。',
       change:'在两次测量均完整的行中，用结局值减去基线值。比较独立组的变化得分。',
       ols:'使用连续结局和 1–12 个数值型预测变量。请明确重编码分类预测变量。HC3 可针对方差不齐调整标准误。各行须相互独立。'
      })[kind];
    }
    dynamic();
    on('form','input',e=>{
      if(!existing||!e.target.name)return;
      const current=q('source-check');
      if(current&&(existing.digest!==digest||existing.sheet!==m.profile.sheet||existing.delimiter!==m.profile.delimiter))return;
      const notice=current||document.createElement('div');
      notice.className='q-saved small';notice.dataset.q='source-check';
      notice.textContent='设置已修改。再次运行前，保存的结果与导出文件仍采用原设置。';
      if(!current)q('invalid').before(notice);
    });
    for(const k of ['scale','kind','group','outcome'])on(k,'change',dynamic);
    if(meta)on('form','input',e=>{
      const confirmation=q('form').querySelector('.q-ack input[required]');
      if(e.target!==confirmation)confirmation.checked=false;
    });
    on('form','submit',async e=>{
      e.preventDefault();
      const form=e.target;
      const values=new FormData(form);
      const opts=Object.fromEntries(values.entries());
      if(!meta){
        opts.threshold=Number(opts.threshold);
        if(opts.kind==='counts'){delete opts.missing;delete opts.second;delete opts.reference;}else delete opts.total;
        if(opts.kind!=='change')delete opts.baseline;
        if(opts.kind!=='binary')delete opts.event;
        if(opts.kind==='ols'){
          opts.predictors=values.getAll('predictors');delete opts.group;
        }else delete opts.predictors;
        if(!opts.group){delete opts.second;delete opts.reference;}
      }
      const run=q('run'),revision=task,ack=form.querySelector('.q-ack input[required]');
      if(run.disabled)return;
      run.disabled=true;run.textContent='正在计算…';
      const problem=q('invalid');problem.hidden=true;
      const payload=m.input;
      const before=JSON.stringify([...values.entries()]);
      try{
        const r=await P.api('quant/'+(meta?'pool':'analyze'),{...payload,spec:opts});
        if(P.state()!==s||!form.isConnected||payload!==m.input||local[mode]!==m||revision!==task)return;
        if(ack&&!ack.checked)throw new Error('合并前请确认样本独立且可比。');
        if(before!==JSON.stringify([...new FormData(form).entries()]))throw new Error('设置已更改。请重新运行以更新估计结果。');
        r.run=new Date().toISOString();existing=s.quant[mode]=r;m.spec=r.spec||opts;
        if(q('source-check'))q('source-check').remove();
        P.save(meta?'已合并研究估计值':'已计算汇总结局');
        output(q('output'),s,mode,r);
        q('output').scrollIntoView({block:'start'});
        P.toast('估计结果已保存至此项目。');
      }catch(err){
        problem.hidden=false;problem.textContent=err.message;
      }finally{
        run.disabled=q('source').hasAttribute('aria-busy');run.innerHTML=icon('play')+(meta?'合并研究':'运行分析');
      }
    });
  }
  source();if(m.profile)configure();
  if(existing?.table&&Array.isArray(existing.points)) output(q('output'),s,mode,existing);
 });
}
register('data');
register('synthesis');
})();
