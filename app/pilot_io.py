"""Read an empty questionnaire, then build fresh, visibly synthetic pretest files.

Only the main Word body and visible Excel cell values are read. The upload is
never reopened by Office, cached, attached to a model request or redistributed.
"""
import base64
import binascii
import hashlib
from io import BytesIO
import json
import math
from pathlib import PurePosixPath
import re
import unicodedata
import zipfile
import zlib
import struct

from lxml import etree as ET


MAX_QUESTIONS = 200
MAX_RESPONSES = 200
MAX_TEXT = 65000
MAX_INPUT = 8 * 1024**2
MAX_OUT = 64 * 1024**2
MAX_ANSWERS = 4000000
MAX_TABLE_CELLS = 60000
WORD = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SHEET = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
RELS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
TYPES = ('single', 'multi', 'scale', 'text')
INVALID = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]')
BAD_PARTS = re.compile(
    r'(^|/)(vba[^/]*|activex|embeddings|externallinks|macrosheets|dialogsheets|'
    r'connections\.xml|querytables|customui|webextensions|oleobject[^/]*)(/|$)', re.I)
UNSAFE_TYPE = re.compile(r'macroEnabled|vbaProject|oleObject|activeX|externalLink|aFChunk', re.I)


def _zh(data):
    return data.get('lang') in ('zh', 'zh-CN')


def _message(zh, en, cn):
    return cn if zh else en


class _FormError(ValueError):
    pass


def _require(ok, zh, en, cn):
    if not ok:
        raise _FormError(_message(zh, en, cn))


def _text(value, zh, limit=2000):
    _require(isinstance(value, str) and len(value) <= limit and not INVALID.search(value),
             zh, 'Invalid or oversized text in the pretest.', '预试中的文字格式无效或超出长度限制。')
    return value.strip()


def _safe_xml(archive, name, zh):
    raw = archive.read(name)
    parser = ET.XMLParser(load_dtd=False, no_network=True, resolve_entities=False,
                          huge_tree=False, remove_comments=True, remove_pis=True)
    _require(b'<!DOCTYPE' not in raw.upper(), zh, 'Document type declarations are not allowed.',
             '请移除文档类型声明。')
    root = ET.fromstring(raw, parser=parser)
    _require(not root.getroottree().docinfo.doctype, zh, 'Unsupported XML declaration.',
             '不支持此 XML 声明。')
    return root


def _validate_package(archive, kind, zh):
    files = archive.infolist()
    bad_en = 'Use a regular, unencrypted DOCX or XLSX without macros, linked files or embedded objects.'
    bad_zh = '请使用不含宏、外部链接、嵌入对象或密码保护的标准 DOCX 或 XLSX 问卷。'
    _require(0 < len(files) <= 768, zh, bad_en, bad_zh)
    size, names = 0, set()
    for info in files:
        name = info.filename
        norm = name.lower()
        _require(
            name == info.orig_filename and name and norm not in names and len(name) < 512
            and not info.flag_bits & 1 and info.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
            and not name.startswith('/') and not re.search(r'[\\:%]|\.\.', name)
            and not BAD_PARTS.search(norm) and not norm.endswith(('.exe', '.js', '.vbs', '.hta')),
            zh, bad_en, bad_zh)
        size += info.file_size
        _require(size <= 32 * 1024**2 and info.file_size <= 12 * 1024**2
                 and info.file_size <= max(512000, info.compress_size * 250), zh,
                 'The Office package exceeds safe extraction limits. Use a smaller blank form.',
                 '文件解压后超出安全上限，请改用更小的空白问卷。')
        names.add(norm)
    main = 'word/document.xml' if kind == 'docx' else 'xl/workbook.xml'
    expected = 'wordprocessingml.document.main+xml' if kind == 'docx' else 'spreadsheetml.sheet.main+xml'
    _require({main, '[content_types].xml', '_rels/.rels'} <= names, zh, bad_en, bad_zh)
    types = _safe_xml(archive, '[Content_Types].xml', zh)
    _require(any(n.get('PartName') == '/' + main and n.get('ContentType', '').endswith(expected)
                 for n in types) and not any(UNSAFE_TYPE.search(n.get('ContentType', '')) for n in types),
             zh, bad_en, bad_zh)
    for f in files:
        if f.filename.lower().endswith('.rels'):
            relationships = _safe_xml(archive, f.filename, zh)
            for relation in relationships:
                target = relation.get('Target', '')
                _require(relation.get('TargetMode', 'Internal').lower() == 'internal'
                         and not UNSAFE_TYPE.search(relation.get('Type', ''))
                         and not re.search(r'[:\\]|^//', target) and len(target) <= 768,
                         zh, bad_en, bad_zh)


def _plain(s):
    return re.sub(r'[\s\u3000]+', ' ', s).strip()


def _truth(s):
    return str(s).lower() in ('1', 'true', 'on', 'yes')


def _word_rows(archive, notes, zh):
    body = _safe_xml(archive, 'word/document.xml', zh).find(WORD+'body')
    _require(body is not None, zh, 'No Word body found.', '找不到 Word 正文。')
    hidden_styles = set()
    if 'word/styles.xml' in archive.namelist():
        for style in _safe_xml(archive, 'word/styles.xml', zh).findall(WORD+'style'):
            if style.find(WORD+'rPr/'+WORD+'vanish') is not None:
                hidden_styles.add(style.get(WORD+'styleId'))
    skip = {WORD+t for t in ('del', 'moveFrom', 'drawing', 'pict', 'object', 'txbxContent', 'fldSimple')}

    def walk(node, tags):
        for part in node:
            if part.tag in tags:
                yield part
            elif part.tag in skip:
                notes.add('skipped')
            elif part.tag in {WORD+'sdt', WORD+'sdtContent', WORD+'customXml', WORD+'ins'}:
                yield from walk(part, tags)

    def paragraph(p):
        style = p.find(WORD+'pPr/'+WORD+'pStyle')
        if style is not None and style.get(WORD+'val') in hidden_styles:
            notes.add('skipped')
            return ''
        parts = []
        for run in walk(p, {WORD+'r'}):
            props = run.find(WORD+'rPr')
            if props is not None and any(
                    (e.tag in {WORD+'vanish', WORD+'webHidden', WORD+'specVanish'} and
                     _truth(e.get(WORD+'val', '1'))) or
                    (e.tag == WORD+'rStyle' and e.get(WORD+'val') in hidden_styles)
                    for e in props):
                notes.add('skipped')
                continue
            for chunk in run:
                if chunk.tag == WORD+'t':
                    parts.append(chunk.text or '')
                elif chunk.tag in {WORD+'br', WORD+'cr'}:
                    parts.append('\n')
                elif chunk.tag == WORD+'tab':
                    parts.append('\t')
                elif chunk.tag in skip or chunk.tag in {WORD+'instrText', WORD+'fldChar'}:
                    notes.add('skipped')
        return ''.join(parts)

    block = 0
    for el in walk(body, {WORD+'tbl', WORD+'p'}):
        if el.tag == WORD+'p':
            for line in paragraph(el).splitlines():
                if line.strip():
                    yield None, [line.strip()]
        else:
            block += 1
            for row in walk(el, {WORD+'tr'}):
                cells = []
                for cell in walk(row, {WORD+'tc'}):
                    lines = [paragraph(p) for p in walk(cell, {WORD+'p'})]
                    cells.append('\n'.join(v.strip() for v in lines if v.strip()))
                if any(cells):
                    yield block, cells


