"""Check the language-specific DOCX files as delivered to a word processor."""
from io import BytesIO
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from docx import Document
from report import render


NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
W = "{" + NS["w"] + "}"
SAMPLE = {
    "title": "调查 Survey 2026",
    "sections": [{"heading": "A 组", "text": "样本 n = 45\n第二行\n\n95% CI",
                  "rows": [["条目", "Mean"], ["X", "-0.00235"]]}],
}


class ReportFonts(unittest.TestCase):
    def test_chinese_font_in_every_word_story_and_style(self):
        raw = render(SAMPLE, chinese=True)
        doc = Document(BytesIO(raw))
        self.assertEqual(doc.tables[0].cell(1, 1).text, "-0.00235")
        expected = {W + attr: "仿宋" for attr in ("ascii", "hAnsi", "eastAsia", "cs")}
        with ZipFile(BytesIO(raw)) as archive:
            self.assertIsNone(archive.testzip())
            self.assertFalse(any(n.startswith("word/fonts/") for n in archive.namelist()))
            for name in ("document", "header1", "footer1", "styles", "stylesWithEffects", "numbering"):
                with self.subTest(part=name):
                    root = ET.fromstring(archive.read("word/" + name + ".xml"))
                    fonts = root.findall(".//w:rFonts", NS)
                    self.assertTrue(fonts)
                    for font in fonts:
                        self.assertEqual(font.attrib, expected)
                    for parent in root.findall(".//w:r", NS) + root.findall(".//w:style", NS):
                        self.assertIsNotNone(parent.find("w:rPr/w:rFonts", NS))
                    if name.startswith("styles"):
                        self.assertIsNotNone(root.find("w:docDefaults/w:rPrDefault/w:rPr/w:rFonts", NS))
                    elif name == "footer1":
                        field = root.find(".//w:fldSimple[@w:instr='PAGE']", NS)
                        self.assertEqual(field.get(W + "dirty"), "true")
                        self.assertIsNotNone(field.find("w:r/w:rPr/w:rFonts", NS))
                        self.assertEqual(field.findtext("w:r/w:t", namespaces=NS), "1")
            table = ET.fromstring(archive.read("word/fontTable.xml"))
            aliases = table.findall("w:font[@w:name='仿宋']/w:altName", NS)
            self.assertEqual([a.get(W + "val") for a in aliases], ["Zhuque Fangsong (technical preview)"])
            self.assertFalse(any(e.tag.startswith(W + "embed") for e in table.iter()))

    def test_english_keeps_its_existing_typography(self):
        with ZipFile(BytesIO(render(SAMPLE))) as archive:
            for name in ("document", "header1", "footer1"):
                root = ET.fromstring(archive.read("word/" + name + ".xml"))
                for font in root.findall(".//w:rFonts", NS):
                    self.assertEqual(font.get(W + "ascii"), "Times New Roman")
                    self.assertEqual(font.get(W + "hAnsi"), "Times New Roman")
                    self.assertIsNone(font.get(W + "eastAsia"))
                if name == "footer1":
                    field = root.find(".//w:fldSimple[@w:instr='PAGE']", NS)
                    self.assertIsNone(field.find("w:r", NS))
            table = ET.fromstring(archive.read("word/fontTable.xml"))
            self.assertIsNone(table.find("w:font[@w:name='仿宋']", NS))
