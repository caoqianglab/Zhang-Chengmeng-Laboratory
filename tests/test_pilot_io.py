"""Round trips on new, in-memory blank forms and expressly synthetic records."""
import base64
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZIP_DEFLATED

from docx import Document
from openpyxl import Workbook, load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'app'))
import pilot_io as io


def save(doc):
    out = BytesIO()
    doc.save(out)
    return out.getvalue()


def parse(doc, ext='docx', lang='en'):
    return io.parse(dict(name='survey.'+ext, lang=lang, file=base64.b64encode(
        doc if isinstance(doc, bytes) else save(doc)).decode('ascii')))


def change(doc, part, transform):
    out = BytesIO()
    with ZipFile(BytesIO(save(doc))) as old, ZipFile(out, 'w', ZIP_DEFLATED) as new:
        for name in old.namelist():
            content = old.read(name)
            new.writestr(name, transform(content) if name == part else content)
        if part not in old.namelist():
            new.writestr(part, transform(b''))
    return out.getvalue()


def sample(kind='docx', lang='zh'):
    return dict(format=kind, lang=lang, never_export='NO_EXPORT',
                questions=[
                    dict(id='Q1', type='single', text='Choose?', options=['Yes', 'No']),
                    dict(id='Q2', type='multi', text='多选', options=['甲', '乙', '丙']),
                    dict(id='Q3', type='text', text='=1+1', options=[]),
                    dict(id='Q4', type='scale', text='Rate', construct='Ease', reverse=True,
                         options=['1', '2', '3'])],
                responses=[
                    dict(id='P001', label='Sample A', proof='NO_EXPORT',
                         answers=dict(Q1='Yes', Q2=['甲', '丙'], Q3='=SUM(1,2)', Q4='3')),
                    dict(id='P200', label='Sample B', proof='NO_EXPORT',
                         answers=dict(Q1='No', Q2=['乙'], Q3=None, Q4='1'))])


def summary():
    return dict(notes=['Simulated test'], audit=dict(models=[{'id': 'example'}], sampling={'n': 2}),
                sections=[dict(title='Diagnostics', columns=['Item', 'Mean'], rows=[['Q4', 2.0]],
                               note='Test')], secret='NO_EXPORT')