def _letters(x):
    col = 0
    for c in x:
        col = col*26 + ord(c) - 64
    return col


def _sheet_rows(archive, notes, zh):
    book = _safe_xml(archive, 'xl/workbook.xml', zh)
    rels = _safe_xml(archive, 'xl/_rels/workbook.xml.rels', zh)
    sheets = {r.get('Id'): r.get('Target', '') for r in rels if r.get('Type', '').endswith('/worksheet')}
    shared = []
    bad_en, bad_zh = 'Check the worksheet layout and shared cells.', '请检查工作表布局和共享单元格。'

    def string_content(si):
        return ''.join((item.text or '') if item.tag == SHEET+'t' else (item.findtext(SHEET+'t') or '')
                       for item in si if item.tag in {SHEET+'t', SHEET+'r'})

    if 'xl/sharedStrings.xml' in archive.namelist():
        strings = _safe_xml(archive, 'xl/sharedStrings.xml', zh)
        shared = [string_content(s) for s in strings.findall(SHEET+'si')]
    hidden_styles = set()
    if 'xl/styles.xml' in archive.namelist():
        styles = _safe_xml(archive, 'xl/styles.xml', zh)
        masked = {e.get('numFmtId') for e in styles.findall(SHEET+'numFmts/'+SHEET+'numFmt')
                  if e.get('formatCode', '').strip() == ';;;'}
        hidden_styles = {str(i) for i, style in enumerate(styles.findall(SHEET+'cellXfs/'+SHEET+'xf'))
                         if style.get('numFmtId') in masked}
    seen, total, expanded = set(), 0, 0
    for i, sheet in enumerate(book.findall(SHEET+'sheets/'+SHEET+'sheet')):
        if sheet.get('state', 'visible') != 'visible':
            notes.add('skipped')
            continue
        path = sheets.get(sheet.get(RELS+'id'))
        if path is None:
            notes.add('skipped')
            continue
        path = path[1:] if path.startswith('/') else 'xl/'+path
        _require(re.fullmatch(r'xl/worksheets/[^/]+\.xml', path) and path not in seen and len(seen) < 64,
                 zh, bad_en, bad_zh)
        seen.add(path)
        root = _safe_xml(archive, path, zh)
        hidden = set()
        for col in root.findall(SHEET+'cols/'+SHEET+'col'):
            if _truth(col.get('hidden', '0')) or col.get('width') == '0':
                a, b = int(col.get('min', '0')), int(col.get('max', '0'))
                hidden.update(range(max(1, a), min(256, b)+1))
        for row in root.findall(SHEET+'sheetData/'+SHEET+'row'):
            if _truth(row.get('hidden', '0')) or row.get('ht') == '0':
                notes.add('skipped')
                continue
            values = {}
            prev = 0
            for cell in row.findall(SHEET+'c'):
                total += 1
                _require(total <= MAX_TABLE_CELLS, zh, 'Use a blank form with at most 60,000 cells.',
                         '请使用不超过 60,000 个单元格的空白问卷。')
                ref = cell.get('r')
                if ref:
                    match = re.fullmatch(r'([A-Z]{1,3})\d{1,7}', ref)
                    _require(match, zh, bad_en, bad_zh)
                    pos = _letters(match[1])
                else:
                    pos = prev + 1
                prev = pos
                kind = cell.get('t', 'n')
                if pos in hidden or cell.get('s') in hidden_styles or cell.find(SHEET+'f') is not None or kind == 'e':
                    notes.add('skipped')
                    continue
                if kind == 'inlineStr':
                    si = cell.find(SHEET+'is')
                    val = string_content(si) if si is not None else ''
                else:
                    val = cell.findtext(SHEET+'v') or ''
                    if kind == 's' and val:
                        _require(val.isdecimal() and int(val) < len(shared), zh, bad_en, bad_zh)
                        val = shared[int(val)]
                expanded += len(val)
                _require(expanded <= 2*1024**2 and len(val) <= 32767, zh, bad_en, bad_zh)
                if val.strip():
                    _require(1 <= pos <= 256 and pos not in values, zh, bad_en, bad_zh)
                    values[pos] = val.strip()
            if values:
                yield i+1, [values.get(j, '') for j in range(1, max(values)+1)]
    if len(seen) > 1:
        notes.add('sheets')


_STEM = re.compile(r'^\s*(?:第\s*\d{1,3}\s*题[\s:：.、）)]*|(?:Q|Item)\s*\d{1,3}(?!\d)[\s:：.、）)]*|'
                   r'\d{1,3}[、:：)）]|\d{1,3}[.．](?!\d)|[(（]\d{1,3}[)）])\s*', re.I)
# Dotted abbreviations ("e.g.", "U.S.", "M.D.") are not choice markers.
_LETTER = re.compile(r'(?<![a-zA-Z0-9])(?<![A-Za-z]\.)(?:[(（][A-Za-z][)）]|'
                     r'[A-Za-z](?:[、．)）:：]|\.(?![A-Za-z]\.)))\s*')
_NUM_LABEL = re.compile(r'(?<!\w)(\d{1,2})[.．、)）:：](?!\d)\s*')
_PAIR = re.compile(r'(?:是\s*[/、]\s*否|yes\s*/\s*no)(?:\s*[/、]\s*[^/、]+)*$', re.I)
_BOX = re.compile(r'(?:[□☐○◯●◉▫①-⑳]|[\[（(]\s*[\]）)])\s*')
_HEADING = re.compile(r'^(?:section\s+\w+|part\s+\w+|(?:[一二三四五六七八九十]+[、.]|第.{1,4}(?:部分|节|章))|'
                      r'说明[:：]|填[答写]说明|答题说明|注意事项|instructions?\b|directions?\b|'
                      r'please (?:read|complete|respond to)|感谢您|本(?:次调查|问卷)|本调查|问卷说明)', re.I)
