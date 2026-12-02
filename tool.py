"""Report upcoming or overdue certificates from a local inventory."""
import argparse
import csv
import json
import re
import sys
from datetime import date, datetime, timezone
from pathlib import Path


def iso_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError("expected YYYY-MM-DD")
    return date.fromisoformat(value)


def reminders(stream, today, days):
    reader = csv.DictReader(stream, strict=True)
    if reader.fieldnames != ["name", "expires"]:
        raise ValueError("expected exactly two headers: name,expires")
    seen = set()
    result = []
    for row in reader:
        name = (row["name"] or "").strip()
        if not name or name in seen or None in row or not row["expires"]:
            raise ValueError(f"invalid or duplicate row at line {reader.line_num}")
        seen.add(name)
        try:
            expires = iso_date(row["expires"].strip())
        except ValueError as exc:
            raise ValueError(f"invalid expires date at line {reader.line_num}") from exc
        remaining = (expires - today).days
        if remaining <= days:
            result.append({"name": name, "expires": expires.isoformat(), "days_remaining": remaining})
    return sorted(result, key=lambda item: (item["days_remaining"], item["name"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--days", type=int, default=30, help="include dates through this many days ahead")
    parser.add_argument("--as-of", type=iso_date, default=datetime.now(timezone.utc).date())
    args = parser.parse_args()
    if args.days < 0:
        parser.error("--days must be nonnegative")
    try:
        with args.inventory.open(encoding="utf-8-sig", newline="") as stream:
            result = reminders(stream, args.as_of, args.days)
    except (OSError, ValueError, csv.Error) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return int(bool(result))


if __name__ == "__main__":
    sys.exit(main())
