# CSV Sales Cleaner

A small Python tool (standard library only) for a very common chore: a sales
export arrives messy — duplicate rows, blank lines, stray spaces around
values, and dates in two different formats — and you need clean totals out
of it.

## What it does

Given a CSV with columns `date, product, quantity, unit_price`, it:

1. Skips blank lines and strips extra whitespace from every field
2. Normalises dates to `YYYY-MM-DD` (accepts `YYYY-MM-DD` and `DD/MM/YYYY`)
3. Removes exact duplicate rows (after cleaning)
4. Skips rows with missing or non-numeric values
5. Prints a summary — **total sales, sales by product, sales by date** —
   and writes it to `summary.txt`

## Usage

```bash
python3 clean_sales.py                      # reads sample_sales.csv
python3 clean_sales.py --input my_sales.csv --output my_summary.txt
```

## Sample data

`sample_sales.csv` contains 20 data rows with deliberate mess: 2 duplicate
rows, a blank line, products with extra spaces (`" Mug "`, `" Backpack "`),
and dates in both `YYYY-MM-DD` and `DD/MM/YYYY` formats. After cleaning,
18 rows are kept.

Example output:

```
Rows read: 20, kept: 18, duplicates removed: 2, invalid skipped: 0

Total sales: 547.48

Sales by product:
  Backpack: 119.98
  Desk Lamp: 140.00
  Mug: 80.00
  Notebook: 125.00
  Pen: 82.50
```

(Full output, including sales by date, is written to `summary.txt`.)

## License

MIT — see [LICENSE](LICENSE).
