// Controlled, synthetic aggregate tables. No real respondent data.
const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs'),path=require('path')
;(async()=>{
 const browser=await chromium.launch({channel:process.env.CHANNEL||'msedge',headless:true})
 try{
  const page=await browser.newPage({viewport:{width:1470,height:1000},acceptDownloads:true})
  page.setDefaultTimeout(9000)
  const base=(process.argv[2]||'http://127.0.0.1:49342/').replace(/\/$/,'')
  const errors=[]
  page.on('pageerror',err=>errors.push(err.message))
  page.on('request',r=>{if(/^https?:/.test(r.url())&&!r.url().startsWith(base))errors.push('External request')})
  page.on('dialog',d=>d.accept())
  const q=k=>page.locator('#du'+k)
  const fill=async vals=>{for(let [k,v] of Object.entries(vals))await q(k).fill(v)}
  const confirm=async()=>{
   for(let k of ['Defined','Comparable','Clearance'])if(await q(k).isVisible())await q(k).check()
  }
  const run=async()=>{await confirm();await q('Run').click();await q('CSV').waitFor()}
  await page.goto(base+'/#paired')
  await page.locator('#paDemand').click()
  assert(await q('Form').isVisible())
  assert(!(await page.locator('#paForm').isVisible()))
  assert.equal(await q('Unmet0').inputValue(),'')
  await q('Size').selectOption('2')
  await q('Basis').selectOption('both')
  await q('Precision').selectOption('0')
  await fill({Source:'Illustrative table',Population:'Respondents eligible for both services',Period:'Survey year',Weighting:'Unweighted',Label0:'Service A',Label1:'Follow-up service',Unmet0:'48',Receipt0:'31',Extra0:'1',Total0:'80',Unmet1:'30',Receipt1:'5',Total1:'35'})
  await run()
  assert.match(await q('Results').innerText(),/order reverses/)
  assert.match(await q('Results').innerText(),/59\.01%/)
  if(process.env.TEST_OUTPUT)await page.screenshot({path:path.join(process.env.TEST_OUTPUT,'demand-results.png')})
  const download=async k=>{
   const event=page.waitForEvent('download');await q(k).click();const obj=await event
   const text=fs.readFileSync(await obj.path(),'utf8');await obj.delete();return text
  }
  const text=await download('Text'),csv=await download('CSV')
  assert.match(text,/Without the printed total/)
  assert.match(csv,/A minus B/)
  assert.match(csv,/Categories only/)
  await fill({Unmet0:'70'})
  assert(!(await q('CSV').isVisible()))
  assert(!(await q('Clearance').isChecked()))
  await confirm();await q('Run').click();await q('Error').waitFor()
  assert.match(await q('Error').innerText(),/No table fits/)
  await fill({Label0:'<b>One</b>',Unmet0:'48',Extra0:'<2',Source:'=TEST(9)'})
  await run()
  assert.match(await q('Results').innerText(),/<b>One<\/b>/)
  assert.match(await q('Results').innerText(),/inequality/)
  assert.match(await download('CSV'),/'=TEST\(9\)/)
  await q('Basis').selectOption('components')
  assert.equal(await q('Total0').inputValue(),'')
  await run()
  assert.doesNotMatch(await q('Results').innerText(),/Check without/)
  await q('Basis').selectOption('total')
  assert.equal(await q('Extra0').inputValue(),'')
  assert(!(await q('Receipt1').isVisible()))
  await fill({Total0:'80',Total1:'35'})
  await run()
  for(let width of [1280,890,590,360]){
    await page.setViewportSize({width,height:820})
    const issues=await page.evaluate(()=>{
     const list=[...document.querySelectorAll('#duPanel input,#duPanel select,#duPanel button,.du-switch button')].filter(n=>n.offsetWidth)
     const problems=list.filter(n=>n.getBoundingClientRect().left < -1||n.getBoundingClientRect().right>innerWidth+1)
     for(let i=0;i<list.length;i++)for(let j=0;j<i;j++){
       const a=list[i].getBoundingClientRect(),b=list[j].getBoundingClientRect()
       if(Math.min(a.right,b.right)>Math.max(a.left,b.left)+1&&Math.min(a.bottom,b.bottom)>Math.max(a.top,b.top)+1)problems.push(list[i])
     }
     return problems.map(n=>n.id)
    })
    assert.deepEqual(issues,[])
    if(width===360&&process.env.TEST_OUTPUT)await page.screenshot({path:path.join(process.env.TEST_OUTPUT,'demand-mobile.png')})
  }
  await page.setViewportSize({width:1470,height:900})
  await q('Size').selectOption('1')
  assert.equal(await q('Unmet1').inputValue(),'')
  await fill({Unmet0:'0',Total0:'0'})
  await run()
  assert.match(await q('Results').innerText(),/Demand may be zero/)
  await page.locator('#paOverlap').click()
  assert(await page.locator('#paForm').isVisible())
  await page.locator('#paDemand').click()
  assert(!(await q('CSV').isVisible()))
  assert(!(await q('Defined').isChecked()))
  await q('Reset').click()
  assert.equal(await q('Unmet0').inputValue(),'')
  await q('Precision').selectOption('exact')
  await fill({Source:'Illustrative table',Population:'Eligible responses',Period:'Survey year',Weighting:'Counts converted to percentages',Label0:'One service',Unmet0:'6',Total0:'10'})
  await run()
  assert.match(await q('Results').innerText(),/60\.00%/)
  await q('Save').click()
  assert.deepEqual(errors,[])
  console.log('PASS demand categories, alternate bases, boundary values, text and CSV exports, four widths and local-only use.')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
