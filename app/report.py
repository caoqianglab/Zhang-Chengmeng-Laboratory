"""Editable DOCX report from explicitly selected sections."""
from io import BytesIO
from docx import Document
from docx.shared import Pt, Inches,RGBColor
from docx.oxml import OxmlElement, parse_xml
from docx.opc.oxml import serialize_part_xml
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
import re,base64,struct
def clean(x):return re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]','',str(x))
def table_widths(values,n):
    """Give long numeric cells room for a sign and all their digits."""
    equal=6.55/n
    needs=[0.0]*n
    for row in values[1:]:
        if not isinstance(row,list) or len(row)!=n:
            raise ValueError('Ragged report table.')
        for j,v in enumerate(row):
            text=str(v)
            if len(text)>9 and re.fullmatch(r'[+−-]?(?:\d+\.?\d*|\.\d+)(?:[Ee][+−-]?\d+)?%?',text):
                needs[j]=max(needs[j],min(2.0,.24+(.064 if n>=5 else .071)*len(text)))
    # Share spare space only among columns whose contents still fit.
    room=[max(0,equal-max(.72,v)) for v in needs]
    grow=[max(0,v-equal) for v in needs]
    transfer=min(sum(room),sum(grow))
    if not transfer:return [equal]*n
    return [equal+transfer*(up/sum(grow)-down/sum(room)) for up,down in zip(grow,room)]

def _fangsong(doc):
    """Use the same face for all scripts, including fields and future edits."""
    face = '仿宋'
    attributes = {qn('w:' + script): face for script in ('ascii', 'hAnsi', 'eastAsia', 'cs')}
    for part in doc.part.package.parts:
        name = str(part.partname)
        if name == '/word/fontTable.xml':
            # Word's substitute font is optional. No font file is embedded.
            root = parse_xml(part.blob)
            font = OxmlElement('w:font')
            font.set(qn('w:name'), face)
            alternate = OxmlElement('w:altName')
            alternate.set(qn('w:val'), 'Zhuque Fangsong (technical preview)')
            font.append(alternate)
            root.append(font)
            part._blob = serialize_part_xml(root)
            continue
        if not re.fullmatch(r'/word/(?:document|header\d+|footer\d+|styles|stylesWithEffects|numbering)\.xml', name):
            continue
        # python-docx preserves the compatibility stylesheet as a raw part.
        raw = not hasattr(part, 'element')
        root = parse_xml(part.blob) if raw else part.element
        for element in root.iter(qn('w:style'), qn('w:r')):
            element.get_or_add_rPr()
        for properties in root.iter(qn('w:rPr')):
            fonts = properties.get_or_add_rFonts()
            # Theme references take precedence over explicit names in Word.
            fonts.attrib.clear()
            fonts.attrib.update(attributes)
        if raw:
            part._blob = serialize_part_xml(root)


