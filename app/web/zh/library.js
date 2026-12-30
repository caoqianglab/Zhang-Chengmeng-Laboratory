/* Zhang Chengmeng's Laboratory · source library and evidence review */
(() => {
'use strict';
const P=window.P, e=x=>P.esc(String(x??'')), I=P.icon, cache=new WeakMap(), edits=new WeakMap();
const STATES={pending:'待筛选',included:'已纳入',maybe:'待复核',excluded:'已排除'};
const metadata={title:'标题',authors:'作者',year:'发表年份',journal:'期刊或出版平台',doi:'DOI',url:'来源网址',language:'语言',abstract:'摘要'};
const coding={
  design:['研究设计','访谈、队列研究、政策分析等'],
  context:['研究场景与时段','地点、服务环境、日期等'],
  population:['研究人群','纳入条件与样本量'],
  family:['共同研究编号','关联同一研究的多篇报告'],
  identityTerms:['参与者使用的称谓','保留原始用语，注明用语由谁选择。'],
  engagement:['社群参与','在设计、解读或传播中的角色'],
  outcome:['结局或主题','测量指标、时间点或主题编码'],
  finding:['研究发现','保留单位、分母及不确定性信息。区分解读和原文引用。'],
  appraisal:['批判性评价','抽样、缺失的视角及潜在偏倚来源'],
  memo:['审阅备忘录','需复核或与社群伙伴讨论的要点']
};
const fields=['id','status','reason','title','authors','year','journal','doi','pmid','pmcid','language','url','source','publicationType','notice',...Object.keys(coding),'quote','anchor'];
const label=v=>Object.hasOwn(STATES,v)?STATES[v]:STATES.pending;
const mem=s=>{
  if(!Array.isArray(s.library))s.library=[];
  if(!Array.isArray(s.searchHistory))s.searchHistory=[];
  if(!cache.has(s)) cache.set(s,{filter:'',status:'all',pg:0,selected:'',tab:'search',query:'',provider:'europepmc',yearFrom:'',yearTo:'',limit:'20',oa:false,chunk:0,phrase:'',notice:'',problem:'',paste:'',format:'auto'});
  return cache.get(s);
};
P.prepareQuery=query=>{
 const q=String(query??'').trim().replace(/[\r\n]+/g,' '),u=mem(P.state());
 if(!q||q.length>1000){P.toast('检索式长度须为 1 至 1,000 个字符。','error');return false}
 if(u.busy){P.toast('请等待当前检索完成。','error');return false}
 if(u.query.trim()&&u.query.trim()!==q&&!confirm('用此 Europe PMC 检索式替换当前检索词吗？'))return false;
 Object.assign(u,{tab:'search',query:q,provider:'europepmc',notice:'检索式已就绪。检索前请核实筛选条件。',problem:'',next:null});
 P.go('library');return true
};
const src=a=>[a.journal,a.year,a.language].filter(Boolean).join('  ·  ');
const cut=(v,n)=>String(v||'').length>n?String(v).slice(0,n)+'…':String(v||'');
const list=s=>s.library;
const find=(s,id)=>list(s).find(a=>a.id===id);
const actions=(buttons)=>buttons.map(([key,icon,text,cl=''])=>'<button type="button" class="'+cl+'" data-lib="'+key+'">'+(icon?I(icon):'')+e(text)+'</button>').join('');
function csv(name,rows){P.download(name,'\uFEFF'+P.csv(rows),'text/csv;charset=utf-8')}
function ris(rows){
 const tag=(k,v)=>v?k+'  - '+String(v).replace(/[\r\n]+/g,' ')+'\r\n':'';
 return rows.map(a=>tag('TY',/book/i.test(a.publicationType)?'BOOK':/article|jour/i.test(a.publicationType)?'JOUR':'GEN')+
 tag('TI',a.title)+String(a.authors||'').split(/;\s*/).map(x=>tag('AU',x)).join('')+
 tag('AN',/^[1-9]\d{0,11}$/.test(a.pmid)?'PMID: '+a.pmid:'')+tag('AN',/^PMC\d{1,14}$/i.test(a.pmcid)?a.pmcid:'')+
 tag('PY',a.year)+tag('JO',a.journal)+tag('DO',a.doi)+tag('UR',a.url)+tag('LA',a.language)+tag('AB',a.abstract)+'ER  - \r\n').join('\r\n')
}
function link(a){
 let u=String(a.url||'').trim();
 if(!u && a.doi)u='https://doi.org/'+encodeURI(a.doi);
 try{const addr=new URL(u);if(!['https:','http:'].includes(addr.protocol)||addr.username||addr.password)return '';
 return '<a class="button lw-link" target="_blank" rel="noopener noreferrer" href="'+e(addr.href)+'">'+I('external-link')+'查看原文</a>'}catch{return ''}
}
function norm(t){return String(t||'').normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]/gu,'')}
function doiKey(value){
  let raw=String(value||'').trim();
  if(/^https?:\/\/(?:dx\.)?doi\.org\//i.test(raw)){
    try{raw=decodeURIComponent(new URL(raw).pathname.replace(/^\/+/,''))}
    catch{return raw}
  }
  return raw.replace(/^doi\s*:\s*/i,'').trim().toLowerCase()
}
function ids(r){
  const d=doiKey(r.doi);
  const pmid=String(r.pmid||'').trim().replace(/^PMID\s*:\s*/i,''),pmc=String(r.pmcid||'').trim().toUpperCase();
  return [/^10\.\d{4,9}\/[^\s<>"?#]+$/.test(d)&&'doi:'+d,/^[1-9]\d{0,11}$/.test(pmid)&&'pmid:'+pmid,/^PMC\d{1,14}$/.test(pmc)&&'pmc:'+pmc].filter(Boolean)
}
function merge(s,items){
 const strong=new Map(),fallback=new Map(),added=[],dups=[];
 const weak=r=>r.year&&norm(r.title).length>=12?norm(r.title)+'/'+String(r.year).trim():'';
 const index=(map,k,r)=>{if(!map.has(k))map.set(k,new Set());map.get(k).add(r)};
 const add=r=>{ids(r).forEach(x=>index(strong,x,r));const k=weak(r);if(k)index(fallback,k,r)};
 const compatible=(x,r)=>x.every(id=>!ids(r).some(key=>key.split(':')[0]===id.split(':')[0]&&key!==id));
 const invalidate=r=>{P.invalidateSource?.(s,r.id)};
 list(s).forEach(add);
 for(const item of items){
   const keys=ids(item),hits=new Set(keys.flatMap(k=>[...strong.get(k)||[]]));
   const candidates=[...(hits.size?hits:fallback.get(weak(item))||[])].filter(r=>compatible(keys,r));
   const exact=candidates.filter(r=>keys.length&&keys.every(k=>ids(r).includes(k)));
   const old=exact.length===1?exact[0]:candidates.length===1?candidates[0]:null;
   if(!old&&(hits.size||candidates.length>1))item.notice=[item.notice,'请核实引文标识符之间的冲突或歧义。'].filter(Boolean).join(' · ');
   if(old){
     for(const k of ['authors','journal','abstract','year','doi','pmid','pmcid','url','oa','language','license','publicationType','notice']) if(!old[k]&&item[k]){old[k]=item[k];invalidate(old)}
     if(item.notice&&!String(old.notice||'').includes(item.notice)){old.notice=[old.notice,item.notice].filter(Boolean).join(' · ');invalidate(old)}
     old.source=[...new Set(String(old.source||'').split(' · ').concat(item.source).filter(Boolean))].join(' · ');
     dups.push(old.id);add(old)
   }else{
     let item2={...item,id:P.uid(),status:'pending'};added.push(item2);add(item2)
   }
 }
 s.library=[...added,...list(s)];
 return {ids:added.map(a=>a.id),matches:dups,added:added.length,duplicates:dups.length}
}
function citeRow(a){return [a.title,a.authors,a.journal,a.year,a.doi&&'DOI '+a.doi].filter(Boolean).join(' · ')}
function chips(s,u){
 let counts={};for(const a of list(s))counts[a.status]=(counts[a.status]||0)+1;
 return '<div class="lw-statebar" aria-label="筛选记录">'+Object.entries({all:'全部',...STATES}).map(([k,name])=>'<button type="button" data-status="'+k+'" aria-pressed="'+(u.status===k)+'">'+name+' <b>'+(k==='all'?list(s).length:counts[k]||0)+'</b></button>').join('')+'</div>'
}
function status(a){return '<span class="lw-status lw-'+(Object.hasOwn(STATES,a.status)?a.status:'pending')+'">'+label(a.status)+'</span>'}
function options(vals,choice){return Object.entries(vals).map(([key,name])=>'<option value="'+e(key)+'" '+(key===String(choice)?'selected':'')+'>'+e(name)+'</option>').join('')}
function searchBox(s,u){
 return `<form id="lw-search" class="lw-gap">
  <label class="field">关键词、Europe PMC 检索式或 DOI
   <span class="lw-searchline"><input id="lw-query" maxlength="1000" required value="${e(u.query)}" placeholder="按主题、标题或 DOI 检索"><button class="primary" type="submit">${I('search')} 检索并添加</button></span>
  </label>
  <div class="lw-filters">
   <label class="field">检索范围<select id="lw-provider">${options({europepmc:'Europe PMC',crossref:'Crossref',both:'两个数据库'},u.provider)}</select></label>
   <label class="field">起始年份<input type="number" id="lw-yearFrom" value="${e(u.yearFrom)}" min="1000" max="2999" placeholder="年份"></label>
   <label class="field">结束年份<input type="number" id="lw-yearTo" value="${e(u.yearTo)}" min="1000" max="2999" placeholder="年份"></label>
   <label class="field">每个数据库<select id="lw-limit">${options({10:'10 条结果',20:'20 条结果',50:'50 条结果',100:'100 条结果'},u.limit)}</select></label>
  </div>
  <div class="between"><label class="lw-check"><input type="checkbox" id="lw-oa" ${u.oa?'checked':''} ${u.provider!=='europepmc'?'disabled':''}>仅开放获取 · Europe PMC</label>
  <details class="lw-tips"><summary>检索指南</summary><div class="lw-guide">
    <p>Europe PMC 支持字段名、引号内的短语及大写的 AND、OR、NOT。加入当地社群使用的术语有助于扩大检索范围。</p>
    <p>Crossref 按书目匹配程度排序。请使用关键词或 DOI。部分记录可能无摘要。Crossref 与 Europe PMC 的检索结果可能重复。</p>
    <p>检索时将添加所选各数据库的首批结果。如需继续翻页，请单独选择 Europe PMC。可按年份缩小检索范围。日志将记录检索请求的原文与日期。</p>
  </div></details></div>
  <div class="lw-info">${I('globe')}<span>检索词和筛选条件将发送至所选数据库，请勿在检索式中包含个人信息。新记录将进入待审阅队列。</span></div>
 </form>`
}
function importer(u){
 return `<div class="lw-gap">
 <label class="lw-drop">${I('file-up')}<span><b>导入书目或文章</b><small>支持 UTF-8 编码的 RIS、BibTeX、CSV、TSV 或文本型 PDF，最大 12 MB</small></span><input aria-label="选择文献文件" type="file" id="lw-file" accept=".txt,.ris,.bib,.bibtex,.csv,.tsv,.pdf"></label>
 <details ${u.paste?'open':''}><summary>粘贴书目</summary><div class="lw-guide lw-gap">
 <label class="field">书目文本<textarea rows="4" id="lw-paste" placeholder="Title,Authors,Year,Journal,DOI,Abstract">${e(u.paste)}</textarea></label>
 <div class="lw-searchline"><select id="lw-format" aria-label="书目格式">${options({auto:'自动识别格式',ris:'RIS',bib:'BibTeX',csv:'CSV',tsv:'TSV'},u.format)}</select>${actions([['paste','plus','添加记录','primary']])}</div></div></details>
 <div class="between"><span class="small muted">表格导入仅要求标题字段。文件保留在本机。</span>${actions([['template','download','CSV 表头','ghost']])}</div>
 <p class="small muted">如要为现有文献添加 PDF，请在证据审阅中选中记录，点击“附加 PDF”。分享项目前请确认您有权保留并分享原文。</p>
 </div>`
}
function history(s){
 let events=s.searchHistory.slice().reverse();
 if(!events.length)return '<div class="lw-info">'+I('history')+'<span>此处显示检索与导入记录。日志将随项目一同保存。</span></div>';
 return `<div class="lw-gap"><div class="between"><div class="muted small">获取数为去重前检查的记录数。</div>${actions([['log','download','日志 CSV']])}</div>
 <div class="lw-scroll"><div class="table-wrap"><table><thead><tr><th>日期 / 来源</th><th>检索式</th><th>已获取</th><th>已匹配</th><th>已添加</th></tr></thead><tbody>${events.map((a,i)=>`<tr><td>${e(String(a.when||'').slice(0,10))}<br>${e(a.provider)}</td><td><div class="lw-break">${e(a.query)}</div>${a.query?'<button class="ghost" data-repeat="'+(events.length-i-1)+'">载入检索式</button>':''}${a.warning?'<div class="lw-alert">'+e(a.warning)+'</div>':''}</td><td>${e(a.fetched)}</td><td>${e(a.duplicates)}</td><td>${e(a.added)}</td></tr>`).join('')}</tbody></table></div></div></div>`
}
function filter(s,u){
 const terms=u.filter.trim().toLowerCase().split(/\s+/).filter(Boolean);
 return list(s).filter(r=>{
   if(u.status!=='all'&&u.status!==r.status)return false;
   if(!terms.length)return true;
   const text=[...fields,'abstract','license'].map(k=>String(r[k]||'')).join(' ').toLowerCase();
   return terms.every(q=>text.includes(q))
 })
}
function library(root,s){
 const u=mem(s);
 root.innerHTML=`<div class="lw-app stack">
 <section class="card lw-gap lw-intake">
  <div class="lw-tabs">${Object.entries({search:['search','文献检索'],import:['upload','导入'],log:['history','检索日志']}).map(([id,[icon,name]])=>'<button data-tab="'+id+'" aria-pressed="'+(u.tab===id)+'">'+I(icon)+name+'</button>').join('')}</div>
  ${u.tab==='search'?searchBox(s,u):u.tab==='import'?importer(u):history(s)}
  <div class="lw-feedback" role="status"></div><div class="lw-more" hidden>${actions([['more','arrow-down','获取下一页']])}</div>
 </section>
 <section class="card lw-gap">
  <div class="between"><h3>文献库 <span class="lw-n">${list(s).length}</span></h3><div class="row">${list(s).length?actions([['ris','download','导出 RIS'],['review','arrow-right','筛选文献','primary']]):''}</div></div>
  ${list(s).length?chips(s,u)+'<input type="search" id="lw-filter" aria-label="筛选文献库" placeholder="按标题、作者、结局或 DOI 筛选…" value="'+e(u.filter)+'">':''}
  <div class="lw-results"></div>
 </section></div>`;
 const b=root.querySelector('.lw-app'), $=q=>b.querySelector(q);
 function show(){
  const found=filter(s,u),size=12;u.pg=Math.max(0,Math.min(u.pg,Math.ceil(found.length/size)-1));
  $('.lw-results').innerHTML=found.length?`<div class="lw-cards">${found.slice(u.pg*size,(u.pg+1)*size).map(a=>`<article class="lw-ref">
   <div class="row">${status(a)}${a.oa?'<span class="lw-open">开放获取</span>':''}<span class="lw-sub">${e(a.source)}</span>${a.notice?'<span class="lw-warn">'+e(a.notice)+'</span>':''}</div>
   <button type="button" class="lw-refname" data-open="${e(a.id)}">${e(a.title)}</button>
   <div class="lw-sub">${e([cut(a.authors,165),src(a)].filter(Boolean).join(' · '))}</div>
   ${a.abstract?'<details><summary>摘要</summary><p class="lw-break">'+e(a.abstract)+'</p></details>':''}
   <div class="between"><span class="lw-sub">${e(a.doi||a.pmcid||'')}</span><div class="row">${link(a)}<button data-open="${e(a.id)}">审阅 ${I('arrow-right')}</button></div></div>
  </article>`).join('')}</div>
  <div class="between lw-pages"><span>${u.pg*size+1}–${Math.min((u.pg+1)*size,found.length)} / ${found.length}</span><div class="row"><button data-pg="-1" ${u.pg===0?'disabled':''}>上一页</button><button data-pg="1" ${(u.pg+1)*size>=found.length?'disabled':''}>下一页</button></div></div>`:
  `<div class="lw-empty">${I('book-open')}<b>${list(s).length?'未找到匹配记录':'建立研究文献库'}</b><span>${list(s).length?'请尝试其他筛选条件。':'请检索数据库或导入文献。筛选前将按标识符匹配重复记录。'}</span></div>`;
 }
 const opts=()=>({provider:u.provider,query:u.query.trim(),yearFrom:u.yearFrom,yearTo:u.yearTo,oa:u.oa,limit:Number(u.limit)});
 function more(){ $('.lw-more').hidden=!!u.busy||u.tab!=='search'||!u.next||u.next.key!==JSON.stringify(opts()) }
 function feedback(){
  more();
  const text=u.busy||u.problem||u.notice;
  $('.lw-feedback').innerHTML=text?'<div class="'+(u.busy?'lw-info':u.problem?'lw-alert':'lw-done')+'">'+e(text)+'</div>':'';
  b.querySelectorAll('#lw-search button,#lw-search input,#lw-search select,#lw-paste,#lw-format,[data-lib="paste"],#lw-file').forEach(x=>x.disabled=!!u.busy||(x.id==='lw-oa'&&u.provider!=='europepmc'))
 }
 async function insert(type,file,next=false){
  if(u.busy)return;
  const opt=opts(),key=JSON.stringify(opt),format=u.format,paste=u.paste;
  if(next){if(!u.next||u.next.key!==key)return;opt.cursor=u.next.cursor}
  else if(type==='search')u.next=null;
  u.busy=type==='search'?'正在检索所选数据库…':'正在读取本地文件…';u.notice=u.problem='';feedback();
  try{
   let d,tag;
   if(type==='search'){d=await P.api('library/search',opt);tag=opt.provider;const cursor=d.sources?.[0]?.nextCursor;u.next=tag==='europepmc'&&cursor?{key,cursor}:null}
   else if(file&&/\.pdf$/i.test(file.name)){
    if(file.size>12*1024**2)throw Error('请选择不超过 12 MB 的文本型 PDF 文件。');
    const data=await P.api('library/pdf',{file:await P.file64(file)});
    d={records:[{...data,status:'pending',authors:'',journal:'',year:'',doi:'',source:'PDF',abstract:'',passageType:'PDF'}]};tag='PDF'
   }else{
    if(file&&file.size>16*1024**2)throw Error('请选择小于 16 MB 的文献目录文件。');
    d=await P.api('library/import',{text:file?await file.text():paste,format:file?file.name.split('.').pop():format});
    tag=d.records[0].source
   }
   if(P.state()!==s)return;
   const batch=merge(s,d.records);
   const warning=(d.warnings||[]).join(' ');
   let note=type==='search'?d.sources.map(x=>x.name+' · '+Number(x.hits).toLocaleString('zh-CN')+' 条命中').join('   /   ')+'. ':'';
   note+=d.records.length+' 条已获取，'+batch.added+' 条已添加，'+batch.duplicates+' 条已匹配。';
   if(d.skipped)note+=' '+d.skipped+' 条因缺少标题已跳过。';
   if(tag==='PDF')note+=' 请在证据审阅中核实标题和引文信息。';
   if(type==='search'&&!d.records.length&&!warning)note+=' 请尝试减少检索词或扩大日期范围。';
   if(type==='search'&&warning)note+=' 仅获取了部分结果。请重新检索暂时不可用的数据库。';
   s.searchHistory.push({...batch,...(type==='search'?opt:{query:''}),when:new Date().toISOString(),provider:tag,hits:d.hits??d.records.length,fetched:d.records.length,sources:d.sources||[],skipped:d.skipped||0,warning});
   Object.assign(u,{notice:note,problem:warning?note+' '+warning:''});
   if(type==='import'&&!file&&u.paste===paste)u.paste='';
   // A background retrieval must not switch the record being read or erase
   // an unfinished pasted bibliography in the other intake tab.
   if(b.isConnected)Object.assign(u,{pg:0,selected:batch.ids[0]||batch.matches[0]||'',filter:'',status:'all',chunk:0,phrase:''});
   P.save('文献库 · '+tag+' · '+batch.added+' 条已添加，'+batch.duplicates+' 条已匹配');
   P.toast(batch.added+(batch.added===1?' 条新文献':' 条新文献'))
  }catch(err){u.problem=err.message}
  finally{u.busy='';if(P.state()===s){if(b.isConnected)library(root,s);else if(location.hash==='#library')P.refresh()}}
 }
 show();feedback();
 $('#lw-search')?.addEventListener('submit',event=>{event.preventDefault();insert('search')});
 $('#lw-file')?.addEventListener('change',event=>{let f=event.target.files[0];if(f)insert('import',f)});
 $('#lw-filter')?.addEventListener('input',event=>{u.filter=event.target.value;u.pg=0;show()});
 for(const k of ['query','yearFrom','yearTo','limit','provider','oa','paste','format'])$('#lw-'+k)?.addEventListener('input',event=>{
  u[k]=k==='oa'?event.target.checked:event.target.value;
  if(k==='provider'){$('#lw-oa').disabled=u.provider!=='europepmc';if($('#lw-oa').disabled){$('#lw-oa').checked=false;u.oa=false}}
  more()
 });
 b.addEventListener('click',ev=>{
  const btn=ev.target.closest('button');if(!btn)return;
  const d=btn.dataset;
  if(d.tab){u.tab=d.tab;u.notice=u.problem='';library(root,s);return}
  if(d.status){u.status=d.status;u.pg=0;library(root,s);return}
  if(d.pg){u.pg+=Number(d.pg);show();$('.lw-results').scrollIntoView({block:'start'});return}
  if(d.repeat!=null){let q=s.searchHistory[+d.repeat];if(!q)return;for(const k of ['provider','query','yearFrom','yearTo','limit','oa'])if(q[k]!=null)u[k]=q[k];u.tab='search';u.notice=u.problem='';library(root,s);return}
  if(d.open||d.lib==='review'){
   const chosen=d.open||filter(s,u).find(a=>a.status==='pending')?.id||filter(s,u)[0]?.id;
   if(!chosen)return P.toast('暂无符合筛选条件的记录。','error');
   u.selected=chosen;u.phrase='';u.chunk=0;P.go('screen');return
  }
  if(d.lib==='template')csv('reference-headings.csv',[['Title','Authors','Year','Journal','DOI','Abstract','Language','URL','PMID','PMCID']]);
  if(d.lib==='paste')insert('import');
  if(d.lib==='more')insert('search',null,true);
  if(d.lib==='ris'){let rows=filter(s,u);if(!rows.length)return P.toast('未找到匹配记录。','error');P.download('references.ris',ris(rows),'application/x-research-info-systems;charset=utf-8');P.toast(rows.length+' 条匹配记录已导出')}
  if(d.lib==='log'){
   let header=['when','provider','query','yearFrom','yearTo','oa','limit','hits','fetched','duplicates','added','skipped','warning','cursor','sources','ids','matches'];
   csv('search-log.csv',[['时间','来源','检索式','起始年份','结束年份','开放获取','上限','命中数','已获取','重复数','已添加','已跳过','警告','游标','来源详情','记录编号','匹配编号'],...s.searchHistory.map(a=>header.map(k=>Array.isArray(a[k])?JSON.stringify(a[k]):String(a[k]??'')))])
  }
 });
}

// Export the physical cells captured from XML. Separators in the reader are display text.
const tableFields=['pmcid','doi','table','table_label','table_id','caption','grid','row','source_row','row_kind','section','row_label','column','column_header','rowspan','colspan','value','raw_text','locator','header_origin'];
function tableGroups(a){
 const valid=n=>Number.isInteger(n)&&n>0;
 if(!a||!['Europe PMC','Local JATS XML'].includes(a.passageType)||!Array.isArray(a.tableGrids))return [];
 return a.tableGrids.filter(g=>g&&g.pmcid===a.pmcid&&(!a.doi||!g.doi||String(a.doi).toLowerCase()===g.doi)&&
   valid(g.table)&&valid(g.grid)&&Array.isArray(g.headers)&&Array.isArray(g.inherited)&&Array.isArray(g.rows)&&
   g.rows.every(r=>r&&valid(r.row)&&valid(r.source_row)&&Array.isArray(r.cells)&&r.cells.length&&
    r.cells.every((c,j)=>c&&valid(c.column)&&valid(c.rowspan)&&valid(c.colspan)&&c.column+c.colspan<=257&&
     (!j||r.cells[j-1].column+r.cells[j-1].colspan<=c.column)&&typeof c.raw_text==='string'&&typeof c.value==='string'))&&
   new Set(g.rows.map(r=>r.row)).size===g.rows.length&&
   g.rows.some(r=>r.row_kind==='data'&&r.cells.some(c=>c.value)))
}
function tableTools(a,grids){
 if(!grids.length)return a.tableCount?'<div class="lw-sub">没有可导出为 CSV 的完整结构化表格区域。'+(a.tableGrids?'请核对原文表格。':'重新载入文章以提取单元格。')+'</div>':'';
 const choices={all:'所有可用表格区域 ('+grids.length+')'};
 for(const g of grids){
  const key='t'+g.table, name='表 '+g.table;
  if(!choices[key])choices[key]=name+' · '+cut(g.caption||g.table_label||'整表',90);
  choices[key+'-g'+g.grid]=name+' · 表格区域 '+g.grid+' · '+g.rows.length+' 行';
 }
 return '<div class="lw-tabletools"><label for="lw-table-scope">原表单元格</label>'+
   '<div class="lw-searchline"><select id="lw-table-scope">'+options(choices,'all')+'</select>'+
   actions([['tablecsv','download','导出表格 CSV']])+'</div>'+
   '<div class="lw-sub">原表的每个单元格各占一行，包括空白单元格。请核对原文中的表头、分组界限及脚注。按文本导入可保留符号和数值精度。</div>'+
   (a.truncated?'<div class="lw-alert">原文已截断，仅可使用截断前完整读取的表格区域。</div>':'')+
   '<details id="lw-totals"><summary>核对合计</summary><div class="lw-guide lw-gap">'+
   '<p>逐行比较文中报告的总数与两组之和。请选择同一表格区域中的计数列。原始单元格保持不变。</p>'+
   '<label class="field">原表及表格区域<select id="lw-total-grid"><option value="">选择表格区域</option>'+
   grids.map(g=>'<option value="t'+g.table+'-g'+g.grid+'">表 '+g.table+' / 区域 '+g.grid+' · '+e(cut(g.caption||g.table_label,100))+'</option>').join('')+
   '</select></label><div class="lw-gap" id="lw-total-fields"></div><div id="lw-total-result" role="status" class="lw-gap"></div></div></details></div>'
}
function bindTotals($,a,grids){
 const grid=$('#lw-total-grid'),fields=$('#lw-total-fields'),out=$('#lw-total-result');
 if(!grid)return;
 grid.onchange=()=>{
  fields.replaceChildren();out.replaceChildren();
  const g=grids.find(t=>'t'+t.table+'-g'+t.grid===grid.value);
  if(!g)return;
  const rows=g.rows.filter(r=>r.row_kind==='data');
  const cols=[...new Set(rows.flatMap(r=>r.cells.filter(c=>c.colspan===1&&c.rowspan===1).map(c=>c.column)))].sort((a,b)=>a-b);
  if(cols.length<3){fields.textContent='请选择包含三个不同计数列的表格区域。';return}
  const name=j=>'C'+j+' · '+(g.headers[j-1]||'列 '+j);
  const opts='<option value="">选择列</option>'+cols.map(j=>'<option value="'+j+'">'+e(name(j))+'</option>').join('');
  const labels={n:'报告总数',a:'A 组',b:'B 组'};
  fields.innerHTML=Object.entries(labels).map(([id,text])=>'<label class="field">'+text+'<select id="lw-total-'+id+'">'+opts+'</select></label>').join('')+
   '<div class="lw-sub" id="lw-total-hint"></div><label class="lw-check"><input type="checkbox" id="lw-total-confirm" disabled> 我已核实两组互不重叠，合并后覆盖全部样本，并且均采用未加权计数。</label>'+
   '<button type="button" id="lw-total-run" disabled>比较计数</button>';
  const selects=Object.keys(labels).map(k=>$('#lw-total-'+k)),check=$('#lw-total-confirm'),run=$('#lw-total-run'),hint=$('#lw-total-hint');
  let chosen=[];
  const values=()=>selects.map(x=>Number(x.value));
  const reset=()=>{
   out.replaceChildren();check.checked=false;run.disabled=true;
   chosen=values();
   const distinct=new Set(chosen).size===3;
   check.disabled=!distinct||!chosen.every(j=>cols.includes(j));
   hint.textContent=chosen.includes(0)?'请选择全部三列。':!distinct?'请选择三个不同的列。':
    chosen.map((j,k)=>Object.values(labels)[k]+': '+name(j)).join(' · ');
  };
  selects.forEach(el=>el.onchange=reset);
  check.onchange=()=>{out.replaceChildren();run.disabled=check.disabled||!check.checked};
  reset();
  run.onclick=()=>{
   if(run.disabled||!check.checked||values().some((j,k)=>chosen[k]!==j))return reset();
   if(!tableGroups(a).includes(g)){reset();out.textContent='来源已发生变化。请重新打开文献，核实当前表格。';return}
   let equal=0;
   const different=[],skipped=[];
   for(const row of rows){
    const cells=chosen.map(j=>row.cells.find(c=>c.column===j));
    const line='行 '+row.row+' · XML 行 '+row.source_row+' · '+[row.section,row.row_label].filter(Boolean).join(' / ');
    if(!cells.every(c=>c&&c.rowspan===1&&c.colspan===1&&c.value===c.raw_text.trim()&&/^[0-9]{1,15}$/.test(c.value))){
     skipped.push('<div class="lw-sub">'+e(line)+' · '+cells.map(c=>e(c?cut(c.value,40)||'∅':'—')).join(' / ')+'</div>');
     continue
    }
    const [n,x,y]=cells.map(c=>Number(c.value));
    if(n===x+y){equal++;continue}
    different.push('<div class="lw-alert"><div><strong>'+e(line)+'</strong><br>报告总数 '+n+' · 分组 '+x+' + '+y+' = '+(x+y)+'<br>报告总数减去两组之和：'+(n-x-y)+'</div></div>')
   }
   const checked=equal+different.length;
   out.innerHTML='<div class="lw-info"><span>'+rows.length+' 行数据 · '+checked+' 行已核对 · '+equal+' 行相符 · '+different.length+' 行不符 · '+skipped.length+' 行未核对</span></div>'+
    different.join('')+(different.length?'<p class="lw-sub">请对照原文中的定义、注释及分母复核这些差异。</p>':'')+
    (skipped.length?'<details><summary>未核对的行 ('+skipped.length+')</summary><p class="lw-sub">总数 / A / B。每个计数必须位于独立、未合并的单元格中，由 1 至 15 位数字组成。缺失或带注释的单元格不参与核对。</p>'+skipped.join('')+'</details>':'');
  }
 }
}
function exportTables(grids,scope){
 const selected=grids.filter(g=>scope==='all'||scope==='t'+g.table||scope==='t'+g.table+'-g'+g.grid);
 if(!selected.length)return P.toast('未选择完整的原始表格区域。','error');
 const lines=[P.csv([[...tableFields,'escaped_fields']])];
 let size=0;
 for(const g of selected)for(const r of g.rows)for(const c of r.cells){
  const names=[],origins=new Set();
  if(r.row_kind!=='group')for(let j=c.column;j<c.column+c.colspan;j++){
   const name=g.headers[j-1]||'列 '+j;
   if(!names.includes(name))names.push(name);
   origins.add(!g.headers[j-1]?'position':g.inherited.includes(j)?'grid 1 + current':'current')
  }
  const rec={...g,...r,...c,column_header:names.join(' + '),header_origin:[...origins].join(' | ')};
  const escaped=[];
  const fields=tableFields.map(k=>{
   const x=String(rec[k]??'');
   size+=x.length;
   // Guard even signed strings, width variants and invisible prefixes. The audit field is reversible.
   if(/^[\s\p{Cc}\p{Cf}]*[=+@＝＋＠－-]/u.test(x)){escaped.push(k);return "'"+x}
   return x
  });
  if(size>32000000)return P.toast('选择范围过大，请选择较小的表格区域。','error');
  lines.push(P.csv([[...fields,escaped.join(' ')]]))
 }
 P.download(selected[0].pmcid+'-'+scope+'-cells.csv','\uFEFF'+lines.join('\r\n'),'text/csv;charset=utf-8');
 P.toast((lines.length-1)+' 个原始单元格已导出')
}
function sourceList(a){
 const all=a.abstract?[{label:'Abstract',text:a.abstract}]:[];
 if(Array.isArray(a.passages))for(const x of a.passages)if(x&&typeof x.text==='string')all.push(x);
 return all
}
function verified(a){
 return a.quote&&sourceList(a).some(p=>p.label===a.anchor&&p.text.includes(a.quote))
}
function validSnippet(a){return a.quote?verified(a)?(/ · Table \d/.test(a.anchor)?'与以下来源的格式化文本一致：':'与以下来源的原文完全一致：')+(a.anchor==='Abstract'?'摘要':a.anchor):'请对照原文核实引文。':'未选择摘录。'}
function select(u,id){Object.assign(u,{selected:id,phrase:'',chunk:0})}
function screen(root,s){
 const u=mem(s),rows=filter(s,u);
 let a=rows.find(x=>x.id===u.selected)||rows[0];
 if(a&&a.id!==u.selected)select(u,a.id);
 let current=a?rows.indexOf(a):0;
 const grids=tableGroups(a),canLoad=a&&/^PMC\d{1,14}$/.test(a.pmcid)&&a.oa!==false;
 const heading=`<div class="between"><h3>审阅队列</h3><div class="row">${actions([['return','book-open','文献库'],...(list(s).length?[['matrix','download','证据矩阵'],['flow','download','流程 CSV']]:[])])}</div></div>`;
 root.innerHTML=`<div class="lw-app stack">
  <section class="card lw-gap">${heading}
  ${list(s).length?chips(s,u)+`<div class="lw-searchline"><input type="search" id="lw-find" aria-label="筛选队列" placeholder="查找标题、作者、标签或 DOI" value="${e(u.filter)}">${actions([['filter','search','筛选']])}</div>`:''}
  ${!a?`<div class="lw-empty">${I('list-checks')}<b>${list(s).length?'当前视图无匹配记录':'准备筛选'}</b><span>${list(s).length?'请尝试其他状态或清除筛选条件。':'导入文献后，可审阅研究背景、筛选决策及原文摘录。'}</span>${actions([list(s).length?['reset','rotate-ccw','显示全部']:['return','search','查找文献','primary']])}</div>`:
  `<div class="lw-browser"><button aria-label="上一条记录" data-lib="prev" ${!current?'disabled':''}>${I('chevron-left')}</button>
  <select aria-label="当前记录" id="lw-which">${rows.map((r,i)=>'<option value="'+e(r.id)+'" '+(r===a?'selected':'')+'>'+e((i+1)+' / '+rows.length+' · '+cut(r.title,100))+'</option>').join('')}</select>
  <button aria-label="下一条记录" data-lib="next" ${current===rows.length-1?'disabled':''}>${I('chevron-right')}</button></div>`}
  </section>
  ${a?`<section class="card lw-gap">
  <div class="between"><div class="row">${status(a)}<span class="lw-sub">${e([a.source,a.publicationType].filter(Boolean).join(' · '))}</span></div>${link(a)}</div>
  <div><h2 class="lw-break">${e(a.title)}</h2><p class="lw-sub">${e([a.authors,src(a),a.doi].filter(Boolean).join(' · '))}</p></div>
  ${a.notice?'<div class="lw-alert">'+I('circle-alert')+'<span>请在证据综合前检查这条记录。'+e(a.notice)+'</span></div>':''}
  <div class="lw-assess"><label class="field">决策理由或备注<input id="lw-reason" data-field="reason" value="${e(a.reason)}" placeholder="排除时必填"></label>
  <div class="row">${[['included','纳入'],['maybe','待复核'],['excluded','排除'],['pending','重置']].map(([k,v])=>'<button class="'+(k==='included'?'primary':k==='excluded'?'danger':'')+'" data-decision="'+k+'" '+(k===a.status?'disabled':'')+'>'+v+'</button>').join('')}</div></div>
  <details><summary>引文详情</summary><div class="lw-guide lw-fields">${Object.entries(metadata).map(([k,name])=>`<label class="field ${['title','abstract','url'].includes(k)?'lw-wide':''}">${name}${k==='abstract'?'<textarea rows="4" data-meta="abstract">'+e(a.abstract)+'</textarea>':'<input data-meta="'+k+'" value="'+e(a[k])+'">'}</label>`).join('')}<div class="row lw-wide">${actions([['apply','check','更新引文'],['delete','trash-2','删除记录','danger']])}</div></div></details>
  </section>
  <div class="lw-work">
  <section class="card lw-gap">
  <div class="between"><h3>原文阅读区</h3>${a.oa?'<span class="pill">开放获取</span>':''}</div>
  <div class="row">
  ${canLoad?actions([['xml','book-open','加载全文']]):''}
  ${/^PMC\d{1,14}$/.test(a.pmcid)?'<label class="button lw-filebtn">'+I('file-code-2')+' 附加 JATS XML<input id="lw-xmlfile" aria-label="附加 JATS XML" type="file" accept=".xml,.nxml"></label>':''}
  <label class="button lw-filebtn">${I('paperclip')} 附加 PDF<input id="lw-readerfile" aria-label="附加 PDF" type="file" accept=".pdf"></label>
  ${a.passages?.length?actions([['unload','trash-2','清除正文','ghost']]):''}</div>
  <div class="lw-sub">${canLoad?'获取全文时会将 PMCID 发送给 Europe PMC。':''}请附加已获授权的文本型 PDF。PMC 记录也可附加与之匹配的 UTF-8 JATS XML。文件大小上限为 12 MB，提取的段落将保存在本项目中。</div>
  ${a.passages?.length?'<p class="lw-sub">'+e(a.passageType==='Local JATS XML'?'本地 JATS XML':a.passageType)+' · '+a.passages.length+' 段'+(a.truncated?' · 部分原文':'')+' '+e(a.license)+'</p>':''}
  ${a.tableCount?'<div class="lw-info">检测到表格 · '+e(a.tableCount)+'。请按表号或行查找。各行重复显示表头以保留上下文，∅ 表示空白单元格。请对照原文逐行核实。</div>':''}
  ${Array.isArray(a.tableWarnings)?a.tableWarnings.map(t=>'<div class="lw-alert">'+e(t)+'</div>').join(''):''}
  ${a?tableTools(a,grids):''}
  <div id="lw-readerinfo" aria-live="polite"></div>
  <input type="search" maxlength="200" placeholder="查找原文中的短语" id="lw-phrase" aria-label="在原文中查找" value="${e(u.phrase)}">
  <div id="lw-passage" class="lw-gap"></div>
  <div class="lw-rule"></div>
  <div class="between"><h4>原文摘录</h4><button type="button" hidden data-lib="locate">定位摘录</button></div><p class="lw-sub" id="lw-anchor"></p>
  <blockquote id="lw-excerpt">${e(a.quote)}</blockquote>
  <div class="row">${actions([['clear','x','清除摘录','ghost']])}</div>
  </section>
  <section class="card lw-gap">
   <div class="between"><h3>证据提取</h3><span class="lw-sub" id="lw-progress"></span></div>
   <p class="small muted">保留文献所载的自我描述用语。未报告的细节请留空。备注中不要写入个人标识信息。</p>
   <div class="lw-fields">${Object.entries(coding).map(([k,[name,hint]])=>{
    const big=['finding','memo','appraisal','engagement','identityTerms'].includes(k);
    return '<label class="field '+(big?'lw-wide':'')+'">'+name+(big?'<textarea rows="'+(k==='finding'?4:2)+'" data-field="'+k+'" placeholder="'+e(hint)+'">'+e(a[k])+'</textarea>':'<input data-field="'+k+'" placeholder="'+e(hint)+'" value="'+e(a[k])+'">')+'</label>'
   }).join('')}</div>
   <div class="lw-info" id="lw-family" hidden></div>
   <div class="row">${actions([['pin','bookmark-plus','保存研究发现','primary'],['advance','arrow-right','下一条待筛选记录']])}</div>
   <p class="lw-sub">编辑内容暂存在内存中。请保存项目以保留更改。固定至笔记本时将保留研究发现和引文，不含摘录。</p>
  </section>
  </div>`:''}
 </div>`;
 const b=root.querySelector('.lw-app'),$=q=>b.querySelector(q);
 const rerender=()=>screen(root,s);
 const change=id=>{select(u,id);rerender()};
 const filterQueue=()=>{u.filter=$('#lw-find').value;u.pg=0;rerender()};
 const parts=a?sourceList(a):[];
 const matched=()=>{
  const q=u.phrase.trim().toLowerCase();
  if(!q)return parts;
  const exact=parts.filter(x=>String(x.label).toLowerCase()===q);
  return exact.length?exact:parts.filter(x=>(String(x.label)+' '+x.text).toLowerCase().includes(q))
 };
 function reader(){
   const found=matched();u.chunk=Math.min(Math.max(u.chunk,0),Math.max(found.length-1,0));
   const chunk=found[u.chunk];
   $('#lw-passage').innerHTML=chunk?`<div class="between"><div class="lw-sub">${e(chunk.label==='Abstract'?'摘要':chunk.label)}</div>
   <div class="row"><button data-lib="back" aria-label="上一段" ${u.chunk===0?'disabled':''}>${I('chevron-left')}</button>
   <span class="lw-sub">${u.chunk+1} / ${found.length}</span>
   <button data-lib="forward" aria-label="下一段" ${u.chunk>=found.length-1?'disabled':''}>${I('chevron-right')}</button></div></div>
   <div class="lw-source" id="lw-text" tabindex="0"></div>
   <div class="lw-sub">请在阅读区选取文字，或使用整段文本，最多 1,200 个字符。</div>
   <div class="row">${actions([['capture','quote','保存摘录']])}</div>`:
   '<div class="lw-info">'+e(parts.length?'没有匹配此短语的段落。':'仅有引文信息。请添加摘要或附加 PDF 以开始阅读。')+'</div>';
   if(chunk){
    const el=$('#lw-text');
    if(!u.phrase.trim())el.textContent=chunk.text;
    else{
     const pattern=new RegExp(u.phrase.trim().replace(/[.*+?^${}()|[\]\\]/g,'\\$&'),'giu');
     let from=0,match;
     while((match=pattern.exec(chunk.text))){el.append(chunk.text.slice(from,match.index));const mark=document.createElement('mark');mark.textContent=match[0];el.append(mark);from=match.index+match[0].length}
     el.append(chunk.text.slice(from))
    }
   }
   $('#lw-excerpt').textContent=a.quote||'';
   $('#lw-anchor').textContent=validSnippet(a);
   $('[data-lib="locate"]').hidden=!verified(a);
   $('#lw-anchor').classList.toggle('lw-warn',!!a.quote&&!verified(a));
 }
 function progress(){
  $('#lw-progress').textContent=Object.keys(coding).filter(k=>String(a[k]||'').trim()).length+' / '+Object.keys(coding).length+' 个字段';
  const family=String(a.family||'').trim().toLowerCase(),count=family?list(s).filter(x=>String(x.family||'').trim().toLowerCase()===family).length:0;
  const el=$('#lw-family');el.hidden=count<2;el.textContent=count>=2?count+' 篇报告共用此研究编号。合并前请检查样本有无重叠。':''
 }
 async function load(file,xml=false){
  if(u.loading)return P.toast('文献仍在加载。','error');
  if(file&&file.size>12*1024**2)return P.toast('请选择不超过 12 MB 的文献文件。','error');
  if(a.passages?.length&&!confirm('替换该记录已加载的全部段落吗？请根据新文本核实已保存的引文。'))return;
  const start={pmcid:a.pmcid,doi:a.doi,passages:a.passages};
  u.loading=true;$('#lw-readerinfo').textContent=xml?'正在读取本地 JATS XML…':file?'正在读取本地 PDF…':'正在获取开放获取全文…';
  try{
   let out=file&&!xml?await P.api('library/pdf',{file:await P.file64(file)}):await P.api('library/fulltext',{pmcid:a.pmcid,doi:a.doi||'',...(xml?{xmlFile:await P.file64(file)}:{})});
   if(P.state()!==s||!list(s).includes(a))return;
   if(a.pmcid!==start.pmcid||a.doi!==start.doi||a.passages!==start.passages)return P.toast('加载期间引文或正文已更改，请重试。','error');
   if(file&&!xml&&out.title&&out.title!=='无标题 PDF'&&norm(out.title)!==norm(a.title)&&!confirm('PDF 标题与此引文不符。是否将“'+cut(out.title,170)+'”关联到“'+cut(a.title,170)+'”?'))return;
   P.invalidateSource(s,a.id);
   Object.assign(a,{passages:out.passages,truncated:out.truncated,passageType:xml?'Local JATS XML':file?'PDF':'Europe PMC',tableCount:out.tableCount||0,tableWarnings:out.tableWarnings||[],tableGrids:out.tableGrids||[]});
   P.save('已加载原文段落 · '+a.id);
   if(b.isConnected){u.chunk=a.abstract?1:0;u.phrase='';rerender()}
   else if(location.hash==='#screen'&&u.selected===a.id){u.chunk=a.abstract?1:0;u.phrase='';P.refresh()}
   else P.toast('原文已添加到记录。');
  }catch(err){if(b.isConnected)$('#lw-readerinfo').textContent=err.message;else if(P.state()===s)P.toast(err.message,'error')}
  finally{u.loading=false;if(b.isConnected&&$('#lw-readerinfo')?.textContent.endsWith('…'))$('#lw-readerinfo').textContent=''}
 }
 if(a){
  progress();reader();bindTotals($,a,grids);
  // Keep unsaved citation edits per article through a reader refresh,
  // navigation or a delayed full-text response. Persist only on Apply.
  const dirty=edits.get(a)||{};
  const editor=$('[data-meta]').closest('details');
  if(Object.keys(dirty).length)editor.open=true;
  b.querySelectorAll('[data-meta]').forEach(el=>{
    const key=el.dataset.meta;
    if(Object.hasOwn(dirty,key))el.value=dirty[key];
    el.oninput=()=>{
      if(el.value===String(a[key]??''))delete dirty[key];
      else dirty[key]=el.value;
      if(Object.keys(dirty).length)edits.set(a,dirty);
      else edits.delete(a)
    }
  });
  $('#lw-which').onchange=evt=>change(evt.target.value);
  $('#lw-phrase').oninput=evt=>{u.phrase=evt.target.value;u.chunk=0;reader()};
  if($('#lw-xmlfile'))$('#lw-xmlfile').onchange=evt=>{let f=evt.target.files[0];evt.target.value='';if(f)load(f,true)};
  $('#lw-readerfile').onchange=evt=>{let f=evt.target.files[0];evt.target.value='';if(f)load(f)};
  b.querySelectorAll('[data-field]').forEach(el=>el.oninput=()=>{
    const k=el.dataset.field;
    if(k==='reason'&&a.status==='excluded'&&!el.value.trim()){
      if(u.status==='excluded')u.status='all';
      a.status='pending';a.reason=el.value;delete a.reviewedAt;
      P.invalidateSource(s,a.id);
      if(!filter(s,u).includes(a))u.filter='';
      P.save('已移除排除理由，记录已恢复为待筛选。');
      rerender();root.querySelector('#lw-reason')?.focus({preventScroll:true});return
    }
    if(a[k]!==el.value)P.invalidateSource(s,a.id);a[k]=el.value;P.save();progress()
  })
 }
 $('#lw-find')?.addEventListener('keydown',ev=>{if(ev.key==='Enter')filterQueue()});
 let selection='';
 b.addEventListener('mousedown',evt=>{
  if(!evt.target.closest('[data-lib="capture"]'))return;
  const sel=getSelection(),el=$('#lw-text');
  selection=sel&&el&&el.contains(sel.anchorNode)&&el.contains(sel.focusNode)?String(sel).trim():''
 });
 b.addEventListener('click',ev=>{
  const btn=ev.target.closest('button');if(!btn)return;
  const d=btn.dataset,op=d.lib;
  if(d.status){u.filter=$('#lw-find').value;u.status=d.status;u.pg=0;rerender();return}
  if(op==='return'){P.go('library');return}
  if(op==='reset'){u.status='all';u.filter='';u.pg=0;rerender();return}
  if(op==='filter')return filterQueue();
  if(op==='matrix'){
    if(!confirm('导出全部记录、筛选决策、摘录和提取笔记吗？分发前请核实个人信息和分享权限。'))return;
    return csv('evidence-matrix.csv',[[...fields.map(k=>metadata[k]||coding[k]?.[0]||({id:'编号',status:'状态',reason:'理由',pmid:'PMID',pmcid:'PMCID',source:'来源',publicationType:'出版物类型',notice:'提示',quote:'摘录',anchor:'定位信息'}[k]||k)),'原文核查'],...list(s).map(r=>[...fields.map(k=>k==='status'?label(r.status):r[k]||''),validSnippet(r)])])
  }
  if(op==='flow'){
   const h=s.searchHistory;
   const data=[['阶段','记录数'],['已获取',h.reduce((n,x)=>n+(Number(x.fetched)||0),0)],['已匹配',h.reduce((n,x)=>n+(Number(x.duplicates)||0),0)],['当前记录',list(s).length],...Object.entries(STATES).map(([k,v])=>[v,list(s).filter(x=>x.status===k).length])];
   const counts=new Map();
   for(const r of list(s).filter(x=>x.status==='excluded'))counts.set(r.reason||'缺少理由',(counts.get(r.reason||'缺少理由')||0)+1);
   return csv('review-flow.csv',data.concat([...counts].map(([reason,n])=>['已排除 · '+reason,n])))
  }
  if(!a)return;
  if(d.decision){
   const k=d.decision;
   if(k==='excluded'&&!String(a.reason||'').trim()){$('#lw-reason').focus();return P.toast('请填写排除理由。','error')}
   if(k!=='included')P.invalidateSource(s,a.id);
   a.status=k;
   if(k==='pending')delete a.reviewedAt;
   else a.reviewedAt=new Date().toISOString();
   P.save('已筛选 '+a.id+' · '+label(k));P.toast(label(k)+' · 已保存决策');
   if(u.status!=='all'&&u.status!==k)select(u,rows[current+1]?.id||rows[current-1]?.id||'');
   return rerender()
  }
  if(op==='next'||op==='prev'){
   const all=list(s),ix=all.indexOf(a),visible=new Set(filter(s,u));
   const next=(op==='next'?all.slice(ix+1):all.slice(0,ix).reverse()).find(x=>visible.has(x));
   return next?change(next.id):rerender()
  }
  if(op==='advance'){
   const all=list(s),ix=all.indexOf(a),pending=new Set(filter(s,{...u,status:'pending'}));
   const next=[...all.slice(ix+1),...all.slice(0,ix)].find(x=>pending.has(x));
   if(!next)return P.toast(u.filter.trim()?'当前筛选条件下没有其他待筛选记录。':'没有其他待筛选记录。');
   u.status='pending';change(next.id);root.scrollIntoView({block:'start'});return
  }
  if(op==='tablecsv')return exportTables(grids,$('#lw-table-scope').value);
  if(op==='xml')return load();
  if(op==='unload'&&confirm('删除全文段落吗？摘要和已保存的摘录将予以保留。')){
   P.invalidateSource(s,a.id);delete a.tableCount;delete a.tableWarnings;delete a.tableGrids;delete a.passages;delete a.passageType;delete a.truncated;P.save('已清除原文 · '+a.id);select(u,a.id);return rerender()
  }
  if(op==='forward'||op==='back'){u.chunk+=op==='forward'?1:-1;return reader()}
  if(op==='locate'){
   const ix=parts.findIndex(p=>p.label===a.anchor&&p.text.includes(a.quote));
   if(ix<0)return P.toast('请核实当前来源。','error');
   u.phrase='';$('#lw-phrase').value='';u.chunk=ix;reader();
   const text=parts[ix].text,start=text.indexOf(a.quote),el=$('#lw-text'),mark=document.createElement('mark');
   mark.textContent=a.quote;el.replaceChildren(text.slice(0,start),mark,text.slice(start+a.quote.length));
   mark.scrollIntoView({block:'center'});return
  }
  if(op==='capture'){
   const part=matched()[u.chunk];if(!part)return;
   const sel=getSelection(),el=$('#lw-text');
   const chosen=selection||(sel&&el&&el.contains(sel.anchorNode)&&el.contains(sel.focusNode)?String(sel).trim():'')||part.text;
   selection='';
   if(chosen.length>1200)return P.toast('请在阅读区选择较短的摘录。','error');
   if(!part.text.includes(chosen))return P.toast('请选择本段中的连续文本。','error');
   if(a.quote&&!confirm('替换上一条摘录吗？'))return;
   P.invalidateSource(s,a.id);a.quote=chosen;a.anchor=part.label;P.save('已关联摘录 · '+a.id);reader();return P.toast('原文摘录已保存')
  }
  if(op==='clear'&&a.quote){P.invalidateSource(s,a.id);a.quote='';a.anchor='';P.save('已移除摘录 · '+a.id);return reader()}
  if(op==='apply'){
   const vals={};b.querySelectorAll('[data-meta]').forEach(el=>vals[el.dataset.meta]=el.value.trim());
   if(!vals.title)return P.toast('请填写标题。','error');
   vals.doi=doiKey(vals.doi);
   if(vals.doi&&!/^10\.\d{4,9}\/[^\s<>"?#]+$/i.test(vals.doi))return P.toast('请核实 DOI。','error');
   if(vals.doi&&list(s).some(r=>r!==a&&doiKey(r.doi)===vals.doi))return P.toast('已有另一条记录使用此 DOI。','error');
   if(vals.year&&!/^[12]\d{3}$/.test(vals.year))return P.toast('请输入四位数的发表年份。','error');
   if(vals.url&&!link({url:vals.url}))return P.toast('请输入 HTTP 或 HTTPS 格式的来源网址。','error');
   if(vals.doi!==doiKey(a.doi)&&(a.pmcid||(a.pmid&&a.doi)))return P.toast('此记录已关联数据库标识符。如需更改 DOI，请导入新引文。','error');
   if(vals.doi!==doiKey(a.doi)&&vals.url===a.url&&/^https?:\/\/(?:dx\.)?doi\.org\//i.test(vals.url))vals.url=vals.doi?'https://doi.org/'+encodeURI(vals.doi):'';
   if(/^https?:\/\/(?:dx\.)?doi\.org\//i.test(vals.url)&&vals.doi&&doiKey(vals.url)!==vals.doi)return P.toast('DOI 与来源网址指向不同文献。','error');
   edits.delete(a);
   if(Object.keys(vals).every(k=>vals[k]===String(a[k]??'')))return P.toast('引文无变化。');
   P.invalidateSource(s,a.id);Object.assign(a,vals);P.save('已更新引文 · '+a.id);P.toast('引文已保存');rerender()
  }
  if(op==='delete'&&confirm('删除此引文及其段落和笔记吗？检索日志和已有的研究笔记将予以保留。')){
   P.invalidateSource(s,a.id);s.library=list(s).filter(x=>x!==a);P.save('已移除文献 · '+a.id);select(u,rows[current+1]?.id||'');rerender()
  }
  if(op==='pin'){
   if(!String(a.finding||'').trim())return P.toast('请先在提取表中填写研究发现。','error');
   if(a.status!=='included')return P.toast('请先审阅该记录并选择“纳入”。','error');
   const before=s.notes?.[0];P.pin({title:cut(a.title,160),body:a.finding,source:citeRow(a),refs:[a.id]});
   if(s.notes?.[0]&&s.notes[0]!==before)s.notes[0].refs=[a.id]
  }
 })
}
P.tableGroups=tableGroups;
P.register('library',library);
P.register('screen',screen);
})();
