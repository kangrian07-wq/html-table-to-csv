import unittest
from html_table_to_csv import extract_tables, table_to_csv

HTML = """<table><tr><th>Name</th><th>City</th></tr>
<tr><td rowspan="2">Ana</td><td>Jakarta</td></tr>
<tr><td>Bandung</td></tr>
<tr><td colspan="2">Total &amp; summary</td></tr></table>
<table><tr><td>second</td></tr></table>"""

class TestExtract(unittest.TestCase):
    def test_spans_and_entities(self):
        tables = extract_tables(HTML)
        self.assertEqual(len(tables), 2)
        self.assertEqual(tables[0][1], ["Ana", "Jakarta"])
        self.assertEqual(tables[0][2], ["Ana", "Bandung"])       # rowspan repeated
        self.assertEqual(tables[0][3], ["Total & summary", "Total & summary"])  # colspan
    def test_csv_quoting(self):
        out = table_to_csv([["a,b", 'say "hi"']])
        self.assertEqual(out.strip(), '"a,b","say ""hi"""')
    def test_no_table(self):
        self.assertEqual(extract_tables("<p>none</p>"), [])

if __name__ == "__main__":
    unittest.main()
