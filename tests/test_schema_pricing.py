import pytest

from product_sync import Option, PricingRule, Product


def test_product_requires_sku_and_name():
    with pytest.raises(ValueError):
        Product(sku=" ", name="Shirt", cost=1000)
    with pytest.raises(ValueError):
        Product(sku="A1", name="", cost=1000)


def test_negative_cost_rejected():
    with pytest.raises(ValueError):
        Product(sku="A1", name="Shirt", cost=-1)


def test_option_strips_empty_values():
    opt = Option("Color", ["Black", " ", "White "])
    assert opt.values == ["Black", "White"]


def test_pricing_margin_and_round_up():
    rule = PricingRule(margin_percent=30, round_to=100)
    assert rule.price_for(10000) == 13000.0
    assert rule.price_for(10001) == 13100.0  # 13001.3 -> rounded up


def test_pricing_fixed_fee_and_minimum():
    rule = PricingRule(margin_percent=0, fixed_fee=3000, round_to=1000, minimum_price=9900)
    assert rule.price_for(1000) == 9900.0
    assert rule.price_for(8000) == 11000.0


def test_apply_returns_new_products():
    p = Product(sku="A1", name="Shirt", cost=10000)
    [priced] = PricingRule(margin_percent=50).apply([p])
    assert priced.price == 15000.0
    assert p.price is None
