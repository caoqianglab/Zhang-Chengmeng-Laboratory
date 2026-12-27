/* Offline model requests. Verify context withdrawal and truncated response handling. */
const assert=require('node:assert/strict'),{chromium}=require('playwright')
const url=process.argv[2]||'http://127.0.0.1:49341/'
if(!/^http:\/\/127\.0\.0\.1:\d+\/$/.test(url))throw Error('Local tests only')
;(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||'msedge',headless:true})
 const p=await browser.newPage(),$=s=>p.locator(s),errors=[],calls=[]
 p.setDefaultTimeout(5000)
 p.on('pageerror',e=>errors.push(e.message));p.on('dialog',d=>d.accept())
 try{
  await p.route('**/*',r=>r.request().url().startsWith(url)?r.continue():r.abort())
  await p.route('**/api/model',async r=>{
   calls.push(r.request().postDataJSON().message)
   const answer='Mock turn '+calls.length
   await r.fulfill({json:{answer,model:'mock-local',usage:15,incomplete:calls.length===5}})
  })
  await p.goto(url+'#assistant')
  await $('#aiModel').waitFor()
  await p.evaluate(()=>{
   P.state().library=[{id:'r1',title:'Previously included record',status:'included',finding:'Withdrawn text'}]
   P.state().memory=[{id:'m1',kind:'Methods',label:'Cohort',body:'Old cohort definition'}]
   P.refresh()
  })
  const ask=async n=>{
   await $('#aiInstruction').fill('Question '+n);await $('#aiOK').check();await $('#aiSend').click()
   await p.waitForFunction(k=>document.querySelector('#aiResult pre')?.textContent==='Mock turn '+k,n)
  }
  await $('#aiModel').fill('mock-local')
  await $('[name=attach]').check();await ask(1)
  await $('[name=attach]').uncheck();await $('#memDepth').selectOption('1');await ask(2)
  assert.match(calls[1],/Mock turn 1/)
  await p.evaluate(()=>{P.state().library[0].status='excluded';P.refresh()})
  assert.doesNotMatch(await $('#aiPreview').inputValue(),/Mock turn/,'Withdrawn evidence must not reappear in follow-up turns')
  assert(await $('#aiPin').isDisabled())
  assert(await $('#aiRemember').isDisabled())
  await $('#memClear').click()
  await $('[data-memory]').check();await ask(3)
  await $('#memDepth').selectOption('1');await ask(4)
  await $('[data-mdelete]').click()
  assert.doesNotMatch(await $('#aiPreview').inputValue(),/Mock turn|Old cohort definition/)
  assert(await $('#aiPin').isDisabled())
  await $('#memClear').click()
  await ask(5);assert(await $('#aiPin').isDisabled());assert(await $('#aiRemember').isDisabled())
  await $('#memDepth').selectOption('1');assert.doesNotMatch(await $('#aiPreview').inputValue(),/Mock turn 5/)
  await $('#memClear').click()
  await ask(6);assert(await $('#aiPin').isEnabled())
  await $('#aiConnect').click()
  await $('#cxUrl').fill('http://127.0.0.1:9999/test/{model}/{model}')
  await $('#cxModel').fill('fixture')
  await $('#cxKey').fill(require('node:crypto').randomUUID())
  await $('#cxApply').click()
  await $('#connectionForm').waitFor({state:'detached'})
  assert.match(await $('#aiDest').textContent(),/test\/fixture\/fixture$/)
  await $('#aiOK').check()
  await $('#aiModel').fill('different-path')
  assert.equal(await $('#aiKey').inputValue(),'')
  assert(!await $('#aiOK').isChecked())
  assert.equal(calls.length,6)
  assert.deepEqual(errors,[]);console.log('PASS: evidence withdrawal, memory deletion, incomplete responses, recovery and endpoint key reset')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
