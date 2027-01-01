"""Regenerate the worked examples in the source distribution from the shipping catalogue."""
import ast
from pathlib import Path

from export_toolkit import ROOT, catalog
import methods
import zh_results

DEST = ROOT / 'docs' / 'methods'
SECTIONS = {
    10: ('statistics', 'General statistics', '基础与多元统计'),
    11: ('epidemiology', 'Epidemiology', '流行病学'),
    12: ('synthesis', 'Meta-analysis', 'Meta 分析'),
    13: ('clinical', 'Clinical studies', '临床研究'),
    0: ('design', 'Study design, measurement, equity and inference', '研究设计、测量、公平与统计推断'),
}


def text(value):
    return str(value).replace('|', '\\|').replace('<', '&lt;').replace('>', '&gt;').replace('\n', ' ')


def table(head, rows):
    def row(vals):
        return '| ' + ' | '.join(map(text, vals)) + ' |'
    return [row(head), row(['---'] * len(head)), *[row(r) for r in rows], '']


def generate(data, zh):
    def t(a, b):
        return b if zh else a
    def val(v):
        return {'paired':'配对样本','independent':'独立样本'}.get(v,v) if zh else v
    rel = t('methods.js', 'zh/methods.js')
    js = (ROOT/'app/web'/rel).read_text('utf-8')
    legacy = {entry[0]:entry for entry in ast.literal_eval(js.split('const tools=')[1].split('const kit=')[0].strip())}
    index = [t('# Methods handbook', '# 方法工具箱操作手册'), '',
             t('[中文版](README-zh.md)', '[English](README.md)'), '',
             t('Every worked example uses synthetic inputs. Choose **Load example** inside a calculator to reproduce it. The output tables below show the first three rows at the default settings. Export CSV in the application for all rows.',
               '本手册的算例均为模拟数据。进入对应工具并点击“载入示例”，保持默认参数即可复算。下方示例结果展示前 3 行，完整结果可在软件内导出为 CSV。'), '',
             t('Start with the study design and unit of observation. Compare plausible methods using **Keep for comparison** before changing settings. Save the input separately. [Data entry and result export](../Methods.md).',
               '请先确定研究设计与观测单位。调整参数前点击“保留作对照”，再比较不同假设下的结果。原始输入请另行妥善保存。[数据录入与结果导出](../Methods.md)。'), '']
    suffix = t('.md','-zh.md')
    for group, (slug, name, cn) in SECTIONS.items():
        file = slug + suffix
        items = [(k,v) for k,v in data.items() if v.get('group',0)==group]
        index += [f'## [{t(name,cn)}]({file}) · {len(items)}', '']
        lines = ['# '+t(name,cn), '', t('[All calculators](README.md)', '[全部工具](README-zh.md)'), '',
                 t('Synthetic inputs · default settings · first three output rows at most.',
                   '模拟输入 · 默认参数 · 示例结果最多展示前三行。'), '']
        links = []
        for k, info in items:
            if group:
                label, hint, fields = info['title'][zh], info['hint'][zh], []
            else:
                entry = legacy[k]
                label, fields = entry[3], entry[5]
                hint = entry[6] if len(entry)>6 else ''
            level = t(['Basic','Intermediate','Advanced'], ['基础','中级','高级'])[info['level']-1]
            links.append([f'[{label}]({file}#{k})',level,info['guide'][zh]])
            lines += [f'<a name="{k}"></a>', '', '## '+label, '', info['guide'][zh], '']
            if hint:
                lines += [f"**{t('Input order','数据顺序')}**　{hint}", '']
            if fields:
                lines += table(t(['Field','Example'],['输入项','示例值']),
                               [[f[1],val(info['sample'][f[0]])] for f in fields])
            if info['options']:
                lines += [f"**{t('Choosing the method','方法与参数选择')}**　"+info['choice'][zh], '']
                options = []
                for _,en,ch,default,domain in info['options']:
                    if isinstance(domain,list):
                        desc = ' · '.join(o[1+zh] for o in domain)
                        default = next(o[1+zh] for o in domain if o[0]==default)
                    else:
                        desc = ' – '.join(map(str,domain))
                    options.append([t(en,ch),default,desc])
                lines += table(t(['Setting','Default','Available choices or range'],['参数','默认值','选项或范围']),options)
            if 'text' in info['sample']:
                lines += [t('**Synthetic input · omit headings**','**模拟输入 · 不含表头**'), '',
                          ' · '.join(info['columns'][zh].split(',')), '',
                          '```text',info['sample']['text'].rstrip(),'```','']
            result = methods.handle(k,info['sample'],zh)
            if zh and not result.pop('_localized', False):
                result = zh_results.localize('methods/'+k,result)
            lines += [t('**Worked result**','**示例结果**'), '', result['method'],'']
            lines += table(result['table'][0],result['table'][1:4])
            lines += [f"**{t('Interpretation','结果解读')}**　"+info['guide'][zh+2], '',result['note'],'',
                      t('[Back to the catalogue](README.md)','[返回全部工具](README-zh.md)'), '']
        index += table(t(['Method','Level','Use'],['方法','层级','适用场景']),links)
        (DEST/file).write_text('\n'.join(lines),encoding='utf-8',newline='\n')
    (DEST/('README'+suffix)).write_text('\n'.join(index),encoding='utf-8',newline='\n')


if __name__ == '__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    definitions = catalog()
    for chinese in (False,True):
        generate(definitions,chinese)
    print('Handbook generated in both languages for', len(definitions), 'calculators.')
