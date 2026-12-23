"""Audit inventory turnover and days held with aligned start/end balance evidence."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation


def number(value, label):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label}: expected a finite number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{label}: expected a finite number") from None
    if not result.is_finite():
        raise ValueError(f"{label}: expected a finite number")
    return result


def nonnegative(value, label):
    result = number(value, label)
    if result < 0:
        raise ValueError(f"{label}: cannot be negative")
    return result


def iso(value):
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    parsed = date.fromisoformat(value)
    if str(parsed) != value:
        raise ValueError("date must be YYYY-MM-DD")
    return parsed


def identifier(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: nonempty text required")
    return value.strip()


def meta(row):
    return (identifier(row["entity"],"entity"),identifier(row["scope"],"scope"),
            identifier(row["currency"],"currency").upper())


def amount(row,key,allow_zero=True):
    scale=number(row["scale"],"scale")
    if scale<=0:
        raise ValueError("positive scale required")
    value=nonnegative(row["value"], key)*scale
    if not allow_zero and value==0:
        raise ValueError("positive value required")
    return value


def analyze(data):
    cogs=data["cost_of_sales"]
    opening=data["opening_inventory"]
    closing=data["closing_inventory"]
    start,end=iso(cogs["start"]),iso(cogs["end"])
    if end<start:
        raise ValueError("cost period invalid")
    if not meta(cogs)==meta(opening)==meta(closing):
        raise ValueError("entity, scope, currency mismatch")
    # Opening balance must be the immediately prior calendar day.
    if iso(opening["date"]).toordinal()!=start.toordinal()-1 or iso(closing["date"])!=end:
        raise ValueError("inventory balance dates do not bracket cost-of-sales period")
    period_days=(end-start).days+1
    a=amount(opening,"opening inventory")
    b=amount(closing,"closing inventory")
    c=amount(cogs,"cost of sales")
    avg=(a+b)/2
    turns=c/avg if avg>0 else None
    days=avg*period_days/c if c>0 and avg>0 else None
    return {"currency":meta(cogs)[2],"period_days":period_days,
            "opening_inventory_base":a,"closing_inventory_base":b,"average_inventory_base":avg,
            "cost_of_sales_base":c,"period_turnover":turns,
            "365_day_equivalent_turnover":turns*365/period_days if turns is not None else None,
            "days_inventory_held":days,"sources":{k:identifier(v["source"],"source") for k,v in
              (("cogs",cogs),("opening",opening),("closing",closing))},
            "warnings":["Zero denominator: applicable ratio unavailable"] if avg==0 or c==0 else []}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON input file, or - for stdin")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, parse_float=Decimal)
        else:
            with open(args.input, encoding="utf-8") as stream:
                data = json.load(stream, parse_float=Decimal)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        report = analyze(data)
        print(json.dumps(report, default=str, indent=2, sort_keys=True))
    except (OSError, KeyError, TypeError, ValueError, ArithmeticError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
