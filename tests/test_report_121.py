"""Validate exact table values and Word layout for long signed bounds."""
import unittest
from io import BytesIO
from docx import Document
from report import render, table_widths

class ReportWidth(unittest.TestCase):
    def test_limits_stay_numeric(self):
        grid=[['Estimate','Low','High','Margin','Lower','Upper','Result'],
              ['-0.015185','-0.090979597816188448','0.075723767377282226','0.05','No','No','Not established']]
        doc=Document(BytesIO(render({'sections':[{'heading':'Limits','rows':grid}]})))
        table=doc.tables[0]
        self.assertEqual([[v.text for v in r.cells] for r in table.rows],grid)
        widths=[c.width.inches for c in table.columns]
        self.assertAlmostEqual(sum(widths),6.55,places=2)
        self.assertGreater(min(widths[1:3]),1.4)
        self.assertGreaterEqual(min(widths),.719)
    def test_other_tables(self):
        for n in range(1,9):
            for v in ('1.23','-1.444444444444444e-122','0'*55):
                w=table_widths([['A']*n,[v]+['0']*(n-1)],n)
                self.assertAlmostEqual(sum(w),6.55)
                self.assertGreaterEqual(min(w),.719)
        self.assertRaises(ValueError,table_widths,[['Value'],['2','3']],1)

