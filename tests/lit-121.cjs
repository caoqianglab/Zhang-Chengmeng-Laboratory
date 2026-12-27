// An offline browser-to-parser round trip. Synthetic article and citation.
const {chromium}=require('playwright'),assert=require('node:assert/strict')
const {execFileSync}=require('node:child_process'),fs=require('node:fs')
const python=process.env.PYTHON||(fs.existsSync('build/venv/Scripts/python.exe')?'build/venv/Scripts/python.exe':'python')
function run(body,input=''){
  const code="import json,sys;sys.path[:0]=['app','tests'];import library;from test_lit_121 import article;print(json.dumps("+body+"))"
  return JSON.parse(execFileSync(python,['-B','-c',code],{encoding:'utf8',input}))
}
const output=run("article(sys.stdin.read())",'<thead><tr><th>Answer</th><th>N</th><th>Group A</th><th>Group B</th></tr></thead><tbody>'+
  [1,2,3,4].map(j=>'<tr><td>Answer '+j+'</td><td><bold>'+j+'</bold></td><td>21<sup>3</sup></td><td>5<break/>1</td></tr>').join('')+'</tbody>')
;(async()=>{
  const browser=await chromium.launch({channel:process.env.CHANNEL||'msedge',headless:true})
  try{
    const page=await browser.newPage(),errors=[],$=s=>page.locator(s)
    page.setDefaultTimeout(4000)
    page.on('pageerror',e=>errors.push(e.message))
    await page.route('**/*',r=>r.fulfill({contentType:'text/html',body:'<main id="root"></main>'}))
    await page.goto('http://127.0.0.1/')
    for(const f of ['base','library'])await page.addStyleTag({path:'app/web/'+f+'.css'})
    await page.addScriptTag({path:'app/web/core.js'})
    await page.evaluate(data=>{
      const pages={},s={library:[{id:'r1',title:'Sample',status:'included',pmcid:'PMC88',pmid:'123',passageType:'Local JATS XML',...data}],notes:[]}
      Object.assign(P,{register:(k,f)=>pages[k]=f,go:k=>pages[k](document.getElementById('root'),s),state:()=>s,icon:()=>'',toast:()=>{},download:(_,data)=>window.risText=data})
    },output)
    for(const f of ['library','service-map'])await page.addScriptTag({path:'app/web/'+f+'.js'})
    await page.evaluate(()=>P.go('library'))
    await $('[data-lib=ris]').click()
    const row=run("library.ingest(dict(text=sys.stdin.read()))",await page.evaluate(()=>window.risText)).records[0]
    assert.deepEqual([row.pmid,row.pmcid],['123','PMC88'])
    await page.evaluate(()=>{
      document.querySelector('#root').innerHTML='<form><textarea name="text"></textarea><span id="mFileNote"></span></form>'
      P.serviceMap(document.querySelector('form'),P.state(),'care')
    })
    await $('details summary').click()
    await $('#smSource').selectOption('0')
    for(let j=0;j<4;j++)await $('#smRow'+j).selectOption(String(j+1))
    assert.equal(await $('[name=smCol]').count(),1)
    await $('[name=smCol][value="2"]').check()
    await $('#smConfirm').check()
    await $('#smUse').click()
    assert.equal(await $('textarea').inputValue(),'1,2,3,4')
    async function compare(data,pmcid,n,x,y){
      await page.evaluate(({data,pmcid})=>{
        Object.assign(P.state().library[0],data,{pmcid})
        P.go('screen')
      },{data,pmcid})
      const saved=await page.evaluate(()=>JSON.stringify(P.state().library))
      await $('#lw-totals > summary').click()
      await $('#lw-total-grid').selectOption('t1-g1')
      assert.equal(await $('#lw-total-n').inputValue(),'')
      await $('#lw-total-n').selectOption(n)
      await $('#lw-total-a').selectOption(x)
      await $('#lw-total-b').selectOption(x)
      assert(await $('#lw-total-confirm').isDisabled())
      await $('#lw-total-b').selectOption(y)
      assert(await $('#lw-total-run').isDisabled())
      await $('#lw-total-confirm').check()
      await $('#lw-total-run').click()
      const report=await $('#lw-total-result').innerText()
      await $('#lw-total-result details summary').click()
      for(const width of [320,390,910,1400]){
        await page.setViewportSize({width,height:950})
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Overflow at '+width)
      }
      assert.equal(await page.evaluate(()=>JSON.stringify(P.state().library)),saved)
      await $('#lw-total-a').selectOption(y)
      assert(!await $('#lw-total-confirm').isChecked())
      assert.equal(await $('#lw-total-result').innerText(),'')
      return report
    }
    const check=run("article(sys.stdin.read())",'<thead><tr><th>Total</th><th>A</th><th>B</th></tr></thead><tbody>'+
      '<tr><td>0</td><td>0</td><td>0</td></tr><tr><td>9</td><td>5</td><td>3</td></tr>'+
      '<tr><td>10</td><td>2<sup>3</sup></td><td>8</td></tr><tr><td>9</td><td colspan="2">9</td></tr></tbody>')
    const report=await compare(check,'PMC88','1','2','3')
    assert.match(report,/4 data rows .* 2 checked .* 1 matched .* 1 differed .* 2 unchecked/)
    assert.match(report,/Reported 9 .* Groups 5 \+ 3 = 8/)
    if(fs.existsSync('validation/canada/PMC8979617.xml')){
      const sample=run("library.fulltext(dict(pmcid='PMC8979617',xmlFile=__import__('base64').b64encode(open('validation/canada/PMC8979617.xml','rb').read()).decode()))")
      const real=await compare(sample,'PMC8979617','2','4','6')
      assert.match(real,/41 data rows .* 32 checked .* 30 matched .* 2 differed .* 9 unchecked/)
      assert.match(real,/Reported 50 .* Groups 19 \+ 22 = 41/)
      assert.match(real,/Reported 73 .* Groups 18 \+ 64 = 82/)
      console.log('PASS PMC8979617 Table 1 count comparison')
    }
    assert.deepEqual(errors,[])
    console.log('PASS RIS identifiers, JATS footnotes, line breaks, verified count transfer and read-only totals at four widths')
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
