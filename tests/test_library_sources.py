"""Regression tests for open XML tables, mixed index failures, and metadata matching."""
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from unittest.mock import patch
from xml.etree import ElementTree as ET

import library

MAIN = Path(__file__).resolve().parents[1]


def read_xml(xml, **other):
    with patch("library.request",return_value=xml.encode("utf8")):
        return library.fulltext(dict(pmcid="PMC123",**other))


class TableReview(unittest.TestCase):
    def test_jats_sections_nested_table_and_numbering(self):
        data=read_xml("""<article xmlns='example'><body><sec><title>Findings</title>
        <p>First paragraph<table-wrap id="t"><label>Table 1</label>
        <caption><title>Exploratory results</title><p>By site</p></caption>
        <table><thead><tr><th rowspan="2">Site</th><th colspan="2">Visit</th></tr>
        <tr><th>n</th><th>%</th></tr></thead>
        <tbody><tr><td rowspan="2">North</td><td>23</td><td>11.5</td></tr>
        <tr><td>10</td><td/></tr></tbody></table>
        <table-wrap-foot><fn><label>a</label><p>Original note</p></fn></table-wrap-foot>
        </table-wrap>continues here.</p><p>Second paragraph</p></sec></body></article>""")
        rows={r["label"]:r["text"] for r in data["passages"]}
        self.assertEqual(rows["PMC123 · ¶1 · Findings"],"First paragraph continues here.")
        self.assertEqual(rows["PMC123 · ¶2 · Findings"],"Second paragraph")
        self.assertEqual(rows["PMC123 · Table 1 · Caption"],"Exploratory results By site")
        self.assertEqual(rows["PMC123 · Table 1 · Row 1"],"Site = North | Visit / n = 23 | Visit / % = 11.5")
        self.assertEqual(rows["PMC123 · Table 1 · Row 2"],"Site = North | Visit / n = 10 | Visit / % = ∅")
        self.assertEqual(rows["PMC123 · Table 1 · Notes 1"],"a Original note")
        self.assertFalse(data["truncated"])
        self.assertEqual(data["tableCount"],1)

    def test_multiple_grids_and_external_float(self):
        data=read_xml("""<article><body><p>Data follow.</p></body>
          <floats-group><table-wrap><label>Table 1</label>
          <table><thead><tr><th rowspan="2"/><th colspan="4">Visits</th></tr>
          <tr><th colspan="2">West</th><th colspan="2">East</th></tr></thead>
          <tbody><tr><td>All</td><td colspan="2">30</td><td colspan="2">40</td></tr></tbody></table>
          <table><thead><tr><th>Wave</th><th>N</th><th>%</th><th>N</th><th>%</th></tr></thead>
          <tbody><tr><td>Early</td><td>12</td><td>40.0</td><td>5</td><td>12,5</td></tr></tbody></table>
          </table-wrap><table-wrap><graphic/></table-wrap></floats-group></article>""")
        rows={r["label"]:r["text"] for r in data["passages"]}
        self.assertEqual(rows["PMC123 · Table 1 · Grid 1 · Row 1"],
                         "Column 1 = All | Visits / West = 30 | Visits / East = 40")
        self.assertEqual(rows["PMC123 · Table 1 · Grid 2 · Row 1"],
                         "Wave = Early | Visits / West / N = 12 | Visits / West / % = 40.0 | Visits / East / N = 5 | Visits / East / % = 12,5")
        self.assertTrue(data["tableWarnings"])

    def test_wrong_source(self):
        for mode,expected in (("pmcid","PMC999"),("doi","10.1111/unrelated")):
            xml=f"""<article><front><article-meta><article-id pub-id-type="{mode}">{expected}</article-id></article-meta></front><body><p>text</p></body></article>"""
            with self.assertRaises(ValueError):
                read_xml(xml,doi="10.5555/requested")

    def test_local_validation_xml_when_available(self):
        path=MAIN/"validation"/"public"/"PMC11143024.xml"
        if not path.is_file():
            self.skipTest("Optional source XML is outside the installed package")
        xml=path.read_bytes()
        root=ET.fromstring(xml)
        raw_rows=root.findall(".//table-wrap[@id='Tab2']//tr")
        with patch("library.request",return_value=xml):
            out=library.fulltext({"pmcid":"PMC11143024"})
        passages={r["label"]:r["text"] for r in out["passages"]}
        self.assertEqual(len(passages),len(out["passages"]))
        for row_no in (1,2,3):
            cells=[" ".join("".join(el.itertext()).split()) for el in raw_rows[row_no+26]]
            pairs=[s.rsplit(" = ",1) for s in passages[f"PMC11143024 · Table 2 · Grid 7 · Row {row_no}"].split(" | ")]
            self.assertEqual([kv[1] for kv in pairs],cells)
            self.assertEqual(len(cells),15)
            self.assertEqual(pairs[3][0],"TGD people / Binary / Total / N")
            self.assertEqual(pairs[9][0],"TGD people / Nonbinary / Total / N")
            self.assertEqual(len({kv[0] for kv in pairs}),15)


