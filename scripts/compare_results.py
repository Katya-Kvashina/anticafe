"""Сравнение CSV Python и Java независимо от перевода строк."""
import csv
import sys
from pathlib import Path
def compare(left,right):
    left,right=Path(left),Path(right)
    expected={f"{s}_{kind}.csv" for s in ("first","best","worst") for kind in ("visits","timeline")}
    assert {p.name for p in left.glob("*.csv")}==expected, "Missing/unexpected Python CSV"
    assert {p.name for p in right.glob("*.csv")}==expected, "Missing/unexpected Java CSV"
    for name in sorted(expected):
        def rows(p):
            with p.open(newline="",encoding="utf8") as f:return list(csv.reader(f))
        a,b=rows(left/name),rows(right/name)
        if a!=b:raise AssertionError(f"Different results: {name}")
        print(f"MATCH {name}: {len(a)-1} rows")
    print(f"Matched {len(expected)}/{len(expected)} CSV files")
if __name__=="__main__":
    if len(sys.argv)!=3:raise SystemExit("Usage: compare_results.py <Python output> <Java output>")
    compare(*sys.argv[1:])
