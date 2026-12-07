"""Command-line interface: product-sync <file.csv> [options]"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from .exporters.cafe24 import Cafe24Exporter, to_payload
from .importers import InputFileError, read_csv
from .pricing import PricingRule


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="product-sync",
        description="Import supplier products from CSV, apply pricing, and upload to Cafe24.",
    )
    p.add_argument("csv", help="supplier product CSV file")
    p.add_argument("--margin", type=float, default=30, help="margin percent (default 30)")
    p.add_argument("--fee", type=float, default=0, help="fixed fee added to cost before margin")
    p.add_argument("--round", dest="round_to", type=int, default=100,
                   help="round price up to this unit (default 100)")
    p.add_argument("--min-price", type=float, default=0, help="minimum selling price")
    p.add_argument("--publish", action="store_true",
                   help="make products visible and for sale (default: hidden)")
    p.add_argument("--dry-run", action="store_true",
                   help="print the Cafe24 payloads without uploading")
    p.add_argument("--encoding", help="force input encoding, e.g. utf-8 or cp949")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        products = read_csv(args.csv, encoding=args.encoding)
    except (InputFileError, ValueError, OSError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    rule = PricingRule(args.margin, args.fee, args.round_to, args.min_price)
    products = rule.apply(products)
    print(f"Loaded {len(products)} product(s) from {args.csv}", file=sys.stderr)

    if args.dry_run:
        for prod in products:
            print(json.dumps(to_payload(prod, publish=args.publish), ensure_ascii=False, indent=2))
        return 0

    mall_id = os.environ.get("CAFE24_MALL_ID", "")
    token = os.environ.get("CAFE24_ACCESS_TOKEN", "")
    if not mall_id or not token:
        print("error: set CAFE24_MALL_ID and CAFE24_ACCESS_TOKEN (or use --dry-run)",
              file=sys.stderr)
        return 2

    exporter = Cafe24Exporter(mall_id, token, api_version=os.environ.get("CAFE24_API_VERSION") or None)
    results = exporter.upload(products, publish=args.publish)
    failed = 0
    for r in results:
        if r.ok:
            print(f"OK    {r.sku} -> product_no {r.product_no}")
        else:
            failed += 1
            print(f"FAIL  {r.sku}: {r.error}")
    print(f"{len(results) - failed} uploaded, {failed} failed", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
