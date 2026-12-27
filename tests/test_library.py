"""Offline checks. No credentials, real people or private study material required."""
import base64
import io
import unittest
import urllib.parse as url
from unittest.mock import patch
import library


class EvidenceIO(unittest.TestCase):
    def test_ris_continuations_two_authors_and_skips(self):
        fixture = """TY  - JOUR
TI  - Example paper
AU  - A, T
AU  - B, R
JO  - Methods
AB  - First line
      Second line
DO  - https://doi.org/10.1234/AbC
PY  - 2020/05/17
ER  -
TY  - BOOK
AU  - B, R
ER  -"""
        result = library.handle("import", {"text":fixture})
        self.assertEqual(result["skipped"], 1)
        item = result["records"][0]
        self.assertEqual(item["doi"], "10.1234/abc")
        self.assertEqual(item["year"], "2020")
        self.assertEqual(item["authors"], "A, T; B, R")
        self.assertEqual(item["abstract"], "First line Second line")

    def test_bibtex(self):
        fixture = r"""@article{paper, title = {A {Mixed} Methods Study},
                              abstract="first, second", year=2019, journal={Words \& Numbers},
                              author = {A, T and B, R}}
                     @book(alt, title = "Another record", date = {2020-04-18})"""
        first, second = library.handle("import", {"text":fixture})["records"]
        self.assertEqual(first["authors"], "A, T; B, R")
        self.assertEqual(first["title"], "A Mixed Methods Study")
        self.assertEqual(first["journal"], "Words & Numbers")
        self.assertEqual(first["abstract"], "first, second")
        self.assertEqual(second["year"], "2020")
        self.assertEqual(second["status"], "pending")

    def test_tabular_utf8(self):
        tsv = "\ufeff\u6807\u9898\t\u4f5c\u8005\t\u5e74\u4efd\t\u6458\u8981\tURL\n\u5065\u5eb7\u4e0e\u652f\u6301\t\u7814\u7a76\u7ec4\t2019\t\u6458\u8981\u5185\u5bb9\tjavascript:void(0)"
        row = library.ingest({"format":"tsv", "text":tsv})["records"][0]
        self.assertEqual(row["url"], "")
        self.assertEqual(row["year"], "2019")
        self.assertEqual(row["title"], "\u5065\u5eb7\u4e0e\u652f\u6301")
        csv = 'Title,Journal,Year,DOI\n"A, B","Health",2021,doi:10.1234/J'
        row = library.ingest({"format":"csv", "text":csv})["records"][0]
        self.assertEqual(row["title"], "A, B")
        self.assertEqual(row["url"], "https://doi.org/10.1234/j")

    def test_malformed_inputs(self):
        for txt in ["", "No heading", "Publisher\nMissing title", "TY  - JOUR\nER  - "]:
            with self.assertRaises(ValueError):
                library.ingest({"text":txt})
        with self.assertRaises(ValueError):
            library.handle("unknown",{})
        with self.assertRaises(ValueError):
            library.handle("pdf", {"file":"abc"})

    def test_pdf_local_only(self):
        from pypdf import PdfWriter
        from pypdf.generic import NameObject, DictionaryObject, DecodedStreamObject
        w = PdfWriter()
        w.add_metadata({"/Title":"Synthetic pages"})
        for i in range(2):
            p=w.add_blank_page(width=220,height=180)
            p[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"):DictionaryObject({NameObject("/F"):DictionaryObject({
                  NameObject("/Type"):NameObject("/Font"),
                  NameObject("/BaseFont"):NameObject("/Helvetica"),
                  NameObject("/Subtype"):NameObject("/Type1")
                })})})
            data=DecodedStreamObject()
            data.set_data(f"BT /F 12 Tf 20 80 Td (page number {i+1}) Tj ET".encode())
            p[NameObject("/Contents")]=data
        out=io.BytesIO()
        w.write(out)
        result=library.handle("pdf",{"file":base64.b64encode(out.getvalue()).decode()})
        self.assertEqual(result['title'],'Synthetic pages')
        self.assertEqual(result['passages'][1],{"label":"PDF · p. 2","text":"page number 2"})


