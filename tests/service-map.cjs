// Replay the archived public project offline and check explicit table links.
const {chromium}=require('playwright'),assert=require('node:assert/strict')
const url=process.argv[2]||'http://127.0.0.1:49341/'
if(!/^http:\/\/127\.0\.0\.1:\d+\/$/.test(url))throw Error('Expect local server.')
;(async()=>{
 const channel=process.env.CHANNEL||'msedge',b=await chromium.launch({channel,headless:true})
 const p=await b.newPage({viewport:{width:390,height:860}}),$=s=>p.locator(s),errors=[]
 p.setDefaultTimeout(4500);p.on('dialog',d=>d.accept());p.on('pageerror',e=>errors.push(e.message))
 const at=async k=>p.waitForFunction(k=>document.querySelector('#nav a.active')?.hash==='#'+k,k)
 const go=async k=>{await p.evaluate(k=>P.go(k),k);await at(k)}
 try{
  await p.goto(url)
  const xmlFile=require('fs').readFileSync('validation/norway/PMC12681104.xml').toString('base64')
  await p.evaluate(async xmlFile=>{
    const meta={pmcid:'PMC12681104',doi:'10.1186/s12889-025-25243-1'}
    const parsed=await P.api('library/fulltext',{...meta,xmlFile})
    P.state().library.push({...parsed,...meta,passageType:'Local JATS XML',id:'norway',title:'TransNor',status:'included'})
  },xmlFile)
  await p.waitForFunction(()=>P.state().library.length===1)
  await go('guide')
  let paths=0
  for(let j=0;j<8;j++){
   await $('[data-guide="'+j+'"]').click()
   const links=await $('[data-route]').evaluateAll(nodes=>nodes.map(x=>x.dataset.route))
   for(let k of links){
    await $('[data-route="'+k+'"]').click()
    if(['design','identity','voices','synthesis'].includes(k))await at(k)
    else {await at('tools');await $('#mForm').waitFor()}
    paths++;await go('guide')
   }
  }
  await go('tools')
  for(const k of ['care','omnibus']){
   await $('[data-tool="'+k+'"]').click()
   await $('.sm-map summary').click();await $('#smSource').selectOption('1')
   for(let j=0;j<4;j++)await $('#smRow'+j).selectOption(String(j+2))
   await $('#smRow3').selectOption('3');assert.match(await $('#smGrid').innerText(),/distinct/)
   await $('#smRow3').selectOption('7');assert.match(await $('#smGrid').innerText(),/different sections/)
   await $('#smRow3').selectOption('5')
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Mobile overflow')
   assert(await $('#smUse').isDisabled())
   if(k==='omnibus')assert(await $('[name=smCol][value="2"]').isDisabled())
   for(let c of k==='omnibus'?[4,6,8,10]:[2])await $('[name=smCol][value="'+c+'"]').check()
   await $('#smConfirm').check()
   if(k==='care'){
    await p.setViewportSize({width:1440,height:1000});await p.evaluate(()=>scrollTo(0,0))
    if(process.env.CAPTURE_MAP==='1')await p.screenshot({path:'validation/norway/mapping.png',fullPage:true})
    await p.setViewportSize({width:390,height:860})
   }
   await $('#smUse').click()
   assert.equal(await $('#mForm textarea').inputValue(),k==='care'?'281,161,57,68':'40,208\n41,193\n69,133\n11,33')
   await $('#mForm button.primary').click();await $('#mPin').click()
   assert(await p.evaluate(()=>P.state().notes[0].refs[0]===P.state().library[0].id&&P.state().notes[0].source.includes('Rows 2, 3, 4, 5')))
   if(k==='care'){
    await $('#mForm textarea').fill('211,161,57,68')
    assert.equal(await $('#mPin').count(),0)
    await $('#mForm button.primary').click();await $('#mPin').click()
    assert(await p.evaluate(()=>!P.state().notes[0].refs.length&&P.state().notes[0].source==='Methods toolkit'))
   }
   await $('#mBack').click()
  }
  assert.deepEqual(errors,[]);console.log('PASS',channel,paths,'topic shortcuts, row mapping, totals, draft links, edits and mobile width')
 }catch(err){console.log(errors,(await $('body').innerText()).slice(-270));throw err}finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
