"""Audit physical XML cells and DOI lookups without contacting a live provider."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import library

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = """<article><front><article-meta><article-id pub-id-type='pmcid'>PMC77</article-id>
<article-id pub-id-type='doi'>10.5555/Example</article-id></article-meta></front>
<body><p>Sample</p><table-wrap id='T1'><label>Table A</label>
<caption><title>Sites "A" &amp; B</title></caption><table>
<thead><tr><th>Location</th><th>N</th><th>%</th></tr></thead>
<tbody><tr><td colspan="3">Visit</td></tr>
<tr><th scope="row" rowspan="2">Town | zone = A</th><td>=SUM(2,3)</td><td> 1.30<sup>a</sup> </td></tr>
<tr><td></td><td>−2,0</td></tr>
<tr><td> Other </td><td colspan="2">n/a</td></tr></tbody>
<tfoot><tr><td colspan="3">Blank cells indicate no response.</td></tr></tfoot>
</table><table><tbody><tr><td>＝1+1</td><td>+3</td><td> -2</td></tr></tbody></table></table-wrap>
<table-wrap><label>Table B</label><graphic/></table-wrap></body></article>"""


def extracted(raw,pmcid="PMC77"):
    with patch("library.request", return_value=raw):
        return library.fulltext(dict(pmcid=pmcid))


class StructuredTables(unittest.TestCase):
    def test_physical_cells_are_not_reader_fragments(self):
        result = extracted(SAMPLE.encode())
        a,b = result["tableGrids"]
        self.assertEqual((a["table"],a["grid"],a["doi"],a["table_label"]),(1,1,"10.5555/example","Table A"))
        self.assertEqual(a["headers"],["Location","N","%"])
        self.assertEqual(a["caption"],'Sites "A" & B')
        self.assertEqual(b["grid"],2)
        self.assertTrue(result["tableWarnings"])
        group,first,second,third,last = a["rows"]
        self.assertEqual(group["row_kind"],"group")
        self.assertEqual(len(group["cells"]),1)
        self.assertEqual(group["cells"][0]["colspan"],3)
        self.assertEqual(first["section"],"Visit")
        self.assertEqual(first["locator"],"PMC77 · Table 1 (Table A) · Grid 1 · Row 2")
        self.assertEqual(first["source_row"],3)
        self.assertEqual(first["cells"][0]["rowspan"],2)
        self.assertEqual(first["cells"][2]["raw_text"]," 1.30a ")
        self.assertEqual(first["cells"][2]["value"],"1.30a")
        self.assertEqual(second["row_label"],"Town | zone = A")
        self.assertEqual([c["column"] for c in second["cells"]],[2,3])
        self.assertEqual([c["value"] for c in second["cells"]],["","−2,0"])
        self.assertEqual(third["cells"][1]["colspan"],2)
        self.assertEqual(last["row_kind"],"footer")
        self.assertEqual(result, json.loads(json.dumps(result)))

    def test_missing_data_and_invalid_spans(self):
        for html in ["<graphic/>", "<table><thead><tr><th>N</th></tr></thead></table>",
                     "<table><tr><td/></tr></table>", "<table><tr><td colspan='5000'>1</td></tr></table>",
                     "<table><tr><td colspan='300'>5</td></tr></table>"]:
            xml=f"<article><body><p>A</p><table-wrap>{html}</table-wrap></body></article>".encode()
            out=extracted(xml)
            self.assertEqual(out["tableGrids"],[])
            self.assertTrue(out["tableWarnings"])

    def test_truncation_does_not_export_incomplete_grids(self):
        with patch("library.MAX_TEXT",80):
            out=extracted(SAMPLE.encode())
        self.assertTrue(out["truncated"])
        self.assertEqual(out["tableGrids"],[])

    def test_full_height_cell(self):
        xml=b"""<article><body><table><tbody><tr><td rowspan='0'>Area</td><td>1</td></tr>
            <tr><td>2</td></tr></tbody></table></body></article>"""
        rows=extracted(xml)["tableGrids"][0]["rows"]
        self.assertEqual(rows[0]["cells"][0]["rowspan"],2)
        self.assertEqual(rows[1]["cells"][0]["column"],2)
        self.assertEqual(rows[1]["row_label"],"Area")

    def test_norway_all_physical_body_cells(self):
        path=ROOT/"validation/norway/PMC12681104.xml"
        if not path.is_file():
            self.skipTest("Optional public article is absent")
        raw=path.read_bytes()
        article=ET.fromstring(raw)
        grids=extracted(raw,path.stem)["tableGrids"]
        self.assertEqual(len(grids),4)
        for g in grids:
            table=article.find(f".//table-wrap[@id='{g['table_id']}']/table")
            rows=table.findall("./tbody/tr")
            self.assertEqual(len(rows),len(g["rows"]))
            for actual,original in zip(g["rows"],rows):
                self.assertEqual([c["raw_text"] for c in actual["cells"]],["".join(c.itertext()) for c in original])
        age=grids[0]["rows"][5:8]
        self.assertEqual([r["row_label"] for r in age],["16–24","25–34",">34"])
        self.assertEqual([r["section"] for r in age],["Age"]*3)
        self.assertEqual(grids[0]["rows"][3]["section"],"")
        counsel=grids[1]["rows"][1:5]
        self.assertEqual([r["section"] for r in counsel],["Transition-related counselling"]*4)
        self.assertEqual([r["cells"][1]["value"] for r in counsel],["281","161","57","68"])
        self.assertEqual(grids[1]["headers"][7],"Nonbinary AFAB / n")

    def test_spot_inherited_headers_and_numeric_columns(self):
        path=ROOT/"validation/public/PMC11143024.xml"
        if not path.is_file():
            self.skipTest("Optional public article is absent")
        raw=path.read_bytes()
        result=extracted(raw,path.stem)
        g=next(g for g in result["tableGrids"] if g["table"]==2 and g["grid"]==7)
        self.assertEqual(g["inherited"],list(range(2,16)))
        self.assertEqual(g["headers"][3],"TGD people / Binary / Total / N")
        original=ET.fromstring(raw).findall(".//table-wrap[@id='Tab2']//tr")[27:30]
        for row,tr in zip(g["rows"],original):
            self.assertEqual([c["raw_text"] for c in row["cells"]],["".join(c.itertext()) for c in tr])


class IdentifierLookup(unittest.TestCase):
    def test_doi_url_and_mixed_mismatch(self):
        def request(url):
            if url.startswith(library.BASE):
                return {"hitCount":1,"resultList":{"result":[{"title":"Correct title","doi":"10.1111/item"}]}}
            return {"message":{"title":["Wrong DOI"],"DOI":"10.1111/unrelated"}}
        with patch("library.request",side_effect=request):
            d=library.search(dict(query="https://doi.org/10.1111%2FItem?source=ref#sec",provider="both"))
        self.assertTrue(d["partial"])
        self.assertIn("Crossref",d["warnings"][0])
        self.assertEqual([r["title"] for r in d["records"]],["Correct title"])

    def test_imported_missing_identifier_markers_do_not_collide(self):
        text="Title,PMID\nFirst,N/A\nSecond,N/A\nThird,PMID: 555\nFourth,0\n"
        rows=library.ingest({"text":text})["records"]
        self.assertEqual([r["pmid"] for r in rows],["","","555",""])

    def test_filtered_page_can_continue_without_visible_rows(self):
        response={"hitCount":4,"nextCursorMark":"next","resultList":{"result":[{"title":"Old","pubYear":2001}]}}
        with patch("library.request",return_value=response):
            d=library.search(dict(query="query",yearFrom="2020",limit=1))
        self.assertEqual(d["records"],[])
        self.assertEqual(d["sources"][0]["nextCursor"],"next")


if __name__=="__main__":
    unittest.main()

