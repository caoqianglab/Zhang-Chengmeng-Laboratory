const {chromium}=require('playwright');
(async()=>{
 const b=await chromium.launch({channel:process.env.CHANNEL||'msedge',headless:true})
 try{
 const failures=[]
 const p=await b.newPage()
 p.on('pageerror',e=>failures.push(e.message))
 p.on('console',m=>{if(m.type()==='error')console.log('Console',m.text().slice(0,110))})
 await p.goto(process.argv[2]||'http://127.0.0.1:49341/')
 for(let w of [1440,1024,390]){
  await p.setViewportSize({width:w,height:w>1200?960:825})
  for(let h of ['home','guide','design','protocol','identity','library','screen','data','paired','synthesis','voices','tools','assistant','notebook','reports']){
   await p.evaluate(key=>P.go(key),h);await p.waitForTimeout(95)
   let result=await p.evaluate(()=>[document.documentElement.scrollWidth,document.querySelector('#mount').innerText.length])
   if(result[0]>w+1||result[1]<25)failures.push([h,w,result])
   if([1440,390].includes(w)||h==='home')await p.screenshot({path:'validation/'+h+'-'+w+'.png',fullPage:true})
  }
 }
 if(failures.length)throw Error(JSON.stringify(failures))
 console.log('PASS 15 workspaces at 390, 1024 and 1440 px')
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exit(1)})

