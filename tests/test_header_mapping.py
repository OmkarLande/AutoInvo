"""Tests for the custom-to-fixed column mapping engine."""

import pytest

from autoinvo import AutoInvo, CsvImportOptions, DataImportError
from autoinvo.importers.header_mapping import normalize_headers


def test_default_aliases_map_to_standard_keys():
    assert normalize_headers(["Item", "Qty", "Unit-Cost", "Line_Total"]) == [
        "description", "quantity", "unit_price", "amount",
    ]


def test_custom_map_wins_and_unknown_headers_are_kept():
    headers = normalize_headers(["Product Name", "Price", "Notes"], {"product name": "description", "PRICE": "amount"})
    assert headers == ["description", "amount", "Notes"]


def test_default_aliases_can_be_disabled():
    assert normalize_headers(["Qty", "Date"], use_default_aliases=False) == ["Qty", "Date"]


def test_duplicate_after_mapping_raises():
    with pytest.raises(ValueError, match="quantity"):
        normalize_headers(["Qty", "Quantity"])


def test_csv_import_applies_mapping():
    result = AutoInvo().import_csv(b"Item,Qty,Rate\nWidget,2,15.00\n")
    assert result.headers == ["description", "quantity", "unit_price"]
    assert result.rows[0] == {"description": "Widget", "quantity": "2", "unit_price": "15.00"}


def test_csv_import_mapping_opt_out_and_duplicate_error():
    raw = AutoInvo().import_csv(b"Qty\n2\n", CsvImportOptions(map_headers=False))
    assert raw.headers == ["Qty"]
    with pytest.raises(DataImportError, match="duplicate"):
        AutoInvo().import_csv(b"Qty,Quantity\n1,2\n")
