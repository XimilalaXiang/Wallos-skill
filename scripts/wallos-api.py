#!/usr/bin/env python3
"""Wallos API helper — used by the Wallos Cursor Skill."""

import argparse
import json
import os
import sys
import urllib.request
import urllib.parse
import urllib.error
from datetime import datetime, timedelta

BASE_URL = os.environ.get("WALLOS_URL", "").rstrip("/")
API_KEY = os.environ.get("WALLOS_API_KEY", "")

if not BASE_URL or not API_KEY:
    print(json.dumps({"error": "Set WALLOS_URL and WALLOS_API_KEY environment variables"}))
    sys.exit(1)


def _get(path: str, params: dict | None = None) -> dict:
    p = {"api_key": API_KEY}
    if params:
        p.update(params)
    url = f"{BASE_URL}{path}?{urllib.parse.urlencode(p)}"
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}", "body": e.read().decode()[:500]}
    except Exception as e:
        return {"error": str(e)}


def cmd_list(args):
    params = {}
    if args.active:
        params["state"] = "0"
    if args.inactive:
        params["state"] = "1"
    if args.sort:
        params["sort"] = args.sort
    if args.category:
        params["category"] = args.category
    if args.payment:
        params["payment"] = args.payment
    if args.convert:
        params["convert_currency"] = "true"
    data = _get("/api/subscriptions/get_subscriptions.php", params)
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_categories(args):
    data = _get("/api/categories/get_categories.php")
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_payments(args):
    data = _get("/api/payment_methods/get_payment_methods.php")
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_currencies(args):
    data = _get("/api/currencies/get_currencies.php")
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_household(args):
    data = _get("/api/household/get_household.php")
    print(json.dumps(data, ensure_ascii=False, indent=2))


def cmd_stats(args):
    data = _get("/api/subscriptions/get_subscriptions.php", {"convert_currency": "true"})
    if "error" in data:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    subs = data.get("subscriptions", [])
    active = [s for s in subs if not s.get("inactive", 0)]

    monthly_total = 0.0
    for s in active:
        price = float(s.get("price", 0))
        cycle = int(s.get("cycle", 3))
        freq = int(s.get("frequency", 1))
        if cycle == 1:  # daily
            monthly_total += price * 30 / freq
        elif cycle == 2:  # weekly
            monthly_total += price * 4.33 / freq
        elif cycle == 3:  # monthly
            monthly_total += price / freq
        elif cycle == 4:  # yearly
            monthly_total += price / (12 * freq)

    result = {
        "total_subscriptions": len(subs),
        "active": len(active),
        "inactive": len(subs) - len(active),
        "estimated_monthly_cost": round(monthly_total, 2),
        "estimated_yearly_cost": round(monthly_total * 12, 2),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_upcoming(args):
    data = _get("/api/subscriptions/get_subscriptions.php", {"sort": "next_payment", "state": "0", "convert_currency": "true"})
    if "error" in data:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    days = int(args.days) if args.days else 30
    cutoff = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d")
    subs = data.get("subscriptions", [])
    upcoming = [s for s in subs if s.get("next_payment", "9999-12-31") <= cutoff]
    result = {"upcoming_within_days": days, "count": len(upcoming), "subscriptions": upcoming}
    print(json.dumps(result, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description="Wallos API helper")
    sub = parser.add_subparsers(dest="command")

    p_list = sub.add_parser("list", help="List subscriptions")
    p_list.add_argument("--active", action="store_true")
    p_list.add_argument("--inactive", action="store_true")
    p_list.add_argument("--sort", choices=["name", "price", "next_payment", "id", "category_id"])
    p_list.add_argument("--category", help="Category ID filter")
    p_list.add_argument("--payment", help="Payment method ID filter")
    p_list.add_argument("--convert", action="store_true", help="Convert to main currency")
    p_list.set_defaults(func=cmd_list)

    p_cat = sub.add_parser("categories", help="List categories")
    p_cat.set_defaults(func=cmd_categories)

    p_pay = sub.add_parser("payments", help="List payment methods")
    p_pay.set_defaults(func=cmd_payments)

    p_cur = sub.add_parser("currencies", help="List currencies")
    p_cur.set_defaults(func=cmd_currencies)

    p_hh = sub.add_parser("household", help="List household members")
    p_hh.set_defaults(func=cmd_household)

    p_stats = sub.add_parser("stats", help="Spending statistics")
    p_stats.set_defaults(func=cmd_stats)

    p_up = sub.add_parser("upcoming", help="Upcoming payments")
    p_up.add_argument("--days", default="30", help="Look-ahead days (default 30)")
    p_up.set_defaults(func=cmd_upcoming)

    args = parser.parse_args()
    if not args.command:
        parser.print_help()
        sys.exit(1)
    args.func(args)


if __name__ == "__main__":
    main()
