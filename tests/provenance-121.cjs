/* Local regression for indirect source edits and interrupted table imports. */
const {chromium}=require('playwright'),assert=require('node:assert/strict')
;(async()=>{
 const channel=process.env.CHANNEL||'msedge',b=await chromium.launch({channel,headless:true})
 const p=await b.newPage(),$=q=>p.locator(q),errors=[]
 p.setDefaultTimeout(6500);p.on('pageerror',x=>errors.push(x.message))
 try{
  await p.goto(process.argv[2]||'http://127.0.0.1:49341/')
  await p.evaluate(()=>{
   const s=P.state();s.library=[{id:'ref',title:'Test source',status:'included'}]
   s.notes=['evidence','interpretation','summary','unrelated'].map((id,j)=>({id,title:id,body:id+' passage',parents:j===1?['evidence']:j===2?['interpretation']:[],refs:j===0?['ref']:[],reviewed:true}))
   P.go('screen')
  })
  await $('[data-field=finding]').fill('Revised outcome')
  assert.deepEqual(await p.evaluate(()=>P.state().notes.map(n=>n.reviewed)),[false,false,false,true])
  await p.evaluate(()=>P.go('reports'))
  await $('#pwPreview').getByText('unrelated passage',{exact:false}).first().waitFor()
  assert(!(await $('#pwPreview').innerText()).includes('summary passage'))
  await p.evaluate(()=>P.go('tools'))
  await $('[data-tool=trend]').click()
  const form=$('#mForm [name=text]'),data='12,50\n17,50\n20,50'
  await form.fill(data);await $('#mForm button.primary').click();await $('#mPin').waitFor()
  await p.evaluate(()=>{File.prototype.text=function(){return new Promise(r=>window.finishRead=r)}})
  const upload=()=>$('#mFile').setInputFiles({name:'updated.csv',mimeType:'text/csv',buffer:Buffer.from('dummy')})
  await upload();assert.equal(await $('#mPin').count(),0)
  await $('#mForm button.primary').click();assert(!(await $('#mOut').innerText()).trim())
  await form.fill('10,42\n10,50\n18,60');await p.evaluate(()=>finishRead('wrong'))
  assert((await form.inputValue()).startsWith('10,42'))
  await upload();await $('#mHeader').check();await p.evaluate(()=>finishRead('stale'))
  assert.equal(await $('#mFileNote').textContent(),'')
  await upload();await p.evaluate(v=>finishRead('A,B\n'+v),data);assert.equal(await form.inputValue(),data)
  await $('#mForm button.primary').click();await $('#mPin').waitFor()
  assert.deepEqual(errors,[]);console.log('PASS',channel,'dependency chain and interrupted imports')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