_TITLE = re.compile(r'(?:问卷|调查表|量表|调查问卷|问卷调查|questionnaire|survey|scale)(?:\s*[（(][^()]*[）)])?$', re.I)
_KIND = re.compile(r'[(（【\[]\s*(多选(?:题)?|可多选|单选(?:题)?|量表(?:题)?|填空(?:题)?|简答(?:题)?|'
                   r'开放(?:题)?|(?:multi|single)[ -]?(?:choice|select)|select all that apply|scale|text)\s*[)）】\]]', re.I)
_NUMBER = re.compile(r'^\s*(?:Q\s*)?\d{1,4}[.、）)]?\s*$', re.I)
_PROMPT = re.compile(r'^(?:请(?:问|描述|选择|填写|说明|评价|分享|写出)|你|您|是否|过去|如果|若|我|'
                     r'how |where |why |which |who |what |when |would |is |do |did |are |have |describe |'
                     r'rate |please |i |my )', re.I)
_SKIP = re.compile(r'^(?:作答|答案|回答|请作答|请在此填写|answer|response)\s*[:：]?\s*[_＿.… ]*$', re.I)
_COLUMNS = {
    'prompt': ('prompt', 'stem', 'item', 'question', 'itemtext', 'questiontext', 'wording', 'statement',
               '题干', '题项', '问项', '条目', '条目内容', '问题', '题目', '题目内容', '陈述', '问题描述',
               '问卷题目', '题干内容', '项目', '内容', '问题内容'),
    'number': ('number', 'no', 'id', 'itemid', 'questionid', 'qid', 'index', 'itemno', '题号', '编号', '序号', '题目编号'),
    'options': ('选项', '选项内容', '备选项', '答案选项', '可选答案', 'options', 'choices', 'responseoptions',
                'allowedvalues', 'values', 'answers', '选项json', '量表范围', 'range'),
    'kind': ('题型', '问题类型', '类型', 'kind', 'type', 'format', 'questiontype', 'responsetype', 'itemtype'),
    'exclude': ('answer', 'response', 'result', 'participant', 'respondent', 'notes', 'note', 'comment', 'comments',
                'score', 'name', '填写', '答复', '填写答案', '作答', '回答', '答案', '结果', '得分', '备注', '跳题逻辑',
                '姓名', '测量目的', '说明', '题目说明', '允许自行描述', '可选答', '拒答选项', '敏感问题', '提问目的')
}


def _header(s):
    stripped = re.sub(r'[\s。.（）():：\-_]+', '', s).lower()
    for name, labels in _COLUMNS.items():
        if stripped in labels:
            return name
    if stripped in ('option', 'choice', '选项文字', '选项标签') or re.fullmatch(
            r'(?:option|choice|选项|备选项|选项内容)?[a-z]|(?:option|choice|选项|备选项)\d{1,2}', stripped):
        return 'choice'
    return ''


def _kind(s):
    val = _plain(s).lower()
    if re.search(r'多选|multi(?:ple)?(?:[\s-]?(?:select|choice))?|select all|check all', val):
        return 'multi'
    if re.search(r'量表|量尺|评分|打分|scale|rating|likert', val):
        return 'scale'
    if re.search(r'单选|单项|single|select one|radio', val):
        return 'single'
    if re.search(r'填空|开放|简答|问答|文本|open[\s-]?ended|free[\s-]?text|text', val):
        return 'text'
    return ''


def _range(text):
    bounds = re.search(r'(?<![\d.])(\d{1,2})\s*(?:[-–—~～至到]|\bto\b)\s*(\d{1,2})(?!\d)', text, re.I)
    if bounds:
        lo, hi = int(bounds[1]), int(bounds[2])
        if 1 <= abs(hi-lo) < 50:
            step = 1 if hi > lo else -1
            return [str(i) for i in range(lo, hi+step, step)]
    return []


def _split_options(raw):
    if raw.startswith('[') and raw.endswith(']'):
        try:
            values = json.loads(raw)
            if isinstance(values, list) and all(isinstance(x, (str, int, float)) for x in values):
                return [str(x).strip() for x in values if str(x).strip()]
        except (ValueError, TypeError, RecursionError):
            pass
    labels = list(_NUM_LABEL.finditer(raw))
    if len(labels) >= 2 and labels[0].start() == 0 and _numeric([s[1] for s in labels]):
        return _trim_pieces(raw[left.end():right.start() if right else len(raw)]
                            for left, right in zip(labels, labels[1:]+[None]))
    if _BOX.search(raw):
        pieces = _BOX.split(raw)
    elif '|' in raw or '｜' in raw:
        # An explicit field separator takes precedence over punctuation inside
        # a choice, e.g. "Housemate; friend | Other, please specify".
        pieces = re.split(r'[|｜]', raw)
    elif _LETTER.match(raw) or len(_LETTER.findall(raw)) > 1:
        pieces = _LETTER.split(raw)
    elif re.fullmatch(r'\s*\d{1,2}\s*(?:[-–—~～至到]|\bto\b)\s*\d{1,2}\s*', raw, re.I) and _range(raw):
        return _range(raw)
    elif re.fullmatch(r'\s*\d+(?:\s+\d+){1,49}\s*', raw):
        pieces = raw.split()
    else:
        pieces = re.split(r'(?:[\n\r;；|｜、]+|\s+/\s+)', raw)
        if len(pieces) == 1:
            pieces = re.split(r'[,，]', raw)
        if len(pieces) == 1:
            # Keep the common N/A category intact when using slash separators.
            pieces = re.split(r'(?<!\bN)/|/(?!A\b)', raw, flags=re.I)
    return _trim_pieces(pieces)


def _trim_pieces(pieces):
    cleaned = []
    for value in pieces:
        s = value.strip(' \t\n\r|｜；;、')
        marker = _LETTER.match(s)
        if marker:
            s = s[marker.end():].strip()
        if s:
            cleaned.append(s)
    return cleaned


def _numeric(options):
    if not (2 <= len(options) <= 50 and all(re.fullmatch(r'\d{1,3}', s) for s in options)):
        return False
    vals = [int(s) for s in options]
    step = vals[1]-vals[0]
    return abs(step) == 1 and all(b == a+step for a, b in zip(vals, vals[1:]))


def _type_and_options(text, options, hint):
    tag = _KIND.search(text)
    kind = _kind(hint) or (_kind(tag[1]) if tag else '')
    if not kind and re.search(r'多选|选择所有|select all|check all', text, re.I):
        kind = 'multi'
    if not kind and re.search(r'(?:请.{0,8}(?:打分|评分)|\b(?:likert|scale of|rate from)\b)', text, re.I):
        kind = 'scale'
    if not kind and _range(text) and re.search(
            r'\bscale\b|\b(?:score|rate)\b|(?:量表|评分|打分)|[（(]\s*\d{1,2}\s*(?:[-–—~～至到]|\bto\b)\s*\d{1,2}\s*(?:分|级)?[）)]',
            text, re.I):
        kind = 'scale'
    if not options and kind == 'scale':
        options = _range(hint) or _range(text)
    if not kind and _numeric(options):
        kind = 'scale'
    return kind or ('single' if options else 'text'), options


