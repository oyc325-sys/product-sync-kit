"""Read supplier product files (CSV) into standard Product objects."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

from ..schema import Option, Product

# Accepted header names (lower-cased) -> canonical field name.
HEADER_ALIASES: Dict[str, str] = {
    "sku": "sku", "code": "sku", "상품코드": "sku", "자체상품코드": "sku",
    "name": "name", "product_name": "name", "상품명": "name",
    "cost": "cost", "supply_price": "cost", "원가": "cost", "공급가": "cost",
    "description": "description", "상세설명": "description",
    "image_urls": "image_urls", "images": "image_urls", "이미지": "image_urls",
    "options": "options", "옵션": "options",
    "stock": "stock", "재고": "stock",
    "supplier": "supplier", "공급사": "supplier",
}

REQUIRED = ("sku", "name", "cost")


class InputFileError(ValueError):
    """Raised when the input file can't be turned into products.

    `errors` lists (line_number, message) for every bad row.
    """

    def __init__(self, errors: List[Tuple[int, str]]):
        self.errors = errors
        lines = "\n".join(f"  line {n}: {msg}" for n, msg in errors)
        super().__init__(f"{len(errors)} problem(s) in input:\n{lines}")


def parse_options(text: str) -> List[Option]:
    """Parse 'Color=Black/White;Size=S/M/L' into Option objects."""
    options = []
    for part in (text or "").split(";"):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise ValueError(f"option '{part}' must look like Name=Value1/Value2")
        name, values = part.split("=", 1)
        options.append(Option(name, values.split("/")))
    return options


def _number(text: str) -> float:
    return float(text.replace(",", "").replace("원", "").strip())


def _row_to_product(row: Dict[str, str]) -> Product:
    stock_text = row.get("stock", "").strip()
    return Product(
        sku=row.get("sku", ""),
        name=row.get("name", ""),
        cost=_number(row.get("cost", "")),
        description=row.get("description", "").strip(),
        image_urls=[u.strip() for u in row.get("image_urls", "").split("|") if u.strip()],
        options=parse_options(row.get("options", "")),
        stock=int(_number(stock_text)) if stock_text else None,
        supplier=row.get("supplier", "").strip(),
    )


def read_csv(path: Union[str, Path], encoding: Optional[str] = None) -> List[Product]:
    """Read a CSV file. Tries UTF-8 (with or without BOM), then CP949,
    which Korean Excel often uses. All bad rows are reported together.
    """
    path = Path(path)
    encodings = [encoding] if encoding else ["utf-8-sig", "cp949"]
    last_error: Optional[Exception] = None
    for enc in encodings:
        try:
            with path.open(newline="", encoding=enc) as f:
                return _read_rows(csv.DictReader(f))
        except UnicodeDecodeError as e:
            last_error = e
    raise ValueError(f"Could not decode {path} as {', '.join(encodings)}") from last_error


def _read_rows(reader: csv.DictReader) -> List[Product]:
    mapping = {h: HEADER_ALIASES.get(h.strip().lower(), h.strip().lower())
               for h in (reader.fieldnames or [])}
    missing = [f for f in REQUIRED if f not in mapping.values()]
    if missing:
        raise InputFileError([(1, f"missing required column(s): {', '.join(missing)}")])

    products: List[Product] = []
    errors: List[Tuple[int, str]] = []
    seen_skus = set()
    for line_no, raw in enumerate(reader, start=2):
        row = {mapping[k]: (v or "") for k, v in raw.items() if k is not None}
        if not any(v.strip() for v in row.values()):
            continue  # skip blank lines
        try:
            product = _row_to_product(row)
        except ValueError as e:
            errors.append((line_no, str(e)))
            continue
        if product.sku in seen_skus:
            errors.append((line_no, f"duplicate sku '{product.sku}'"))
            continue
        seen_skus.add(product.sku)
        products.append(product)

    if errors:
        raise InputFileError(errors)
    return products
