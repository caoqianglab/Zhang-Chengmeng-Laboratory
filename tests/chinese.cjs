// This test uses only loopback and an in-memory project.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const url = process.argv[2]
assert(/^http:\/\/127\.0\.0\.1:\d+\/$/.test(url))
;(async () => {
  const browser = await chromium.launch({channel:process.env.CHANNEL || 'chromium',headless:true})
  try {
    const page = await browser.newPage()
    const errors = []
    page.on('pageerror', e=>errors.push(e.message))
    page.on('dialog', d=>d.accept())
    page.setDefaultTimeout(8000)
    const $ = sel=>page.locator(sel)
    await page.goto(url)
    await $('#heroStart').waitFor()
    assert.equal(await $('html').getAttribute('lang'),'zh-CN')
    assert((await $('footer.dedication').textContent()).includes('张橙萌（原名张澄悦）'))
    assert.equal(await $('footer.dedication').evaluate(e=>getComputedStyle(e).color),'rgb(71, 87, 102)')
    const pages=await $('#nav a').evaluateAll(a=>a.map(x=>x.hash))
    assert.equal(pages.length,15)
    for(const width of [1440,1024,390]) {
      await page.setViewportSize({width,height:900})
      for(const hash of pages) {
        await page.evaluate(hash=>P.go(hash.slice(1)),hash)
        await page.waitForFunction(hash=>document.querySelector('#nav a.active')?.hash===hash,hash)
        assert.deepEqual(errors,[])
        assert(await $('#mount').evaluate(el=>el.innerText.trim().length>0),hash)
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),width+' '+hash)
        assert(await page.evaluate(()=>document.querySelector('footer.dedication').getBoundingClientRect().top>=document.querySelector('#main').getBoundingClientRect().bottom-1),hash)
        if(process.env.ZCL_VISUAL && width===1440) {
          fs.writeFileSync(process.env.ZCL_VISUAL+'/'+hash.slice(1)+'.txt',await $('body').innerText())
          if(['#home','#assistant','#reports'].includes(hash))
            await page.screenshot({path:process.env.ZCL_VISUAL+'/'+hash.slice(1)+'.png',fullPage:true})
        }
      }
    }
    const title='Study · 研究 · Context / Methods'
    const save=async()=>{
      await $('#save').click()
      await $('#secure').uncheck()
      const [file]=await Promise.all([page.waitForEvent('download'),$('#saveNow').click()])
      return fs.readFileSync(await file.path())
    }
    const open=async(data)=>{
      await $('#projectFile').setInputFiles({name:'study.prism',mimeType:'application/json',buffer:data})
      await page.waitForFunction(t=>P.state().title===t,title)
    }
    await page.evaluate(t=>{P.state().title=t;P.state().question='Study · What is the denominator?';P.go('home')},title)
    const zh=await save()
    await page.goto(url+'en/')
    await $('#heroStart').waitFor()
    assert((await $('footer.dedication').textContent()).includes('formerly Zhang Chengyue'))
    assert.equal(await $('footer.dedication').evaluate(e=>getComputedStyle(e).color),'rgb(129, 145, 162)')
    await open(zh)
    const en=await save()
    await page.goto(url+'zh/')
    await $('#heroStart').waitFor()
    await open(en)
    assert.equal(await page.evaluate(()=>P.state().question),'Study · What is the denominator?')
    assert.deepEqual(errors,[])
    console.log('PASS 15 Chinese pages at 3 widths, bilingual footers, Chinese → English → Chinese project')
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)})
