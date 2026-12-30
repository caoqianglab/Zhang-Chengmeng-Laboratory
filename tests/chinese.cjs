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
    // Emulate a machine without a locally installed Chinese font.
    const session=await page.context().newCDPSession(page)
    await session.send('DOM.enable')
    await session.send('CSS.enable')
    await session.send('CSS.setLocalFontsEnabled',{enabled:false})
    await page.goto(url)
    await $('#heroStart').waitFor()
    assert.equal(await $('html').getAttribute('lang'),'zh-CN')
    assert((await $('footer.dedication').textContent()).includes('张橙萌（原名张澄悦）'))
    assert.equal(await $('footer.dedication').evaluate(e=>getComputedStyle(e).color),'rgb(71, 87, 102)')
    const fangSong = () => page.evaluate(async()=>{
      await document.fonts.ready
      const samples=await document.fonts.load('16px FangSong','张橙萌的实验室 Methods 125')
      return samples.some(f=>f.status==='loaded') &&
        Array.from(document.querySelectorAll('body,body *')).filter(n=>n.getClientRects().length&&n.textContent.trim())
          .every(n=>getComputedStyle(n).fontFamily.startsWith('FangSong'))
    })
    const pages=await $('#nav a').evaluateAll(a=>a.map(x=>x.hash))
    assert.equal(pages.length,15)
    for(const width of [1440,1024,390]) {
      await page.setViewportSize({width,height:900})
      for(const hash of pages) {
        await page.evaluate(hash=>P.go(hash.slice(1)),hash)
        await page.waitForFunction(hash=>document.querySelector('#nav a.active')?.hash===hash,hash)
        assert.deepEqual(errors,[])
        if(width===1440)assert(await fangSong(),'FangSong '+hash)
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
    const doc=await session.send('DOM.getDocument')
    const node=await session.send('DOM.querySelector',{nodeId:doc.root.nodeId,selector:'footer.dedication'})
    const used=await session.send('CSS.getPlatformFontsForNode',{nodeId:node.nodeId})
    assert(used.fonts.some(f=>f.isCustomFont && f.glyphCount>10),JSON.stringify(used.fonts))
    await session.send('CSS.setLocalFontsEnabled',{enabled:true})
    await page.setViewportSize({width:1280,height:800})
    await page.evaluate(()=>P.go('design'))
    await $('.v-tabs [data-v-key="items"]').click()
    await $('.v-shell [name=label]').fill('示例问卷 / Test')
    await $('.v-shell [name=type]').selectOption('text')
    await $('.v-shell [type=submit]').click()
    const [form] = await Promise.all([page.waitForEvent('download'),$('[data-v-act="print"]').click()])
    const html=fs.readFileSync(await form.path(),'utf8')
    assert(html.includes('示例问卷')&&html.includes('font/ttf;base64,')&&html.includes('SIL OPEN FONT LICENSE'))
    const formPage = await browser.newPage()
    await formPage.setContent(html)
    assert(await formPage.evaluate(async()=>{
      await document.fonts.ready
      return document.fonts.check('16px FangSong','问卷')&&getComputedStyle(document.querySelector('h1')).fontFamily.startsWith('FangSong')
    }))
    await formPage.close()
    assert(await page.evaluate(async()=>{
      const svg=await P.withFangSong(P.forest({title:'比例复核',points:[['示例',0.5,0.4,0.6]],axis:'Proportion'}))
      const element=new DOMParser().parseFromString(svg,'image/svg+xml')
      const image=new Image()
      image.src=URL.createObjectURL(new Blob([svg],{type:'image/svg+xml'}))
      try {
        await image.decode()
        return image.naturalWidth===860 && !element.querySelector('parsererror') && svg.includes('font/ttf;base64,')
      } finally {URL.revokeObjectURL(image.src)}
    }),'portable chart')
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