def render(data,chinese=False):
    brand='张橙萌的实验室' if chinese else "Zhang Chengmeng's Laboratory"
    doc=Document()
    t=clean(data.get('title','研究记录' if chinese else 'Study record'))
    sections=data.get('sections',[])
    if not isinstance(sections,list) or not sections or len(sections)>120 or sum(len(str({k:v for k,v in sec.items() if k!='png'})) for sec in sections if isinstance(sec,dict))>1750000 or sum(1 for sec in sections if isinstance(sec,dict) and sec.get('png'))>2:raise ValueError('Choose at least one section and keep the report below 1.75 million characters.')
    meta=doc.core_properties;meta.title=t[:200];meta.author='';meta.last_modified_by='';meta.comments=''
    page=doc.sections[0];page.page_width=Inches(8.27);page.page_height=Inches(11.69)
    page.left_margin=page.right_margin=Inches(.85);page.top_margin=page.bottom_margin=Inches(.82)
    def typ(r,size=11,b=False,col='162E4B'):
        r.font.name='Times New Roman';r.font.size=Pt(size);r.bold=b;r.font.color.rgb=RGBColor.from_string(col)
        return r
    base=doc.styles['Normal'];base.font.name='Times New Roman';base.font.size=Pt(11);base.paragraph_format.space_after=Pt(6)
    def caption(line,level):
        p=doc.add_paragraph(style='Title' if level==0 else 'Heading 1')
        p.paragraph_format.keep_with_next=True;p.paragraph_format.space_before=Pt(12)
        typ(p.add_run(clean(line)),16 if level else 23,True);return p
    typ(page.header.paragraphs[0].add_run(brand+'     /     '+clean(data.get('kind','研究记录' if chinese else 'RESEARCH RECORD')).upper()),9,True,'346B90')
    f=page.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    typ(f.add_run(brand+'    ·    1.8.2       /       '),9,False,'445B76')
    num=OxmlElement('w:fldSimple');num.set(qn('w:instr'),'PAGE');f._p.append(num)
    if chinese:
        # Format the cached field value and ask Word to refresh it on open.
        num.set(qn('w:dirty'),'true')
        num.append(typ(f.add_run('1'),9,False,'445B76')._r)
    caption(t,0)
    cells=0
    for s in sections:
        if not isinstance(s,dict):raise ValueError('Check the selected sections.')
        caption(s.get('heading',''),1)
        prose=clean(s.get('text',''))
        compact=bool(s.get('rows')) and not s.get('png') and len(prose)<1100 and prose.count('\n')<14
        for para in prose.split('\n\n'):
            if para.strip():
                p=doc.add_paragraph();typ(p.add_run(para))
                if compact or (s.get('png') and len(prose)<600):p.paragraph_format.keep_with_next=True
        if s.get('png'):
            try:
                raw=base64.b64decode(s['png'],validate=True)
                w,h=struct.unpack('>II',raw[16:24])
                if not raw.startswith(b'\x89PNG\r\n\x1a\n') or w!=2580 or h>2600 or h<400 or len(raw)>1500000:raise ValueError()
                g=doc.add_picture(BytesIO(raw),width=Inches(6.45))
                if h<=1800:doc.paragraphs[-1].paragraph_format.keep_with_next=True
                g._inline.docPr.set('descr',clean(s.get('heading',''))+('区间估计。具体数值见下表。' if chinese else ' interval estimates. Numerical values follow in the table.'))
            except Exception:raise ValueError('Could not embed the interval graphic.')
        values=s.get('rows')
        if values is None or values==[]:continue
        if not isinstance(values,list) or not values or not isinstance(values[0],list) or not 1<=len(values[0])<=8:raise ValueError('Use a table with 1–8 columns.')
        n=len(values[0]);cells+=len(values)*n
        if cells>6500:raise ValueError('The report is too large. Use CSV for long tables.')
        tab=doc.add_table(rows=0,cols=n);tab.autofit=False
        widths=table_widths(values,n)
        for col,width in zip(tab.columns,widths):col.width=Inches(width)
        for j,vals in enumerate(values):
            if not isinstance(vals,list) or len(vals)!=n:raise ValueError('Ragged report table.')
            row=tab.add_row()
            if sum(len(str(v)) for v in vals)<450:row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
            if j==0:row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
            for cell,v,width in zip(row.cells,vals,widths):
                cell.width=Inches(width)
                pr=cell._tc.get_or_add_tcPr();bd=OxmlElement('w:tcBorders')
                for side in (['top','bottom'] if j==0 else ['bottom'] if j==len(values)-1 else []):
                    b=OxmlElement('w:'+side);b.set(qn('w:val'),'single');b.set(qn('w:sz'),'8' if side=='top' or j else '4');b.set(qn('w:color'),'162E4B');bd.append(b)
                pr.append(bd)
                p=cell.paragraphs[0];p.paragraph_format.space_before=Pt(3);p.paragraph_format.space_after=Pt(3)
                p.paragraph_format.keep_with_next=(j==0 or (compact and len(values)<=7 and j<len(values)-1 and len(str(values))<1150));typ(p.add_run(clean(v)),9 if n>=5 else 10,j==0)
        doc.add_paragraph().paragraph_format.space_after=Pt(0)
    if chinese:_fangsong(doc)
    b=BytesIO();doc.save(b);return b.getvalue()