class MixedSearch(unittest.TestCase):
    def test_both_failure_directions(self):
        for failed in ("Europe PMC","Crossref","both"):
            def fetch(url):
                name="Europe PMC" if url.startswith(library.BASE) else "Crossref"
                if failed in ("both",name):
                    raise ValueError("Unavailable")
                if name=="Europe PMC":
                    return {"hitCount":1,"resultList":{"result":[None,{"title":"Available A","pubTypeList":{"pubType":None}}]}}
                return {"message":{"total-results":1,"items":[None,{"title":["Available B"],"author":None,"update-to":None}]}}
            with patch("library.request",side_effect=fetch):
                if failed=="both":
                    with self.assertRaisesRegex(ValueError,"Europe PMC.*Crossref"):
                        library.search(dict(query="query",provider="both"))
                    continue
                d=library.search(dict(query="query",provider="both"))
            self.assertEqual(len(d["records"]),1)
            self.assertTrue(d["partial"])
            self.assertNotEqual(d["sources"][0]["name"],failed)
            self.assertIn(failed,d["warnings"][0])

    def test_empty_response_is_distinct_from_missing_payload(self):
        with patch("library.request",return_value={}):
            with self.assertRaisesRegex(ValueError,"Crossref"):
                library.search(dict(query="query",provider="crossref"))
        with patch("library.request",return_value={"message":{"total-results":0,"items":[]}}):
            out=library.search(dict(query="query",provider="crossref"))
        self.assertFalse(out["partial"])
        self.assertEqual(out["hits"],0)
        self.assertEqual(out["records"],[])

    @unittest.skipUnless(shutil.which("node"), "Node is optional for the browser matching test")
    def test_conflicting_identifiers_and_preserved_decisions(self):
        runner=r"""
        const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
        const code=fs.readFileSync('app/web/library.js','utf8').replace("P.register('library',library);","window.merge=merge;");
        let counter=0,profile={window:{P:{register(){},uid(){return 'r'+counter++}}}};
        vm.runInNewContext(code,profile);
        let merge=profile.window.merge,s={library:[],notes:[]};
        let a={title:'A long synthetic title',year:'2024',doi:'10.1234/paper',pmid:'11',source:'test'};
        let b={...a,doi:'10.1234/other',pmid:'22'};
        merge(s,[a,b]);assert.equal(s.library.length,2);
        s.library[0].status='included';
        merge(s,[{...a,doi:'10.1234/PAPER',abstract:'A supplement'}]);
        assert.equal(s.library.length,2);assert.equal(s.library[0].status,'included');
        assert.equal(s.library[0].abstract,'A supplement');
        let conflict={...a,pmid:b.pmid};
        merge(s,[conflict]);assert.equal(s.library.length,3);assert.ok(s.library[0].notice.includes('conflicting'));
        merge(s,[{...a,doi:'',pmid:''}]);assert.equal(s.library.length,4);
        """
        subprocess.run(["node","-e",runner],cwd=MAIN,check=True,timeout=10)


if __name__=="__main__":
    unittest.main()

