(()=>{
const {esc:e,icon:i}=P
const group=['All tools','Study planning','Measurement','Inference','Equity & policy','Evidence review','Access to care','Advanced models','Survey & longitudinal','Meta-research']
const tools=[
 ['protocol',1,'book-marked','Protocol history','Compare research plans and record amendments.'],
 ['power',1,'target','Power & sample size','Paired change or two independent means, with attrition.',
 [['type','Comparison',['independent','paired']],['effect','Standardized difference'],['power','Target power',.8],['alpha','Two-sided α',.05],['loss','Expected loss fraction',0]]],
 ['precision',1,'scan-line','Survey precision','Set a target margin and account for survey design.',
 [['proportion','Expected proportion'],['margin','Absolute margin'],['design_effect','Design effect',1],['loss','Nonresponse fraction',0]]],
 ['identity',4,'list-checks','Response audit','Compare denominators and overlapping survey responses.'],
 ['intersection',4,'scan-eye','Intersectional privacy','Check how joint categories change the risk of small cells.',[['minimum','Small-cell threshold',5]],'Two explicit categorical fields per row. Use one row per person and a distinct label for a declined question. Names and identifiers are unnecessary.'],
 ['scale',2,'sliders-horizontal','Scale reliability','Item–total correlations, α if dropped and bootstrap intervals.',[],'One person per row and 2–60 numeric items per person. Reverse-score items first. Supply complete observations only.'],
 ['agreement',2,'git-compare','Bland–Altman agreement','Compare two measurement methods for the same people.',[],'Measurement A, measurement B. One row per person with at least five complete pairs.'],
 ['missing',4,'scan-search','Missing outcome bounds','Compare respondent-only and full-cohort denominators.',[['events','Observed events'],['observed','Observed outcomes'],['eligible','Total eligible']]],
 ['weights',4,'scale','Survey weights','Kish effective sample size and a weight-capping diagnostic.',[],'Outcome, positive weight. One row per independent observation. Include at least five rows.'],
 ['policy',4,'landmark','Policy comparison','Difference in differences across two periods and two settings.',[],'Four rows of events, total. In order, use policy area before, policy area after, comparison area before and comparison area after.'],
 ['binary',3,'columns-2','Two-group effects','Risk difference, risk ratio and odds ratio with intervals.',[['events_a','Events in A'],['total_a','Total A'],['events_b','Events in B'],['total_b','Total B']]],
 ['adjust',3,'list-checks','Multiplicity control','Compare Benjamini–Hochberg, Holm and Bonferroni.',[],'Enter a single family of at least two p-values. One value per line.'],
 ['equivalence',3,'equal','Equivalence testing','Two one-sided tests against a meaningful symmetric margin.',[['estimate','Effect estimate'],['se','Standard error'],['df','Degrees of freedom'],['margin','Equivalence margin']]],
 ['standardize',4,'sliders-vertical','Direct standardization','Compare crude and standardized differences using a shared population.',[],'One row per stratum. Enter events A, total A, events B, total B, target weight. Use at least two independent strata and at least five events and five non-events per group in every stratum. Positive target weights are normalized.'],
 ['rubin',3,'combine','Multiple imputation pooling','Combine estimates and uncertainty using Rubin’s rules.',[],'One row per imputed dataset. Enter the scalar estimate and its standard error. Use at least two completed datasets and a common estimation scale.'],
 ['mcnemar',3,'arrow-left-right','Paired binary change','Examine transitions and run an exact McNemar test.',[],'One row of counts in this order. No to no, no to yes, yes to no, yes to yes. Use one complete pair per person.'],
 ['ordinal',2,'list-ordered','Ordinal agreement','Linear and quadratic weighted κ with bootstrap intervals.',[['min_score','Lowest possible score'],['max_score','Highest possible score']],'Two ordered ratings per item. Enter at least five complete pairs on the same integer scale. Use ordered instrument scores only. Never rank identities.'],
 ['multi_rater',2,'users-round','Multiple coders','Estimate nominal Krippendorff’s α with incomplete ratings.',[],'One item per row. Use 2–60 coder columns, with empty cells for missing decisions. Include at least five items with two or more ratings.'],
 ['screening',5,'list-check','Screening agreement','Review discordant decisions, κ, Gwet’s AC1 and class agreement.',[['neither','Both excluded'],['a_only','Only A included'],['b_only','Only B included'],['both','Both included']]],
 ['overlap',5,'blend','Search overlap','Compare unique citations and overlap between two sources.',[['unique_a','Unique to source A'],['unique_b','Unique to source B'],['shared','Shared by A and B']]],
 ['care',6,'heart-handshake','Service preference & receipt','Separate unmet need among all respondents from unmet need among those who wanted care.',[],'One row of four counts for the same service. Wanted and received, wanted but unmet, did not want but received, did not want or receive. Each cell needs five. Exclude other responses explicitly.'],
 ['cascade',6,'list-start','Service pathway','Compare retention at each step with the share of everyone who started.',[],'Enter nested cumulative counts. Start with the eligible population and use one count per line. Steps must be nested within the same cohort, even when follow-up is incomplete.'],
 ['selection',6,'scan-eye','Nonresponse sensitivity','Examine how missing outcomes could shift a difference between two groups.',[],'Two rows, A then B. Enter observed events, respondents and eligible count per group. Include all eligible participants in the last count.'],
 ['composition_gap',6,'split','Composition of a gap','Separate composition and within-stratum differences using the Kitagawa decomposition.',[],'One row per shared stratum. Enter events A, total A, events B, total B. Each person must belong to one stratum.'],
 ['rounding',5,'scan-line','Reported denominator check','Find integer denominators consistent with a rounded percentage and sample size.',[],'Enter the event count, reported percentage from 0 to 100 and maximum eligible count per row. Retain the exact decimal places. Use unweighted counts.'],
 ['fisher',3,'table-2','Fisher exact test','Compare two independent proportions with an exact conditional odds ratio interval.',[],'Two independent groups, A then B. Enter event count and total for each group. Do not enter a percentage or the non-event count.'],
 ['omnibus',3,'chart-column','Independent group proportions','Test a common proportion, measure Cramér’s V and locate departures with adjusted residuals.',[],'One row per disjoint group. Enter events, total. Each group must have at least five events and five non-events. The reported group numbers follow input order.'],
 ['mh',7,'layers','Stratified odds ratio','Mantel–Haenszel pooling with a conditional association test.',[],'At least two independent strata. Enter events A, total A, events B, total B in each row. Check for effect variation across strata first.'],
 ['logistic',7,'trending-up','Logistic regression','Estimate adjusted odds ratios with confidence intervals and model checks.',[],'Enter a binary outcome (0 or 1) and 1–12 numeric predictors. One independent observation per row. Use at least ten events and ten non-events per predictor, and five per cell for binary predictors.'],
 ['modified_poisson',7,'chart-no-axes-combined','Modified Poisson','Estimate adjusted prevalence ratios with robust standard errors for a binary outcome.',[],'One independent row per person. Enter outcome (0 or 1) then 1–12 numeric predictors. Use at least ten events and ten non-events per predictor, and five per cell for binary predictors.'],
 ['welch',7,'between-horizontal-end','Welch mean difference','Compare two means with unequal variances and estimate Hedges’ g.',[],'Enter two rows, A then B. Supply mean, sample standard deviation and sample size. Use independent groups with a common instrument and scale.'],
 ['rank_sum',7,'list-ordered','Rank sum comparison','Compare two independent distributions using the Mann–Whitney statistic.',[],'One observation per row. Enter group (A or B) followed by a numeric score. Include at least five independent observations per group.'],
 ['meta_regression',9,'scatter-chart','Random-effects meta-regression','Assess a study-level moderator with REML and modified Knapp–Hartung inference.',[],'Enter effect, standard error and numeric moderator per independent study. At least ten studies. Use log ratios for ratio measures.'],
 ['prediction_interval',9,'chart-no-axes-combined','Prediction intervals for ratios','Compare intervals for the pooled ratio and a new setting as heterogeneity changes.',[],'Enter pooled log ratio, standard error, between-study SD (tau) and number of studies per scenario. Use at least three studies.'],
 ['paired_tost',8,'between-horizontal-end','Paired equivalence','Test whether a paired mean change lies within a prespecified symmetric margin.',[],'One row. Enter complete pairs, baseline mean, baseline SD, follow-up mean, follow-up SD, correlation and positive margin in outcome units.'],
 ['reliability_icc',2,'chart-column','Interrater reliability · ICC','Compare absolute agreement and consistency for repeated numerical ratings.',[],'One person or item per row. Use the same 2–12 raters in column order. At least ten complete rows.'],
 ['auc',7,'chart-spline','ROC discrimination · AUC','Estimate concordance and uncertainty for a measured binary outcome and continuous score.',[],'Enter event (0 or 1), score. Higher scores indicate the event. Include at least five in each outcome group. Use an independently measured outcome. Do not predict identity.'],
 ['clustered',8,'network','Clustered survey proportion','Allow for dependence within sites in an overall proportion.',[],'One independent cluster per row. Enter events, total. Include at least five clusters. Use mutually exclusive, unweighted counts.'],
 ['paired_rates',8,'repeat-2','Paired prevalence change','Compare binary outcomes in the same participants at two time points.',[],'One row in this order. Neither visit, follow-up only, baseline only, both. Use complete pairs and at least five per cell.'],
 ['trend',8,'trending-up','Ordered trend test','Cochran–Armitage trend across equally spaced exposure or time categories.',[],'Enter events, total per independent group in ascending order. Use at least three groups. Do not rank gender identities.'],
 ['equity_index',8,'scale','Slope & relative inequality','Estimate absolute and relative gaps across the distribution of an ordered social measure.',[],'Enter events, total per independent group from the lowest to the highest exposure or resource level. At least three rows. Record direction explicitly. Never rank identities.'],
 ['agreement_limits',3,'git-compare','Proportion equivalence','Check a two-group proportion difference against a prespecified margin.',[],'One row. Enter events A, total A, events B, total B and a positive margin as a fraction. Use independent groups.'],
 ['data',3,'chart-spline','Regression & contrasts','Model an outcome with covariates or analyze paired change.'],
 ['synthesis',3,'chart-no-axes-column','Evidence synthesis','Forest plots, heterogeneity and leave-one-out analyses.'],
 ['voices',2,'messages-square','Coding agreement','Double coding, disagreements and theme comparison.'],
 ['design',1,'clipboard-pen-line','Inclusive instruments','Write participant-defined options and export a codebook.']]
const kit=P.toolkit;kit.extend(group,tools)
let next=''
P.method=k=>{next=k;P.go('tools')}
P.register('tools',(root,s)=>{
 let filt=0,query=''
 const mode={level:0,fresh:false}
 function catalog(){
 root.innerHTML=`<div class="stack"><div class="between"><input id="mSearch" aria-label="Find a method" style="max-width:365px" placeholder="Find a method, test or research task" value="${e(query)}"><span id="mCount" aria-live="polite" class="small muted"></span></div><div class="row" id="mTabs">${group.map((g,j)=>`<button data-mtab="${j}" class="${j===filt?'primary':''}" aria-pressed="${j===filt}">${g}</button>`).join('')}</div>
 <div class="three m-grid">${tools.filter(t=>!filt||filt===t[1]).map(([key,j,ico,label,desc])=>`<button class="m-tile" data-tool="${key}"><span class="m-icon ${j%2?'':'m-rose'}">${i(ico)}</span><strong>${label}</strong><span class="muted">${desc}</span><span class="m-next">${i('arrow-up-right')}</span></button>`).join('')}</div><p id="mNone" hidden>No matching tool. Clear the search or select All tools.</p></div>`
 const search=root.querySelector('#mSearch')
 kit.filters(root,mode,filter)
 function filter(){
  const aliases={meta_regression:'meta analysis meta regression moderator reml heterogeneity',prediction_interval:'meta analysis prediction interval pi',paired_tost:'paired tost pre post equivalence',reliability_icc:'icc intraclass correlation',auc:'roc auc delong',clustered:'survey design effect clusters',paired_rates:'paired binary change risk difference',trend:'cochran armitage',equity_index:'sii rii ridit inequality',agreement_limits:'two groups newcombe noninferiority',mh:'cmh stratified odds ratio',modified_poisson:'glm regression risk ratio robust',rank_sum:'wilcoxon ranks',selection:'tipping point',omnibus:'chi square pearson cramers',care:'counselling unmet needs wanted obtained gender affirming treatment',cascade:'retention attrition',rounding:'audit precision',binary:'risk ratio odds ratio newcombe',equivalence:'tost',adjust:'fdr bonferroni holm benjamini hochberg',scale:'cronbach alpha',data:'hc3 linear ols paired change',synthesis:'meta-analysis random effects paule mandel hartung knapp',policy:'did difference in differences',weights:'kish',multi_rater:'alpha reliability',screening:'cohen kappa',ordinal:'kappa',overlap:'jaccard',voices:'cohen kappa qualitative',agreement:'bland altman',standardize:'standardisation composition',intersection:'disclosure small groups',missing:'attrition sensitivity'}
  let count=0
  for(let tile of root.querySelectorAll('[data-tool]')){
   let corpus=(tile.innerText+' '+(aliases[tile.dataset.tool]||'')).toLowerCase()
   if(tile.style.display==='none')corpus=(tile.textContent+' '+(aliases[tile.dataset.tool]||'')).toLowerCase()
   corpus+=' '+kit.terms(tile.dataset.tool)
   let ok=query.trim().toLowerCase().split(/\s+/).every(v=>corpus.includes(v))
   ok=ok&&kit.accept(tile.dataset.tool,mode)
   tile.style.display=ok?'':'none';if(ok)count++
  }
  root.querySelector('#mCount').textContent=count+(count===1?' tool':' tools')
  root.querySelector('#mNone').hidden=!!count
 }
 search.oninput=()=>{query=search.value;filter()};filter()
 root.querySelectorAll('[data-mtab]').forEach(b=>b.onclick=()=>{filt=+b.dataset.mtab;catalog()})
 root.querySelectorAll('[data-tool]').forEach(b=>b.onclick=()=>tool(b.dataset.tool))
 }
 function tool(k){
 let t=tools.find(x=>x[0]===k);if(!t)return catalog()
 let [key,j,ico,label,desc,fields,hint]=t
 if(!fields)return P.go(k)
 root.innerHTML=`<div class="stack"><div class="between"><button type="button" id="mBack">${i('arrow-left')} All tools</button><span class="pill">${group[j]}</span></div><article class="card stack"><div><h2>${label}</h2><p class="muted">${desc}</p></div>
 <form id="mForm" class="stack"><div class="three">${fields.map(([name,text,v])=>`<label class="field">${text}${Array.isArray(v)?`<select name="${name}">${v.map(o=>`<option value="${o}">${o[0].toUpperCase()+o.slice(1)}</option>`).join('')}</select>`:`<input required name="${name}" type="number" step="any" value="${v??''}">`}</label>`).join('')}</div>
 ${hint?`<label class="field">${hint}<textarea name="text" required rows="6" placeholder="Paste comma-separated or tab-separated data without a header"></textarea></label><div class="row"><button type="button" id="mLoad">${i('upload')} Load CSV or TSV</button><input id="mFile" type="file" hidden accept=".csv,.tsv,.txt"><label><input id="mHeader" type="checkbox"> Skip the first line as a header</label><span class="small muted" id="mFileNote" role="status"></span></div>`:''}
 <div class="between"><span class="muted small">${i('shield-check')} Inputs stay local. ${k==='rounding'?'Enter the published percentage on the 0–100 scale, including trailing zeros.':'Use fractions from 0 to 1 for proportions and digits only for counts.'}</span><button class="primary">${i('calculator')} Calculate</button></div></form></article><div id="mOut" aria-live="polite"></div></div>`
 root.querySelector('#mBack').onclick=catalog;window.scrollTo(0,0)
 const form=root.querySelector('form'),out=root.querySelector('#mOut')
 let rev=0,reading=false;form.oninput=()=>{reading=false;rev++;out.classList.remove('m-error');out.replaceChildren()}
 if(hint){
  P.serviceMap(form,s,k)
  const file=root.querySelector('#mFile'),text=form.elements.text,note=root.querySelector('#mFileNote')
  root.querySelector('#mLoad').onclick=()=>file.click()
  file.onchange=async()=>{
   const f=file.files[0];file.value='';if(!f)return
   const retained=text.value.trim()?' Prior input retained.':''
   form.oninput()
   note.textContent='Reading the selected table…'
   if(f.size>3e6){note.textContent='Select a UTF-8 table up to 3 MB.'+retained;return}
   let current=rev,header=root.querySelector('#mHeader').checked;reading=true
   try{
    let body=(await f.text()).replace(/^\uFEFF/,'')
    if(current!==rev||!root.isConnected)return
    if(header)body=body.replace(/^[^\r\n]*(?:\r\n?|\n|$)/,'')
    if(!body.trim()||body.includes('\uFFFD')||body.includes('\x00'))throw Error()
    controls.study();text.value=body;text.dispatchEvent(new Event('input',{bubbles:true}))
    note.textContent='Loaded in this view. Check the first data row and the column order.'
   }catch{if(current===rev)note.textContent='Choose a non-empty UTF-8 table.'+retained}finally{if(current===rev)reading=false}
  }
  form.addEventListener('input',ev=>{if(ev.target===text||ev.target.id==='mHeader')note.textContent=''})
 }
 const controls=kit.mount(form,k)
 form.onsubmit=async ev=>{
 ev.preventDefault()
 if(reading)return
 let n=++rev;out.classList.remove('m-error');out.textContent='Calculating…'
 try{
 const params=Object.fromEntries(new FormData(form)),run=new Date().toISOString()
 controls.collect(params)
 const link=form.mapped&&form.mapped.values===params.text?form.mapped:null
 const encoded=new TextEncoder().encode(JSON.stringify([k,params]))
 const inputSHA256=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',encoded)),v=>v.toString(16).padStart(2,'0')).join('')
 let r=await P.api('methods/'+k,params)
 if(n!==rev||s!==P.state()||!out.isConnected)return
 controls.label(r)
 let table=r.table,summary=[r.title,r.method,table.slice(0,41).map(a=>a.join(' | ')).join('\n'),table.length>41?'First 40 rows shown. Export the full table separately.':'',r.note].filter(Boolean).join('\n\n')
 out.innerHTML=`<article class="card stack"><div class="between"><h3>${e(r.title)}</h3><div class="row"><button id="mCsv">${i('download')} CSV</button><button id="mPin">${i('notebook-pen')} Add finding</button></div></div><p>${e(r.method)}</p><div class="table-wrap" style="max-height:400px"><table>${table.slice(0,401).map((a,j)=>'<tr>'+a.map(x=>j?'<td>'+e(x)+'</td>':'<th>'+e(x)+'</th>').join('')+'</tr>').join('')}</table></div>${table.length>401?'<p>Preview of 400 rows. The CSV includes all rows.</p>':''}<p class="callout">${e(r.note)}</p><span class="small muted">Review small counts before sharing. Results enter your study only when you add a finding.</span></article>`
 out.querySelector('#mCsv').onclick=()=>P.download('ZCL-'+key+'.csv','\uFEFF'+P.csv(table),'text/csv')
 out.querySelector('#mPin').onclick=()=>P.pin({title:r.title,body:summary,rows:table.slice(0,41),analysis:{method:k,run,inputSHA256},source:link?.source||'Methods toolkit',refs:link?.refs})
 controls.compare(out,inputSHA256,r,params)
 out.scrollIntoView({block:'nearest'})
 }catch(err){if(n===rev&&s===P.state()&&out.isConnected){out.className='m-error';out.textContent=err.message}}
 }
 }
 if(next){let k=next;next='';tool(k)}else catalog()
})
})()
