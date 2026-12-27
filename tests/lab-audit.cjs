// Local plotting regression. No network, server or user records.
const {chromium}=require('playwright'),path=require('node:path'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:process.env.CHANNEL||'msedge',headless:true})
 try{
  const p=await b.newPage()
  await p.setContent('<main></main>')
  await p.evaluate(()=>window.P={esc:String,icon:()=>'',register:()=>{}})
  await p.addScriptTag({path:path.resolve('app/web/quant.js')})
  const text=await p.evaluate(()=>{
   const a='abcdefghijklmnopqrst-1-ABCDEFG',b='abcdefghijklmnopqrst-2-ABCDEFG'
   const r={axis:'Mean',title:'Response',points:[[a,1,.99999999,1.00000002],[b,1,.99999999,1.00000002]]}
   document.querySelector('main').innerHTML=P.forest(r)
   return [...document.querySelectorAll('svg text')].map(e=>e.textContent)
  })
  assert.equal(new Set(text.slice(-6,-1)).size,5)
  assert(text.some(v=>v.includes('0.99999999')&&v.includes('1.00000002')))
  assert(text.some(v=>v.startsWith('1 · ')))
  assert(text.some(v=>v.startsWith('2 · ')))
  console.log('PASS interval digits, distinct tick labels and disambiguated study abbreviations.')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})
