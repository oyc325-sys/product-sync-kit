# Contributing

Thanks for your interest! Small, focused pull requests are easiest to review.

## Setup

```bash
pip install -e ".[dev]"
pytest -q
```

## Good first contributions

- **New storefront exporter** (Shopify, WooCommerce, Naver Smartstore):
  add `product_sync/exporters/<name>.py` following `cafe24.py`, with a
  `to_payload(product)` function and an `upload(products)` method, plus tests
  that mock HTTP calls (no real credentials in tests).
- **New importer** (Excel `.xlsx`, a supplier's JSON feed): add
  `product_sync/importers/<name>.py` returning a list of `Product`.
- Docs and translations.

## Rules

- Never commit API keys or tokens. Use environment variables.
- Importers should only read data that suppliers provide or allow you to use.
  Respect each supplier's terms of service.
- 한국어로 이슈나 PR을 남기셔도 됩니다.
