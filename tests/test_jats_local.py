"""Local full text should be source-linked and independent of a live literature service."""
from pathlib import Path
from unittest.mock import patch
import unittest,base64,library
BASE=Path(__file__).resolve().parents[1]/'validation'
class JATS(unittest.TestCase):
    def use(self,body,**kw):
        data={'xmlFile':base64.b64encode(body).decode(),'pmcid':'PMC12681104','doi':'10.1186/s12889-025-25243-1'}
        with patch('library.request',side_effect=AssertionError('Unexpected network call')):
            return library.handle('fulltext',{**data,**kw})
    def test_local_grid_agrees(self):
        raw=(BASE/'norway'/'PMC12681104.xml').read_bytes()
        a=self.use(raw)
        with patch('library.request',return_value=raw):
            b=library.fulltext({'pmcid':'PMC12681104','doi':'10.1186/s12889-025-25243-1'})
        self.assertEqual(a,b)
        self.assertEqual(sum(len(r['cells']) for g in a['tableGrids'] for r in g['rows']),817)
    def test_conflicting_ids(self):
        raw=(BASE/'norway'/'PMC12681104.xml').read_bytes()
        for opts in [{'pmcid':'PMC11143024'},{'doi':'10.1186/another'}]:
            with self.assertRaises(ValueError):self.use(raw,**opts)
    def test_bad_inputs(self):
        for raw in [b'x',b'\xff\x00',b'<article><body><p>Unverified</p></body></article>',b'<!ENTITY sample "test">',b'<a>'*135+b'</a>'*135]:
            with self.assertRaises(ValueError):self.use(raw)
    def test_doi_when_pmcid_missing_in_file(self):
        raw=b'<article><front><article-meta><article-id pub-id-type="doi">10.1186/s12889-025-25243-1</article-id></article-meta></front><body><p>Verified by the article DOI. This is a synthetic paragraph with enough words.</p></body></article>'
        self.assertTrue(self.use(raw)['passages'])
if __name__=='__main__':unittest.main()

