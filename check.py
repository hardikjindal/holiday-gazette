"""Check every data file. Use --write to also rebuild holidays.json."""
import csv
import datetime as dt
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
FIELDS = ["date", "name_local", "name_en", "region", "type", "status", "source_url", "checked_on"]
TYPES = {"public", "government", "bank", "optional"}
STATUSES = {"confirmed", "tentative"}


def check(text, region, year, today):
    """Return (rows, errors) for one file's text."""
    reader = csv.DictReader(io.StringIO(text), strict=True)
    if reader.fieldnames != FIELDS:
        return [], [f"header must be {','.join(FIELDS)}"]
    rows, errors, seen = [], [], set()
    for n, row in enumerate(reader, 2):
        if None in row or None in row.values():
            errors.append(f"line {n}: wrong number of columns")
            continue
        rows.append(row)
        for field, value in row.items():
            if value != value.strip() or (not value and field != "name_local"):
                errors.append(f"line {n}: {field} is empty or has extra spaces")
        for field in ("date", "checked_on"):
            try:
                if dt.date.fromisoformat(row[field]).isoformat() != row[field]:
                    raise ValueError
            except ValueError:
                errors.append(f"line {n}: {field} must be a real YYYY-MM-DD date")
        if row["date"][:4] != year:
            errors.append(f"line {n}: date is not in {year}")
        # One day of slack: contributors can be ahead of the CI server's UTC date.
        if row["checked_on"] > (today + dt.timedelta(days=1)).isoformat():
            errors.append(f"line {n}: checked_on is in the future")
        if row["region"] != region:
            errors.append(f"line {n}: region must be {region}")
        if row["type"] not in TYPES:
            errors.append(f"line {n}: type must be one of {sorted(TYPES)}")
        if row["status"] not in STATUSES:
            errors.append(f"line {n}: status must be one of {sorted(STATUSES)}")
        if not row["source_url"].startswith("https://"):
            errors.append(f"line {n}: source_url must start with https://")
        key = (row["date"], row["name_en"], row["type"])
        if key in seen:
            errors.append(f"line {n}: duplicate row")
        seen.add(key)
    if [r["date"] for r in rows] != sorted(r["date"] for r in rows):
        errors.append("rows must be sorted by date")
    if not rows and not errors:
        errors.append("file has no rows")
    return rows, errors


def main():
    codes = {r["code"] for r in csv.DictReader((ROOT / "regions.csv").open(encoding="utf-8"))}
    everything, failed = [], False
    for path in sorted((ROOT / "data").glob("**/*")):
        if path.is_dir():
            continue
        region, year = path.parent.name, path.stem
        rows, errors = check(path.read_text(encoding="utf-8"), region, year, dt.date.today())
        if region not in codes or path.suffix != ".csv" or path.parent.parent != ROOT / "data":
            errors.append("path must be data/<code from regions.csv>/<year>.csv")
        everything += rows
        failed = failed or bool(errors)
        print(f"{region} {year}: {len(rows)} rows")
        for error in errors:
            print(f"  ERROR {error}")
        if not errors:
            # Weekdays let a reviewer compare with the printed source.
            for r in rows:
                print(f"  {r['date']} {dt.date.fromisoformat(r['date']):%a} {r['type']:<10} {r['name_en']}")
    output = "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in everything) + "\n]\n"
    target = ROOT / "holidays.json"
    if failed or not everything:
        return "Fix the errors above."
    if "--write" in sys.argv:
        target.write_text(output, encoding="utf-8", newline="\n")
    elif not target.exists() or target.read_text(encoding="utf-8") != output:
        return "holidays.json is out of date. Run: python check.py --write"
    print(f"OK: {len(everything)} rows")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
