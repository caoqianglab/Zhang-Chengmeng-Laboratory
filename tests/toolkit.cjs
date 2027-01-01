// Offline browser exercises using synthetic quantities and ratings.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs')
const rows='0,0\n'.repeat(12)+'1,0\n'.repeat(8)+'0,1\n'.repeat(6)+'1,1\n'.repeat(14)
const cases={
 meta_regression:{text:Array.from({length:10},(_,j)=>[j/10+(j%2)*0.1,0.2,j].join(',')).join('\n')},
 prediction_interval:{text:'0.2,0.1,0.15,12\n0.2,0.1,0.3,12'},
 paired_tost:{text:'30,10,2,10.2,2,0.7,1'},reliability_icc:{text:Array.from({length:10},(_,j)=>[j,j+(j%2),j-(j%3)].join(',')).join('\n')},
 auc:{text:'0,1\n0,2\n0,3\n0,4\n0,5\n1,3\n1,4\n1,6\n1,7\n1,8'},
 clustered:{text:'5,20\n8,20\n12,20\n9,20\n6,20'},paired_rates:{text:'50,20,10,40'},trend:{text:'10,50\n20,50\n30,50'},equity_index:{text:'10,50\n20,50\n30,50'},agreement_limits:{text:'45,100,43,100,0.15'},
 logistic:{text:rows},modified_poisson:{text:rows},welch:{text:'20,5,30\n15,4,25'},rank_sum:{text:'A,3\nA,5\nA,7\nA,8\nA,10\nB,1\nB,2\nB,4\nB,6\nB,9'},
 fisher:{text:'1,10\n11,14'},mh:{text:'12,40,6,35\n8,30,7,45'},composition_gap:{text:'15,20,18,30\n8,40,6,20'},cascade:{text:'100\n75\n55\n40'},selection:{text:'30,60,80\n20,50,75'},
 care:{text:'45,20,5,25'},rounding:{text:'30,50.0,110\n5,12.1,20'},omnibus:{text:'10,20\n28,40\n33,60'},
 power:{effect:0.5},precision:{proportion:0.5,margin:.05},
 intersection:{text:'a,x\n'.repeat(6)+'a,y\n'.repeat(5)+'b,x\n'.repeat(6)},
 scale:{text:'1,2,1\n2,1,3\n2,3,3\n3,2,5\n4,5,4\n5,4,5'},
 agreement:{text:'1,2\n2,1\n2,3\n3,2\n4,5\n5,4'},missing:{events:10,observed:60,eligible:80},
 weights:{text:'1,1\n2,1\n3,1\n4,1\n5,2'},policy:{text:'20,100\n30,100\n15,100\n18,100'},
 binary:{events_a:19,total_a:50,events_b:10,total_b:50},adjust:{text:'.03\n.5\n.01\n.1'},
 equivalence:{estimate:0,se:1,df:30,margin:2},
 standardize:{text:'20,100,5,50,1\n45,50,80,100,1'},
 rubin:{text:'.3,.1\n.5,.2\n.4,.1'},mcnemar:{text:'45,17,8,30'},
 ordinal:{min_score:1,max_score:5,text:'1,1\n2,3\n4,5\n3,2\n2,2\n4,4\n1,2\n5,4\n3,3\n5,5'},
 multi_rater:{text:'a,a,a\nb,b,a\na,a,b\nb,b,b\nb,b,\na,,a\na,b,a\nb,b,b\nb,a,a\na,a,a'},
 screening:{neither:78,a_only:8,b_only:2,both:12},overlap:{unique_a:40,unique_b:20,shared:40}
}
;(async()=>{
 const channel=process.env.CHANNEL||'msedge'
 const b=await chromium.launch({channel,headless:true}),p=await b.newPage({viewport:{width:1280,height:860}})
 try{
  const errors=[],log={channel,results:{}},sel=t=>p.locator(t)
  p.on('pageerror',err=>errors.push(err.message))
  await p.goto((process.argv[2]||'http://127.0.0.1:49342/')+'#tools')
  await sel('#mCount').waitFor()
  assert.equal(await sel('[data-tool]').count(),126)
  for(let [query,count] of [['mcnemar',1],['tost',2],['regression',6],['nothing at all',0],['',126]]){
   await sel('#mSearch').fill(query)
   assert.equal(await sel('[data-tool]:visible').count(),count)
  }
  await sel('#mNew').check()
  assert.equal(await sel('[data-tool]:visible').count(),80)
  await sel('#mLevel').selectOption('3')
  const advanced=await sel('[data-tool]:visible').count()
  assert(advanced>0&&advanced<80)
  await sel('#mLevel').selectOption('0')
  const ids=await sel('[data-tool]:visible').evaluateAll(tiles=>tiles.map(x=>x.dataset.tool))
  for(const id of ids){
   const check=await p.evaluate(async k=>{
    const get=q=>document.querySelector(q)
    get('[data-tool="'+k+'"]').click()
    const form=get('#mForm')
    if(form.elements.text.value||!get('.tk-guide')||!get('[data-param]'))throw Error(k)
    get('#mExample').click()
    await form.onsubmit({preventDefault(){}})
    const ok=get('#mOut #mPin')&&get('.tk-source:not([hidden])')&&get('#mOut tbody tr')
    const message=ok?'ok':get('#mOut').textContent.slice(0,180)
    get('#mBack').click()
    return message
   },id)
   assert.equal(check,'ok',id)
  }
  await sel('#mNew').uncheck()
  await sel('[data-tool=stat_binomial]').click()
  await sel('#mGrid').click()
  await sel('dialog tbody input').nth(0).fill('4')
  await sel('dialog tbody input').nth(1).fill('20')
  await sel('#mApply').click()
  assert.equal(await sel('#mForm textarea').inputValue(),'4,20')
  await sel('#mForm textarea').fill('20,ignored,4')
  await sel('#mColumns').fill('3,1')
  await sel('#mForm button.primary').click()
  await sel('#mKeep').click()
  await sel('[data-param=interval]').selectOption('exact')
  assert.equal(await sel('#mOut article').count(),0)
  await sel('#mForm button.primary').click()
  await sel('#mCsv').waitFor()
  assert.notEqual(await sel('#mOut table').innerText(),await sel('#mReference table').innerText())
  await sel('#mForget').click()
  await sel('#mBack').click()
  for(const [k,d] of Object.entries(cases)){
   await sel('[data-tool="'+k+'"]').click()
   for(let [name,t] of Object.entries(d))await sel('#mForm [name="'+name+'"]').fill(String(t))
   await sel('#mForm button.primary').click()
   await p.waitForFunction(()=>{let v=document.querySelector('#mOut');return v&&(v.querySelector('article')||v.classList.contains('m-error'))})
   assert.equal(await sel('#mPin').count(),1,k+' '+(await sel('#mOut').innerText()).slice(0,190))
   const rows=await sel('#mOut tr').evaluateAll(nodes=>nodes.map(n=>Array.from(n.children,t=>t.innerText)))
   assert(rows.length>1)
   assert(rows.every(x=>x.length===rows[0].length),k)
   log.results[k]=rows
   if(k==='standardize'){
    await p.setViewportSize({width:1280,height:1180});await p.evaluate(()=>{window.scrollTo(0,0);document.getElementById('toast').textContent='' });await p.screenshot({path:'validation/standardization.png',fullPage:true})
   }
   await sel('#mPin').click()
   await p.setViewportSize({width:390,height:825})
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=391),k)
   await p.setViewportSize({width:1280,height:860})
   await sel('#mBack').click()
  }
  assert.equal(await p.evaluate(()=>P.state().notes.length),40)
  for(const k of ['protocol','design','data','identity','synthesis','voices']){
   await sel('[data-tool="'+k+'"]').click()
   await p.waitForFunction(k=>document.querySelector('#nav a.active')?.hash==='#'+k,k)
   await p.evaluate(()=>P.go('tools'))
  }
  await p.evaluate(()=>P.go('home'))
  await sel('#heroStart').waitFor()
  assert.equal((await sel('#heroStart').innerText()).trim(),process.env.ZCL_CHINESE==='1'?'编辑研究':'Edit study')
  await p.evaluate(()=>{P.state().title='Methods · synthetic calculations';P.state().notes.forEach(n=>n.reviewed=true);P.go('reports')})
  await sel('#pwPreview table').first().waitFor()
  assert.equal(await sel('#pwPreview table').count(),40)
  const [f]=await Promise.all([p.waitForEvent('download'),sel('#docx').click()])
  await f.saveAs('validation/toolkit.docx')
  assert.deepEqual(errors,[])
  fs.writeFileSync('validation/toolkit-'+channel+'.json',JSON.stringify(log,null,2))
  console.log('PASS '+channel+' 120 methods, 6 workspaces, search, mobile widths and 40 report tables')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
