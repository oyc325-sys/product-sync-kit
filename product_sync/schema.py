"""Standard product model shared by all importers and exporters."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Option:
    """One option axis, e.g. name="Color", values=["Black", "White"]."""

    name: str
    values: List[str]

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        self.values = [v.strip() for v in self.values if v and v.strip()]
        if not self.name:
            raise ValueError("Option name must not be empty")
        if not self.values:
            raise ValueError(f"Option '{self.name}' has no values")


@dataclass
class Product:
    """A storefront-neutral product.

    `cost` is what you pay the supplier. `price` is the selling price and is
    usually filled in by a PricingRule.
    """

    sku: str
    name: str
    cost: float
    price: Optional[float] = None
    description: str = ""
    image_urls: List[str] = field(default_factory=list)
    options: List[Option] = field(default_factory=list)
    stock: Optional[int] = None
    supplier: str = ""

    def __post_init__(self) -> None:
        self.sku = self.sku.strip()
        self.name = self.name.strip()
        if not self.sku:
            raise ValueError("Product sku must not be empty")
        if not self.name:
            raise ValueError(f"Product {self.sku}: name must not be empty")
        if self.cost < 0:
            raise ValueError(f"Product {self.sku}: cost must not be negative")
        if self.stock is not None and self.stock < 0:
            raise ValueError(f"Product {self.sku}: stock must not be negative")

    @property
    def has_options(self) -> bool:
        return bool(self.options)
