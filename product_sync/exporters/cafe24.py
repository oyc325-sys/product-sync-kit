"""Cafe24 Admin API exporter.

Docs: https://developers.cafe24.com/docs/en/api/admin/

You need an OAuth 2.0 access token with the `mall.write_product` scope.
Create an app in the Cafe24 Developers center to get one.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests

from ..schema import Product


@dataclass
class UploadResult:
    sku: str
    ok: bool
    product_no: Optional[int] = None
    error: str = ""


def _fmt_price(value: Optional[float]) -> str:
    if value is None:
        raise ValueError("price is not set; apply a PricingRule first")
    return f"{value:.2f}"


def to_payload(product: Product, shop_no: int = 1, publish: bool = False) -> Dict[str, Any]:
    """Map a standard Product to a Cafe24 'create product' request body."""
    flag = "T" if publish else "F"
    request: Dict[str, Any] = {
        "product_name": product.name,
        "custom_product_code": product.sku,
        "supply_price": _fmt_price(product.cost),
        "price": _fmt_price(product.price),
        "display": flag,
        "selling": flag,
    }
    description = product.description
    if product.image_urls:
        # Cafe24 product images must be uploaded to Cafe24 storage separately.
        # Until that is implemented, show supplier images in the description.
        imgs = "".join(f'<p><img src="{u}" alt=""></p>' for u in product.image_urls)
        description = imgs + description
    if description:
        request["description"] = description
    if product.options:
        request["has_option"] = "T"
        request["option_type"] = "T"  # combination options
        request["options"] = [
            {"name": o.name, "value": o.values} for o in product.options
        ]
    return {"shop_no": shop_no, "request": request}


class Cafe24Exporter:
    def __init__(
        self,
        mall_id: str,
        access_token: str,
        api_version: Optional[str] = None,
        shop_no: int = 1,
        session: Optional[requests.Session] = None,
        max_retries: int = 3,
    ):
        if not mall_id or not access_token:
            raise ValueError("mall_id and access_token are required")
        self.base_url = f"https://{mall_id}.cafe24api.com/api/v2/admin"
        self.shop_no = shop_no
        self.max_retries = max_retries
        self.session = session or requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        })
        if api_version:
            self.session.headers["X-Cafe24-Api-Version"] = api_version

    def create_product(self, product: Product, publish: bool = False) -> UploadResult:
        payload = to_payload(product, shop_no=self.shop_no, publish=publish)
        url = f"{self.base_url}/products"
        for attempt in range(self.max_retries + 1):
            resp = self.session.post(url, json=payload, timeout=30)
            if resp.status_code == 429 and attempt < self.max_retries:
                # Rate limited: back off and retry.
                time.sleep(float(resp.headers.get("Retry-After", 2 ** attempt)))
                continue
            break
        if resp.status_code in (200, 201):
            data = resp.json().get("product", {})
            return UploadResult(product.sku, True, data.get("product_no"))
        try:
            message = resp.json().get("error", {}).get("message", resp.text)
        except ValueError:
            message = resp.text
        return UploadResult(product.sku, False, error=f"HTTP {resp.status_code}: {message}")

    def upload(self, products: List[Product], publish: bool = False) -> List[UploadResult]:
        """Create each product. One failure does not stop the rest."""
        results = []
        for p in products:
            try:
                results.append(self.create_product(p, publish=publish))
            except (requests.RequestException, ValueError) as e:
                results.append(UploadResult(p.sku, False, error=str(e)))
        return results
