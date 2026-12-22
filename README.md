# html-table-to-csv

Extract tables from an HTML file into CSV — `colspan`/`rowspan` handled by
repeating the spanned cell, nested tags stripped, entities unescaped.
Save a page (or paste its table HTML), get a spreadsheet-ready CSV.
Zero dependencies.

## Try it in 1 minute

```bash
git clone https://github.com/kangrian07-wq/html-table-to-csv
cd html-table-to-csv
python3 html_table_to_csv.py examples/page.html
# Product,Price
# Coffee,15000
# Tea,10000
python3 html_table_to_csv.py page.html --list      # how many tables, what size
python3 html_table_to_csv.py page.html --table 2 > second.csv
cat page.html | python3 html_table_to_csv.py       # or via stdin
```

## Tests

```bash
python3 -m unittest -v
```