class ReadTest(unittest.TestCase):
    def test_word_body_table_and_choices(self):
        doc = Document()
        doc.sections[0].header.paragraphs[0].text = 'PRIVATE'
        doc.sections[0].footer.paragraphs[0].text = 'PRIVATE'
        doc.core_properties.author = 'PRIVATE'
        doc.add_paragraph('体验问卷')
        doc.add_paragraph('第1题 您愿意继续吗？（单选）')
        doc.add_paragraph('A. 是 | B. 否')
        doc.add_paragraph('2. 请选择（多选）  □ 内容  □ 格式  □ 其他')
        doc.add_paragraph('3. 请给出建议？').add_run('PRIVATE').font.hidden = True
        table = doc.add_table(rows=0, cols=5)
        for row in [['序号', '问题', '题型', '选项', '答案'], ['4', '满意度', '量表', '1–5', 'PRIVATE'],
                    ['5', '其他意见', '文本', '', 'PRIVATE']]:
            for cell, value in zip(table.add_row().cells, row):
                cell.text = value
        out = parse(doc, 'DOCX', 'zh-CN')
        self.assertNotIn('PRIVATE', str(out))
        self.assertEqual(out['format'], 'docx')
        q = out['questions']
        self.assertEqual([r['type'] for r in q], ['single', 'multi', 'text', 'scale', 'text'])
        self.assertEqual(q[0]['options'], ['是', '否'])
        self.assertEqual(q[1]['options'], ['内容', '格式', '其他'])
        self.assertEqual(q[3]['options'], list('12345'))
        self.assertEqual(q[4]['id'], 'Q5')
        self.assertTrue(any('隐藏' in x for x in out['warnings']))

    def test_english_and_numbered_likert_choices(self):
        doc = Document()
        for line in ('Service survey', 'Q1. Rate the service (scale 1 to 5).',
                     'Q2. Which? (select all that apply)', 'A) Stop', 'B) Go',
                     '3. Would you return? Yes / No', '4. 请给本题评分',
                     '1. 不同意 2. 一般 3. 同意', '5. Comments?'):
            doc.add_paragraph(line)
        rows = parse(doc)['questions']
        self.assertEqual([i['type'] for i in rows], ['scale', 'multi', 'single', 'scale', 'text'])
        self.assertEqual(rows[0]['options'], list('12345'))
        self.assertEqual(rows[1]['options'], ['Stop', 'Go'])
        self.assertEqual(rows[2]['options'], ['Yes', 'No'])
        self.assertEqual(rows[3]['options'], ['不同意', '一般', '同意'])

    def test_xlsx_visible_cells_and_matrix(self):
        wb = Workbook()
        ws = wb.active
        ws.append(['Item ID', 'Question', 'Type', 'Option A', 'Option B', 'Answer', 'Option C'])
        ws.append([1, 'Continue?', 'Single', 'Yes', 'No', 'PRIVATE', 'PRIVATE'])
        ws.append([2, 'PRIVATE', 'Text'])
        ws.row_dimensions[3].hidden = True
        ws.column_dimensions['G'].hidden = True
        ws.append([3, '=COUNT(1,2)'])
        hidden = wb.create_sheet()
        hidden.append(['PRIVATE'])
        hidden.sheet_state = 'veryHidden'
        matrix = wb.create_sheet()
        matrix.append(['问题', 1, 2, 3, 4, 5])
        matrix.append(['Ease'])
        matrix.append(['Comfort'])
        another = wb.create_sheet()
        another.append(['题目', '选项', '题型'])
        another.append(['选择', '["A","B"]', '多选'])
        out = parse(wb, 'xlsx')
        self.assertNotIn('PRIVATE', str(out))
        self.assertNotIn('COUNT', str(out))
        self.assertEqual(out['format'], 'xlsx')
        self.assertEqual([x['type'] for x in out['questions']], ['single', 'scale', 'scale', 'multi'])
        self.assertEqual(out['questions'][0]['options'], ['Yes', 'No'])
        self.assertEqual(out['questions'][2]['options'], list('12345'))
        self.assertTrue(any('workbook order' in x for x in out['warnings']))

    def test_item_code_and_question_are_distinct(self):
        wb = Workbook()
        wb.active.append(['Item', 'Question', 'Type', 'Options'])
        wb.active.append(['Q1', 'Continue?', 'single', 'Yes | No'])
        second = wb.create_sheet()
        second.append(['题目', '内容', '类型', '选项'])
        second.append(['Q2', '轻松吗？', '单选', '是|否'])
        third = wb.create_sheet()
        third.append(['Q3. How was your visit?', 'Q4. How could we improve?'])
        rows = parse(wb, 'xlsx')['questions']
        self.assertEqual([r['text'] for r in rows],
                         ['Continue?', '轻松吗？', 'How was your visit?', 'How could we improve?'])
        self.assertEqual(rows[0]['options'], ['Yes', 'No'])
        self.assertEqual(rows[1]['options'], ['是', '否'])

    def test_repeated_stems_and_vertically_merged_options(self):
        wb = Workbook()
        ws = wb.active
        ws.append(['Item ID', 'Question', 'Type', 'Option'])
        ws.append(['A1', 'Who could help?', 'multi', 'A friend, if nearby'])
        ws.append([None, None, None, 'Parent; guardian'])
        ws.append([None, None, None, 'Family / relatives'])
        ws.merge_cells('A2:A4')
        ws.merge_cells('B2:B4')
        ws.append(['A2', 'Who could help?', 'multi', 'Colleague'])
        ws.append(['A2', 'Who could help?', 'multi', 'Other'])
        ws.append(['A3', 'If you answered No, skip this item.\nAny comment?', 'text'])
        ws.append(['A4', 'Rate your access (5–1)', 'scale'])
        table = wb.create_sheet()
        table.append(['题号', '题干', '题型', '选项'])
        table.append([1, '服务是否便利？', '单选', '是|否'])
        table.append([2, '服务是否便利？', '单选', '是|否'])
        rows = parse(wb, 'xlsx')['questions']
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[0]['options'], ['A friend, if nearby', 'Parent; guardian', 'Family / relatives'])
        self.assertEqual(rows[1]['options'], ['Colleague', 'Other'])
        self.assertEqual(rows[2]['text'], 'If you answered No, skip this item. Any comment?')
        self.assertEqual(rows[2]['options'], [])
        self.assertEqual(rows[3]['options'], list('54321'))
        self.assertEqual(rows[4]['options'], rows[5]['options'])

    def test_single_lettered_option_keeps_punctuation(self):
        doc = Document()
        for line in ['1. What helps? (select all that apply)', 'A. Roommate, if available',
                     'B. Partner / friend', '2. What else?', 'Options: Travel; costs | Other, please specify']:
            doc.add_paragraph(line)
        rows = parse(doc)['questions']
        self.assertEqual(rows[0]['options'], ['Roommate, if available', 'Partner / friend'])
        self.assertEqual(rows[1]['options'], ['Travel; costs', 'Other, please specify'])

    def test_dotted_abbreviations_and_not_applicable(self):
        doc = Document()
        doc.add_paragraph('1. Did a family member (e.g. a parent) support you?')
        doc.add_paragraph('Yes/No/N/A')
        doc.add_paragraph('2. Which? A. Clinic (e.g. virtual) B. Other')
        doc.add_paragraph('3. Where? A. U.S. B. Other')
        rows = parse(doc)['questions']
        self.assertEqual(rows[0]['text'], 'Did a family member (e.g. a parent) support you?')
        self.assertEqual(rows[0]['options'], ['Yes', 'No', 'N/A'])
        self.assertEqual(rows[1]['options'], ['Clinic (e.g. virtual)', 'Other'])
        self.assertEqual(rows[2]['options'], ['U.S.', 'Other'])

    def test_refuse_unsafe_parts_and_external_relations(self):
        doc = Document()
        doc.add_paragraph('1. Question?')
        for part, fn in [
                ('word/vbaProject.bin', lambda _: b'x'), ('word/embeddings/x.obj', lambda _: b'x'),
                ('../word/a.xml', lambda _: b'x'), ('unused.xml', lambda _: b' '*1000000),
                ('word/document.xml', lambda v: v.replace(b'<w:document', b'<!DOCTYPE x><w:document', 1)),
                ('_rels/.rels', lambda v: v.replace(b'Target=', b'TargetMode="External" Target=', 1)),
                ('[Content_Types].xml', lambda v: v.replace(b'document.main+xml', b'macroEnabled.main+xml'))]:
            with self.subTest(part=part), self.assertRaises(ValueError):
                parse(change(doc, part, fn))
        wb = Workbook()
        wb.active['A1'] = 'A'
        wb.active['A1'].hyperlink = 'https://example.org/'
        with self.assertRaises(ValueError):
            parse(wb, 'xlsx')

    def test_invalid_files_and_limits(self):
        for obj, ext in [(b'PK\x03\x04x', 'xlsx'), (b'x', 'docx'), (Workbook(), 'docx'),
                         (Document(), 'xlsx'), (Document(), 'docm'), (Document(), 'docx')]:
            with self.subTest(ext=ext), self.assertRaises(ValueError):
                parse(obj, ext)
        for encoded in (None, '%%%', 'a'*100, '***'):
            with self.assertRaises(ValueError):
                io.parse({'name': 'a.docx', 'file': encoded})
        doc = Document()
        for i in range(201):
            doc.add_paragraph('Q'+str(i+1)+'. How?')
        with self.assertRaisesRegex(ValueError, '200'):
            parse(doc)
        wb = Workbook()
        wb.active.append(['Question'])
        for i in range(100):
            wb.active.append(['a'*700+'?'])
        with self.assertRaisesRegex(ValueError, '65,000'):
            parse(wb, 'xlsx')


