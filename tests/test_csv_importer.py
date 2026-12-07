from pathlib import Path

import pytest

from product_sync.importers import InputFileError, read_csv
from product_sync.importers.csv_importer import parse_options

EXAMPLE = Path(__file__).parent.parent / "examples" / "sample_products.csv"


def test_reads_example_file():
    products = read_csv(EXAMPLE)
    assert [p.sku for p in products] == ["TS-001", "MUG-010", "BAG-205"]
    tee = products[0]
    assert tee.cost == 8500
    assert len(tee.image_urls) == 2
    assert [o.name for o in tee.options] == ["Color", "Size"]
    assert products[2].cost == 12000  # "12,000" parsed


def test_korean_headers_and_cp949(tmp_path):
    f = tmp_path / "kr.csv"
    f.write_text("상품코드,상품명,원가,재고\nK1,머그컵,\"5,000원\",10\n", encoding="cp949")
    [p] = read_csv(f)
    assert (p.sku, p.name, p.cost, p.stock) == ("K1", "머그컵", 5000, 10)


def test_missing_required_column(tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("sku,name\nA,B\n", encoding="utf-8")
    with pytest.raises(InputFileError, match="cost"):
        read_csv(f)


def test_reports_all_bad_rows(tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("sku,name,cost\nA,Shirt,abc\nB,,100\nC,Mug,100\nC,Mug2,100\n", encoding="utf-8")
    with pytest.raises(InputFileError) as e:
        read_csv(f)
    assert [n for n, _ in e.value.errors] == [2, 3, 5]


def test_parse_options_rejects_bad_format():
    with pytest.raises(ValueError):
        parse_options("Color:Black")
