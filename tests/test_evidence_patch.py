"""Regression checks for citations and structural table extraction."""
import unittest
from unittest.mock import patch
import library


class EvidencePatch(unittest.TestCase):
    def test_csv_rejects_corrupted_content(self):
        for bad in ['Title,Year\n"Broken,2021\nNext,2022',
                    'Title, TITLE,Year\nOriginal,Replacement,2023',
                    'Title,Year\nOne, extra comma,2023',
                    'Title,Year\nAbc\x00,2023',
                    'Title,Year\nAbc\ufffd,2023']:
            with self.subTest(case=bad), self.assertRaises(ValueError):
                library.ingest(dict(text=bad))

    def test_csv_dialect_and_optional_tail(self):
        for sep in (';', '\t', ','):
            for end in ('\n','\r','\r\n'):
                text=f'"Title"{sep}"Year"{sep}"Journal"{end}"Care, participation{end}and place"{sep}2023{end}'
                result=library.ingest(dict(text=text))['records']
                self.assertEqual(len(result),1)
                self.assertEqual(result[0]['title'],'Care, participation and place')
                self.assertEqual(result[0]['year'],'2023')
                self.assertEqual(result[0]['journal'],'')
        text='\ufeff\tTitle\tYear\n1\tA\t2023'
        self.assertEqual(library.ingest(dict(text=text))['records'][0]['title'],'A')

    def test_open_filter_and_missing_date_notice(self):
        records=[dict(title='Open',isOpenAccess='Y'),dict(title='Closed',isOpenAccess='N')]
        with patch("library.request",return_value=dict(hitCount=2,resultList=dict(result=records))):
            result=library.search(dict(query='test',oa=True,yearFrom='2010'))
        self.assertEqual([x['title'] for x in result['records']],['Open'])
        self.assertIn("publication year",result['records'][0]['notice'])

    def test_empty_physical_row_ends_preceding_span(self):
        raw=b'<article><body><table><tbody><tr><td rowspan="2">Y</td><td>1</td></tr><tr/><tr><td>Z</td><td>2</td></tr></tbody></table></body></article>'
        with patch('library.request',return_value=raw):
            row=library.fulltext(dict(pmcid='PMC8'))['tableGrids'][0]['rows'][-1]
        self.assertEqual(row['source_row'],3)
        self.assertEqual(row['row_label'],'Z')
        self.assertEqual([c['column'] for c in row['cells']],[1,2])
