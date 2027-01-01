"""Render the bilingual offline reader from the checked-in examples."""
from pathlib import Path
import re
import sys
from markdown_it import MarkdownIt
from html import escape
if len(sys.argv) != 2:
    raise SystemExit('Usage: python tools/handbook_html.py <output-directory> (requires markdown-it-py)')
dest=Path(sys.argv[1])
dest.mkdir(exist_ok=True)
render=MarkdownIt('commonmark',{'html':False}).enable('table').render
for zh in (False,True):
 lang='zh-CN' if zh else 'en'
 def tr(a,b):return b if zh else a
 docs=Path(__file__).resolve().parents[1]/'docs/methods'
 suffix=tr('.md','-zh.md')
 records=[]
 for slug in ('statistics','epidemiology','synthesis','clinical','design'):
  src=(docs/(slug+suffix)).read_text('utf-8')
  category=src.splitlines()[0][2:]
  for key,unit in re.findall(r'<a name="(\w+)"></a>\s+## (.*?)(?=<a name=|\Z)',src,re.S):
   title,unit=unit.split('\n',1)
   html=render(unit.split('\n['+tr('Back to','返回全部'))[0].strip())
   records.append((key,category,title,html))
 assert len(records)==120 and len(set(x[0]for x in records))==120
 title=tr('Methods handbook','方法工具箱操作手册')
 buttons=''.join(f'<button data-id="{k}"><span>{escape(c)}</span>{escape(t)}</button>'for k,c,t,h in records)
 articles=''.join(f'<article id="{k}" hidden><div class="minor">{escape(c)}<i> · </i>{tr("Synthetic example","模拟算例")}</div><h1>{escape(t)}</h1>{h}</article>'for k,c,t,h in records)
 opts=''.join(f'<option>{escape(c)}</option>' for c in dict.fromkeys(x[1] for x in records))
 page=r'''<!DOCTYPE html><html lang="@lang"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>@title · ZCL 1.9.0</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f9fd;color:#172f4b;line-height:1.65;font:16px/1.7 'Segoe UI',sans-serif}html[lang=zh-CN] body{font:17px/1.82 FangSong,STFangsong,serif}button,input,select{font:inherit;color:inherit;background:white}
main{max-width:1450px;margin:auto;display:grid;grid-template-columns:minmax(260px,25%) minmax(0,1fr);min-height:100vh;gap:30px;padding:0 24px}
aside{display:flex;flex-direction:column;gap:12px;height:100vh;position:sticky;top:0;padding:24px 0}
nav{overflow:auto;padding-right:4px}header{font-size:22px;font-weight:bold}small,.minor,button span{font-size:13px;display:block;color:#326995}
button,input,select{display:block;width:100%;text-align:left;padding:9px 12px;border:1px solid #d0e2f1;border-radius:9px}
button{margin-bottom:5px;cursor:pointer;border-color:transparent;background:transparent;line-height:1.45}button:hover,button.current{background:#e0f1fd;border-color:#a1cde9}
article{margin:24px 0;background:white;padding:clamp(16px,3.5vw,50px);border:1px solid #dee7ef;border-radius:18px;border-top:5px solid #96ceec}
article>p:first-of-type{background:#eff8fe;padding:13px 17px;border-radius:10px}strong{color:#863859}h1{line-height:1.25;margin:8px 0 20px}pre{padding:12px 20px;background:#f8fafe;border-left:3px solid #96ceec;font-size:15px;overflow:auto;max-height:320px}
html[lang=zh-CN] pre,html[lang=zh-CN] code{font-family:FangSong,STFangsong,serif}table{border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:.92em;width:100%}th,td{text-align:left;padding:8px 12px;border-bottom:1px solid #dfe8f0}th{background:#fceef5;white-space:nowrap}.wide{overflow:auto}
article>p:nth-last-child(2){padding:13px 17px;background:#fff6fa;border-radius:10px}a{color:#255f90}footer{margin-bottom:20px}
[hidden]{display:none!important}
@media(max-width:750px){main{display:block;padding:0 14px}aside{position:static;max-height:460px;height:auto}nav{max-height:190px}article{margin:0}}
@media print{aside,footer{display:none}main,table{display:block;padding:0}article{border:0;margin:0;padding:0}.wide,pre{overflow:visible;max-height:none;white-space:pre-wrap}table{font-size:9pt}td,th{white-space:normal;padding:3px}}
</style>
<main><aside><header><small>@brand · 1.9.0</small>@title</header>
<input id="search" placeholder="@search" aria-label="@search"><select aria-label="@all"><option value="">@all</option>@options</select>
<small id="count"></small><nav>@buttons</nav></aside>
<div style="min-width:0"><p id="empty" hidden>@empty</p>@articles<footer><small>@foot</small><a href="@other">@switch</a></footer></div></main>
<script>
const all=Array.from(document.querySelectorAll('nav button')),q=document.querySelector('input'),cat=document.querySelector('select')
for(const table of document.querySelectorAll('table')){const w=document.createElement('div');w.className='wide';table.before(w);w.append(table)}
const byId=k=>document.getElementById(k)
const searchText=all.map(b=>(b.textContent+' '+byId(b.dataset.id).textContent).toLowerCase())
function openPage(j){
 byId('empty').hidden=j>=0
 all.forEach((b,n)=>{b.classList.toggle('current',n===j);byId(b.dataset.id).hidden=n!==j})
 if(j>=0)document.querySelector('footer a').href='@other#'+all[j].dataset.id
}
function filter(){
 const words=q.value.toLowerCase().trim().split(/\s+/)
 all.forEach((b,n)=>b.hidden=(cat.value&&b.firstChild.textContent!==cat.value)||words.some(w=>!searchText[n].includes(w)))
 byId('count').textContent=all.filter(b=>!b.hidden).length+' / 120'
 const j=all.findIndex(b=>!b.hidden)
 openPage(j)
}
q.oninput=cat.onchange=filter
all.forEach((b,j)=>b.onclick=()=>{location.hash=b.dataset.id;openPage(j);byId(b.dataset.id).scrollIntoView({block:'start'})})
function route(){const j=all.findIndex(b=>b.dataset.id===location.hash.slice(1));if(j>=0){if(all[j].hidden){q.value=cat.value='';filter()}openPage(j);all[j].scrollIntoView({block:'nearest'})}}
filter();route();window.onhashchange=route
</script></html>'''
 opts={'@empty':tr('No match. Clear the search or select All fields.','未检索到匹配的工具，请清空搜索框或选择全部领域。'),'@lang':lang,'@title':title,'@brand':tr('Zhang Chengmeng’s Laboratory','张橙萌的实验室'),'@search':tr('Search topics, inputs or methods','检索方法、数据字段或研究术语'),'@all':tr('All fields','全部领域'),'@options':opts,'@buttons':buttons,'@articles':articles,'@other':tr('Handbook-zh-CN.html','Handbook-en.html'),'@switch':tr('简体中文','English'),'@foot':tr('Up to three output rows shown for each example. Use the application to export all results.','示例展示前 3 行结果，可在软件中导出完整结果。')}
 for a,b in opts.items():page=page.replace(a,b)
 (dest/('Handbook-'+lang+'.html')).write_text(page,'utf-8')
 print(lang,len(page))
