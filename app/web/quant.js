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
  let svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" role="img" aria-label="${clean(r.title)}" font-family="Segoe UI, Arial, sans-serif"><title>${clean(r.title)} · ${omit?'Leave-one-out':'Interval estimates'}</title><rect width="100%" height="100%" fill="white"/>`;
  const line=(x,y,a,b,c='#d5e2ed',w=1,dash='')=>`<line x1="${x}" y1="${y}" x2="${a}" y2="${b}" stroke="${c}" stroke-width="${w}" ${dash?'stroke-dasharray="'+dash+'"':''}/>`;
  const headline=Array.from(String(r.title)).slice(0,54).join("")+(Array.from(String(r.title)).length>54?'…':'');
  svg+=tr(12,22,headline,0,true)+tr(12,52,omit?'Study omitted':r.meta?'Study':r.axis==='Coefficient'?'Term':'Stratum',0,true)+tr(619,52,'Estimate [95% interval]',0,true);
  if(r.meta&&!omit)svg+=tr(848,52,'Wt.',0,true,'#334c62','end');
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
  svg+=tr(427,axis+43,String(r.axis)+(r.ratio?' · log axis':'')+(omit?' · dashed line marks the full estimate':''),0,false,'#3d586d','middle');
  return svg+'</svg>';
}
P.forest=chart;
function downloadCSV(name,table){
  P.download(name,P.csv(table.map(row=>row.map(x=>typeof x==='string' && /^[\s]*[=+@-]/.test(x)?"'"+x:x))),'text/csv;charset=utf-8');
}
function output(el,s,mode,r){
  const model=r.meta;
  const figure=chart(r);
  const chips=model?`<div class="q-chips">${[['Cochran Q',f(r.q)+' · df '+r.df],['Q p-value',r.p===0?'<1e-300':f(r.p)],['I²',f(r.i2)+'%'],['τ²',f(r.tau)],...(r.prediction?[['95% prediction',r.prediction.map(f).join(' to ')]]:[])].map(([k,v])=>`<div><span>${text(k)}</span><strong>${text(v)}</strong></div>`).join('')}</div>`:'';
  el.innerHTML=`<div class="card stack q-result">
   <div class="between"><div><span class="q-eyebrow">Saved estimate</span><h3>${text(r.title)}</h3></div><div class="row">${button('pin','pin','Pin summary')}${button('remove','trash2','Remove','ghost')}</div></div>
   <div class="q-result-lead">${text(r.summary)}</div>${chips}
   ${figure?`<div class="q-scroll" tabindex="0">${figure}</div>`:''}
   <div class="row">${figure?button('svg','download','Vector figure'):''}${button('csv','table','Estimates CSV')}${button('record','file-text','Analysis JSON')}</div>
   <p class="muted small">${text(r.methods)}</p>
   ${grid(r.table)}
   ${r.contrast?.length?`<div class="between"><h4>Independent contrasts</h4>${button('contrasts','download','Contrasts CSV')}</div>${grid(r.contrast)}`:''}
   ${r.sensitivity?.length?`<details class="q-expand"><summary>Leave one study out · ${r.sensitivity.length-1} refits</summary><div class="stack">
    <p class="muted small">The dashed line marks the full estimate. Shift is the refitted estimate minus the full estimate, both on the displayed scale.</p>
    <div class="q-scroll" tabindex="0">${chart(r,true)}</div><div class="row">${button('omission','download','Influence figure')}${button('infcsv','download','Refits CSV')}</div>${grid(r.sensitivity)}
   </div></details>`:''}
   <details class="q-expand"><summary>Reproduction record</summary><p class="small muted">Reattach the same source file and use these settings to reproduce this estimate. Keep source tables under your own access controls.</p>
   <pre>${text(JSON.stringify({sha256:r.digest,sheet:r.sheet,delimiter:r.delimiter,spec:r.spec,run:r.run},null,2))}</pre></details>
  </div>`;
  const click=(id,fn)=>el.querySelector(`[data-q="${id}"]`)?.addEventListener('click',fn);
  click('remove',()=>{if(confirm('Remove this saved estimate? Pinned summaries are kept separately.')){
    delete s.quant[mode];P.save('Removed quantitative output');P.refresh();
  }});
  click('pin',()=>P.pin({title:r.title,body:[r.summary,r.methods,'Source SHA-256 '+String(r.digest)].join('\n'),source:model?'Synthesis':'Data analysis'}));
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
    <div class="between"><h3>${meta?'Study estimates':'Study observations'}</h3><span class="pill">${icon('shield-check')} Local computation</span></div>
    <p>${meta?'Pool one independent estimate per study. Align the population, measure, direction and follow-up window before combining evidence.':'Use one row per participant or one row per group for published counts. Preserve the original self-descriptions.'}</p>
    <div data-q="source"></div>
    <div role="alert" data-q="notice" class="q-alert" hidden></div>
    <div data-q="profile"></div>
   </div>
   <div data-q="analysis"></div>
   <div data-q="output"></div>
  </div>`;
  const fail=e=>{const n=q('notice');if(n){n.hidden=false;n.textContent=e.message||String(e);n.scrollIntoView({block:'nearest'})}};
  function guide(){
    const concepts=meta?[['sigma','Pool estimates','Compare a common effect with Paule–Mandel random effects.'],['chart-no-axes-combined','Check variation','Read Q, I², τ² and prediction limits together.'],['scan-search','Test influence','Refit after each omission and export vector figures.']]:
      [['chart-column','Describe outcomes','Estimate mean scores or event proportions with 95% intervals.'],['layers','Explore intersections','Compare self-described groups by context with small cells hidden.'],['git-compare','Study change','Pair visits or fit a linear model with robust standard errors.']];
    return `<div class="q-guide">${concepts.map(([sym,label,body])=>`<div>${icon(sym)}<h4>${label}</h4><p>${body}</p></div>`).join('')}</div>`;
  }
  function source(){
    const profile=m.profile;
    if(profile){
      q('source').innerHTML=`<div class="q-loaded"><div class="between"><div><strong>${text(m.name)}</strong><div class="small muted">${profile.n.toLocaleString()} rows · ${profile.fields.length} columns · SHA-256 ${profile.digest.slice(0,12)}…</div></div>${button('clear','x','Detach table')}</div>
       ${profile.sheets.length>1?`<label class="field">Worksheet<select data-q="sheet">${profile.sheets.map(k=>option(k,k,profile.sheet)).join('')}</select></label>`:''}
       <div class="small muted">The source is held in this tab. Detaching it keeps any saved estimate.</div></div>`;
      on('clear','click',()=>{local[mode]={};P.refresh()});
      on('sheet','change',e=>attach({...m.input,sheet:e.target.value},m.name));
      if(profile.issue){q('profile').innerHTML='';return;}
      q('profile').innerHTML=`<details class="q-expand"><summary>Field profile · ${profile.fields.length} columns</summary>
       <p class="small muted">Profile counts are for local inspection. Missing here means blank. Additional missing codes apply at analysis time.</p>
       ${grid([['Field','Observed','Blank','Distinct','Numeric'],...profile.fields.map(t=>[t.name,t.n,t.missing,t.distinct,t.numeric])])}</details>`;
      return;
    }
    q('source').innerHTML=`<div class="stack">
     <div class="q-drop" data-q="zone"><div class="q-fileicon">${icon(meta?'chart-scatter':'table2')}</div>
     <div><h4>Drop a table here</h4><p>CSV, TSV or XLSX · up to 16 MB</p></div>
     <div class="row">${button('file-open','upload','Choose file','primary')}${button('paste-open','clipboard','Paste table')}</div>
     <input data-q="file" type="file" accept=".csv,.tsv,.xlsx,.txt" hidden></div>
     <div class="q-paste stack" data-q="paste-area" hidden>
       <label class="field">${meta?'One study per row':'De-identified records'}<textarea rows="6" data-q="paste" placeholder="Include headers on the first line. Use tabs, commas or semicolons." spellcheck="false" autocomplete="off"></textarea></label>
       <div class="row">${button('read','table','Read table','primary')}${button('cancel','x','Cancel','ghost')}</div>
     </div>
     <div class="between">
     <label class="q-delimiter">Text separator<select data-q="delim"><option value="auto">Automatic</option><option value=",">Comma</option><option value="tab">Tab</option><option value=";">Semicolon</option></select></label>
     <div class="row">${meta?button('library','book-open','Use included studies ('+included.length+')','ghost'):''}${button('template','download','Blank CSV','ghost')}</div>
     </div>
     <p class="small muted">${meta?'Required columns are study label, estimate and standard error. A cohort ID can flag reused samples.':'Use a de-identified copy. Remove names, contacts and identifiers. The analysis never infers gender from other fields.'} ${'Source files stay local. Project files keep only the settings and results.'}</p>
    </div>`;
    if(!existing)q('profile').innerHTML=guide();
    const openPaste=()=>{q('paste-area').hidden=false;q('paste').focus()};
    on('file-open','click',()=>q('file').click());
    on('paste-open','click',openPaste);
    on('read','click',()=>attach({text:q('paste').value},'Pasted table'));
    const cancelLoad=()=>{task++;q('source').removeAttribute('aria-busy');q('notice').hidden=true;};
    on('cancel','click',()=>{cancelLoad();q('paste').value='';q('paste-area').hidden=true;});
    on('paste','input',cancelLoad);on('delim','change',cancelLoad);
    on('template','click',()=>downloadCSV(meta?'estimates.csv':'observations.csv',[meta?['study','estimate','se','cohort']:['context','wave_1','wave_2','access_outcome']]));
    on('library','click',()=>{
      if(!included.length){P.toast('Include studies in screening to prepare a study table.');return;}
      if(q('paste').value&&!confirm('Replace the pasted table with included study labels?'))return;
      cancelLoad();
      q('delim').value='tab';
      q('paste').value=['study\testimate\tse',...included.map((r,i)=>String(r.doi||r.title||'Study '+(i+1)).replace(/[\t\r\n"]/g,' ').slice(0,145)+'\t\t')].join('\n');
      openPaste();P.toast('Fill the estimate and standard error for each independent cohort.');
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
      if(f.size>16777216){fail('Select a file up to 16 MB.');return;}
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
      q('analysis').innerHTML=existing?'<div class="q-saved small" data-q="source-check">The result below belongs to an earlier worksheet.</div>':'';
      fail(Error('Select another worksheet. '+m.profile.issue));return;
    }
    const {fields, digest}=m.profile;
    const names=fields.map(a=>a.name);
    const levels=n=>fields.find(t=>t.name===n)?.levels||[];
    const spec={...(m.spec||{})};
    const field=(id,label,values,def='',prompt='Select field')=>`<label class="field">${text(label)}<select name="${id}" data-q="${id}">${prompt?option('',prompt,''):''}${values.map(item=>Array.isArray(item)?option(item[0],item[1],spec[id]??def):option(item,item,spec[id]??def)).join('')}</select></label>`;
    const find=names=>names.map(n=>fields.find(t=>t.name.toLowerCase()===n)?.name).find(Boolean)||'';
    const check=existing?`<div class="q-saved small" data-q="source-check">${existing.digest===digest&&existing.sheet===m.profile.sheet&&existing.delimiter===m.profile.delimiter?'Source matches your saved estimate.':'The output below belongs to an earlier source.'} Running again replaces the saved estimate. Download or pin it first to keep a separate copy.</div>`:'';
    const body=meta?`<div class="q-form">
      ${field('study','Study label',names,find(['study','label','author','doi']))}
      ${field('cohort','Cohort check',names,'','No cohort column')}
      ${field('estimate','Estimate',names,find(['estimate','effect','yi','beta']))}
      ${field('se','Standard error',names,find(['se','sei','standard error','stderr']))}
      ${field('scale','Input scale',[['difference','Additive effect'],['ratio','Ratio with log SE'],['log','Log ratio with log SE']],'difference','')}
      ${field('model','Pooling model',[['random','Random effects · PM + modified KH'],['fixed','Common effect · inverse variance']],'random','')}
     </div>
     <label class="field">Outcome and time window <input data-q="label" name="label" maxlength="90" placeholder="Use a common measure and time window" value="${text(spec.label)}"></label>
     <p class="muted small" data-q="meta-guide"></p>
     <label class="q-ack"><input type="checkbox" required> I checked that each row represents an independent sample and that the effects are comparable.</label>`:
     `<div class="q-form">
     ${field('kind','Analysis',[['mean','Numeric distribution'],['binary','Event proportion'],['counts','Grouped event counts'],['change','Paired change'],['ols','Linear regression · HC3']],'mean','')}
     ${field('outcome','Outcome',names)}
     <div data-q="den">${field('total','Total count',names,find(['total','denominator','n']))}</div>
     <div data-q="pair">${field('baseline','Baseline measure',names)}</div>
     <div data-q="event-field"></div>
     <div data-q="by">${field('group','First grouping field',names,'','All rows · combined estimate')}</div>
     <div data-q="cross">${field('second','Intersect with',names,'','No second grouping field')}</div>
     <div data-q="compare"></div>
     <label class="field">Minimum cell size<input name="threshold" type="number" value="${text(spec.threshold??5)}" min="3" max="500" step="1" required></label>
     <label class="field" data-q="codes">Missing codes<input name="missing" maxlength="1024" value="${text(spec.missing)}" placeholder="Blanks only · add comma-separated codes"></label>
     </div>
     <div data-q="model" class="stack"><h4>Numeric predictors</h4><div class="q-predict">${names.map(n=>`<label class="q-ack"><input name="predictors" type="checkbox" value="${text(n)}" ${spec.predictors?.includes(n)?'checked':''}>${text(n)}</label>`).join('')}</div></div>
     <p class="muted small" data-q="hint"></p>`;
    q('analysis').innerHTML=`<form class="card stack" data-q="form">
      <div class="between"><h3>${meta?'Define the synthesis':'Choose an estimand'}</h3><span class="pill pink">${meta?'Independent studies':'Complete observations'}</span></div>
      ${check}${body}
      <div class="q-saved small">${meta?'Study labels, estimates and settings will be saved in the project.':'Only reportable groups appear in the output. Group labels and analysis settings can still be sensitive. Review before sharing.'}</div>
      <div role="alert" data-q="invalid" class="q-alert" hidden></div>
      <div class="row"><button data-q="run" type="submit" class="primary">${icon('play')}${meta?'Pool studies':'Run analysis'}</button></div>
    </form>`;
    function dynamic(e){
      if(meta){
        if(e)q('form').querySelector('.q-ack input[required]').checked=false;
        q('meta-guide').textContent=q('scale').value==='difference'?'SEs must use the same units as their estimates. Supply one independent estimate per study.':'Supply SEs of natural log ratios. The estimates and intervals are plotted as ratios on a log axis.';
        return;
      }
      const kind=q('kind').value, reg=kind==='ols', counts=kind==='counts';
      q('den').hidden=!counts;q('codes').hidden=counts;
      q('outcome').parentElement.firstChild.textContent=counts?'Event count':'Outcome';
      q('group').parentElement.firstChild.textContent=counts?'Group label · leave blank to pool all rows':'First grouping field';
      const group=q('group').value;
      q('model').hidden=!reg;q('pair').hidden=kind!=='change';q('event-field').hidden=kind!=='binary';
      q('by').hidden=reg;q('cross').hidden=reg||counts||!group;
      q('compare').hidden=reg||counts||!group||!levels(group).length;
      const previous=e?.target===q('outcome')?'':q('event')?.value;
      const ref=e?.target===q('group')?'':q('reference')?.value;
      q('event-field').innerHTML=field('event','Event value',levels(q('outcome').value),'','Choose a response');
      q('compare').innerHTML=field('reference','Subtract reference',levels(group),'','No contrast');
      if(e?.target===q('outcome'))q('event').value='';else if(previous!==undefined)q('event').value=levels(q('outcome').value).includes(previous)?previous:'';
      if(e?.target===q('group'))q('reference').value='';else if(ref!==undefined)q('reference').value=levels(group).includes(ref)?ref:'';
      for(const v of root.querySelectorAll('input[name="predictors"]')){
        v.disabled=(v.value===q('outcome').value);if(v.disabled)v.checked=false;
      }
      q('hint').textContent=({
       counts:'Use one row per disjoint group. Supply whole event and total counts, with unique group labels. Leave the group field empty to combine counts across rows. Both event and non-event counts must meet the minimum. Intervals use Wilson scores.',
       mean:'Means, quartiles and 95% t intervals. A reference adds independent Welch contrasts within each second grouping level.',
       binary:'Use a two-level outcome. Both event and non-event counts must meet the cell minimum. Estimates use Wilson intervals and contrasts use Newcombe intervals.',
       change:'Outcome minus baseline, within rows with both measures. Compare independent groups on change scores.',
       ols:'Use a continuous outcome and 1–12 numeric predictors. Recode categorical predictors explicitly. HC3 adjusts the standard errors for unequal variance. Rows must be independent.'
      })[kind];
    }
    dynamic();
    on('form','input',e=>{
      if(!existing||!e.target.name)return;
      const current=q('source-check');
      if(current&&(existing.digest!==digest||existing.sheet!==m.profile.sheet||existing.delimiter!==m.profile.delimiter))return;
      const notice=current||document.createElement('div');
      notice.className='q-saved small';notice.dataset.q='source-check';
      notice.textContent='Settings edited. The saved result and exports still use the previous settings until you run again.';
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
      run.disabled=true;run.textContent='Calculating…';
      const problem=q('invalid');problem.hidden=true;
      const payload=m.input;
      const before=JSON.stringify([...values.entries()]);
      try{
        const r=await P.api('quant/'+(meta?'pool':'analyze'),{...payload,spec:opts});
        if(P.state()!==s||!form.isConnected||payload!==m.input||local[mode]!==m||revision!==task)return;
        if(ack&&!ack.checked)throw new Error('Confirm sample independence and comparability before pooling.');
        if(before!==JSON.stringify([...new FormData(form).entries()]))throw new Error('Settings changed. Run again to update this estimate.');
        r.run=new Date().toISOString();existing=s.quant[mode]=r;m.spec=r.spec||opts;
        if(q('source-check'))q('source-check').remove();
        P.save(meta?'Pooled study estimates':'Calculated aggregate outcomes');
        output(q('output'),s,mode,r);
        q('output').scrollIntoView({block:'start'});
        P.toast('Estimate saved to this project.');
      }catch(err){
        problem.hidden=false;problem.textContent=err.message;
      }finally{
        run.disabled=q('source').hasAttribute('aria-busy');run.innerHTML=icon('play')+(meta?'Pool studies':'Run analysis');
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