class EvidenceNetwork(unittest.TestCase):
    @patch("library.request")
    def test_request_scope(self, request):
        for args in [{"query":""},{"query":"x","limit":0},{"query":"x","yearFrom":"2025","yearTo":"2020"},
                     {"query":"x","provider":"crossref","oa":True},{"query":"x","provider":"missing"}]:
            with self.assertRaises(ValueError):
                library.search(args)
        for pmc in ("https://example.org","PMC123/../x","123"):
            with self.assertRaises(ValueError):
                library.fulltext({"pmcid":pmc})
        request.assert_not_called()

    @patch("library.request")
    def test_epmc(self, request):
        request.return_value={"hitCount":1,"resultList":{"result":[{
            "id":"999", "source":"MED", "title":"An <i>example</i> study", "abstractText":"<p>A</p><p>B</p>",
            "pubTypeList":{"pubType":["Retraction of Publication"]},"isOpenAccess":"Y","pmcid":"PMC123",
            "journalInfo":{"journal":{"title":"An outlet"}}}]}}
        d=library.search({"query":"social support","oa":True,"yearFrom":"2018","yearTo":"2021"})
        args=url.parse_qs(url.urlsplit(request.call_args.args[0]).query)
        self.assertIn("PUB_YEAR:[2018 TO 2021]",args["query"][0])
        self.assertIn("OPEN_ACCESS:Y",args["query"][0])
        a=d['records'][0]
        self.assertEqual(a['title'],"An example study")
        self.assertEqual(a['abstract'],"A B")
        self.assertEqual(a['pmid'],"999")
        self.assertTrue(a["oa"] and "Retraction" in a["notice"])

    @patch("library.request")
    def test_cursor(self, request):
        request.return_value={"hitCount":2,"nextCursorMark":"page2a==","resultList":{"result":[{"title":"First"}]}}
        args = {"query":"primary care","limit":1}
        d=library.search(args)
        args["cursor"]=d["sources"][0]["nextCursor"]
        self.assertEqual(args["cursor"],"page2a==")
        d=library.search(args)
        self.assertEqual(d["sources"][0]["nextCursor"],"")
        self.assertEqual(url.parse_qs(url.urlsplit(request.call_args.args[0]).query)["cursorMark"],["page2a=="])
        with self.assertRaises(ValueError):
            library.search({**args,"provider":"crossref"})

    @patch("library.request")
    def test_combined_source_failure(self, request):
        def answer(u):
            if u.startswith(library.BASE):
                raise ValueError("Index unavailable")
            return {"message":{"title":["Test"],"DOI":"10.5555/abc","issued":{"date-parts":[[2021,8,4]]}}}
        request.side_effect=answer
        d=library.search({"query":"https://doi.org/10.5555/abc","provider":"both"})
        self.assertEqual(len(d["warnings"]),1)
        self.assertEqual(d["records"][0]["year"],"2021")
        self.assertEqual(d["records"][0]["source"],"Crossref")

    @patch("library.request")
    def test_xml_section_anchor_and_mismatch(self, request):
        request.return_value=b"""<article><front><article-meta><article-id pub-id-type='pmc'>123</article-id></article-meta></front>
            <body><sec><title>Results</title><p>One <i>two</i>.</p><table-wrap><p>Table</p></table-wrap>
            <sec><title>Details</title><p>End.</p></sec></sec></body></article>"""
        d=library.fulltext({"pmcid":"PMC123"})
        self.assertEqual(d['passages'],[{"text":"One two.","label":"PMC123 · ¶1 · Results"},
                                         {"text":"End.","label":"PMC123 · ¶2 · Details"}])
        with self.assertRaises(ValueError):
            library.fulltext({"pmcid":"PMC456"})
        request.return_value=b"<!ENTITY test 'value'><article/>"
        with self.assertRaises(ValueError):
            library.fulltext({"pmcid":"PMC123"})

    def test_truncation(self):
        result=library.paragraphs(("Heading","statement"*1000) for _ in range(700))
        self.assertTrue(result["truncated"])
        self.assertLessEqual(len(result["passages"]),650)
        self.assertTrue(result["passages"][0]["label"].endswith("part 1"))


if __name__=="__main__":
    unittest.main()

