/* Verify that draft model outputs retain source links and invalid files never replace the active study. */
const {chromium}=require('playwright'),assert=require('node:assert/strict')
;(async()=>{
 const channel=process.env.CHANNEL||'msedge'
 const b=await chromium.launch({channel,headless:true}),p=await b.newPage()
 const errors=[],sel=x=>p.locator(x)
 const go=async page=>{await p.evaluate(k=>P.go(k),page);await p.waitForFunction(k=>document.querySelector('#nav a.active')?.hash==='#'+k,page)}
 let calls=0
 try{
  p.on('pageerror',e=>errors.push(e.message));p.on('dialog',d=>d.accept())
  await p.route('**/api/model',async r=>{
   calls++;const v=r.request().postDataJSON()
   assert.equal(v.provider,'ollama')
   assert(v.approved&&v.message.includes('[R1]'))
   await r.fulfill({json:{answer:'Author check [R1]',model:'offline-test'}})
  })
  await p.goto(process.argv[2]||'http://127.0.0.1:49341/')
  await go('design')
  await sel('[data-v-plan]').first().fill('Draft in progress')
  await go('home')
  assert.equal((await sel('#heroStart').innerText()).trim(),'Edit study')
  await p.evaluate(()=>{P.state().title='Local test';P.state().library=[{id:'r1',title:'Approved synthetic citation',status:'included'}]})
  await go('assistant')
  await sel('#aiModel').fill('offline-test');await sel('[name=attach]').first().check()
  await sel('#aiOK').check();await sel('#aiInstruction').fill('Read the reference.')
  assert(!await sel('#aiOK').isChecked());await sel('#aiSend').click();assert.equal(calls,0)
  await sel('#aiOK').check();await sel('#aiSend').click();await sel('#aiPin').click()
  assert.equal(calls,1)
  assert.deepEqual(await p.evaluate(()=>P.state().notes[0].refs),['r1'])
  await go('notebook');await sel('[data-note]').click();await sel('#nReady').check();await sel('#dialog button.primary').click()
  await go('reports');assert((await sel('#pwPreview').innerText()).includes('Author check'))
  await p.evaluate(()=>{P.state().library=[];P.refresh()})
  assert(!(await sel('#pwPreview').innerText()).includes('Author check'))
  await go('notebook');await sel('[data-note]').click();await sel('#nReady').check();await sel('#dialog button.primary').click()
  assert((await sel('#nAlert').innerText()).includes('unavailable'))
  await sel('#dialog [data-cancel]').click()
  const q=await p.evaluate(()=>P.state())
  for(let corrupt of [{quant:{data:{table:[[1],[1,2]],points:[]}}},{notes:[{...q.notes[0],reviewed:'yes'}]},{library:[{id:'aa',title:'X',passages:[null]}]}]){
   await p.evaluate(()=>document.getElementById('toast').textContent='')
   await sel('#projectFile').setInputFiles({name:'bad.prism',mimeType:'application/json',buffer:Buffer.from(JSON.stringify({format:'prism-1',project:{...q,title:'Corrupt',...corrupt}}))})
   await p.waitForFunction(()=>document.querySelector('#toast').textContent.includes('Invalid'))
   assert.equal(await p.evaluate(()=>P.state().title),'Local test')
  }
  assert.deepEqual(errors,[])
  console.log('PASS',channel,'project validation, initialized study, model approval, provenance and source removal')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
