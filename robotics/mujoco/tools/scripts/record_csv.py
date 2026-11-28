#!/usr/bin/env python3
"""Extract a single numeric CSV stream headed by time or time_s from stdout."""
import csv
import math
import sys

writer = csv.writer(sys.stdout, lineterminator="\n")
header = None
count = 0
previous = -math.inf
for line in sys.stdin:
    row = next(csv.reader([line.strip()]))
    if not row:
        continue
    if header is None:
        if row[0] in ("time", "time_s") and len(row) > 1:
            if len(set(row)) != len(row) or any(not x for x in row):
                sys.exit("Invalid CSV header")
            header = row
            writer.writerow(row)
        continue
    try:
        float(row[0])
    except ValueError:
        if row[0] in ("time", "time_s"):
            sys.exit("Duplicate CSV header")
        continue  # diagnostic text is not telemetry
    try:
        numbers = [float(x) for x in row]
    except ValueError:
        sys.exit(f"Invalid numeric CSV row: {row}")
    if len(row) != len(header) or not all(map(math.isfinite, numbers)):
        sys.exit(f"Invalid CSV row: {row}")
    if numbers[0] <= previous:
        sys.exit("CSV timestamps must strictly increase")
    previous = numbers[0]
    writer.writerow(row)
    count += 1
if header is None or count < 2:
    sys.exit("No valid telemetry: expected time/time_s header and at least two rows")
