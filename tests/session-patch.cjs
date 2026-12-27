/* Regressions for the working copy, linked interpretations and exports.
   Uses synthetic inputs, historical public projects and an intercepted reply. */
const assert=require('node:assert/strict'),{chromium}=require('playwright')
const url=process.argv[2]||'http://127.0.0.1:49341/'
if(!/^http:\/\/127\.0\.0\.1:\d+\/$/.test(url))throw Error('Use the loopback test workspace.')
;(async()=>{
 const channel=process.env.CHANNEL||'msedge',browser=await chromium.launch({channel,headless:true})
 const p=await browser.newPage({viewport:{width:1280,height:960}}),$=x=>p.locator(x)
 const go=async k=>{await p.evaluate(k=>P.go(k),k);await p.waitForFunction(k=>document.querySelector('#nav a.active')?.hash==='#'+k,k)}
 const errors=[],downloaded=[]
 p.setDefaultTimeout(8000);p.on('dialog',d=>d.accept());p.on('pageerror',e=>errors.push(e.message));p.on('download',d=>downloaded.push(d.suggestedFilename()))
 const file=(q,name='fixture')=>({name:name+'.prism',mimeType:'application/json',buffer:Buffer.from(JSON.stringify({format:'prism-1',project:q}))})
 const open=async f=>$('#projectFile').setInputFiles(f)
 try{
  let calls=0
  await p.route('**/api/model',async r=>{
   calls++
   const {approved,provider,message}=r.request().postDataJSON()
   assert(approved&&provider==='ollama')
   await r.fulfill({json:{answer:message.includes('[N1]')?'From a note [N1]':'Check [R1, R9]',model:'local-test'}})
  })
  await p.goto(url)
  const q=await p.evaluate(()=>structuredClone(P.state()))
  const bad=[{protocol:{benefit:12}},{protocol:{versions:[{values:{}}]}},{library:[{id:'1',title:'x',status:'garbled'}]},{notes:[{id:'n',title:'note',body:'x',plain:{}}]},{design:{items:[{id:'q',label:'q',choices:3}]}},{voices:{excerpts:[{id:'e',text:'x',permission:'?'}]}}]
  for(const d of bad){
   await p.evaluate(()=>document.querySelector('#toast').textContent='')
   await open(file({...q,...d,title:'Corrupt'}))
   await p.waitForFunction(()=>document.querySelector('#toast').textContent.includes('Invalid'))
   assert.equal(await p.evaluate(()=>P.state().title),q.title)
  }
  await p.evaluate(()=>{
   const original=File.prototype.arrayBuffer
   File.prototype.arrayBuffer=async function(){
    if(this.name==='first.prism')await new Promise(r=>window.resumeOpen=r)
    return original.call(this)
   }
  })
  await open(file({...q,title:'Slow'},'first'))
  await p.waitForFunction(()=>!!window.resumeOpen)
  await open(file({...q,title:'Latest'},'second'))
  await p.waitForFunction(()=>P.state().title==='Latest')
  await p.evaluate(()=>window.resumeOpen());await p.waitForTimeout(180)
  assert.equal(await p.evaluate(()=>P.state().title),'Latest')
  await go('protocol')
  await p.evaluate(()=>{
   const form=document.querySelector('#protoForm')
   for(const t of form.querySelectorAll('textarea')){t.value=t.name;t.dispatchEvent(new Event('input',{bubbles:true}))}
   form.requestSubmit();form.requestSubmit()
  })
  await p.waitForFunction(()=>P.state().protocol.versions.length>0)
  await p.waitForTimeout(180);assert.equal(await p.evaluate(()=>P.state().protocol.versions.length),1)
  await p.evaluate(()=>{
   const f=document.querySelector('#protoForm')
   const set=(k,v)=>{f.elements[k].value=v;f.elements[k].dispatchEvent(new Event('input',{bubbles:true}))}
   set('method','Revision');set('why','first reason');f.requestSubmit();set('why','revised reason')
  })
  await p.waitForFunction(()=>document.querySelector('#protoMsg').innerText.includes('changed'))
  assert.deepEqual(await p.evaluate(()=>[P.state().protocol.versions.length,P.state().protocol.why]),[1,'revised reason'])
  await $('#protoForm button.primary').click()
  await p.waitForFunction(()=>document.querySelectorAll('#protoTimeline details').length===2)
  assert.equal(await p.evaluate(()=>P.state().protocol.versions[1].previous===P.state().protocol.versions[0].hash),true)
  await p.evaluate(()=>{P.state().library=[{id:'s1',title:'First reference',status:'included',finding:'Original'}]})
  await go('assistant')
  await $('#aiModel').fill('offline');await $('[name=attach]').check();await $('#aiOK').check();await $('#aiSend').click()
  await $('#aiPin').waitFor()
  assert((await $('#aiResult .callout').innerText()).includes('[R9]'))
  await go('home');await p.evaluate(()=>P.state().library[0].finding='Revised')
  await go('assistant');assert(await $('#aiPin').isDisabled());assert(!await $('[name=attach]').isChecked())
  assert.equal(await $('#aiStale').count(),1)
  await p.evaluate(()=>P.state().notes.push({id:'n1',title:'Reviewed input',body:'Sample count',reviewed:true,refs:['s1']}))
  await go('assistant');await $('[name=attach]').nth(1).check()
  await $('#aiOK').check();await $('#aiSend').click()
  await p.waitForFunction(()=>document.querySelector('#aiResult')?.innerText.includes('From a note'))
  await $('#aiPin').click();assert.equal(calls,2)
  await go('notebook');await $('[data-note]').first().click();await $('#nReady').check();await $('#dialog button.primary').click()
  await go('reports');assert((await $('#pwPreview').innerText()).includes('From a note'))
  await go('notebook');await $('[data-note="n1"]').click();await $('#nBody').fill('Revised input');await $('#nReady').check();await $('#dialog button.primary').click()
  await go('reports');assert(!(await $('#pwPreview').innerText()).includes('From a note'))
  await p.evaluate(()=>{
   const orig=P.api
   P.api=async function(action,body){
    if(action==='report'){await new Promise(r=>window.sendReport=r);return new Blob(['intercepted'])}
    return orig(action,body)
   }
  })
  await $('#docx').click();await p.waitForFunction(()=>!!window.sendReport)
  for(const checkbox of await $('[name=sec]').all())await checkbox.uncheck()
  await p.evaluate(()=>window.sendReport())
  await p.waitForFunction(()=>document.querySelector('#toast').innerText.includes('selection changed'))
  assert(await $('#docx').isDisabled());assert.equal(downloaded.length,0)
  await $('[name=sec]').first().check();assert(await $('#docx').isEnabled())
  await p.reload()
  for(const [folder,name,n] of [['canada','Canada',7]]){
   await open('validation/'+folder+'/'+name+'-public.prism')
   await p.waitForFunction(name=>P.state().title.includes(name),name)
   await go('reports');assert((await $('#pwPreview').innerText()).length>180)
   const [doc]=await Promise.all([p.waitForEvent('download'),$('#docx').click()])
   assert.equal(await doc.failure(),null)
   await go('protocol');await go('screen');await go('assistant')
   await go('notebook');assert(await $('[data-note]').count()>=n)
  }
  assert.deepEqual(errors,[])
  console.log('PASS',channel,'invalid and concurrent project loads, protocol double submission, changed model attachments, linked results, cancelled export and public project export')
 }catch(err){console.log(errors,(await $('body').innerText()).slice(-330));throw err}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
