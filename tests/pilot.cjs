/* Test the packaged page against a private loopback model, without any external calls. */
const {chromium}=require('playwright'),http=require('node:http'),assert=require('node:assert/strict')
const fs=require('node:fs'),path=require('node:path')
;(async()=>{
 const seen=new Set(),errors=[]
 let inject=true,requests=0
 const marker='unit_test_nonsecret'
 const server=http.createServer((req,res)=>{
   let raw=''
   req.on('data',x=>raw+=x)
   req.on('end',()=>{
     try{
       assert.equal(req.headers.authorization,'Bearer '+marker)
       assert(!raw.includes(marker))
       const payload=JSON.parse(JSON.parse(raw).messages[1].content)
       assert(payload.fictional_profile.id)
       seen.add(payload.fictional_profile.id)
       requests++
       if(inject){inject=false;res.writeHead(503);res.end();return}
       const answers=Object.fromEntries(payload.current_items.map(q=>[q.id,q.type==='text'?'pretest':q.type==='multi'?[1]:1]))
       const msg={model:'test',choices:[{finish_reason:'stop',message:{content:JSON.stringify({answers})}}]}
       res.writeHead(200,{'Content-Type':'application/json'});res.end(JSON.stringify(msg))
     }catch(err){errors.push(err.message);res.writeHead(400);res.end()}
   })
 })
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve))
 const b=await chromium.launch({channel:process.env.CHANNEL||'chromium',headless:true})
 try{
  for(const lang of ['en','zh']){
   const page=await b.newPage({viewport:{width:1390,height:990}})
   page.setDefaultTimeout(45000)
   const $=x=>page.locator('#'+x)
   page.on('pageerror',ex=>errors.push(ex.message))
   page.on('dialog',dlg=>dlg.accept())
   await page.goto(process.argv[2]+lang+'/')
   await $('connectPilot').click()
   await $('cxProvider').selectOption('custom')
   await $('cxUrl').fill('http://127.0.0.1:'+server.address().port+'/chat')
   await $('cxModel').fill('test')
   await $('cxKey').fill(marker)
   await $('cxApply').click()
   await $('plAll').click()
   await page.waitForFunction(()=>document.querySelector('#plRealized')?.textContent.includes('200'))
   assert.equal(await page.locator('[data-id]:checked').count(),12)
   for(const width of [1440,1024,801,510,390,320]){
     await page.setViewportSize({width,height:900})
     assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'layout '+width)
     if(process.env.ZCL_SCREEN&&[1440,390].includes(width))
       await page.screenshot({path:path.join(process.env.ZCL_SCREEN,lang+'-'+width+'.png')})
   }
   await page.setViewportSize({width:1300,height:900})
   await $('plMethod').selectOption('proportional')
   await $('plN').fill('200')
   await $('plDraw').click()
   await page.waitForFunction(()=>document.querySelector('#plRealized')?.textContent.includes('200'))
   await $('plNext').click()
   const file=process.env.TEST_OUTPUT&&path.join(process.env.TEST_OUTPUT,lang==='en'?'pilot.docx':'pilot.xlsx')
   if(file&&fs.existsSync(file)){
     await $('plFile').setInputFiles(file)
     await page.locator('[data-edit="0"]').waitFor()
   }else{
     await $('plAdd').click()
     await $('plText').fill('What would make this survey easier?')
     await page.locator('#plEditor button.primary').click()
   }
   await $('plReview').click()
   await $('plParallel').selectOption('200')
   await $('plConsent').check()
   await $('plRun').click()
   await $('plZip').waitFor()
   assert.equal(seen.size,200);seen.clear()
   assert.equal(requests,201);requests=0;inject=true
   assert.equal(await page.locator('#plPerson option').count(),200)
   const [dl]=await Promise.all([page.waitForEvent('download'),$('plZip').click()])
   assert(dl.suggestedFilename().startsWith('ZCL-SYNTHETIC-200-'))
   if(file)await dl.saveAs(path.join(process.env.TEST_OUTPUT,'pretest-'+lang+'.zip'))
   assert(await page.evaluate(x=>!JSON.stringify([P.state(),localStorage,sessionStorage]).includes(x),marker))
   await page.locator('[data-tab="1"]').click()
   const before=await page.locator('[data-edit]').count()
   await $('plAdd').click()
   await page.locator('#plEditor [data-cancel]').click()
   assert.equal(await page.locator('[data-edit]').count(),before)
   await page.locator('[data-tab="3"]').click()
   assert.equal(await page.locator('#plPerson option').count(),200)
   await page.locator('[data-tab="2"]').click()
   await $('plConsent').check()
   assert(await $('plRun').isDisabled())
   await page.locator('[data-tab="4"]').click()
   assert(await $('plCompare').isDisabled())
   await $('plSummaries').setInputFiles(['a','b'].map(x=>({name:x+'.json',mimeType:'application/json',buffer:Buffer.from('{}')})))
   await $('plCompare').click()
   await page.waitForFunction(()=>!document.getElementById('plCompare').disabled)
   assert((await $('plCompareMsg').textContent()).length>0)
   assert(!(await $('plCompareDownload').isVisible()))
   await $('plCompareClear').click()
   assert(await $('plCompare').isDisabled())
   await $('connectPilot').click()
   assert.equal(await $('cxKey').inputValue(),'')
   await $('cxKey').fill(marker)
   assert.equal(await page.evaluate(()=>{const key=document.getElementById('cxKey');dispatchEvent(new Event('pagehide'));return key.value}), '')
   assert.deepEqual(errors,[])
   await page.close()
  }
  console.log('PASS survey pilot in both languages, 200 profiles, automatic recovery from HTTP 503, six widths, session cleanup and ZIP')
 }finally{await b.close();server.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
