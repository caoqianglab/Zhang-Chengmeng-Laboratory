// Run against an isolated Zhang Chengmeng's Laboratory process. No requests leave the loopback host.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const url=(process.argv[2]||'http://127.0.0.1:49341/').replace(/#.*$/,'');
if(!/^http:\/\/(?:localhost|127\.0\.0\.1):\d+\/?$/.test(url))throw Error('Use a local test instance');
(async()=>{
const browser=await chromium.launch({channel:process.env.VOICES_BROWSER||'chrome',headless:true});
let p;
try{
const errors=[];
p=await browser.newPage({viewport:{width:1180,height:770}});
p.on('pageerror',err=>errors.push(err.message));
p.on('dialog',async dialog=>{await dialog.accept()});
p.setDefaultTimeout(2800);
await p.goto(url+'#design');await p.locator('.v-shell').waitFor();
const root=p.locator('.v-shell');
const q=a=>root.locator(a);
const key=a=>q('[name="'+a+'"]');
const act=(a)=>q('[data-v-act="'+a+'"]');
const tab=t=>q('.v-tabs [data-v-key="'+t+'"]').click();
const value=async path=>p.evaluate(path=>path.split('.').reduce((v,k)=>v[k],P.state()),path);
const submit=()=>q('[type=submit]').click();
const fill=(a,b)=>key(a).fill(b), select=(a,b)=>key(a).selectOption(b);
const download=async a=>{
 const [d]=await Promise.all([p.waitForEvent('download'),act(a).click()]);
 return fs.readFile(await d.path(),'utf8');
};
async function layouts(){
 for (const width of [393,760,960,1370]){
  await p.setViewportSize({width,height:760});
  const wide=await root.evaluate(el=>[el.scrollWidth-el.clientWidth,document.body.scrollWidth-window.innerWidth]);
  assert.ok(wide.every(n=>n<=1),JSON.stringify({width,wide}));
 }
}
await fill('partnership','A review meeting');assert.equal(await value('design.partnership'),'A review meeting');
await layouts();
await tab('decisions');await fill('input','Prioritize access');await fill('action','Consult');await select('status','deferred');await submit();
assert.equal(await value('design.decisions.0.status'),'deferred');
await act('edit-decision').click();await select('status','agreed');await submit();assert.equal(await value('design.decisions.0.status'),'agreed');
assert.match(await download('plan'),/Prioritize access/);
await tab('items');await fill('label','<script>alert(1)</script>');await fill('choices','a\nb');await key('sensitive').check();
await submit();assert.equal(await value('design.items.length'),0);
await fill('purpose','local only');await submit();
await fill('label','Biological sex?');await select('type','text');await submit();
assert.equal(await value('design.items.length'),2);
await act('up').click();
const instrument=await download('print');
assert.ok(instrument.includes('&lt;script&gt;')&&!instrument.includes('local only'));
assert.ok((await download('codebook')).includes('local only'));
await layouts();await tab('review');
assert.match(await root.innerText(),/Broad proxy/);await fill('prose','Real name');assert.match(await root.innerText(),/Name or identifier/);
await p.evaluate(()=>{P.pin({title:'Access',body:'A test finding',source:'test'});P.go('voices')});
await q('[name=consent]').waitFor();await fill('text','Internal only');await submit();
assert.equal(await value('voices.excerpts.length'),0);await key('consent').check();await submit();
assert.equal(await value('voices.excerpts.0.permission'),'private');
await select('format','csv');
await key('file').setInputFiles({name:'test.csv',mimeType:'text/csv',buffer:Buffer.from('\uFEFFtext,source,permission\r\n"Text, 2",E2,quote\r\n"Text, 2",E2,quote\r\n"Paragraph\n3",E3,quote\r\nText4,E4,quote\r\n')});
await key('consent').check();await submit();await q('.v-accent h3').filter({hasText:'4 excerpts'}).waitFor();
assert.ok((await value('voices.excerpts')).every(e=>e.permission==='private'));
assert.equal(await value('voices.excerpts.2.text'),'Paragraph\n3');
await layouts();
await tab('codes');
for (const name of ['Signal','Constant']){
 await fill('name',name);await fill('theme','Experience');await fill('definition','Test code');await submit();
}
await layouts();await tab('coding');
for(const r of ['a','b']){
 await select('role',r);
 for(let i=0;i<4;i++){
  await act('select').nth(i).click();
  if((r==='a'&&i<=1)||(r==='b'&&i===0))await key('code').first().check();
  await fill('memo','memo '+r+i);await submit();
 }
}
assert.equal(await value('voices.excerpts.1.memob'),'memo b1');
await layouts();
await tab('audit');
const rows=await q('tbody tr').allInnerTexts();
assert.match(rows[0],/75.0%.*0.500/);
assert.match(rows[1],/100.0%.*Undefined/);
await q('summary').first().click();await fill('joint','Discuss context');
assert.equal(await value('voices.excerpts.1.memo'),'Discuss context');
assert.match(await download('export-agreement'),/"0.5"/);
await layouts();
await tab('display');await select('relation','challenge');await fill('reflection','Compare definitions');await submit();
assert.ok((await download('export-bridges')).includes('Divergence'));
assert.ok((await download('export-themes')).includes('"Experience","2","2","1","1","2"'));
await layouts();
await tab('coding');await act('select').nth(1).click();await act('edit-excerpt').click();await select('permission','quote');await key('consent').check();await submit();
await tab('import');
const quotes=await download('quotes');
assert.match(quotes,/Text, 2/);assert.doesNotMatch(quotes,/E2|Internal|memo|Text4/);
await tab('codes');await act('edit-code').first().click();await fill('definition','Revised');await submit();
assert.equal(await value('voices.excerpts.0.a'),null);
assert.equal(await value('voices.excerpts.0.drafta.length'),1);
await tab('coding');await act('select').first().click();
assert.ok(await key('code').first().isChecked());
await tab('codes');await act('remove-code').first().click();
assert.equal(await value('voices.excerpts.0.drafta.length'),0);
assert.deepEqual(errors,[]);
console.log('PASS • design, 4 width checks per page, import/de-duplication, two coders, undefined and nonzero κ, linked themes, quotation scope, recoding.');
} catch(error){
 if(p)console.log((await p.locator('body').innerText()).slice(-680));
 throw error;
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})

