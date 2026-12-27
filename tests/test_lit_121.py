"""Regression checks for citation transfers and unambiguous table values."""
import base64
import unittest
from unittest.mock import patch
import library


def article(table):
    xml = ('<article><front><article-meta><article-id pub-id-type="pmcid">PMC88</article-id>'
           '</article-meta></front><body><table>' + table + '</table></body></article>')
    with patch('library.request', side_effect=AssertionError("Network unavailable")):
        return library.fulltext(dict(pmcid='PMC88',xmlFile=base64.b64encode(xml.encode()).decode()))


class Literature121(unittest.TestCase):
    def test_whole_column_span_without_explicit_tbody(self):
        data = article('<tr><td rowspan="0">Clinic</td><td>2</td></tr><tr><td>5</td></tr>')
        first, second = data['tableGrids'][0]['rows']
        self.assertEqual(first['cells'][0]['rowspan'],2)
        self.assertEqual(second['row_label'],'Clinic')
        self.assertEqual(second['cells'][0]['column'],2)

    def test_pasted_csv_with_ris_like_values(self):
        data = library.ingest(dict(text='Title,Abstract\nFirst,"Header\nTI - next"\nTI - symptoms,Second'))
        first,second = data['records']
        self.assertEqual(first['abstract'],'Header TI - next')
        self.assertEqual(second['title'],'TI - symptoms')
        self.assertEqual(second['source'],'CSV')

    def test_footnotes_are_not_extra_digits(self):
        article_data = article("""<tbody><tr><td>A</td>
             <td>21<sup><xref ref-type="table-fn">3</xref></sup></td>
             <td>12<xref ref-type="table-fn">1</xref></td>
             <td>5<break/>1</td><td><bold>21</bold></td>
             <td>10<sup>2</sup></td><td>O<sub>2</sub></td></tr></tbody>""")
        cells = article_data['tableGrids'][0]['rows'][0]['cells']
        self.assertEqual([c['raw_text'] for c in cells],['A','213','121','51','21','102','O2'])
        self.assertEqual([c['value'] for c in cells],['A','21^[3]','12[1]','5 1','21','10^[2]','O_[2]'])
        self.assertIn('21^[3]', article_data['passages'][0]['text'])

    def test_combined_span_stays_grouped_until_actual_end(self):
        data = article("""<thead><tr><th>Topic</th><th>West</th><th>East</th><th>Other</th></tr></thead>
        <tbody><tr><td>A</td><td colspan="2" rowspan="3">17</td><td>12</td></tr>
        <tr/><tr><td>B</td><td>22</td></tr>
        <tr><td>C</td><td>2</td><td>8</td><td>7</td></tr></tbody>""")
        self.assertEqual(data['passages'][2]['text'],'Topic = B | West + East = 17 | Other = 22')
        self.assertEqual(data['passages'][3]['text'],'Topic = C | West = 2 | East = 8 | Other = 7')
        row = data['tableGrids'][0]['rows'][1]
        self.assertEqual(row['source_row'], 4)
        self.assertEqual([c['column'] for c in row['cells']],[1,4])

    def test_ris_accession_disambiguation(self):
        def ris(fields):
            return library.ingest({'text':'TY  - JOUR\nTI  - Example\n'+fields+'\nER  - '})['records'][0]
        linked = ris('AN  - PMID: 123\nAN  - PMC456')
        self.assertEqual((linked['pmid'],linked['pmcid']),('123','PMC456'))
        self.assertEqual(ris('AN  - 321\nDB  - PubMed')['pmid'],'321')
        self.assertFalse(ris('AN  - 321\nDB  - Other')['pmid'])
        self.assertFalse(ris('AN  - PMID: 123\nAN  - PMID: 789')['pmid'])

    def test_csv_common_field_names(self):
        text = 'Article_Title,Publication_Year,Article_DOI,Source_Title\nExample,2024,10.5555/J,Journal'
        row = library.ingest({'text':text})['records'][0]
        self.assertEqual((row['title'],row['year'],row['doi'],row['journal']),
                         ('Example','2024','10.5555/j','Journal'))
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            library.ingest({'text':'Title,Publication Year,Publication_Year\nExample,2024,2025'})


if __name__ == '__main__':
    unittest.main()
