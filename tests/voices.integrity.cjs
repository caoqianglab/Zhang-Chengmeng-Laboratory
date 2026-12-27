/* Offline checks using synthetic in-memory records. No server or study files. */
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({channel:process.env.VOICES_BROWSER||'chrome',headless:true});
 try{
  const page=await browser.newPage(), errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('dialog',d=>d.accept());
  page.setDefaultTimeout(1800);
  await page.setContent('<main></main>');
  await page.evaluate(()=>{
   const pages={},s={notes:[{id:'n',title:'Study'}],voices:{
    codes:[{id:'c',name:'Access',theme:'Old',definition:'Access'}],
    excerpts:[{id:'x',text:'Sample',source:'T',a:['c'],b:[],permission:'quote',memo:'Reflect'},
      {id:'y',text:'Test',a:['deleted'],b:[],permission:'private'}],
    bridges:[{id:'b',theme:'Old',relation:'challenge',reflection:'Review',finding:'n'}]
   }};
   window.P={register:(k,fn)=>pages[k]=fn,uid:()=>Math.random().toString(36),state:()=>s,save(){},toast:m=>window.msg=m,
    icon:()=>'',esc:x=>String(x).replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;'),
    csv:x=>JSON.stringify(x),download:(n,x)=>window.saved=JSON.parse(x.slice(1))};
   window.mount=()=>pages.voices(document.querySelector('main'),s);
  });
  for(const name of ['voices','identity'])await page.addScriptTag({path:path.resolve(__dirname,'../app/web/'+name+'.js')});
  await page.evaluate(()=>mount());
  const act=a=>page.locator('[data-v-act="'+a+'"]').first().click();
  const tab=a=>page.locator('.v-tabs [data-v-key="'+a+'"]').click();
  const key=k=>page.locator('[name="'+k+'"]').first();
  const submit=()=>page.locator('button[type=submit]').click();
  const v=()=>page.evaluate(()=>P.state().voices);
  assert.equal((await v()).excerpts[1].a,null);
  await key('filter').selectOption('diff');
  await key('code').uncheck();
  assert.equal((await v()).excerpts[0].a,null);
  assert.equal(await page.locator('#v-desk details').count(),0);
  await act('undo');
  assert.deepEqual((await v()).excerpts[0].a,['c']);
  await tab('audit');
  assert.match(await page.locator('main').innerText(),/1 paired excerpts/);
  await tab('coding');await act('edit-excerpt');
  await key('consent').check();await key('text').fill('Revised');
  assert.equal(await key('consent').isChecked(),false);
  assert.equal(await key('permission').inputValue(),'private');
  await key('consent').check();await submit();
  assert.equal((await v()).excerpts[0].permission,'private');
  await tab('import');await key('format').selectOption('csv');
  for(const bad of ['text,source\n"sample"extra,A','text,source\npartial","c','text,source\nsample\0,A']){
   await key('file').setInputFiles({name:'bad.csv',mimeType:'text/csv',buffer:Buffer.from(bad)});
   await key('consent').check();await submit();
   await page.waitForFunction(()=>!document.querySelector('button[type=submit]').disabled);
   assert.equal((await v()).excerpts.length,2);
  }
  await key('file').setInputFiles({name:'ok.csv',mimeType:'text/csv',buffer:Buffer.from('text,source,permission\n"ok,\nline",E2,quote')});
  await key('consent').check();await submit();
  await page.waitForFunction(()=>P.state().voices.excerpts.length===3);
  assert.equal((await v()).excerpts[2].permission,'private');
  await tab('codes');await act('edit-code');await key('theme').fill('New');await submit();
  assert.equal((await v()).bridges[0].theme,'New');
  await act('remove-code');
  assert.equal((await v()).bridges[0].detached,true);
  await key('name').fill('Different');await key('theme').fill('New');await key('definition').fill('Unrelated');await submit();
  await tab('coding');await key('filter').selectOption('all');await key('code').check();await submit();
  await tab('display');await act('edit-bridge');
  assert.equal(await key('theme').inputValue(),'');
  await act('export-bridges');
  assert.equal(await page.evaluate(()=>saved[1][1]),'Unavailable');
  await key('theme').selectOption('New');await submit();assert.equal((await v()).bridges[0].detached,false);
  assert.deepEqual(errors,[]);
  console.log('PASS: draft rollback, permissions, malformed CSV, theme rename, detached and renewed links.');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});

