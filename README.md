# product-sync-kit

Open-source toolkit for small online sellers: turn supplier product files into
a standard product format, apply your pricing rules, and publish to your
storefront.

**Status:** early (v0.1). Cafe24 is supported today. Shopify and WooCommerce
exporters are planned — contributions welcome.

[한국어 안내는 아래에 있습니다.](#한국어-안내)

## Why

Small sellers, especially in Korea, often copy supplier products into their
store by hand, one item at a time. There are few open tools for this. This
project aims to provide simple, auditable building blocks:

```
supplier CSV  →  standard Product  →  pricing rules  →  storefront (Cafe24, ...)
```

## Install

```bash
git clone https://github.com/oyc325-sys/product-sync-kit.git
cd product-sync-kit
pip install -e ".[dev]"
```

## Quick start (5 minutes)

1. Look at `examples/sample_products.csv` — this is the input format.
2. Preview what would be uploaded (no network calls):

```bash
product-sync examples/sample_products.csv --margin 30 --round 100 --dry-run
```

3. To upload for real, copy `.env.example` to `.env`, fill in your Cafe24
   mall ID and OAuth access token, export them, then drop `--dry-run`:

```bash
export CAFE24_MALL_ID=yourmallid
export CAFE24_ACCESS_TOKEN=xxxx
product-sync examples/sample_products.csv --margin 30 --round 100
```

Products are created **hidden and not for sale** by default so you can review
them in the Cafe24 admin first. Add `--publish` to make them visible.

## Input CSV columns

| Column | Required | Meaning |
|---|---|---|
| `sku` | yes | Your unique code for the product |
| `name` | yes | Product name |
| `cost` | yes | Supplier cost (number) |
| `description` | no | HTML or plain text |
| `image_urls` | no | Image URLs separated by `\|` |
| `options` | no | e.g. `Color=Black/White;Size=S/M/L` |
| `stock` | no | Integer |
| `supplier` | no | Supplier name |

Korean headers (`상품코드`, `상품명`, `원가`, `상세설명`, `이미지`, `옵션`, `재고`, `공급사`) also work.

## Project layout

```
product_sync/
  schema.py              Standard Product model
  pricing.py             Margin and rounding rules
  importers/csv_importer.py
  exporters/cafe24.py    Cafe24 Admin API exporter
  cli.py                 Command-line interface
```

To add a new storefront, create `product_sync/exporters/<name>.py` with a
`to_payload(product)` function and an `upload(products)` method. See
`cafe24.py` as the reference.

## Roadmap

- [x] CSV importer with Korean/English headers
- [x] Margin + rounding pricing rules
- [x] Cafe24 exporter (dry-run and live)
- [ ] Shopify exporter (GraphQL Admin API)
- [ ] WooCommerce exporter
- [ ] Image upload to Cafe24 storage
- [ ] Update existing products by SKU instead of always creating

## Contributing

Issues and pull requests are welcome. Please run `pytest` before opening a PR.

## License

MIT

---

## 한국어 안내

공급사(도매처) 상품 파일을 표준 상품 형식으로 바꾸고, 마진 규칙을 적용해
Cafe24 같은 쇼핑몰에 등록하는 오픈소스 도구입니다.

- **미리보기:** `product-sync examples/sample_products.csv --margin 30 --round 100 --dry-run`
- **실제 등록:** `.env.example`을 참고해 `CAFE24_MALL_ID`, `CAFE24_ACCESS_TOKEN`을 설정한 뒤 `--dry-run` 없이 실행
- 기본값으로 **진열 안 함 / 판매 안 함** 상태로 등록되므로, 관리자 화면에서 확인 후 공개하세요. 바로 공개하려면 `--publish`를 붙입니다.
- CSV 헤더는 한국어(`상품코드`, `상품명`, `원가` 등)도 지원합니다.
- 공급사 사이트를 크롤링하기 전에는 반드시 해당 사이트의 이용약관을 확인하세요. 이 도구는 공급사가 제공한 파일을 입력으로 사용하는 것을 전제로 합니다.

- Cafe24 개발자센터에서 앱을 만들고 액세스 토큰을 받는 방법
