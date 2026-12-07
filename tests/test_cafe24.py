from unittest.mock import MagicMock

import pytest

from product_sync import Option, PricingRule, Product
from product_sync.exporters import Cafe24Exporter
from product_sync.exporters.cafe24 import to_payload


def priced(**kw):
    p = Product(sku="TS-001", name="Tee", cost=8500, **kw)
    return PricingRule(margin_percent=30).apply([p])[0]


def test_payload_basic_fields_hidden_by_default():
    body = to_payload(priced())
    req = body["request"]
    assert body["shop_no"] == 1
    assert req["product_name"] == "Tee"
    assert req["custom_product_code"] == "TS-001"
    assert req["supply_price"] == "8500.00"
    assert req["price"] == "11100.00"
    assert req["display"] == "F" and req["selling"] == "F"


def test_payload_publish_options_and_images():
    p = priced(options=[Option("Color", ["Black", "White"])],
               image_urls=["https://x/1.jpg"], description="<p>hi</p>")
    req = to_payload(p, publish=True)["request"]
    assert req["display"] == "T"
    assert req["options"] == [{"name": "Color", "value": ["Black", "White"]}]
    assert req["description"].startswith('<p><img src="https://x/1.jpg"')


def test_payload_requires_price():
    with pytest.raises(ValueError):
        to_payload(Product(sku="A", name="B", cost=1))


def _fake_response(status, json_body):
    r = MagicMock(status_code=status, headers={}, text=str(json_body))
    r.json.return_value = json_body
    return r


def test_upload_reports_success_and_failure_per_product():
    session = MagicMock(headers={})
    session.post.side_effect = [
        _fake_response(201, {"product": {"product_no": 42}}),
        _fake_response(422, {"error": {"message": "price is invalid"}}),
    ]
    exp = Cafe24Exporter("mymall", "token", session=session)
    a, b = PricingRule().apply([Product("A", "a", 100), Product("B", "b", 100)])
    results = exp.upload([a, b])
    assert results[0].ok and results[0].product_no == 42
    assert not results[1].ok and "price is invalid" in results[1].error
    url = session.post.call_args_list[0].args[0]
    assert url == "https://mymall.cafe24api.com/api/v2/admin/products"
    assert session.headers["Authorization"] == "Bearer token"


def test_retries_on_rate_limit(monkeypatch):
    monkeypatch.setattr("time.sleep", lambda s: None)
    session = MagicMock(headers={})
    session.post.side_effect = [
        _fake_response(429, {}),
        _fake_response(201, {"product": {"product_no": 7}}),
    ]
    exp = Cafe24Exporter("m", "t", session=session)
    [r] = exp.upload(PricingRule().apply([Product("A", "a", 100)]))
    assert r.ok and r.product_no == 7
    assert session.post.call_count == 2