def _interpret(rows, notes, zh):
    questions = []
    pending = None
    current = None
    header = None
    pending_id = ''
    cells = 0
    total_text = 0

    def push(text, options, hint=''):
        nonlocal total_text
        text = _plain(_STEM.sub('', text))
        if not text or _SKIP.fullmatch(text) or not re.search(r'\w', text):
            notes.add('review')
            return
        options = [_plain(x) for x in options if x.strip()]
        kind, options = _type_and_options(text, options, hint)
        _require(len(options) <= 50 and all(len(x) <= 240 for x in options), zh,
                 'Use at most 50 choices per item and at most 240 characters per choice.',
                 '每题至多 50 个选项，每个选项至多 240 个字符。')
        _require(len(text) <= 1200 and len(questions) < MAX_QUESTIONS, zh,
                 'Use up to 200 questions of at most 1,200 characters each.',
                 '一次最多导入 200 道题，每题至多 1,200 个字符。')
        total_text += len(text) + sum(map(len, options))
        _require(total_text <= MAX_TEXT, zh, 'Questions and choices exceed 65,000 characters.',
                 '题目与选项总长度超过 65,000 个字符。')
        if len(set(options)) != len(options) or (kind != 'text' and len(options) < 2):
            notes.add('choices')
        questions.append(dict(id='Q'+str(len(questions)+1), text=text, type=kind, options=options))

    def flush():
        nonlocal pending, pending_id
        if pending is not None:
            push(*pending)
            pending = None
        pending_id = ''

    def line(raw):
        nonlocal pending
        text = raw.strip()
        if not text or _SKIP.fullmatch(text) or not re.search(r'\w', text):
            return
        if pending and (_BOX.match(text) or _LETTER.match(text)):
            pending[1].extend(_split_options(text))
            return
        if pending and re.match(r'^(?:选项|choices?|options?)\s*[:：]', text, re.I):
            pending[1].extend(_split_options(re.split(r'[:：]', text, maxsplit=1)[1]))
            return
        if pending and re.fullmatch(r'(?:\d+\s+){1,49}\d+\s*', text):
            pending[1].extend(text.split())
            return
        if pending and _PAIR.fullmatch(text):
            pending[1].extend(_split_options(text))
            return
        if pending and _NUM_LABEL.match(text) and len(_NUM_LABEL.findall(text)) > 1:
            opts = _split_options(text)
            if len(opts) > 1:
                pending[1].extend(opts)
                notes.add('review')
                return
        marker = _STEM.match(text)
        if not marker and (_HEADING.match(text) or _TITLE.search(text) or _NUMBER.match(text)):
            flush()
            notes.add('review')
            return
        flush()
        prompt = _STEM.sub('', text)
        splitter = _BOX.search(prompt)
        if not splitter and len(_LETTER.findall(prompt)) > 1:
            splitter = _LETTER.search(prompt)
        opts = []
        if splitter and splitter.start():
            opts = _split_options(prompt[splitter.start():])
            prompt = prompt[:splitter.start()].strip()
        elif re.search(r'[\t?？:：]', prompt):
            parts = re.split(r'(?<=[?？])|[\t:：]', prompt, maxsplit=1)
            if len(parts) == 2 and parts[1].strip():
                candidate = parts[1].strip()
                if (re.search(r'[|｜;；\t]', candidate) or _PAIR.fullmatch(candidate) or
                        re.fullmatch(r'(?:\d+\s+){1,49}\d+', candidate)):
                    opts = _split_options(candidate.replace('\t', '|'))
                    prompt = parts[0]
        if not marker and not (opts or _PROMPT.match(prompt) or re.search(r'[?？_＿]', prompt) or _KIND.search(prompt)):
            notes.add('review')
        pending = [prompt, opts]

    for group, row in rows:
        _require(sum(map(len, row)) <= 131072, zh, 'Shorten long paragraphs or table rows.',
                 '请缩短过长的段落或表格行。')
        cells += len(row)
        _require(cells <= MAX_TABLE_CELLS, zh, 'Use a smaller questionnaire with fewer cells.',
                 '请减少问卷中的单元格数量。')
        if group != current:
            flush()
            header = None
            current = group
        if group is None:
            line(row[0])
            continue
        keys = [_header(cell) for cell in row]
        if 'prompt' in keys and (len(row) == 1 or
                any(k in keys for k in ('number', 'kind', 'options', 'choice', 'exclude')) or
                len([x for x in row if x.strip()]) >= 3):
            flush()
            if keys.count('prompt') > 1:
                # In bilingual codebooks "Item | Question | Type" and
                # "题目 | 内容 | 选项" can both use the first label as an ID.
                order = ('questiontext', 'itemtext', '题干', '问题内容', '题目内容', '条目内容',
                         '题干内容', 'statement', 'prompt', 'question', '问题', '内容', '题目', 'item')
                candidates = [j for j, k in enumerate(keys) if k == 'prompt']
                preferred = min(candidates, key=lambda j: next((i for i, s in enumerate(order)
                                if _plain(row[j]).lower().replace(' ', '') == s), len(order)))
                for j in candidates:
                    if j != preferred:
                        keys[j] = 'number' if 'number' not in keys else 'exclude'
                notes.add('review')
            header = (keys, row[:])
            continue
        if header:
            keys, labels = header
            idx = keys.index('prompt')
            code = row[keys.index('number')].strip() if 'number' in keys and keys.index('number') < len(row) else ''
            hint = row[keys.index('kind')] if 'kind' in keys and keys.index('kind') < len(row) else ''
            opts = []
            for k, val in zip(keys, row):
                if k == 'options' and val:
                    opts.extend(_split_options(val))
                elif k == 'choice' and val:
                    opts.append(val)
            raw = row[idx].strip().splitlines() if len(row) > idx else []
            same_code = not code or (pending_id and pending_id == code)
            matching = pending and same_code and (not hint or pending[2] == hint)
            if not raw:
                # A vertically merged question cell may continue into several
                # option rows. Never append a new item code to its predecessor.
                if opts and matching:
                    pending[1].extend(opts)
                notes.add('review')
                continue
            if not opts and 'options' not in keys and 'choice' not in keys:
                matrix = [s for k, s in zip(keys, labels) if not k and s]
                if len(matrix) >= 2:
                    opts = matrix
                    notes.add('matrix')
            if (len(raw) > 1 and not opts and _kind(hint) != 'text'
                    and all(_BOX.match(s.strip()) or _LETTER.match(s.strip()) or
                            _PAIR.fullmatch(s.strip()) for s in raw[1:])):
                for s in raw[1:]:
                    opts.extend(_split_options(s.strip()))
                raw = raw[:1]
            stem = _plain(' '.join(raw))
            if (matching and pending[0] == stem and len(opts) == 1 and opts[0] not in pending[1]
                    and ('choice' in keys or 'options' in keys)):
                pending[1].extend(opts)
                notes.add('review')
            else:
                flush()
                pending = [stem, opts, hint]
                pending_id = code
            continue
        values = [cell for cell in row if cell.strip()]
        if len(values) > 1 and all(re.match(r'^\s*Q\s*\d{1,3}(?:[\s:：.、）)]|\D)', v, re.I)
                                  and _STEM.sub('', v).strip() for v in values):
            flush()
            for v in values:
                line(v)
            flush()
            notes.add('review')
            continue
        if len(values) > 1 and _NUMBER.match(values[0]) and not _numeric(values):
            values = values[1:]
        if len(values) == 1:
            for part in values[0].splitlines():
                line(part)
            continue
        if len(values) >= 2 and not header and row[0] == '':
            flush()
            header = (['prompt']+['']*(len(row)-1), row[:])
            notes.add('matrix')
            continue
        if pending and (_numeric(values) or all(_BOX.match(o) or _LETTER.match(o) for o in values)):
            pending[1].extend(_split_options('|'.join(values)) if not _numeric(values) else values)
            continue
        flush()
        if values:
            stem, choices = values[0], values[1:]
            hint = ''
            if choices and _kind(choices[0]):
                hint = choices.pop(0)
            opts = _split_options(choices[0]) if len(choices) == 1 else choices
            pending = [stem, opts, hint]
            notes.add('review')
    flush()
    return questions


