// Windows-to-Linux project interchange, using only the public UI and synthetic text.
const fs = require('node:fs')
const assert = require('node:assert/strict')
const {chromium} = require('playwright')
const [url, mode, fixture, exchange, channel] = process.argv.slice(2)
assert.match(url, /^http:\/\/127\.0\.0\.1:\d+\/$/)
assert(['record', 'transfer', 'check'].includes(mode))
// Intentionally public. Never use this fixture phrase to protect a real project.
const example = 'public-synthetic-example-160'
const title = 'Synthetic exchange · Δ'
const question = 'Does the sample retain its text and notes?'
const area = 'Software test'
const original = ['First synthetic note', 'No participant data. Example α = 0.05.\nLine two · 测试']
const added = ['Second synthetic note', 'Synthetic round trip · Example β = 0.20.']

async function run() {
  const browser = await chromium.launch({channel, headless:true})
  const errors = []
  try {
    const page = await browser.newPage({acceptDownloads:true})
    page.setDefaultTimeout(15000)
    page.on('pageerror', e => errors.push(e.message))
    await page.route('**/*', route => {
      const req = route.request()
      if (req.url().startsWith(url) && !req.url().includes('/api/model') &&
          !req.url().includes('/api/library/')) return route.continue()
      if (req.url().startsWith('blob:')) return route.continue()
      errors.push('Unexpected outbound request')
      return route.abort()
    })
    const at = selector => page.locator(selector)
    const closeDialog = () => at('#dialog').waitFor({state:'hidden'})
    async function note([name, body]) {
      await at('#nav a[href="#notebook"]').click()
      await at('#addNote').click()
      await at('#nTitle').fill(name)
      await at('#nBody').fill(body)
      await at('#dialog button.primary').click()
      await closeDialog()
    }
    async function save(path) {
      await at('#save').click()
      assert(await at('#secure').isChecked())
      await at('#pass').fill(example)
      await at('#repeat').fill(example)
      const [file] = await Promise.all([page.waitForEvent('download'), at('#saveNow').click()])
      assert.match(file.suggestedFilename(), /\.prism$/)
      await file.saveAs(path)
      await closeDialog()
      const encrypted = fs.readFileSync(path, 'utf8')
      const container = JSON.parse(encrypted)
      assert.equal(container.format, 'prism-1')
      assert(container.ciphertext && container.salt && container.iv && !container.project)
      for (const value of [title, original[0], added[0], example])
        assert(!encrypted.includes(value))
    }
    async function open(path, count) {
      await page.goto(url)
      assert.equal(await page.evaluate(() => P.state().notes.length), 0)
      await at('#projectFile').setInputFiles(path)
      await at('#unlock').fill(example)
      await at('#dialog button.primary').click()
      await closeDialog()
      await page.waitForFunction(n => P.state().notes.length === n, count)
      const project = await page.evaluate(() => P.state())
      assert.equal(project.title, title)
      assert.equal(project.question, question)
      assert.equal(project.area, area)
      assert.equal(project.library.length, 0)
      assert.deepEqual(project.notes.map(n => [n.title, n.body]), count === 1 ? [original] : [added, original])
      return project
    }

    if (mode === 'record') {
      await page.goto(url)
      await at('#heroStart').click()
      await at('#studyTitle').fill(title)
      await at('#studyQuestion').fill(question)
      await at('#studyArea').fill(area)
      await at('#projectForm button.primary').click()
      await note(original)
      await save(fixture)
    }
    const first = await open(fixture, 1)
    if (mode !== 'record') {
      if (mode === 'transfer') {
        await note(added)
        await save(exchange)
      }
      const returned = await open(exchange, 2)
      assert.equal(returned.id, first.id)
      assert.equal(returned.created, first.created)
      assert.deepEqual(returned.notes[1], first.notes[0])
      assert.notEqual(returned.notes[0].id, first.notes[0].id)
      assert.deepEqual(returned.log.slice(0, first.log.length), first.log)
    }
    assert.deepEqual(errors, [])
    console.log('PASS encrypted synthetic project, Unicode, metadata and note history:', mode)
  } finally {
    await browser.close()
  }
}
run().catch(err => {console.error(err); process.exitCode = 1})

