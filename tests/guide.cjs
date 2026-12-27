// Browser regression against the local application. Only status and a synthetic Fisher test may reach the server.
const assert=require('node:assert/strict'),{chromium}=require('playwright')
const origin=process.argv[2]||'http://127.0.0.1:49341/'
if(!/^http:\/\/127\.0\.0\.1:\d+\/$/.test(origin))throw Error('Use the loopback workspace.')
const anchors=[
 ['unmet need','denominator map'],['two-step','measurement crosswalk'],
 ['resilience','screening cutoffs'],['intersectionality','population composition'],
 ['policy change','timeline of jurisdictions'],['participatory','divergent interpretations'],
 ['scoping review','evidence map'],['data privacy','release checklist']
]
;(async()=>{
 const channel=process.env.CHANNEL||'msedge',browser=await chromium.launch({channel,headless:true})
 try{
  const p=await browser.newPage({viewport:{width:1280,height:870}}),errors=[],blocked=[]
  const $=selector=>p.locator(selector)
  const at=async k=>p.waitForFunction(k=>document.querySelector('#nav a.active')?.hash==='#'+k,k)
  const go=async k=>{await p.evaluate(k=>P.go(k),k);await at(k)}
  let reject=false,dialogs=0,calculations=0
  p.setDefaultTimeout(6500)
  p.on('pageerror',err=>errors.push(err.message))
  p.on('dialog',async d=>{dialogs++;if(reject)await d.dismiss();else await d.accept()})
  await p.route('**/*',async route=>{
   const r=route.request(),url=new URL(r.url())
   if(url.origin+'/'===origin){
    if(url.pathname==='/api/methods/fisher'){calculations++;return route.continue()}
    if(url.pathname==='/api/status'||(r.method()==='GET'&&!url.pathname.startsWith('/api/')))return route.continue()
   }
   blocked.push(url.pathname);await route.abort()
  })
  await p.goto(origin+'#guide');await at('guide')
  assert.equal(await $('[data-guide]').count(),8)
  const queries=new Set(),prompts=new Set()
  await p.evaluate(()=>P.state().library.push({id:'synthetic',title:'Fixture for attachment selection',status:'included'}))
  for(const [j,[term,fragment]] of anchors.entries()){
   if(j===4)await p.setViewportSize({width:390,height:835})
   const card=$('[data-guide="'+j+'"]')
   await card.click()
   assert.equal(await card.getAttribute('aria-pressed'),'true')
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Guide overflow '+j)
   const name=(await card.innerText()).trim(),query=await $('#gdQuery').inputValue()
   const prompt=await $('article:has(#gdPrompt) details p').textContent()
   assert(query.includes('TITLE_ABS:"transgender"')&&query.includes(' AND ')&&query.includes('TITLE_ABS:"'+term+'"'),name)
   assert(prompt.includes(fragment),name)
   queries.add(query);prompts.add(prompt)
   if(!j){
    await $('#gdQuery').fill('  ');await $('#gdSend').click();await at('guide')
    assert.match(await $('#toast').textContent(),/characters/)
    await $('#gdReset').click();assert.equal(await $('#gdQuery').inputValue(),query)
   }
   if(j===1){
    const before=dialogs
    reject=true;await $('#gdSend').click();reject=false
    assert.equal(dialogs,before+1);await at('guide')
    await go('library');assert.equal(await $('#lw-query').inputValue(),[...queries][0])
    await go('guide')
   }
   await $('#gdSend').click();await at('library')
   assert.equal(await $('#lw-query').inputValue(),query)
   assert.equal(await $('#lw-provider').inputValue(),'europepmc')
   assert.equal(await p.evaluate(()=>P.state().searchHistory.length),0)
   assert.equal(await p.evaluate(()=>P.state().library.length),1)
   await $('#lw-provider').selectOption('crossref')
   await go('guide')
   if(j===1){
    const before=dialogs
    reject=true;await $('#gdPrompt').click();reject=false
    assert.equal(dialogs,before+1);await at('guide')
    await go('assistant');assert.equal(await $('#aiInstruction').inputValue(),'Synthetic draft')
    await go('guide')
   }
   await $('#gdPrompt').click();await at('assistant')
   assert.equal(await $('#aiTask option:checked').textContent(),name+' · research guide')
   assert.equal(await $('#aiInstruction').inputValue(),prompt)
   assert.equal(await $('#aiPreview').inputValue(),prompt)
   assert.equal(await $('#aiList input:checked').count(),0)
   assert.equal(await $('#aiOK').isChecked(),false)
   if(!j)await $('#aiInstruction').fill('Synthetic draft')
   await $('#aiList input').first().check()
   await $('#aiOK').check()
   await go('guide')
  }
  assert.equal(queries.size,8);assert.equal(prompts.size,8)
  assert.deepEqual(blocked,[]);assert.equal(calculations,0)
  await p.setViewportSize({width:1280,height:870})
  await go('tools');await $('[data-tool="fisher"]').click()
  const text=$('#mForm [name=text]'),header=$('#mHeader'),calc=$('#mForm button.primary')
  const upload=async(body,expected='Loaded',name='synthetic.csv')=>{
   const [picker]=await Promise.all([p.waitForEvent('filechooser'),$('#mLoad').click()])
   assert.equal(await picker.element().getAttribute('id'),'mFile')
   await picker.setFiles({name,mimeType:'text/csv',buffer:Buffer.from(body)})
   await p.waitForFunction(t=>document.querySelector('#mFileNote').textContent.includes(t),expected)
   assert.equal(await $('#mFile').inputValue(),'')
  }
  assert.equal(await header.isChecked(),false)
  await upload('1,10\n11,14');assert.equal(await text.inputValue(),'1,10\n11,14')
  await calc.click();await $('#mPin').waitFor()
  const output=await $('#mOut table').innerText()
  await header.check();assert.equal(await $('#mPin').count(),0)
  await upload('\uFEFFEvents,Total\r\n1,10\r\n11,14')
  assert.equal(await text.inputValue(),'1,10\n11,14')
  await calc.click();await $('#mPin').waitFor()
  assert.equal(await $('#mOut table').innerText(),output)
  await upload('A\tB\n1\t10\n11\t14','Loaded','synthetic.tsv')
  assert.equal(await text.inputValue(),'1\t10\n11\t14')
  await calc.click();await $('#mPin').waitFor()
  assert.equal(await $('#mOut table').innerText(),output)
  for(const [input,message] of [['A,B\n','non-empty'],['A,B\n1,\x00','non-empty'],[Buffer.from([65,10,255]),'non-empty'],[Buffer.alloc(3000001),'3 MB']]){
   await upload(input,message)
   assert.equal(await text.inputValue(),'1\t10\n11\t14')
  }
  await upload('A,B\nbad,10\n11,14')
  assert.equal(await $('#mPin').count(),0)
  await calc.click();await $('#mOut.m-error').waitFor()
  assert((await $('#mOut').innerText()).trim())
  assert.equal(await $('#mCsv').count(),0)
  assert.equal(calculations,4)
  assert.deepEqual(errors,[]);assert.deepEqual(blocked,[])
  console.log('PASS '+channel+' · all eight research guides, replacement cancellation, empty permissions and attachments, zero search/model calls, file chooser, header skipping, CSV/TSV parity and invalid inputs')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

