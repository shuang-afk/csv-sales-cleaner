#!/usr/bin/env python3
"""Clean a messy sales CSV and summarise it.

Input CSV columns: date, product, quantity, unit_price

Cleaning steps:
  * skip blank lines
  * strip extra whitespace from every field
  * normalise dates to YYYY-MM-DD (accepts YYYY-MM-DD and DD/MM/YYYY)
  * drop exact duplicate rows (after cleaning)
  * skip rows with missing or non-numeric quantity / unit_price

Output: a summary (total sales, sales by product, sales by date) printed to
stdout and written to a summary file (default: summary.txt).
"""

import argparse
import csv
import sys
from collections import defaultdict
from datetime import datetime

DATE_FORMATS = ("%Y-%m-%d", "%d/%m/%Y")


def normalise_date(raw):
    """Return the date as YYYY-MM-DD, or None if it cannot be parsed."""
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(raw, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None


def clean_rows(rows):
    """Clean raw csv.DictReader rows. Returns (cleaned, stats dict)."""
    cleaned = []
    seen = set()
    stats = {"read": 0, "duplicates": 0, "invalid": 0}

    for row in rows:
        stats["read"] += 1
        try:
            date = normalise_date((row.get("date") or "").strip())
            product = (row.get("product") or "").strip()
            quantity = int((row.get("quantity") or "").strip())
            unit_price = float((row.get("unit_price") or "").strip())
        except ValueError:
            stats["invalid"] += 1
            continue
        if date is None or not product or quantity <= 0 or unit_price < 0:
            stats["invalid"] += 1
            continue

        key = (date, product, quantity, unit_price)
        if key in seen:
            stats["duplicates"] += 1
            continue
        seen.add(key)
        cleaned.append({
            "date": date,
            "product": product,
            "quantity": quantity,
            "unit_price": unit_price,
            "amount": round(quantity * unit_price, 2),
        })

    return cleaned, stats


def summarise(cleaned):
    """Build the summary text for a list of cleaned rows."""
    total = round(sum(r["amount"] for r in cleaned), 2)
    by_product = defaultdict(float)
    by_date = defaultdict(float)
    for r in cleaned:
        by_product[r["product"]] += r["amount"]
        by_date[r["date"]] += r["amount"]

    lines = [f"Total sales: {total:.2f}", "", "Sales by product:"]
    for product in sorted(by_product):
        lines.append(f"  {product}: {by_product[product]:.2f}")
    lines += ["", "Sales by date:"]
    for date in sorted(by_date):
        lines.append(f"  {date}: {by_date[date]:.2f}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Clean a messy sales CSV and summarise it.")
    parser.add_argument("--input", default="sample_sales.csv",
                        help="Input CSV file (default: sample_sales.csv)")
    parser.add_argument("--output", default="summary.txt",
                        help="Summary output file (default: summary.txt)")
    args = parser.parse_args()

    with open(args.input, newline="", encoding="utf-8") as f:
        # Blank lines in the file are skipped by the csv module / DictReader.
        rows = [row for row in csv.DictReader(f) if row and any(
            (v or "").strip() for v in row.values())]
    cleaned, stats = clean_rows(rows)

    summary = summarise(cleaned)
    header = (f"Rows read: {stats['read']}, kept: {len(cleaned)}, "
              f"duplicates removed: {stats['duplicates']}, "
              f"invalid skipped: {stats['invalid']}\n\n")
    output = header + summary

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(output)
    print(output, end="")
    print(f"(summary written to {args.output})", file=sys.stderr)


if __name__ == "__main__":
    main()
