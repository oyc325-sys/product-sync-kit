"""Pricing rules: turn supplier cost into a selling price."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace
from typing import Iterable, List

from .schema import Product


@dataclass(frozen=True)
class PricingRule:
    """Selling price = (cost + fixed_fee) * (1 + margin_percent / 100),
    rounded UP to the nearest `round_to` (e.g. 100 won).

    `minimum_price` is a floor applied after rounding.
    """

    margin_percent: float = 30.0
    fixed_fee: float = 0.0
    round_to: int = 100
    minimum_price: float = 0.0

    def __post_init__(self) -> None:
        if self.margin_percent < 0:
            raise ValueError("margin_percent must not be negative")
        if self.round_to < 1:
            raise ValueError("round_to must be at least 1")

    def price_for(self, cost: float) -> float:
        raw = (cost + self.fixed_fee) * (1 + self.margin_percent / 100)
        # Round to cents first so float noise (e.g. 13000.0000001) doesn't
        # bump the price up a whole step.
        raw = round(raw, 2)
        rounded = math.ceil(raw / self.round_to) * self.round_to
        return float(max(rounded, self.minimum_price))

    def apply(self, products: Iterable[Product]) -> List[Product]:
        """Return new Product objects with `price` filled in."""
        return [replace(p, price=self.price_for(p.cost)) for p in products]
