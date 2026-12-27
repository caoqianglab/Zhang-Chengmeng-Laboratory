// Export both Word reports from the distributed Canadian project in a separate directory.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),{chromium}=require('playwright')
;(async()=>{
 const base=process.argv[2]||'http://127.0.0.1:49342/'
 assert(/^http:\/\/127\.0\.0\.1:\d+\/$/.test(base))
 const output=process.env.TEST_OUTPUT||path.resolve('build/scratch')
 fs.mkdirSync(output,{recursive:true})
 const b=await chromium.launch({channel:process.env.CHANNEL||'msedge',headless:true})
 try{
  const p=await b.newPage({viewport:{width:1320,height:940}}),$=q=>p.locator(q)
  p.on('dialog',d=>d.accept());p.setDefaultTimeout(8000)
  await p.goto(base)
  await $('#projectFile').setInputFiles(path.resolve(__dirname,'../validation/canada/Canada-public.prism'))
  await p.waitForFunction(()=>P.state().notes?.length===7)
  const save=async(selector,name)=>{
   const [d]=await Promise.all([p.waitForEvent('download'),$(selector).click()])
   await d.saveAs(path.join(output,name))
  }
  await p.evaluate(()=>P.go('reports'));await $('#pwPreview').waitFor()
  for(let node of await $('[name=sec]').all())if(/research decisions|quantitative|extracted evidence|search history/i.test(await node.evaluate(x=>x.parentElement.innerText)))await node.check()
  await save('#docx','Canada-analysis.docx')
  await save('#manifest','manifest.json')
  await $('#public').click()
  let text=await $('#pwPreview').innerText()
  for(let phrase of ['with a primary care provider','185','689','26.85%','25.7%','private','The overall count','Which statement'])assert(text.includes(phrase),phrase)
  assert(!text.includes('what pattern is visible across education groups'))
  await save('#docx','Canada-community.docx')
  await p.evaluate(()=>P.go('screen'));await $('[data-field="finding"]').fill('Revised evidence.')
  await p.evaluate(()=>P.go('reports'));await $('#public').click()
  assert(await $('#docx').isDisabled());assert(!(await $('#pwPreview').innerText()).includes('26.85%'))
  console.log('The Canadian summaries, public context and source change passed.')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
