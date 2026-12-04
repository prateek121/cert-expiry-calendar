"""Schedule PQC migration reviews ahead of certificate renewals."""
import argparse
import csv
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from tool import iso_date, reminders


def review(inventory, plans, today):
    assets = reminders(inventory, today, date.max.toordinal())
    if not assets:
        raise ValueError("empty certificate inventory")
    reader = csv.DictReader(plans, strict=True)
    if reader.fieldnames != ["name", "owner", "lead_days", "evidence_ref"]:
        raise ValueError("expected headers name,owner,lead_days,evidence_ref")
    by_name = {}
    names = {asset["name"] for asset in assets}
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(f"incomplete plan at line {reader.line_num}")
        name, owner, lead, evidence = (row[key].strip() for key in reader.fieldnames)
        if name not in names or name in by_name:
            raise ValueError(f"unknown or duplicate certificate at line {reader.line_num}")
        if lead and not (lead.isascii() and lead.isdecimal()):
            raise ValueError(f"expected nonnegative lead_days at line {reader.line_num}")
        by_name[name] = (owner, int(lead) if lead else None, evidence)
    report = []
    for asset in assets:
        name = asset["name"]
        owner, lead, evidence = by_name.get(name, ("", None, ""))
        remaining = asset["days_remaining"]
        flags = []
        if name not in by_name:
            flags.append("missing_plan")
        else:
            if not owner:
                flags.append("assign_owner")
            if lead is None:
                flags.append("estimate_lead_time")
            if not evidence:
                flags.append("record_evidence")
        if remaining < 0:
            flags.append("past_expiry")
        elif lead is not None and remaining <= lead:
            flags.append("review_window_open")
        report.append({**asset, "owner": owner or None, "lead_days": lead,
                       "evidence_ref": evidence or None, "flags": flags})
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("plans", type=Path)
    parser.add_argument("--as-of", type=iso_date, default=datetime.now(timezone.utc).date())
    args = parser.parse_args()
    try:
        with args.inventory.open(encoding="utf-8-sig", newline="") as inv, args.plans.open(
            encoding="utf-8-sig", newline=""
        ) as plans:
            results = review(inv, plans, args.as_of)
    except (ValueError, OSError, csv.Error) as exc:
        parser.exit(2, f"Input error: {exc}\n")
    print(json.dumps(results, indent=2))
    return int(any(row["flags"] for row in results))


if __name__ == "__main__":
    sys.exit(main())