def parse(data):
    """Extract candidate questions for explicit inspection and editing in the UI."""
    if not isinstance(data, dict):
        raise ValueError('Choose a DOCX or XLSX questionnaire.')
    zh = _zh(data)
    suffix = PurePosixPath(str(data.get('name', ''))).suffix.lower()
    _require(suffix in ('.docx', '.xlsx'), zh, 'Choose a DOCX or XLSX questionnaire.',
             '请选择 DOCX 或 XLSX 格式的问卷。')
    encoded = data.get('file')
    _require(isinstance(encoded, str) and 0 < len(encoded) <= 4*((MAX_INPUT+2)//3), zh,
             'Use a blank questionnaire up to 8 MiB.', '请使用不超过 8 MiB 的空白问卷。')
    kind = suffix[1:]
    notes = set()
    try:
        raw = base64.b64decode(encoded, validate=True)
        _require(len(raw) <= MAX_INPUT and raw.startswith(b'PK\x03\x04'), zh,
                 'Use a standard DOCX or XLSX file of at most 8 MiB.', '请使用不超过 8 MiB 的标准 DOCX 或 XLSX 文件。')
        with zipfile.ZipFile(BytesIO(raw)) as archive:
            _validate_package(archive, kind, zh)
            rows = (_word_rows if kind == 'docx' else _sheet_rows)(archive, notes, zh)
            questions = _interpret(rows, notes, zh)
    except _FormError:
        raise
    except (zipfile.BadZipFile, zipfile.LargeZipFile, OSError, RuntimeError, LookupError, TypeError,
            OverflowError, ET.XMLSyntaxError, ValueError, binascii.Error, EOFError, NotImplementedError,
            struct.error, zlib.error):
        raise ValueError(_message(zh, 'Unreadable Office file. Check the format and remove password protection.',
                                  '无法读取 Office 文件，请核对格式并移除密码保护。')) from None
    _require(questions, zh, 'No questions found. Use numbered prompts or a Question column.',
             '未识别出题目，请为题目编号或使用“题目”列。')
    labels = {
        'review': ('Check unnumbered text, headings and table columns before running.',
                   '运行前请核对未编号文字、标题和表格列。'),
        'choices': ('Check repeated or missing choices.', '请检查是否存在选项重复或缺失。'),
        'matrix': ('Check the response scale inferred from the table headings.',
                   '请核对根据表头识别的应答量表。'),
        'skipped': ('Hidden or unsupported content and formulas were skipped.',
                    '已跳过隐藏内容、不支持的对象或公式。'),
        'sheets': ('Visible worksheets were combined in workbook order.', '已按工作簿中的顺序合并可见工作表。')
    }
    return {'format': kind, 'questions': questions,
            'warnings': [_message(zh, *labels[k]) for k in sorted(notes)]}



def _validated_export(data):
    """Rebuild a new, bounded data model. Never copy through uploaded parts or arbitrary fields."""
    if not isinstance(data, dict):
        raise ValueError('Expected a pretest.')
    zh = _zh(data)
    msg = ('Check the item codes, choices and simulated responses.', '请检查题目编号、选项和模拟答卷。')
    items, responses = data.get('questions'), data.get('responses')
    _require(data.get('format') in ('docx', 'xlsx') and isinstance(items, list)
             and 1 <= len(items) <= MAX_QUESTIONS and isinstance(responses, list)
             and 1 <= len(responses) <= MAX_RESPONSES, zh, *msg)
    forms, qs = [], []
    answer_index = {}
    codes, profiles = set(), set()
    total, answers_total = 0, 0
    for item in items:
        _require(isinstance(item, dict), zh, *msg)
        code = _text(item.get('id'), zh, 5)
        stem = _text(item.get('text'), zh, 1200)
        opts = item.get('options', [])
        kind = item.get('type')
        _require(re.fullmatch(r'Q[1-9]\d{0,2}', code) and code not in codes and stem and
                 isinstance(opts, list) and len(opts) <= 50 and kind in TYPES, zh, *msg)
        opts = [_text(v, zh, 240) for v in opts]
        _require(all(opts) and len(opts) == len(set(opts)) and (kind == 'text' or len(opts) >= 2),
                 zh, *msg)
        codes.add(code)
        total += len(stem) + sum(map(len, opts))
        _require(total <= MAX_TEXT, zh, *msg)
        qs.append(dict(id=code, text=stem, options=opts, type=kind,
                       construct=_text(item.get('construct', ''), zh, 128),
                       reverse=item.get('reverse') is True, rotate=item.get('rotate') is True))
    positions = {q['id']: {label: i for i, label in enumerate(q['options'], 1)} for q in qs}
    for response in responses:
        _require(isinstance(response, dict), zh, *msg)
        profile = _text(response.get('id'), zh, 4)
        answers = response.get('answers')
        _require(re.fullmatch(r'P[0-9]{3}', profile) and 1 <= int(profile[1:]) <= MAX_RESPONSES
                 and profile not in profiles and isinstance(answers, dict) and answers.keys() == codes,
                 zh, *msg)
        profiles.add(profile)
        values = []
        check = answer_index[profile] = {'blankItems': [], 'positions': {}, 'answerSHA256': {}}
        for q in qs:
            qid = q['id']
            value = answers[qid]
            lookup = positions[qid]
            if isinstance(value, list):
                _require(q['type'] == 'multi' and len(value) <= 50, zh, *msg)
                parts = [_text(v, zh, 240) for v in value]
            else:
                if type(value) in (int, float):
                    _require(abs(value) <= 1e100, zh, *msg)
                    value = str(value)
                text = '' if value is None else _text(value, zh, 12100 if q['type'] == 'multi' else 2000)
                parts = [text] if text else []
                if q['type'] == 'multi' and text and text not in lookup:
                    parts = [s.strip() for s in re.split('[;；]', text)]
            if not parts:
                check['blankItems'].append(qid)
                normalized = None
                text = ''
            elif q['type'] == 'text':
                normalized = text
            else:
                _require(len(set(parts)) == len(parts) and all(s in lookup for s in parts), zh, *msg)
                check['positions'][qid] = [lookup[s] for s in parts]
                # Retain the returned order and boundaries, even when a label
                # contains the same punctuation as the human-readable separator.
                normalized = parts if q['type'] == 'multi' else parts[0]
                text = ('；' if zh else '; ').join(parts)
            canonical = json.dumps([profile, qid, normalized], ensure_ascii=False, separators=(',', ':'))
            check['answerSHA256'][qid] = hashlib.sha256(canonical.encode('utf-8')).hexdigest()
            answers_total += sum(map(len, parts)) + max(0, len(parts)-1)
            _require(answers_total <= MAX_ANSWERS, zh, 'Export up to four million answer characters at a time.',
                     '一次导出最多 400 万个作答字符。')
            values.append(text)
        forms.append((profile, _text(response.get('label', ''), zh, 256), values))
    return zh, data['format'], qs, forms, answer_index


def _notice(zh):
    return _message(zh, 'SYNTHETIC PRETEST   /   No human respondents   /   No population inference',
                    '合成模拟预试   /   非真人作答   /   不可作为人群研究证据')


def _tag(zh):
    return _message(zh, 'SYNTHETIC', '模拟')


def _docx_writer(qs, zh):
    """One fresh template, distinct marked answer runs for each fictional profile."""
    from docx import Document
    from docx.shared import Pt, Mm, RGBColor
    doc = Document()
    doc.core_properties.author = 'ZCL'
    doc.core_properties.title = _notice(zh)
    doc.core_properties.comments = ''
    section = doc.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.top_margin, section.bottom_margin = Mm(24), Mm(21)
    section.left_margin, section.right_margin = Mm(23), Mm(23)
    section.header_distance, section.footer_distance = Mm(10), Mm(10)
    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(11.5)
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.line_spacing = 1.18
    normal.paragraph_format.widow_control = True

    def run(p, s, size=11.5, bold=False, color='102E46'):
        r = p.add_run(s)
        r.bold = bold
        r.font.size = Pt(size)
        r.font.name = 'Times New Roman'
        r.font.color.rgb = RGBColor.from_string(color)
        return r

    run(section.header.paragraphs[0], _notice(zh), 10.5, True, '833651')
    footer = section.footer.paragraphs[0]
    foot = run(footer, '', 10, True)
    run(footer, _message(zh, '    /    Simulated questionnaire    ·    Zhang Chengmeng’s Laboratory',
                         '    /    模拟问卷    ·    张橙萌的实验室'), 10)
    heading = doc.add_paragraph()
    heading.paragraph_format.keep_with_next = True
    title = run(heading, '', 19, True)
    sub = run(doc.add_paragraph(), '', 12, True, '165876')
    answer_runs = []
    for q in qs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.keep_with_next = True
        run(p, _tag(zh)+'   ·   '+q['id']+'     ', 10, True, '165876')
        run(p, q['text'], 12, True)
        if q['options']:
            p = doc.add_paragraph()
            if sum(map(len, q['options'])) < 350:
                p.paragraph_format.keep_with_next = True
            run(p, _message(zh, 'Options     ', '选项     '), 10.5, True)
            run(p, '   /   '.join(q['options']), 10.5)
        p = doc.add_paragraph()
        run(p, _message(zh, 'Simulated answer     ', '模拟作答     '), 11, True, '833651')
        answer_runs.append(run(p, ''))
    if zh:
        from report import _fangsong
        _fangsong(doc)

    def writer(form):
        profile, label, values = form
        foot.text = _tag(zh)+'  '+profile
        title.text = _message(zh, 'Synthetic profile   ', '模拟角色   ')+profile
        sub.text = label or _message(zh, 'Questionnaire pretest', '问卷预试')
        for r, value in zip(answer_runs, values):
            r.text = value or _message(zh, '[Blank]', '【空白】')
        out = BytesIO()
        doc.save(out)
        return out.getvalue()
    return writer


def _width(s):
    return sum(2 if unicodedata.east_asian_width(c) in ('W', 'F', 'A') else 1 for c in s)


def _lines(value, width):
    if not isinstance(value, str):
        return 1
    return sum(max(1, math.ceil(_width(line)/max(8, width*.84-2))) for line in value.split('\n'))


def _parts(value, width):
    """Keep long text readable within Excel's 409-point row-height ceiling."""
    if not isinstance(value, str) or _lines(value, width) <= 16:
        return [value]
    # The summary retains the exact unwrapped cell value. Page-like continuation
    # rows are for reading in the individual forms and the extended view.
    text = re.sub(r'\n{3,}', '\n\n', value)
    chunks, start, line, pos = [], 0, 1, 0
    for i, char in enumerate(text):
        units = 2 if unicodedata.east_asian_width(char) in ('W', 'F', 'A') else 1
        if char == '\n' or pos+units > max(8, width*.72-2):
            line += 1
            pos = 0
        if line > 15:
            chunks.append(text[start:i])
            start, line = i, 1
        if char != '\n':
            pos += units
    if start < len(text):
        chunks.append(text[start:])
    return chunks


class _Book:
    """New Excel workbooks only. Untrusted text is always literal, never a formula."""
    def __init__(self, zh):
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        self.zh = zh
        self.wb = Workbook()
        self.wb.remove(self.wb.active)
        self.wb.properties.creator = 'ZCL'
        self.wb.properties.title = _notice(zh)
        font = '仿宋' if zh else 'Times New Roman'
        self.styles = {}
        for key, size, bold, fg, bg in (
            ('title', 13, True, '143147', 'C8E8F5'), ('mark', 11, True, '68203D', 'F9E1E8'),
            ('note', 11, False, '182D41', 'F1F6FA'), ('head', 11, True, 'FFFFFF', '214660'),
            ('odd', 11, False, '142837', 'FFFFFF'), ('even', 11, False, '142837', 'F0F8FC')):
            self.styles[key] = (Font(name=font, size=size, bold=bold, color=fg),
                                PatternFill('solid', fgColor=bg))
        self.align = Alignment(wrap_text=True, vertical='center')
        self.cache = {}
        self.continuations = []

    def _put(self, ws, row, col, value, style):
        if value is not None and type(value) not in (float, int, bool):
            _text(value, self.zh, 32767)
        if type(value) in (float, int):
            _require(abs(value) <= 1e300, self.zh, 'Invalid numeric value.', '数值无效。')
            # Excel cannot safely represent more than 15 significant decimal
            # digits. Preserve the source representation rather than rounding.
            if ((type(value) is int and abs(value) >= 10**15) or
                    (type(value) is float and (float(format(value, '.15g')) != value or 0 < abs(value) < 2.23e-308))):
                value = str(value)
        cell = ws.cell(row, col, value)
        if isinstance(value, str):
            cell.data_type = 's'
        if style in self.cache:
            cell._style = self.cache[style]
        else:
            cell.font, cell.fill = self.styles[style]
            cell.alignment = self.align
            self.cache[style] = cell._style
        return cell

    def table(self, name, title, note, columns, rows, widths=None):
        from openpyxl.utils import get_column_letter
        n = len(columns)
        _require(1 <= n <= 64, self.zh, 'Invalid worksheet width.', '工作表列数无效。')
        if widths is None:
            widths = [min(54, max(16, max(_width(str(r[i])) for r in [columns]+rows[:150])+5))
                      for i in range(n)]
            if sum(widths) < 84:
                widths[-1] += 84-sum(widths)
        ws = self.wb.create_sheet(name)
        ws.sheet_view.showGridLines = False
        ws.freeze_panes = 'B5'
        ws.page_setup.orientation = 'landscape'
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth = 1 if sum(widths) <= 180 else 0
        ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_title_rows = '1:4'
        ws.print_title_cols = 'A:A'
        ws.oddHeader.center.text = _notice(self.zh)
        ws.oddHeader.center.font = ('仿宋' if self.zh else 'Times New Roman')+',Bold'
        for k, width in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(k)].width = width
        for j, (val, style) in enumerate(((_notice(self.zh), 'mark'), (title, 'title'), (note, 'note')), 1):
            if n > 1:
                ws.merge_cells(start_row=j, end_row=j, start_column=1, end_column=n)
            self._put(ws, j, 1, val, style)
            ws.row_dimensions[j].height = min(405, 14 + 20*_lines(val, sum(widths)*.9))
        for i, col in enumerate(columns, 1):
            self._put(ws, 4, i, col, 'head')
        ws.row_dimensions[4].height = min(405, 10+18*max(_lines(c, w) for c, w in zip(columns, widths)))
        count = 4
        for row in rows:
            count += 1
            _require(len(row) == n and count <= 50004, self.zh,
                     'Invalid summary dimensions.', '汇总表维度无效。')
            line_counts = [_lines(v, w) for v, w in zip(row, widths)]
            for k, value in enumerate(row, 1):
                self._put(ws, count, k, value, 'odd' if count%2 else 'even')
                if line_counts[k-1] > 20:
                    self.continuations.append((name, get_column_letter(k)+str(count), value))
            ws.row_dimensions[count].height = min(405, 8+18*max(line_counts))
        if count > 4:
            ws.auto_filter.ref = 'A4:'+get_column_letter(n)+str(count)
        return ws

    def finish(self):
        if self.continuations:
            t = lambda en, cn: _message(self.zh, en, cn)
            expanded = []
            for name, ref, value in self.continuations:
                parts = _parts(value, 94)
                expanded.extend([name, ref, f'{i}/{len(parts)}', piece] for i, piece in enumerate(parts, 1))
            for start in range(0, len(expanded), 50000):
                suffix = ' '+str(start//50000+1) if start else ''
                self.table(t('Long text', '长文本')+suffix, t('Full text in reading order', '长文本分段阅读'),
                           t('The source cells contain each full value. Long entries are repeated here in parts.',
                             '原单元格保留完整内容，下方按顺序分段显示长文本。'),
                           t(['Sheet', 'Cell', 'Part', 'Text'], ['工作表', '单元格', '分段', '文字']),
                           expanded[start:start+50000], [21, 15, 12, 94])
        out = BytesIO()
        self.wb.save(out)
        self.wb.close()
        return out.getvalue()


def _xlsx_writer(qs, zh):
    t = lambda en, cn: _message(zh, en, cn)
    tag = _tag(zh)
    def writer(form):
        profile, label, values = form
        wb = _Book(zh)
        rows = []

        def field(key, name, value):
            pieces = _parts(value, 84)
            for index, piece in enumerate(pieces, 1):
                suffix = f'  {index}/{len(pieces)}' if len(pieces) > 1 else ''
                rows.append([key, name+suffix, piece])

        for q, value in zip(qs, values):
            key = tag+' · '+q['id']
            field(key, t('Question', '题目'), q['text'])
            if q['options']:
                field(key, t('Choices', '选项'), '  /  '.join(q['options']))
            field(key, t('Simulated answer', '模拟作答'), value or t('[Blank]', '【空白】'))
        wb.table(t('Synthetic', '模拟答卷'), t('Synthetic profile   ', '模拟角色   ')+profile,
                 label or t('Questionnaire pretest', '问卷预试'),
                 t(['Item', 'Field', 'Content'], ['题号', '字段', '内容']), rows, [24, 23, 84])
        return wb.finish()
    return writer



def _audit_rows(audit, zh):
    def walk(path, v, depth):
        _require(depth < 12, zh, 'The audit record is too deeply nested.', '审计记录嵌套过深。')
        if isinstance(v, dict) and v:
            for key, value in v.items():
                key = _text(key, zh, 512)
                _require(not re.search(r'api[-_ ]?key|password|authorization|credential|secret|access[-_ ]?token',
                                       key, re.I), zh, 'Remove credentials from audit fields.', '请从审计字段中移除凭据。')
                yield from walk(path+[key], value, depth+1)
        elif isinstance(v, list) and v:
            if all(type(x) in (float, str, int, bool) for x in v) and sum(len(str(x)) for x in v) < 900:
                yield ['  /  '.join(path), ' · '.join(map(str, v))]
            else:
                for idx, value in enumerate(v, 1):
                    yield from walk(path+[str(idx)], value, depth+1)
        elif path:
            yield ['  /  '.join(path), str(v) if type(v) in (dict, list) else v]
    return list(walk([], audit, 0))


def _summary_book(summary, qs, forms, answer_index, zh):
    t = lambda en, cn: _message(zh, en, cn)
    tag = _tag(zh)
    wb = _Book(zh)
    intro = [[t('Profiles', '模拟角色数'), len(forms)], [t('Items', '题目数'), len(qs)]]
    intro += [[t('Reading guide', '说明')+' '+str(i), note]
              for i, note in enumerate(summary['notes'], 1)]
    intro += [['S'+str(i).zfill(2), section['title']] for i, section in enumerate(summary['sections'], 1)]
    wb.table(t('Overview', '总览'), t('Simulated questionnaire pretest', '合成问卷预试'),
             t('Use these outputs to review the questionnaire. They cannot establish reliability, '
               'validity or prevalence in people.',
               '可用于检查问卷设计。模拟作答不能证明真实人群中的信度、效度或发生比例。'),
             t(['Field', 'Value'], ['字段', '内容']), intro, [25, 91])
    if summary['audit']:
        wb.table(t('Audit', '审计'), t('Simulation settings', '模拟设置'), _notice(zh),
                 t(['Field', 'Value'], ['字段', '内容']), _audit_rows(summary['audit'], zh), [40, 90])
    kinds = dict(zip(TYPES, t(['Single choice', 'Multiple choice', 'Ordinal', 'Text'],
                               ['单选', '多选', '量表', '文本'])))
    wb.table(t('Items', '题目'), t('Questionnaire codebook', '问卷编码手册'),
             t('See the Choices sheet for the exact order used for scoring.',
               '请在选项表中核对用于计分的选项顺序。'),
             t(['Item', 'Type', 'Construct', 'Reverse', 'Question'], ['题号', '类型', '构念', '反向计分', '题目']),
             [[q['id'], kinds[q['type']], q['construct'],
               t('Yes', '是') if q['reverse'] else t('No', '否'), q['text']] for q in qs],
             [13, 22, 23, 14, 72])
    wb.table(t('Choices', '选项'), t('Ordered choices', '选项顺序'), _notice(zh),
             t(['Item', 'Position', 'Choice'], ['题号', '顺序', '选项']),
             [[q['id'], k, opt] for q in qs for k, opt in enumerate(q['options'], 1)], [18, 19, 84])
    def answer_rows():
        for profile, _, values in forms:
            positions = answer_index[profile]['positions']
            for q, ans in zip(qs, values):
                ref = ', '.join(map(str, positions.get(q['id'], [])))
                detail = ref or (t('Text', '文本') if ans else t('Blank', '空白'))
                yield [tag, profile, q['id'], ans, detail]

    wb.table(t('Answers', '模拟作答'), t('Simulated responses', '模拟应答明细'),
             t('A blank carries no inferred reason. Positions refer to the original questionnaire before rotation or scoring '
               'and preserve selection order. Explicit opt-outs are recorded choices.',
               '空白项不推断原因。位置按轮换与计分前的原始选项顺序从 1 开始编号，按实际返回顺序列出。明确选中的拒答选项单独保留。'),
             t(['Source', 'Profile', 'Item', 'Simulated answer', 'Positions / status'],
               ['来源', '角色', '题号', '模拟作答', '选项位置或状态']),
             answer_rows(), [20, 13, 11, 89, 24])
    for i, section in enumerate(summary['sections'], 1):
        wb.table('S'+str(i).zfill(2), section['title'], section.get('note', ''),
                 section['columns'], section['rows'])
    return wb.finish()


def archive(data, summary):
    """Export fresh forms plus diagnostics. Summary must be computed by the server."""
    zh, kind, qs, forms, answer_index = _validated_export(data)
    msg = ('Invalid pretest summary.', '预试汇总数据格式无效。')
    _require(isinstance(summary, dict) and summary.get('n', len(forms)) == len(forms), zh, *msg)
    if 'items' in summary:
        _require(isinstance(summary['items'], list) and len(summary['items']) == len(qs)
                 and all(isinstance(a, dict) and a.get('id') == q['id'] and a.get('n', len(forms)) == len(forms)
                         for a, q in zip(summary['items'], qs)), zh, *msg)
    cleaned = {k: summary[k] for k in ('items', 'scales', 'similarity', 'sections', 'notes', 'audit')
               if k in summary}
    cleaned.setdefault('sections', [])
    cleaned.setdefault('notes', [])
    cleaned.setdefault('audit', {})
    sections = cleaned['sections']
    _require(isinstance(cleaned['audit'], dict) and isinstance(cleaned['notes'], list)
             and len(cleaned['notes']) <= 1024 and isinstance(sections, list) and len(sections) <= 64, zh, *msg)
    cells = 0
    for section in sections:
        _require(isinstance(section, dict) and 'title' in section and isinstance(section.get('columns'), list)
                 and isinstance(section.get('rows'), list) and 1 <= len(section['columns']) <= 64
                 and len(section['rows']) <= 40000, zh, *msg)
        width = len(section['columns'])
        cells += len(section['rows'])*width
        _require(cells <= 1000000 and all(isinstance(r, (list, tuple)) and len(r) == width
                                        for r in section['rows']), zh, *msg)
    manifest = {'synthetic': True, 'notice': _notice(zh), 'format': kind, 'n': len(forms),
                'questions': qs, **cleaned, 'answerIndex': answer_index,
                'answerEncoding': {
                    'positions': 'One-based original questionnaire option positions, in returned order before scoring.',
                    'blankItems': 'Explicit blank outputs, without an inferred reason.',
                    'answerSHA256': 'SHA-256 of compact UTF-8 JSON [profile ID,item ID,value]. '
                                    'The value is null for a blank, an ordered array of labels for multiple '
                                    'choice, or a trimmed string otherwise. Non-ASCII text is unescaped.'},
                'sha256': {}}
    out = BytesIO()
    limit = ('This archive exceeds 64 MiB. Export fewer profiles at a time.',
             '压缩包超过 64 MiB，请减少一次导出的模拟角色数量。')
    with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=3) as z:
        def write(name, content):
            _require(len(content) <= MAX_OUT, zh, *limit)
            z.writestr(name, content)
            _require(out.tell() <= MAX_OUT, zh, *limit)
            manifest['sha256'][name] = hashlib.sha256(content).hexdigest()
        write('SYNTHETIC-summary.xlsx', _summary_book(cleaned, qs, forms, answer_index, zh))
        writer = (_docx_writer if kind == 'docx' else _xlsx_writer)(qs, zh)
        for form in forms:
            write('SYNTHETIC-'+form[0]+'.'+kind, writer(form))
        z.writestr('SYNTHETIC-summary.json',
                   json.dumps(manifest, allow_nan=False, ensure_ascii=False, indent=2).encode('utf-8'))
    _require(out.tell() <= MAX_OUT, zh, *limit)
    return out.getvalue()
