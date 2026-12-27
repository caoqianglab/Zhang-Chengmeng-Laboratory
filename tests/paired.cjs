// Test local UI, untrusted labels, suppression and report definitions with synthetic aggregates.
const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),assert=require('node:assert/strict')
const folder=process.env.TEST_OUTPUT
;(async()=>{
 const b=await chromium.launch({channel:process.env.CHANNEL||'msedge',headless:true})
 try{
  const p=await b.newPage({viewport:{width:1340,height:950}});p.setDefaultTimeout(6000)
  let errors=[],external=[]
  const base=process.argv[2]||'http://127.0.0.1:49342/'
  p.on('pageerror',e=>errors.push(e.message))
  p.on('request',r=>{if(r.url().startsWith('http')&&!r.url().startsWith(base.replace(/\/$/,'')))external.push('outside')})
  p.on('dialog',d=>d.accept())
  const q=x=>p.locator('#pa'+x)
  const fill=async(k,v)=>{await q(k).fill(v)}
  const run=async()=>{for(let k of ['same','disjoint','cleared'])if(await q(k).isVisible())await q(k).check()
   await q('Run').click();await q('Table').waitFor()}
  await p.goto(base.replace(/\/$/,'')+'/#paired')
  assert.equal(await q('barrier').inputValue(),'')
  for(let [k,v]of Object.entries({barrier:'Cost barrier',contact:'Checkup',population:'Respondents to both items',period:'Last year',source:'Synthetic example',weighting:'Person weights'}))await fill(k,v)
  await q('Groups').selectOption('2');await q('Precision').selectOption('exact')
  for(let [k,v]of Object.entries({name0:'Group one <label>',name1:'Group two',u0:'30',r0:'40',u1:'20',r1:'15'}))await fill(k,v)
  await run()
  assert((await q('Decision').innerText()).includes('Order undetermined'))
  await fill('h0','10')
  assert.equal(await q('Table').count(),0);assert(!(await q('same').isChecked()))
  await fill('h1','8');await run()
  assert((await q('Decision').innerText()).includes('B is higher'))
  assert.equal(await q('Result').locator('label label').count(),0)
  assert((await q('Table').innerText()).includes('33.33%'))
  if(folder)await p.screenshot({path:path.join(folder,'paired-result.png')})
  for(let width of [375,768,1120,1440]){
   await p.setViewportSize({width,height:910})
   const audit=await p.evaluate(()=>{
     const a=[...document.querySelectorAll('#paForm input,#paForm select,#paForm textarea,#paRun,#paClear')].filter(t=>t.offsetWidth).map(t=>t.getBoundingClientRect())
     return {overflow:document.documentElement.scrollWidth>innerWidth+1,collision:a.some((t,i)=>a.slice(i+1).some(k=>Math.min(k.right,t.right)>Math.max(k.left,t.left)+1&&Math.min(k.bottom,t.bottom)>Math.max(k.top,t.top)+1))}
   })
   assert.deepEqual(audit,{overflow:false,collision:false},'layout '+width+' '+JSON.stringify(audit))
   if(folder&&[375,1440].includes(width)){
    await p.evaluate(()=>scrollTo(0,0));await p.screenshot({path:path.join(folder,'paired-'+width+'.png')})
   }
  }
  await q('Mode').selectOption('counts')
  for(let key of ['u0','u1','h0','h1','r0','r1'])assert.equal(await q(key).inputValue(),'')
  for(let [k,v]of Object.entries({n0:'100',n1:'100',u0:'30',r0:'40',h0:'10',u1:'20',r1:'15',h1:'8'}))await fill(k,v)
  await run();assert((await q('Decision').innerText()).includes('B is higher'))
  await fill('h0','4')
  for(let k of ['same','disjoint','cleared'])await q(k).check()
  await q('Run').click();await q('Error').waitFor();assert((await q('Error').innerText()).includes('five'))
  await q('Base').selectOption('separate')
  for(let k of ['validU','validR','pairedN'])for(let j of [0,1])await fill(k+j,'100')
  await fill('h0','10')
  await fill('pairedN1','99')
  for(let k of ['same','disjoint','cleared'])await q(k).check()
  await q('Run').click();await q('Error').waitFor();assert((await q('Error').innerText()).includes('sets differ'))
  await fill('pairedN1','100');await run()
  assert((await q('Result').innerText()).includes('All three valid-answer counts agree'))
  await q('Base').selectOption('joint')
  await q('Mode').selectOption('sdr')
  let series='replicate,u_a,r_a,h_a,u_b,r_b,h_b\n'+Array.from({length:81},(_,i)=>i+',30,40,'+(i?11:10)+',20,15,'+(i?9:8)).join('\n')
  await fill('Rep',series);await run()
  assert((await q('Table').innerText()).includes('SE 2.00 pp'))
  assert((await q('Table').innerText()).includes('SE 0.00 pp'))
  await q('Pin').click()
  let saved=await p.evaluate(()=>P.state().notes[0]);assert.equal(saved.reviewed,false)
  assert(saved.scope.includes('both items'));assert(saved.basis.includes('80 SDR'))
  assert(!JSON.stringify(saved).includes('replicate,u_a'))
  await q('Clear').click();assert.equal(await q('Table').count(),0)
  assert.equal(await q('barrier').inputValue(),'')
  await p.evaluate(()=>P.go('notebook'))
  await p.locator('[data-note]').first().click()
  await p.locator('#nPlain').fill('Different answers can coexist.')
  await p.locator('#nReady').check();await p.locator('#dialog button.primary').click()
  await p.evaluate(()=>P.go('reports'));await p.locator('#public').click()
  assert(!(await p.locator('#pwPreview').innerText()).includes('Different answers'))
  await p.evaluate(()=>P.go('notebook'));await p.locator('[data-note]').first().click()
  await p.locator('#nRoute').fill('Speak privately to the meeting host after the session.')
  await p.locator('#nReady').check();await p.locator('#dialog button.primary').click()
  await p.evaluate(()=>P.go('reports'));await p.locator('#public').click()
  let t=await p.locator('#pwPreview').innerText()
  for(let frag of ['Different answers','meeting host','Respondents to both items','80 SDR','A private way to respond']) {
   assert(t.includes(frag),frag)
  }
  assert.deepEqual(errors,[]);assert.deepEqual(external,[])
  console.log('Paired reports, survey replicates, response routes and four viewports passed.')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