class ArchiveTest(unittest.TestCase):
    def test_independent_docx_forms_and_bilingual_summary(self):
        with ZipFile(BytesIO(io.archive(sample(), summary()))) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), 4)
            self.assertTrue(all(s.startswith('SYNTHETIC-') for s in z.namelist()))
            evidence = json.loads(z.read('SYNTHETIC-summary.json'))
            self.assertTrue(evidence['synthetic'])
            self.assertEqual(evidence['n'], 2)
            self.assertEqual(evidence['audit']['models'][0]['id'], 'example')
            self.assertNotIn('NO_EXPORT', str(evidence))
            self.assertEqual(evidence['questions'][3]['reverse'], True)
            for name, digest in evidence['sha256'].items():
                self.assertEqual(sha256(z.read(name)).hexdigest(), digest)
            for code in ['P001', 'P200']:
                doc = Document(BytesIO(z.read('SYNTHETIC-'+code+'.docx')))
                self.assertIn('非真人', doc.sections[0].header.paragraphs[0].text)
                self.assertIn(code, doc.sections[0].footer.paragraphs[0].text)
                body = '\n'.join(p.text for p in doc.paragraphs)
                self.assertIn('模拟角色   '+code, body)
                self.assertEqual(body.count('模拟作答'), 4)
                self.assertIn('甲；丙' if code == 'P001' else '【空白】', body)
                self.assertEqual('=SUM(1,2)' in body, code == 'P001')
                self.assertEqual(doc.paragraphs[-1].runs[-1].font.name, '仿宋')
            wb = load_workbook(BytesIO(z.read('SYNTHETIC-summary.xlsx')))
            self.assertIn('审计', wb.sheetnames)
            self.assertEqual(wb['S01']['B5'].value, 2)
            self.assertEqual(wb['模拟作答']['D7'].data_type, 's')
            self.assertEqual(wb['模拟作答']['D7'].value, '=SUM(1,2)')
            self.assertEqual(wb['模拟作答']['D7'].font.name, '仿宋')
            self.assertEqual(wb['模拟作答'].max_row, 12)
            for sheet in wb:
                self.assertIn('合成模拟', sheet['A1'].value)
                self.assertEqual(sheet.print_title_rows.replace('$', ''), '1:4')

    def test_xlsx_formula_cells_and_summary_as_text(self):
        data = sample('xlsx', 'en')
        data['responses'][0]['label'] = '=HYPERLINK("https://example.org/")'
        data['responses'][1]['answers']['Q3'] = '@test'
        s = summary()
        s['sections'][0]['rows'][0][0] = '=2+2'
        with ZipFile(BytesIO(io.archive(data, s))) as z:
            for name in z.namelist():
                if name.endswith('xlsx'):
                    w = load_workbook(BytesIO(z.read(name)))
                    self.assertEqual(w.active['A1'].font.name, 'Times New Roman')
                    self.assertIn('SYNTHETIC', w.active['A1'].value)
                    for sheet in w:
                        for row in sheet:
                            self.assertFalse(any(c.data_type == 'f' or c.hyperlink for c in row))
                    if 'P001' in name:
                        self.assertIn('=SUM(1,2)', [c.value for c in w.active['C']])
                    if 'summary' in name:
                        self.assertEqual(w['S01']['A5'].value, '=2+2')

    def test_long_text_preserved_and_displayed_in_readable_sections(self):
        data = sample('xlsx', 'zh')
        raw = '问卷预试'*500
        data['responses'][0]['answers']['Q3'] = raw
        data['questions'][2]['text'] = '评价'*600
        with ZipFile(BytesIO(io.archive(data, summary()))) as z:
            wb = load_workbook(BytesIO(z.read('SYNTHETIC-summary.xlsx')))
            self.assertEqual(wb['模拟作答']['D7'].value, raw)
            self.assertIn('长文本', wb.sheetnames)
            self.assertEqual(''.join(row[3] for row in wb['长文本'].iter_rows(min_row=5, values_only=True)
                                     if row[0] == '模拟作答' and row[1] == 'D7'), raw)
            form = load_workbook(BytesIO(z.read('SYNTHETIC-P001.xlsx'))).active
            parts = [row[2] for row in form.iter_rows(min_row=5, values_only=True)
                     if 'Q3' in row[0] and '模拟作答' in row[1]]
            self.assertGreater(len(parts), 1)
            self.assertEqual(''.join(parts), raw)

    def test_ordered_answer_index_and_hashes_include_explicit_blanks(self):
        data = sample('xlsx', 'en')
        data['questions'][1]['options'] = ['First; second', 'First', 'second', 'Other, please specify']
        data['responses'][0]['answers'].update(Q2=['Other, please specify', 'First; second'],
                                               Q3='Synthetic text on a separate sheet')
        data['responses'][1]['answers'].update(Q2=[], Q3=None)
        with ZipFile(BytesIO(io.archive(data, summary()))) as z:
            raw = z.read('SYNTHETIC-summary.json')
            self.assertNotIn(b'Synthetic text on a separate sheet', raw)
            info = json.loads(raw)
            a, b = [info['answerIndex'][p] for p in ('P001', 'P200')]
            self.assertEqual(a['positions']['Q2'], [4, 1])
            self.assertEqual(a['positions']['Q4'], [3])
            self.assertEqual(a['blankItems'], [])
            self.assertEqual(b['blankItems'], ['Q2', 'Q3'])
            for profile, entry in [('P001', a), ('P200', b)]:
                answers = next(r['answers'] for r in data['responses'] if r['id'] == profile)
                self.assertEqual(set(answers), set(entry['answerSHA256']))
                for qid, answer in answers.items():
                    encoded = json.dumps([profile, qid, answer or None], ensure_ascii=False,
                                         separators=(',', ':')).encode('utf-8')
                    self.assertEqual(entry['answerSHA256'][qid], sha256(encoded).hexdigest())
            wb = load_workbook(BytesIO(z.read('SYNTHETIC-summary.xlsx')))
            self.assertEqual(wb['Answers']['E6'].value, '4, 1')
            self.assertEqual(wb['Answers']['E10'].value, 'Blank')
            self.assertEqual(wb['Answers']['E11'].value, 'Blank')

    def test_missing_item_is_not_a_blank_and_mismatched_summary_is_rejected(self):
        data = sample()
        del data['responses'][0]['answers']['Q2']
        with self.assertRaises(ValueError):
            io.archive(data, summary())
        for answer in (['甲', '甲'], ['Unknown']):
            data = sample()
            data['responses'][0]['answers']['Q2'] = answer
            with self.assertRaises(ValueError):
                io.archive(data, summary())
        for bad in (dict(n=1), dict(items=[{'id': 'Q3'}])):
            with self.assertRaises(ValueError):
                io.archive(sample(), dict(summary(), **bad))

    def test_excel_keeps_large_exact_values_and_plain_text(self):
        s = summary()
        s['sections'][0]['rows'] = [['+1', 12345678901234567890], ['@field', .12345678901234567],
                                    ['=1+1', 0.25], ['-1+2', 22]]
        with ZipFile(BytesIO(io.archive(sample(), s))) as z:
            wb = load_workbook(BytesIO(z.read('SYNTHETIC-summary.xlsx')))
            rows = list(wb['S01'].iter_rows(min_row=5))
            self.assertTrue(all(r[0].data_type == 's' for r in rows))
            self.assertEqual([r[1].value for r in rows],
                             ['12345678901234567890', str(.12345678901234567), .25, 22])

    def test_export_bounds_and_profile_ids(self):
        for ident in ('P000', 'P201', 'P200', 'P01', '../x'):
            data = sample()
            data['responses'][0]['id'] = ident
            with self.assertRaises(ValueError):
                io.archive(data, summary())
        with patch.object(io, 'MAX_ANSWERS', 2), self.assertRaises(ValueError):
            io.archive(sample(), summary())
        with patch.object(io, 'MAX_OUT', 100), self.assertRaises(ValueError):
            io.archive(sample(), summary())
        bad = summary()
        bad['audit']['apiKey'] = 'not-a-key'
        with self.assertRaises(ValueError):
            io.archive(sample(), bad)
        data = sample()
        data['responses'][0]['answers']['Q1'] = '\x00'
        with self.assertRaises(ValueError):
            io.archive(data, summary())


if __name__ == '__main__':
    unittest.main()
