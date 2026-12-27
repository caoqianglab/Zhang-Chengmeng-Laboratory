// Session-bound asynchronous analysis, permission changes and finding integrity.
const assert=require('node:assert/strict')
const {chromium}=require('playwright')
const {calculate}=require('../app/web/identity.js')
const url=process.argv[2]||'http://127.0.0.1:49341/'
if(!/^http:\/\/127\.0\.0\.1:\d+\/$/.test(url))throw Error('Use the local test server.')
assert.throws(()=>calculate(Array(10).fill('A;B'),{sep:'; ',k:5}),/spaces/)
;(async()=>{
 const channel=process.env.CHANNEL||'msedge',b=await chromium.launch({channel,headless:true})
 const p=await b.newPage(),errors=[],$=s=>p.locator(s),q=k=>$('[data-q="'+k+'"]')
 p.on('pageerror',e=>errors.push(e.message));p.on('dialog',d=>d.accept());p.setDefaultTimeout(6200)
 const go=async k=>{await p.evaluate(k=>P.go(k),k);await p.waitForFunction(k=>document.querySelector('#nav a.active')?.hash==='#'+k,k)}
 const hold=async op=>p.evaluate(op=>{
   const request=P.api
   window.release=null
   P.api=async(url,data)=>{
    const r=await request(url,data)
    if(url===op){P.api=request;await new Promise(resolve=>window.release=resolve)}
    return r
   }
 },op)
 const paused=()=>p.waitForFunction(()=>!!window.release)
 const release=()=>p.evaluate(async()=>{window.release();await new Promise(resolve=>requestAnimationFrame(()=>resolve()))})
 const act=k=>$('[data-v-act="'+k+'"]').first().click()
 const tab=k=>$('.v-tabs [data-v-key="'+k+'"]').click()
 try{
  await p.goto(url);await go('data')
  await q('paste-open').click()
  const data='outcome,other\n1,8\n2,2\n3,4\n4,5\n5,8\n6,9\n'
  await q('paste').fill(data)
  await hold('quant/profile');await q('read').click();await paused();await q('cancel').click();await release()
  assert.equal(await q('run').count(),0);assert.equal(await q('source').getAttribute('aria-busy'),null)
  await q('paste-open').click();await q('paste').fill(data)
  await hold('quant/profile');await q('read').click();await paused();await q('paste').fill(data+'7,1');await release()
  assert.equal(await q('run').count(),0)
  await q('read').click();await q('outcome').selectOption('outcome');await q('run').click()
  await q('pin').waitFor();await q('outcome').selectOption('other')
  assert.match(await q('source-check').innerText(),/previous settings/)
  assert.equal(await p.evaluate(()=>P.state().quant.data.spec.outcome),'outcome')
  await q('run').click();await p.waitForFunction(()=>P.state().quant.data.spec.outcome==='other')
  assert.equal(await q('source-check').count(),0)
  await go('identity');await go('data');assert.match(await q('source-check').innerText(),/matches/)
  await q('outcome').selectOption('outcome')
  assert.match(await q('source-check').innerText(),/previous settings/)
  await go('synthesis');await q('file').setInputFiles('examples/synthetic-effects.csv')
  const ack=$('.q-ack input[required]')
  await ack.check();await q('label').fill('Example')
  assert.equal(await ack.isChecked(),false)
  await ack.check();await hold('quant/pool');await q('run').click();await paused()
  await ack.uncheck();await release();await q('invalid').waitFor()
  assert.equal(await p.evaluate(()=>P.state().quant.synthesis),undefined)
  await ack.check();await q('run').click();await q('pin').waitFor()
  await p.evaluate(()=>{
   const s=P.state()
   s.voices={codes:[{id:'c',theme:'T',name:'Generic',definition:'Code 1'}],
    excerpts:[{id:'x',permission:'quote',text:'Sample',a:['c'],b:[]}],bridges:[]}
   s.library=[{id:'study',status:'included',title:'Example'}]
   s.notes=[{id:'n',title:'Example',reviewed:true,refs:['study'],updated:'stamp-1',body:'Summary'}]
   P.download=(name,text)=>window.saved={name,text}
  })
  await go('voices');await act('edit-excerpt');await $('[name=permission]').selectOption('private')
  await act('quotes');assert.equal(await p.evaluate(()=>window.saved),undefined)
  await act('cancel');await tab('display')
  await $('[name=reflection]').fill('Consistent');await $('button[type=submit]').click()
  const status=async()=>{await act('export-bridges');return p.evaluate(()=>P.parse(saved.text)[1].at(-1))}
  assert.equal(await status(),'Linked')
  await p.evaluate(()=>{P.state().notes[0].updated='stamp-2'})
  await tab('display');assert.match(await $('#mount').innerText(),/finding has changed/)
  assert.equal(await status(),'Needs review')
  await act('edit-bridge');await $('button[type=submit]').click()
  assert.equal(await status(),'Linked')
  await p.evaluate(()=>{P.state().library[0].status='excluded'})
  assert.equal(await status(),'Needs review')
  await p.evaluate(()=>{P.state().library[0].status='included';P.state().notes[0].reviewed=false})
  assert.equal(await status(),'Needs review')
  assert.deepEqual(errors,[])
  console.log('PASS',channel,'profile cancellation, edited settings, pooling consent, quote scope and linked findings.')
 }catch(e){console.error(errors,(await $('body').innerText()).slice(-330));throw e}
 finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

