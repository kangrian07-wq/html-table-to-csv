#!/usr/bin/env python3
"""Extract HTML tables into CSV files, locally.

Handles colspan/rowspan by repeating the spanned cell, strips nested tags,
and unescapes entities. Works on a saved .html file or stdin -- paste a
table from a web page, save it, get a spreadsheet-ready CSV. Stdlib only.
"""
import argparse, csv, io, sys
from html.parser import HTMLParser

class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables, self._table, self._row, self._cell = [], None, None, None
        self._spans = {}  # col -> [value, rows_left]
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table":
            self._table, self._spans = [], {}
        elif tag == "tr" and self._table is not None:
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._cell = {"text": [], "colspan": int(a.get("colspan", 1) or 1),
                          "rowspan": int(a.get("rowspan", 1) or 1)}
        elif tag == "br" and self._cell is not None:
            self._cell["text"].append(" ")
    def handle_data(self, data):
        if self._cell is not None:
            self._cell["text"].append(data)
    def handle_endtag(self, tag):
        if tag in ("td", "th") and self._cell is not None:
            value = " ".join("".join(self._cell["text"]).split())
            col = len(self._row)
            while col in self._spans and self._spans[col][1] > 0:
                self._row.append(self._spans[col][0]); col += 1
            for i in range(self._cell["colspan"]):
                self._row.append(value)
                if self._cell["rowspan"] > 1:
                    self._spans[col + i] = [value, self._cell["rowspan"] - 1, True]
            self._cell = None
        elif tag == "tr" and self._row is not None:
            col = len(self._row)
            while col in self._spans and self._spans[col][1] > 0:
                self._row.append(self._spans[col][0]); col += 1
            for v in self._spans.values():
                if len(v) > 2 and v[2]:
                    v[2] = False  # created this row: starts counting next row
                elif v[1] > 0:
                    v[1] -= 1
            if self._row:
                self._table.append(self._row)
            self._row = None
        elif tag == "table" and self._table is not None:
            self.tables.append(self._table)
            self._table = None

def extract_tables(html):
    p = TableParser(); p.feed(html); return p.tables

def table_to_csv(rows):
    buf = io.StringIO()
    csv.writer(buf).writerows(rows)
    return buf.getvalue()

def main(argv=None):
    p = argparse.ArgumentParser(description="Extract HTML tables to CSV.")
    p.add_argument("file", nargs="?", help="HTML file (default: stdin)")
    p.add_argument("--table", type=int, default=1, help="which table, 1-based (default 1)")
    p.add_argument("--list", action="store_true", help="list tables and sizes, write nothing")
    a = p.parse_args(argv)
    html = open(a.file, encoding="utf-8", errors="replace").read() if a.file else sys.stdin.read()
    tables = extract_tables(html)
    if not tables:
        print("no <table> found", file=sys.stderr); return 1
    if a.list:
        for i, t in enumerate(tables, 1):
            print(f"table {i}: {len(t)} rows x {max(len(r) for r in t)} cols")
        return 0
    if not 1 <= a.table <= len(tables):
        print(f"table {a.table} out of range (found {len(tables)})", file=sys.stderr); return 1
    sys.stdout.write(table_to_csv(tables[a.table - 1]))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
