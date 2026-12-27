/* Local research planning aids. Nothing here is counted as study evidence. */
(()=>{
const {el,esc:e,icon:i}=P
const terms=['transgender','gender diverse','gender nonconforming','nonbinary','non-binary','gender minority','trans people','trans men','trans women']
const references=[
 ['Measurement and self-description','National Academies, 2022','https://doi.org/10.17226/26424'],
 ['Ethics in transgender health research','Transgender Health, 2017','https://doi.org/10.1089/trgh.2017.0012'],
 ['Working with trans communities','Trans Health Research, Australia','https://www.transresearch.org.au/professional/engagement'],
 ['Care preferences and service receipt','Bolstad and colleagues, 2025','https://doi.org/10.1186/s12889-025-25243-1'],
 ['Health access and regional context','Trans PULSE Canada, 2019 survey','https://pmc.ncbi.nlm.nih.gov/articles/PMC8695530/'],
 ['Interpreting reported barriers','Fisher and colleagues, 2024','https://doi.org/10.1007/s40618-023-02251-9']]
const topics=[
 ['Access & unmet need','heart-handshake',['access to care','unmet need','gender-affirming care','counselling','barriers to care'],
 'Who wanted a service, and who received it?','Separate receipt, preference, unmet need and uncertain preferences. Someone may receive a service they did not want. Report the time window and keep the four responses separate.',
 ['Define the service and who was asked.','Distinguish all respondents from those who wanted care.','Record how waiting, refusal, uncertainty and no contact were counted.'],
 [['care','Preference & receipt'],['cascade','Service pathway'],['selection','Nonresponse'],['omnibus','Group comparison'],['clustered','Clustered surveys'],['agreement_limits','Equivalence of rates']],
 'Build a denominator map for each service. Distinguish people eligible, asked, answering, wanting care and receiving wanted care. Preserve non-requested receipt, uncertainty and missingness. Calculate a share only when numerator and denominator refer to the same people, period and service. Contrast barriers among service users with unmet need among those wanting care. Point out any reporting conflict and show which cells require confirmation.',[3,4,5]],
 ['Identity measurement','list-checks',['gender identity measurement','self-identification','two-step','gender identity question','multiple response'],
 'How did people describe themselves?','Keep self-description, assigned sex, sexual orientation and administrative markers separate. Retain the response options, local wording and changes between survey versions.',
 ['Check whether multiple choices and write-ins were possible.','Separate responses from unique respondents.','Record who proposed, reviewed and translated the wording.'],
 [['design','Instrument design'],['identity','Response audit'],['intersection','Disclosure review']],
 'Construct a measurement crosswalk that preserves the source language. Separate participant-selected descriptions from investigator groupings, administrative codes and response status. Note whether multiple responses were allowed and how the denominator was counted. Flag incompatible definitions without inferring any identity. Suggest optional wording for community review.',[0,1]],
 ['Well-being & support','sprout',['quality of life','wellbeing','well-being','resilience','social support','belonging'],
 'What does a higher score mean to respondents?','Match instrument version, scoring direction and follow-up period. Keep support, belonging, resilience and distress visible as distinct outcomes.',
 ['Check translation, item direction and validated score range.','Distinguish repeated observations from independent samples.','Discuss which magnitude matters with community partners.'],
 [['scale','Scale reliability'],['welch','Welch difference'],['rank_sum','Rank sum'],['equivalence','Equivalence'],['paired_tost','Paired equivalence'],['auc','Score discrimination']],
 'Map the reported measures of well-being and support. Record scale, direction, validation population, language and timing. Separate group averages from changes within people. Check potential ceiling and floor effects. Identify where the data address strengths, resilience or belonging. Do not interpret screening cutoffs as diagnoses.',[0,2,3]],
 ['Equity & context','layers',['intersectionality','geographic disparities','rural','structural stigma','insurance','housing'],
 'Which differences persist after aligning the comparison?','A population mix can change a crude contrast. Decide which contextual strata matter, check support in both groups and agree on a target before standardizing.',
 ['Document the rationale for the reference population.','Check that strata are disjoint and represented in both groups.','Review disclosure risk before reporting intersections.'],
 [['standardize','Standardization'],['composition_gap','Decomposition'],['mh','Stratified odds'],['modified_poisson','Prevalence ratios'],['equity_index','Resource gradient']],
 'Specify each contrast, reference, unit, setting and eligible base. Separate differences in population composition from differences within strata. Check whether all compared populations have support and whether a common effect is meaningful. Identify plausible contextual explanations and confounding. Never frame identity as the cause of inequity.',[4,0,1]],
 ['Policy & time','landmark',['policy change','health insurance','legal gender recognition','health services','longitudinal'],
 'When did the policy reach the people being studied?','Distinguish announcement, implementation and actual access. Link the exposure window to survey collection dates and account for changes in eligibility.',
 ['Separate repeated surveys from follow-up of the same people.','Assess pre-intervention trends, overlap and other changes.','Record changes in eligibility and nonresponse across waves.'],
 [['policy','Policy comparison'],['mcnemar','Paired change'],['selection','Nonresponse'],['weights','Survey weights'],['trend','Trend test'],['paired_rates','Paired rates']],
 'Create a timeline of jurisdictions, implementation, measurement waves and eligibility. Identify concurrent changes, pre-trend evidence, repeated people and clustering. Explain the assumptions behind each proposed comparison. Distinguish a reported association from a policy effect. Treat legal descriptions as study context, not current legal advice.',[4,1]],
 ['Partnership & narratives','messages-square',['community engagement','participatory','co-design','qualitative','lived experience'],
 'Whose interpretation guides the analysis?','Record how partners choose questions, interpret dissent and review the return of results. Permission to analyze material and permission to quote it are distinct.',
 ['Document decision rights and compensation.','Check language access and permission separately for each use.','Record unresolved disagreements and how people can respond.'],
 [['design','Partner decisions'],['voices','Qualitative lab'],['multi_rater','Coding agreement'],['ordinal','Ordered ratings'],['reliability_icc','Continuous ratings']],
 'Separate what participants reported, what researchers inferred and what partners reviewed. Preserve divergent interpretations and decisions about wording. Describe the evidence for community involvement at each stage. Propose accessible feedback questions without speaking on behalf of participants. Do not reproduce identifiable quotations.',[1,2]],
 ['Evidence synthesis','book-open-check',['systematic review','meta-analysis','scoping review','patient reported outcomes'],
 'Can these estimates answer the same question?','Track study populations, repeated cohorts, outcome windows and incompatible response definitions. Check percentages against their row or subgroup totals.',
 ['Preserve study and report identifiers separately.','Check nonexclusive response categories and changing denominators.','Agree on effect scale, study overlap and sensitivity checks.'],
 [['rounding','Denominators'],['screening','Screening agreement'],['overlap','Source overlap'],['synthesis','Meta-analysis'],['meta_regression','Moderators'],['prediction_interval','Prediction intervals']],
 'Create an evidence map by cohort, publication, recruitment setting, outcome, follow-up, weighting and unit. Flag reused samples, inconsistent denominators and changing definitions of gender. Identify which estimates can be compared on a common scale. Leave unresolved discrepancies for verification and distinguish absent information from evidence of absence.',[5,3,0]],
 ['Publication & privacy','shield-check',['data privacy','research ethics','confidentiality','disclosure','community dissemination'],
 'What is appropriate to share?','A combination of location, age, service and personal narrative can be identifying. Review linked tables, public quotes, prior releases and community preferences together.',
 ['Check rare intersections and recoverable complements.','Confirm separate permissions for quotation and dissemination.','Describe what the sample supports in everyday language.'],
 [['intersection','Small cells'],['identity','Linked margins'],['design','Return plan']],
 'Prepare a release checklist for the supplied summaries. Look for linked margins, rare combinations and indirect identification through contextual details. Suggest what to withhold, aggregate or return for review. Do not attempt to reconstruct hidden cells. Draft a plain-language explanation of the estimates and their sample boundaries.',[1,2,0]]
]
const expression=a=>'('+a.map(x=>'TITLE_ABS:"'+x+'"').join(' OR ')+')'
const prompt=t=>t[7]+' Cite supplied records using their bracketed IDs. Distinguish reported values from your own calculations and state each denominator. Do not fill missing values or assume a population label.'
P.guideTasks=topics.map(t=>[t[0]+' · research guide',prompt(t)])
const sessions=new WeakMap()
P.register('guide',(root,s)=>{
 let ui=sessions.get(s)
 if(!ui){ui={index:0,drafts:{}};sessions.set(s,ui)}
 function draw(){
  const t=topics[ui.index],title=t[0]
  const defaultQuery=expression(terms)+' AND '+expression(t[2])
  const mem=ui.drafts[ui.index]??={query:defaultQuery}
  const saved=s.guide||[]
  root.innerHTML=`<div class="stack"><div class="guide-cards">${topics.map(([name,icon],j)=>`<button data-guide="${j}" aria-pressed="${ui.index===j}">${i(icon)}<span>${e(name)}</span></button>`).join('')}</div>
  <div class="guide-main"><section class="card stack"><div class="between"><span class="pill">${e(title)}</span><small class="muted">Research planning</small></div>
  <h2>${e(t[3])}</h2><p>${e(t[4])}</p>
  <ol class="guide-list">${t[5].map(a=>'<li>'+e(a)+'</li>').join('')}</ol>
  <div class="row">${t[6].map(([k,n])=>`<button data-route="${k}">${e(n)} ${i('arrow-up-right')}</button>`).join('')}</div>
  <form id="gdForm" class="stack"><label class="field">Decision for this study<textarea rows="2" name="decision" maxlength="2000" required placeholder="Record the definition or analysis choice.">${e(mem.decision)}</textarea></label><label class="field">Rationale and partner input<textarea name="why" rows="2" maxlength="2000" required placeholder="What supports it? Which questions remain open?">${e(mem.why)}</textarea></label>
  <div class="between"><small class="muted">Unrecorded drafts stay in this tab.</small><button class="primary">${i('bookmark')} Record decision</button></div></form></section>
  <aside class="stack"><article class="card stack"><h3>Build a literature search</h3><label class="field">Europe PMC expression<textarea id="gdQuery" rows="6" maxlength="1000">${e(mem.query)}</textarea></label>
  <p class="small muted">Adapt terminology to the setting and language. The next step opens an editable search.</p>
  <div class="row"><button id="gdSend" class="primary">${i('search')} Prepare search</button><button id="gdReset">Reset</button></div></article>
  <article class="card stack"><h3>Review with a model</h3><details><summary>Read the task</summary><p>${e(prompt(t))}</p></details><p class="small muted">Review the request and choose sources in Model assistant. No material is sent here.</p>
  <button id="gdPrompt">${i('sparkles')} Prepare prompt</button></article>
  <article class="card stack"><h3>Further reading</h3>${t[8].map(j=>{let [name,src,url]=references[j];return `<div><a href="${url}" class="pw-link" target="_blank" rel="noopener noreferrer">${e(name)} ${i('external-link')}</a><p class="muted small">${e(src)}</p></div>`}).join('')}<small class="muted">Links open external sites. These resources are separate from included evidence.</small></article></aside></div>
  <div class="card stack"><div class="between"><h3>Research decisions · ${saved.length}</h3>${saved.length?'<button id="gdExport">Export CSV</button>':''}</div>
  ${saved.map(x=>`<div class="callout"><div class="between"><b>${e(x.topic)} · ${e(x.when.slice(0,10))}</b><button class="ghost" data-gdelete="${e(x.id)}">Remove</button></div><p>${e(x.decision)}</p><p>${e(x.why)}</p></div>`).join('')||'<p class="muted">Record a choice above to include it in your project. Only recorded decisions can be selected in the research report.</p>'}</div></div>`
  for(let b of root.querySelectorAll('[data-guide]'))b.onclick=()=>{ui.index=+b.dataset.guide;draw();root.querySelector('[aria-pressed=true]').focus({preventScroll:true})}
  for(let b of root.querySelectorAll('[data-route]'))b.onclick=()=>P.method(b.dataset.route)
  el('gdQuery').oninput=x=>mem.query=x.target.value
  el('gdReset').onclick=()=>{mem.query=defaultQuery;el('gdQuery').value=defaultQuery}
  el('gdSend').onclick=()=>{const q=mem.query.trim();if(!q||q.length>1000)return P.toast('Use 1–1,000 characters.','error');P.prepareQuery(q)}
  el('gdPrompt').onclick=()=>P.preparePrompt(prompt(t))
  const form=el('gdForm')
  form.oninput=x=>mem[x.target.name]=x.target.value
  form.onsubmit=ev=>{ev.preventDefault();const decision=form.elements.decision.value.trim(),why=form.elements.why.value.trim();if(!decision||!why)return P.toast('Fill both fields.','error')
   ;(s.guide??=[]).push({topic:title,decision,why,when:new Date().toISOString(),id:P.uid()});P.save('Recorded a research decision');mem.decision=mem.why='';draw();P.toast('Decision recorded. Save your project to keep it.')}
  for(let b of root.querySelectorAll('[data-gdelete]'))b.onclick=()=>{if(confirm('Remove this decision from the project?')){s.guide=saved.filter(x=>x.id!==b.dataset.gdelete);P.save('Removed a research decision');draw()}}
  if(saved.length)el('gdExport').onclick=()=>P.download('Decisions.csv','\uFEFF'+P.csv([['Topic','Decision','Reason','Time UTC'],...saved.map(x=>[x.topic,x.decision,x.why,x.when])]),'text/csv')
 }
 draw()
})
})()

