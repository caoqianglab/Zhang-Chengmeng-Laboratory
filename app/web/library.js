/* Zhang Chengmeng's Laboratory · source library and evidence review */
(() => {
'use strict';
const P=window.P, e=x=>P.esc(String(x??'')), I=P.icon, cache=new WeakMap(), edits=new WeakMap();
const STATES={pending:'Pending',included:'Included',maybe:'Revisit',excluded:'Excluded'};
const metadata={title:'Title',authors:'Authors',year:'Publication year',journal:'Journal / outlet',doi:'DOI',url:'Source URL',language:'Language',abstract:'Abstract'};
const coding={
  design:['Study design','Interview, cohort, policy analysis…'],
  context:['Setting and period','Location, service context, dates…'],
  population:['Study population','Eligibility and sample size'],
  family:['Shared study ID','Link related reports'], 
  identityTerms:['Terms used by participants','Keep the original language. Note who chose the terms.'],
  engagement:['Community involvement','Roles in design, interpretation or dissemination'],
  outcome:['Outcome or theme','Measure, time point or thematic code'],
  finding:['Finding','Preserve units, denominators and uncertainty. Distinguish interpretation from quotation.'],
  appraisal:['Critical appraisal','Sampling, missing perspectives and potential sources of bias'],
  memo:['Reviewer memo','Points to revisit or discuss with community partners']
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
 if(!q||q.length>1000){P.toast('Use a query of 1–1,000 characters.','error');return false}
 if(u.busy){P.toast('Wait for the current retrieval to finish.','error');return false}
 if(u.query.trim()&&u.query.trim()!==q&&!confirm('Replace the current search terms with this Europe PMC query?'))return false;
 Object.assign(u,{tab:'search',query:q,provider:'europepmc',notice:'Query ready. Check your filters before searching.',problem:'',next:null});
 P.go('library');return true
};
const src=a=>[a.journal,a.year,a.language].filter(Boolean).join('  ·  ');
const cut=(v,n)=>String(v||'').length>n?String(v).slice(0,n)+'…':String(v||'');
const list=s=>s.library;
const find=(s,id)=>list(s).find(a=>a.id===id);
const actions=(buttons)=>buttons.map(([key,icon,text,cl=''])=>'<button type="button" class="'+cl+'" data-lib="'+key+'">'+(icon?I(icon):'')+e(text)+'</button>').join('');
function csv(name,rows){P.download(name,P.csv(rows),'text/csv;charset=utf-8')}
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
 return '<a class="button lw-link" target="_blank" rel="noopener noreferrer" href="'+e(addr.href)+'">'+I('external-link')+'Open source</a>'}catch{return ''}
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
 const invalidate=r=>{if(s.notes?.length)P.invalidateSource(s,r.id)};
 list(s).forEach(add);
 for(const item of items){
   const keys=ids(item),hits=new Set(keys.flatMap(k=>[...strong.get(k)||[]]));
   const candidates=[...(hits.size?hits:fallback.get(weak(item))||[])].filter(r=>compatible(keys,r));
   const exact=candidates.filter(r=>keys.length&&keys.every(k=>ids(r).includes(k)));
   const old=exact.length===1?exact[0]:candidates.length===1?candidates[0]:null;
   if(!old&&(hits.size||candidates.length>1))item.notice=[item.notice,'Check conflicting or ambiguous citation identifiers'].filter(Boolean).join(' · ');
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
 return '<div class="lw-statebar" aria-label="Filter records">'+Object.entries({all:'All',...STATES}).map(([k,name])=>'<button type="button" data-status="'+k+'" aria-pressed="'+(u.status===k)+'">'+name+' <b>'+(k==='all'?list(s).length:counts[k]||0)+'</b></button>').join('')+'</div>'
}
function status(a){return '<span class="lw-status lw-'+(Object.hasOwn(STATES,a.status)?a.status:'pending')+'">'+label(a.status)+'</span>'}
function options(vals,choice){return Object.entries(vals).map(([key,name])=>'<option value="'+e(key)+'" '+(key===String(choice)?'selected':'')+'>'+e(name)+'</option>').join('')}
function searchBox(s,u){
 return `<form id="lw-search" class="lw-gap">
  <label class="field">Keywords, Europe PMC expression or DOI
   <span class="lw-searchline"><input id="lw-query" maxlength="1000" required value="${e(u.query)}" placeholder="Search by topic, title or DOI"><button class="primary" type="submit">${I('search')} Search &amp; add</button></span>
  </label>
  <div class="lw-filters">
   <label class="field">Search in<select id="lw-provider">${options({europepmc:'Europe PMC',crossref:'Crossref',both:'Both indexes'},u.provider)}</select></label>
   <label class="field">From<input type="number" id="lw-yearFrom" value="${e(u.yearFrom)}" min="1000" max="2999" placeholder="Year"></label>
   <label class="field">To<input type="number" id="lw-yearTo" value="${e(u.yearTo)}" min="1000" max="2999" placeholder="Year"></label>
   <label class="field">Per index<select id="lw-limit">${options({10:'10 results',20:'20 results',50:'50 results',100:'100 results'},u.limit)}</select></label>
  </div>
  <div class="between"><label class="lw-check"><input type="checkbox" id="lw-oa" ${u.oa?'checked':''} ${u.provider!=='europepmc'?'disabled':''}>Open access only · Europe PMC</label>
  <details class="lw-tips"><summary>Query guide</summary><div class="lw-guide">
    <p>Europe PMC supports field names, quoted phrases and uppercase AND, OR and NOT. For a broad search include the terms communities use locally.</p>
    <p>Crossref ranks bibliographic matches. Use keywords or a DOI. Its records may have no abstract. Crossref and Europe PMC report overlapping counts.</p>
    <p>Search adds the first page from each selected index. For additional pages, choose Europe PMC alone. Narrow by year for more targeted retrieval. The search log records the exact request and date.</p>
  </div></details></div>
  <div class="lw-info">${I('globe')}<span>These terms and filters go to the selected indexes. Keep personal details out of queries. New records enter the review queue.</span></div>
 </form>`
}
function importer(u){
 return `<div class="lw-gap">
 <label class="lw-drop">${I('file-up')}<span><b>Import a bibliography or article</b><small>UTF-8 RIS, BibTeX, CSV, TSV or a text PDF up to 12 MB</small></span><input aria-label="Choose literature file" type="file" id="lw-file" accept=".txt,.ris,.bib,.bibtex,.csv,.tsv,.pdf"></label>
 <details ${u.paste?'open':''}><summary>Paste a bibliography</summary><div class="lw-guide lw-gap">
 <label class="field">Bibliography text<textarea rows="4" id="lw-paste" placeholder="Title,Authors,Year,Journal,DOI,Abstract">${e(u.paste)}</textarea></label>
 <div class="lw-searchline"><select id="lw-format" aria-label="Bibliography format">${options({auto:'Detect format',ris:'RIS',bib:'BibTeX',csv:'CSV',tsv:'TSV'},u.format)}</select>${actions([['paste','plus','Add records','primary']])}</div></div></details>
 <div class="between"><span class="small muted">Only a title is required for tabular import. Files stay on this device.</span>${actions([['template','download','CSV headings','ghost']])}</div>
 <p class="small muted">To attach a PDF to a citation already in the library, select that record in Evidence review and choose Attach PDF. Check that you can retain and share the text before sharing a project.</p>
 </div>`
}
function history(s){
 let events=s.searchHistory.slice().reverse();
 if(!events.length)return '<div class="lw-info">'+I('history')+'<span>Searches and imports will appear here. The log travels with your saved project.</span></div>';
 return `<div class="lw-gap"><div class="between"><div class="muted small">Retrieved counts are the records examined before deduplication.</div>${actions([['log','download','Log CSV']])}</div>
 <div class="lw-scroll"><div class="table-wrap"><table><thead><tr><th>When / source</th><th>Query</th><th>Retrieved</th><th>Matched</th><th>Added</th></tr></thead><tbody>${events.map((a,i)=>`<tr><td>${e(String(a.when||'').slice(0,10))}<br>${e(a.provider)}</td><td><div class="lw-break">${e(a.query)}</div>${a.query?'<button class="ghost" data-repeat="'+(events.length-i-1)+'">Load query</button>':''}${a.warning?'<div class="lw-alert">'+e(a.warning)+'</div>':''}</td><td>${e(a.fetched)}</td><td>${e(a.duplicates)}</td><td>${e(a.added)}</td></tr>`).join('')}</tbody></table></div></div></div>`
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
  <div class="lw-tabs">${Object.entries({search:['search','Discover'],import:['upload','Import'],log:['history','Search log']}).map(([id,[icon,name]])=>'<button data-tab="'+id+'" aria-pressed="'+(u.tab===id)+'">'+I(icon)+name+'</button>').join('')}</div>
  ${u.tab==='search'?searchBox(s,u):u.tab==='import'?importer(u):history(s)}
  <div class="lw-feedback" role="status"></div><div class="lw-more" hidden>${actions([['more','arrow-down','Retrieve next page']])}</div>
 </section>
 <section class="card lw-gap">
  <div class="between"><h3>Reference library <span class="lw-n">${list(s).length}</span></h3><div class="row">${list(s).length?actions([['ris','download','Export RIS'],['review','arrow-right','Screen records','primary']]):''}</div></div>
  ${list(s).length?chips(s,u)+'<input type="search" id="lw-filter" aria-label="Filter library" placeholder="Filter by title, author, outcome, DOI…" value="'+e(u.filter)+'">':''}
  <div class="lw-results"></div>
 </section></div>`;
 const b=root.querySelector('.lw-app'), $=q=>b.querySelector(q);
 function show(){
  const found=filter(s,u),size=12;u.pg=Math.max(0,Math.min(u.pg,Math.ceil(found.length/size)-1));
  $('.lw-results').innerHTML=found.length?`<div class="lw-cards">${found.slice(u.pg*size,(u.pg+1)*size).map(a=>`<article class="lw-ref">
   <div class="row">${status(a)}${a.oa?'<span class="lw-open">Open access</span>':''}<span class="lw-sub">${e(a.source)}</span>${a.notice?'<span class="lw-warn">'+e(a.notice)+'</span>':''}</div>
   <button type="button" class="lw-refname" data-open="${e(a.id)}">${e(a.title)}</button>
   <div class="lw-sub">${e([cut(a.authors,165),src(a)].filter(Boolean).join(' · '))}</div>
   ${a.abstract?'<details><summary>Abstract</summary><p class="lw-break">'+e(a.abstract)+'</p></details>':''}
   <div class="between"><span class="lw-sub">${e(a.doi||a.pmcid||'')}</span><div class="row">${link(a)}<button data-open="${e(a.id)}">Review ${I('arrow-right')}</button></div></div>
  </article>`).join('')}</div>
  <div class="between lw-pages"><span>${u.pg*size+1}–${Math.min((u.pg+1)*size,found.length)} of ${found.length}</span><div class="row"><button data-pg="-1" ${u.pg===0?'disabled':''}>Previous</button><button data-pg="1" ${(u.pg+1)*size>=found.length?'disabled':''}>Next</button></div></div>`:
  `<div class="lw-empty">${I('book-open')}<b>${list(s).length?'No matching records':'Build a collection for your study'}</b><span>${list(s).length?'Try another filter.':'Search an index or import references. Duplicate identifiers are matched before screening.'}</span></div>`;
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
  u.busy=type==='search'?'Searching selected indexes…':'Reading local file…';u.notice=u.problem='';feedback();
  try{
   let d,tag;
   if(type==='search'){d=await P.api('library/search',opt);tag=opt.provider;const cursor=d.sources?.[0]?.nextCursor;u.next=tag==='europepmc'&&cursor?{key,cursor}:null}
   else if(file&&/\.pdf$/i.test(file.name)){
    if(file.size>12*1024**2)throw Error('Choose a text PDF no larger than 12 MB.');
    const data=await P.api('library/pdf',{file:await P.file64(file)});
    d={records:[{...data,status:'pending',authors:'',journal:'',year:'',doi:'',source:'PDF',abstract:'',passageType:'PDF'}]};tag='PDF'
   }else{
    if(file&&file.size>16*1024**2)throw Error('Choose a bibliography smaller than 16 MB.');
    d=await P.api('library/import',{text:file?await file.text():paste,format:file?file.name.split('.').pop():format});
    tag=d.records[0].source
   }
   if(P.state()!==s)return;
   const batch=merge(s,d.records);
   const warning=(d.warnings||[]).join(' ');
   let note=type==='search'?d.sources.map(x=>x.name+' · '+Number(x.hits).toLocaleString('en-US')+(x.hits===1?' hit':' hits')).join('   /   ')+'. ':'';
   note+=d.records.length+' retrieved, '+batch.added+' added, '+batch.duplicates+' matched.';
   if(d.skipped)note+=' '+d.skipped+' without a title skipped.';
   if(tag==='PDF')note+=' Check the title and citation details in Evidence review.';
   if(type==='search'&&!d.records.length&&!warning)note+=' Try fewer terms or a broader date range.';
   if(type==='search'&&warning)note+=' Partial retrieval. Retry the unavailable index. ';
   s.searchHistory.push({...batch,...(type==='search'?opt:{query:''}),when:new Date().toISOString(),provider:tag,hits:d.hits??d.records.length,fetched:d.records.length,sources:d.sources||[],skipped:d.skipped||0,warning});
   Object.assign(u,{notice:note,problem:warning?note+' '+warning:''});
   if(type==='import'&&!file&&u.paste===paste)u.paste='';
   // A background retrieval must not switch the record being read or erase
   // an unfinished pasted bibliography in the other intake tab.
   if(b.isConnected)Object.assign(u,{pg:0,selected:batch.ids[0]||batch.matches[0]||'',filter:'',status:'all',chunk:0,phrase:''});
   P.save('Library · '+tag+' · '+batch.added+' added, '+batch.duplicates+' matched');
   P.toast(batch.added+(batch.added===1?' new reference':' new references'))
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
   if(!chosen)return P.toast('No records match these filters.','error');
   u.selected=chosen;u.phrase='';u.chunk=0;P.go('screen');return
  }
  if(d.lib==='template')csv('reference-headings.csv',[['Title','Authors','Year','Journal','DOI','Abstract','Language','URL','PMID','PMCID']]);
  if(d.lib==='paste')insert('import');
  if(d.lib==='more')insert('search',null,true);
  if(d.lib==='ris'){let rows=filter(s,u);if(!rows.length)return P.toast('No matching records.','error');P.download('references.ris',ris(rows),'application/x-research-info-systems;charset=utf-8');P.toast(rows.length+' matching records exported')}
  if(d.lib==='log'){
   let header=['when','provider','query','yearFrom','yearTo','oa','limit','hits','fetched','duplicates','added','skipped','warning','cursor','sources','ids','matches'];
   csv('search-log.csv',[header,...s.searchHistory.map(a=>header.map(k=>Array.isArray(a[k])?JSON.stringify(a[k]):String(a[k]??'')))])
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
 if(!grids.length)return a.tableCount?'<div class="lw-sub">No complete, structured grids available for CSV. '+(a.tableGrids?'Check the published tables.':'Reload the article to extract cells.')+'</div>':'';
 const choices={all:'All available grids ('+grids.length+')'};
 for(const g of grids){
  const key='t'+g.table, name='Table '+g.table;
  if(!choices[key])choices[key]=name+' · '+cut(g.caption||g.table_label||'Entire table',90);
  choices[key+'-g'+g.grid]=name+' · Grid '+g.grid+' · '+g.rows.length+' rows';
 }
 return '<div class="lw-tabletools"><label for="lw-table-scope">Source table cells</label>'+
   '<div class="lw-searchline"><select id="lw-table-scope">'+options(choices,'all')+'</select>'+
   actions([['tablecsv','download','Table CSV']])+'</div>'+
   '<div class="lw-sub">One line per source cell, including empty cells. Check headers, group boundaries and footnotes in the article. Import as text to preserve symbols and precision.</div>'+
   (a.truncated?'<div class="lw-alert">Partial text. Only grids fully read before the cutoff are available.</div>':'')+
   '<details id="lw-totals"><summary>Check totals</summary><div class="lw-guide lw-gap">'+
   '<p>Compare the reported total with the sum of two groups in each data row. Choose count columns from one grid. Source cells stay unchanged.</p>'+
   '<label class="field">Source table and grid<select id="lw-total-grid"><option value="">Select a grid</option>'+
   grids.map(g=>'<option value="t'+g.table+'-g'+g.grid+'">Table '+g.table+' / Grid '+g.grid+' · '+e(cut(g.caption||g.table_label,100))+'</option>').join('')+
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
  if(cols.length<3){fields.textContent='Choose a grid with three distinct count columns.';return}
  const name=j=>'C'+j+' · '+(g.headers[j-1]||'Column '+j);
  const opts='<option value="">Choose a column</option>'+cols.map(j=>'<option value="'+j+'">'+e(name(j))+'</option>').join('');
  const labels={n:'Reported total',a:'Group A',b:'Group B'};
  fields.innerHTML=Object.entries(labels).map(([id,text])=>'<label class="field">'+text+'<select id="lw-total-'+id+'">'+opts+'</select></label>').join('')+
   '<div class="lw-sub" id="lw-total-hint"></div><label class="lw-check"><input type="checkbox" id="lw-total-confirm" disabled> I verified that the two groups are mutually exclusive, cover the total and use unweighted counts.</label>'+
   '<button type="button" id="lw-total-run" disabled>Compare counts</button>';
  const selects=Object.keys(labels).map(k=>$('#lw-total-'+k)),check=$('#lw-total-confirm'),run=$('#lw-total-run'),hint=$('#lw-total-hint');
  let chosen=[];
  const values=()=>selects.map(x=>Number(x.value));
  const reset=()=>{
   out.replaceChildren();check.checked=false;run.disabled=true;
   chosen=values();
   const distinct=new Set(chosen).size===3;
   check.disabled=!distinct||!chosen.every(j=>cols.includes(j));
   hint.textContent=chosen.includes(0)?'Select all three columns.':!distinct?'Choose three different columns.':
    chosen.map((j,k)=>Object.values(labels)[k]+': '+name(j)).join(' · ');
  };
  selects.forEach(el=>el.onchange=reset);
  check.onchange=()=>{out.replaceChildren();run.disabled=check.disabled||!check.checked};
  reset();
  run.onclick=()=>{
   if(run.disabled||!check.checked||values().some((j,k)=>chosen[k]!==j))return reset();
   if(!tableGroups(a).includes(g)){reset();out.textContent='The source changed. Reopen this article to check the current table.';return}
   let equal=0;
   const different=[],skipped=[];
   for(const row of rows){
    const cells=chosen.map(j=>row.cells.find(c=>c.column===j));
    const line='Row '+row.row+' · XML row '+row.source_row+' · '+[row.section,row.row_label].filter(Boolean).join(' / ');
    if(!cells.every(c=>c&&c.rowspan===1&&c.colspan===1&&c.value===c.raw_text.trim()&&/^[0-9]{1,15}$/.test(c.value))){
     skipped.push('<div class="lw-sub">'+e(line)+' · '+cells.map(c=>e(c?cut(c.value,40)||'∅':'—')).join(' / ')+'</div>');
     continue
    }
    const [n,x,y]=cells.map(c=>Number(c.value));
    if(n===x+y){equal++;continue}
    different.push('<div class="lw-alert"><div><strong>'+e(line)+'</strong><br>Reported '+n+' · Groups '+x+' + '+y+' = '+(x+y)+'<br>Reported minus sum: '+(n-x-y)+'</div></div>')
   }
   const checked=equal+different.length;
   out.innerHTML='<div class="lw-info"><span>'+rows.length+' data rows · '+checked+' checked · '+equal+' matched · '+different.length+' differed · '+skipped.length+' unchecked</span></div>'+
    different.join('')+(different.length?'<p class="lw-sub">Review the source definitions, notes and denominators for these differences.</p>':'')+
    (skipped.length?'<details><summary>Unchecked rows ('+skipped.length+')</summary><p class="lw-sub">Total / A / B. Each count must be a single, unmerged cell of 1–15 digits. Missing or annotated entries stay unchecked.</p>'+skipped.join('')+'</details>':'');
  }
 }
}
function exportTables(grids,scope){
 const selected=grids.filter(g=>scope==='all'||scope==='t'+g.table||scope==='t'+g.table+'-g'+g.grid);
 if(!selected.length)return P.toast('No complete source grid selected.','error');
 const lines=[P.csv([[...tableFields,'escaped_fields']])];
 let size=0;
 for(const g of selected)for(const r of g.rows)for(const c of r.cells){
  const names=[],origins=new Set();
  if(r.row_kind!=='group')for(let j=c.column;j<c.column+c.colspan;j++){
   const name=g.headers[j-1]||'Column '+j;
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
  if(size>32000000)return P.toast('This selection is too large. Choose a smaller grid.','error');
  lines.push(P.csv([[...fields,escaped.join(' ')]]))
 }
 P.download(selected[0].pmcid+'-'+scope+'-cells.csv','\uFEFF'+lines.join('\r\n'),'text/csv;charset=utf-8');
 P.toast((lines.length-1)+' source cells exported')
}
function sourceList(a){
 const all=a.abstract?[{label:'Abstract',text:a.abstract}]:[];
 if(Array.isArray(a.passages))for(const x of a.passages)if(x&&typeof x.text==='string')all.push(x);
 return all
}
function verified(a){
 return a.quote&&sourceList(a).some(p=>p.label===a.anchor&&p.text.includes(a.quote))
}
function validSnippet(a){return a.quote?verified(a)?(/ · Table \d/.test(a.anchor)?'Matches formatted source in ':'Exact match in ')+a.anchor:'Check quotation against its source.':'No excerpt selected.'}
function select(u,id){Object.assign(u,{selected:id,phrase:'',chunk:0})}
function screen(root,s){
 const u=mem(s),rows=filter(s,u);
 let a=rows.find(x=>x.id===u.selected)||rows[0];
 if(a&&a.id!==u.selected)select(u,a.id);
 let current=a?rows.indexOf(a):0;
 const grids=tableGroups(a),canLoad=a&&/^PMC\d{1,14}$/.test(a.pmcid)&&a.oa!==false;
 const heading=`<div class="between"><h3>Review queue</h3><div class="row">${actions([['return','book-open','Library'],...(list(s).length?[['matrix','download','Evidence matrix'],['flow','download','Flow CSV']]:[])])}</div></div>`;
 root.innerHTML=`<div class="lw-app stack">
  <section class="card lw-gap">${heading}
  ${list(s).length?chips(s,u)+`<div class="lw-searchline"><input type="search" id="lw-find" aria-label="Filter queue" placeholder="Find a title, author, tag or DOI" value="${e(u.filter)}">${actions([['filter','search','Filter']])}</div>`:''}
  ${!a?`<div class="lw-empty">${I('list-checks')}<b>${list(s).length?'No records match this view':'Ready to screen'}</b><span>${list(s).length?'Try another status or clear the filter.':'Bring in references to review study context, decisions and source excerpts.'}</span>${actions([list(s).length?['reset','rotate-ccw','Show all']:['return','search','Find references','primary']])}</div>`:
  `<div class="lw-browser"><button aria-label="Previous record" data-lib="prev" ${!current?'disabled':''}>${I('chevron-left')}</button>
  <select aria-label="Current record" id="lw-which">${rows.map((r,i)=>'<option value="'+e(r.id)+'" '+(r===a?'selected':'')+'>'+e((i+1)+' / '+rows.length+' · '+cut(r.title,100))+'</option>').join('')}</select>
  <button aria-label="Next record" data-lib="next" ${current===rows.length-1?'disabled':''}>${I('chevron-right')}</button></div>`}
  </section>
  ${a?`<section class="card lw-gap">
  <div class="between"><div class="row">${status(a)}<span class="lw-sub">${e([a.source,a.publicationType].filter(Boolean).join(' · '))}</span></div>${link(a)}</div>
  <div><h2 class="lw-break">${e(a.title)}</h2><p class="lw-sub">${e([a.authors,src(a),a.doi].filter(Boolean).join(' · '))}</p></div>
  ${a.notice?'<div class="lw-alert">'+I('circle-alert')+'<span>Check the record before synthesis. '+e(a.notice)+'</span></div>':''}
  <div class="lw-assess"><label class="field">Decision reason or note<input id="lw-reason" data-field="reason" value="${e(a.reason)}" placeholder="Required for exclusion"></label>
  <div class="row">${[['included','Include'],['maybe','Revisit'],['excluded','Exclude'],['pending','Reset']].map(([k,v])=>'<button class="'+(k==='included'?'primary':k==='excluded'?'danger':'')+'" data-decision="'+k+'" '+(k===a.status?'disabled':'')+'>'+v+'</button>').join('')}</div></div>
  <details><summary>Citation details</summary><div class="lw-guide lw-fields">${Object.entries(metadata).map(([k,name])=>`<label class="field ${['title','abstract','url'].includes(k)?'lw-wide':''}">${name}${k==='abstract'?'<textarea rows="4" data-meta="abstract">'+e(a.abstract)+'</textarea>':'<input data-meta="'+k+'" value="'+e(a[k])+'">'}</label>`).join('')}<div class="row lw-wide">${actions([['apply','check','Update citation'],['delete','trash-2','Remove record','danger']])}</div></div></details>
  </section>
  <div class="lw-work">
  <section class="card lw-gap">
  <div class="between"><h3>Source reader</h3>${a.oa?'<span class="pill">Open access</span>':''}</div>
  <div class="row">
  ${canLoad?actions([['xml','book-open','Load full text']]):''}
  ${/^PMC\d{1,14}$/.test(a.pmcid)?'<label class="button lw-filebtn">'+I('file-code-2')+' Attach JATS XML<input id="lw-xmlfile" aria-label="Attach JATS XML" type="file" accept=".xml,.nxml"></label>':''}
  <label class="button lw-filebtn">${I('paperclip')} Attach PDF<input id="lw-readerfile" aria-label="Attach PDF" type="file" accept=".pdf"></label>
  ${a.passages?.length?actions([['unload','trash-2','Clear text','ghost']]):''}</div>
  <div class="lw-sub">${canLoad?'Full text retrieval sends the PMCID to Europe PMC. ':''}Attach a permitted text PDF or, for PMC records, a matching UTF-8 JATS XML file up to 12 MB. Extracted passages are saved in this project.</div>
  ${a.passages?.length?'<p class="lw-sub">'+e(a.passageType)+' · '+a.passages.length+' segments'+(a.truncated?' · partial text':'')+' '+e(a.license)+'</p>':''}
  ${a.tableCount?'<div class="lw-info">Tables found · '+e(a.tableCount)+'. Search by table label or row. Headers are repeated for context. ∅ denotes an empty cell. Verify each rendered row against the source.</div>':''}
  ${Array.isArray(a.tableWarnings)?a.tableWarnings.map(t=>'<div class="lw-alert">'+e(t)+'</div>').join(''):''}
  ${a?tableTools(a,grids):''}
  <div id="lw-readerinfo" aria-live="polite"></div>
  <input type="search" maxlength="200" placeholder="Find a phrase in source text" id="lw-phrase" aria-label="Find in text" value="${e(u.phrase)}">
  <div id="lw-passage" class="lw-gap"></div>
  <div class="lw-rule"></div>
  <div class="between"><h4>Source excerpt</h4><button type="button" hidden data-lib="locate">Locate excerpt</button></div><p class="lw-sub" id="lw-anchor"></p>
  <blockquote id="lw-excerpt">${e(a.quote)}</blockquote>
  <div class="row">${actions([['clear','x','Clear excerpt','ghost']])}</div>
  </section>
  <section class="card lw-gap">
   <div class="between"><h3>Evidence extraction</h3><span class="lw-sub" id="lw-progress"></span></div>
   <p class="small muted">Use self-described terms as reported. Leave unreported details blank. Keep personal identifiers out of notes.</p>
   <div class="lw-fields">${Object.entries(coding).map(([k,[name,hint]])=>{
    const big=['finding','memo','appraisal','engagement','identityTerms'].includes(k);
    return '<label class="field '+(big?'lw-wide':'')+'">'+name+(big?'<textarea rows="'+(k==='finding'?4:2)+'" data-field="'+k+'" placeholder="'+e(hint)+'">'+e(a[k])+'</textarea>':'<input data-field="'+k+'" placeholder="'+e(hint)+'" value="'+e(a[k])+'">')+'</label>'
   }).join('')}</div>
   <div class="lw-info" id="lw-family" hidden></div>
   <div class="row">${actions([['pin','bookmark-plus','Pin finding','primary'],['advance','arrow-right','Next pending']])}</div>
   <p class="lw-sub">Edits update the project in memory. Save the project to keep them. Pins capture the finding and citation, without the excerpt.</p>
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
   $('#lw-passage').innerHTML=chunk?`<div class="between"><div class="lw-sub">${e(chunk.label)}</div>
   <div class="row"><button data-lib="back" aria-label="Previous passage" ${u.chunk===0?'disabled':''}>${I('chevron-left')}</button>
   <span class="lw-sub">${u.chunk+1} / ${found.length}</span>
   <button data-lib="forward" aria-label="Next passage" ${u.chunk>=found.length-1?'disabled':''}>${I('chevron-right')}</button></div></div>
   <div class="lw-source" id="lw-text" tabindex="0"></div>
   <div class="lw-sub">Select a passage in the reader or use the whole segment up to 1,200 characters.</div>
   <div class="row">${actions([['capture','quote','Save excerpt']])}</div>`:
   '<div class="lw-info">'+e(parts.length?'No passage matches this phrase.':'Citation only. Add an abstract or attach a PDF to start reading.')+'</div>';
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
  $('#lw-progress').textContent=Object.keys(coding).filter(k=>String(a[k]||'').trim()).length+' of '+Object.keys(coding).length+' fields';
  const family=String(a.family||'').trim().toLowerCase(),count=family?list(s).filter(x=>String(x.family||'').trim().toLowerCase()===family).length:0;
  const el=$('#lw-family');el.hidden=count<2;el.textContent=count>=2?count+' reports share this study ID. Check for overlapping samples before pooling.':''
 }
 async function load(file,xml=false){
  if(u.loading)return P.toast('An article is still loading.','error');
  if(file&&file.size>12*1024**2)return P.toast('Choose an article no larger than 12 MB.','error');
  if(a.passages?.length&&!confirm('Replace all loaded passages for this record? Check any saved quotation against the new text.'))return;
  const start={pmcid:a.pmcid,doi:a.doi,passages:a.passages};
  u.loading=true;$('#lw-readerinfo').textContent=xml?'Reading local JATS XML…':file?'Reading local PDF…':'Requesting open full text…';
  try{
   let out=file&&!xml?await P.api('library/pdf',{file:await P.file64(file)}):await P.api('library/fulltext',{pmcid:a.pmcid,doi:a.doi||'',...(xml?{xmlFile:await P.file64(file)}:{})});
   if(P.state()!==s||!list(s).includes(a))return;
   if(a.pmcid!==start.pmcid||a.doi!==start.doi||a.passages!==start.passages)return P.toast('The citation or text changed while loading. Please retry.','error');
   if(file&&!xml&&out.title&&out.title!=='Untitled PDF'&&norm(out.title)!==norm(a.title)&&!confirm('The PDF title differs from this citation. Attach “'+cut(out.title,170)+'” to “'+cut(a.title,170)+'”?'))return;
   P.invalidateSource(s,a.id);
   Object.assign(a,{passages:out.passages,truncated:out.truncated,passageType:xml?'Local JATS XML':file?'PDF':'Europe PMC',tableCount:out.tableCount||0,tableWarnings:out.tableWarnings||[],tableGrids:out.tableGrids||[]});
   P.save('Loaded source passages · '+a.id);
   if(b.isConnected){u.chunk=a.abstract?1:0;u.phrase='';rerender()}
   else if(location.hash==='#screen'&&u.selected===a.id){u.chunk=a.abstract?1:0;u.phrase='';P.refresh()}
   else P.toast('Source text added to the record.');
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
      P.save('Exclusion cleared when its reason was removed');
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
    if(!confirm('Export all records, decisions, excerpts and extraction notes? Check for personal details and sharing rights before distributing the file.'))return;
    return csv('evidence-matrix.csv',[[...fields,'source_check'],...list(s).map(r=>[...fields.map(k=>r[k]||''),validSnippet(r)])])
  }
  if(op==='flow'){
   const h=s.searchHistory;
   const data=[['stage','records'],['retrieved',h.reduce((n,x)=>n+(Number(x.fetched)||0),0)],['matched',h.reduce((n,x)=>n+(Number(x.duplicates)||0),0)],['current',list(s).length],...Object.entries(STATES).map(([k,v])=>[v,list(s).filter(x=>x.status===k).length])];
   const counts=new Map();
   for(const r of list(s).filter(x=>x.status==='excluded'))counts.set(r.reason||'Missing reason',(counts.get(r.reason||'Missing reason')||0)+1);
   return csv('review-flow.csv',data.concat([...counts].map(([reason,n])=>['Excluded · '+reason,n])))
  }
  if(!a)return;
  if(d.decision){
   const k=d.decision;
   if(k==='excluded'&&!String(a.reason||'').trim()){$('#lw-reason').focus();return P.toast('Please record an exclusion reason.','error')}
   if(k!=='included')P.invalidateSource(s,a.id);
   a.status=k;
   if(k==='pending')delete a.reviewedAt;
   else a.reviewedAt=new Date().toISOString();
   P.save('Screened '+a.id+' · '+label(k));P.toast(label(k)+' · decision saved');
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
   if(!next)return P.toast(u.filter.trim()?'No other pending records match this filter.':'No other pending records.');
   u.status='pending';change(next.id);root.scrollIntoView({block:'start'});return
  }
  if(op==='tablecsv')return exportTables(grids,$('#lw-table-scope').value);
  if(op==='xml')return load();
  if(op==='unload'&&confirm('Remove full-text passages? The abstract and saved excerpt will remain.')){
   P.invalidateSource(s,a.id);delete a.tableCount;delete a.tableWarnings;delete a.tableGrids;delete a.passages;delete a.passageType;delete a.truncated;P.save('Cleared source text · '+a.id);select(u,a.id);return rerender()
  }
  if(op==='forward'||op==='back'){u.chunk+=op==='forward'?1:-1;return reader()}
  if(op==='locate'){
   const ix=parts.findIndex(p=>p.label===a.anchor&&p.text.includes(a.quote));
   if(ix<0)return P.toast('Check the current source.','error');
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
   if(chosen.length>1200)return P.toast('Select a shorter excerpt within the reader.','error');
   if(!part.text.includes(chosen))return P.toast('Select continuous text from this passage.','error');
   if(a.quote&&!confirm('Replace the previous excerpt?'))return;
   P.invalidateSource(s,a.id);a.quote=chosen;a.anchor=part.label;P.save('Excerpt linked · '+a.id);reader();return P.toast('Exact excerpt saved')
  }
  if(op==='clear'&&a.quote){P.invalidateSource(s,a.id);a.quote='';a.anchor='';P.save('Excerpt removed · '+a.id);return reader()}
  if(op==='apply'){
   const vals={};b.querySelectorAll('[data-meta]').forEach(el=>vals[el.dataset.meta]=el.value.trim());
   if(!vals.title)return P.toast('A title is required.','error');
   vals.doi=doiKey(vals.doi);
   if(vals.doi&&!/^10\.\d{4,9}\/[^\s<>"?#]+$/i.test(vals.doi))return P.toast('Check the DOI.','error');
   if(vals.doi&&list(s).some(r=>r!==a&&doiKey(r.doi)===vals.doi))return P.toast('This DOI already belongs to another record.','error');
   if(vals.year&&!/^[12]\d{3}$/.test(vals.year))return P.toast('Enter a four-digit publication year.','error');
   if(vals.url&&!link({url:vals.url}))return P.toast('Enter an HTTP or HTTPS source URL.','error');
   if(vals.doi!==doiKey(a.doi)&&(a.pmcid||(a.pmid&&a.doi)))return P.toast('This record is linked to an index ID. Import a new citation to change its DOI.','error');
   if(vals.doi!==doiKey(a.doi)&&vals.url===a.url&&/^https?:\/\/(?:dx\.)?doi\.org\//i.test(vals.url))vals.url=vals.doi?'https://doi.org/'+encodeURI(vals.doi):'';
   if(/^https?:\/\/(?:dx\.)?doi\.org\//i.test(vals.url)&&vals.doi&&doiKey(vals.url)!==vals.doi)return P.toast('The DOI and source URL refer to different articles.','error');
   edits.delete(a);
   if(Object.keys(vals).every(k=>vals[k]===String(a[k]??'')))return P.toast('No citation changes.');
   P.invalidateSource(s,a.id);Object.assign(a,vals);P.save('Updated citation · '+a.id);P.toast('Citation saved');rerender()
  }
  if(op==='delete'&&confirm('Remove this citation, its passages and notes? The retrieval log and earlier notebook entries remain.')){
   P.invalidateSource(s,a.id);s.library=list(s).filter(x=>x!==a);P.save('Removed reference · '+a.id);select(u,rows[current+1]?.id||'');rerender()
  }
  if(op==='pin'){
   if(!String(a.finding||'').trim())return P.toast('Write a finding in the extraction form first.','error');
   if(a.status!=='included')return P.toast('Review this record and select Include first.','error');
   const before=s.notes?.[0];P.pin({title:cut(a.title,160),body:a.finding,source:citeRow(a),refs:[a.id]});
   if(s.notes?.[0]&&s.notes[0]!==before)s.notes[0].refs=[a.id]
  }
 })
}
P.tableGroups=tableGroups;
P.register('library',library);
P.register('screen',screen);
})();

