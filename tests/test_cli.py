import json
from pathlib import Path

from product_sync.cli import main

EXAMPLE = str(Path(__file__).parent.parent / "examples" / "sample_products.csv")


def test_dry_run_prints_payloads(capsys):
    assert main([EXAMPLE, "--margin", "30", "--dry-run"]) == 0
    out = capsys.readouterr().out
    first = json.loads(out[: out.index("\n}\n") + 2])
    assert first["request"]["custom_product_code"] == "TS-001"
    assert first["request"]["price"] == "11100.00"


def test_live_run_without_credentials_fails(monkeypatch, capsys):
    monkeypatch.delenv("CAFE24_MALL_ID", raising=False)
    monkeypatch.delenv("CAFE24_ACCESS_TOKEN", raising=False)
    assert main([EXAMPLE]) == 2
    assert "CAFE24_MALL_ID" in capsys.readouterr().err


def test_missing_file(capsys):
    assert main(["does-not-exist.csv", "--dry-run"]) == 2
