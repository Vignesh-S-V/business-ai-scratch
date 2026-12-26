import json
from io import BytesIO
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import polars as pl
import pytest

from data.collectors.provenance import assert_source_allowed, sha256_file
from data.collectors.synthetic_business_data import generate_synthetic_business_data
from data.collectors.wikidata_countries import (
    build_country_query,
    parse_sparql_bindings,
)
from data.collectors.world_bank_indicators import fetch_indicator
from data.process.normalize_business_sales import normalize_business_sales


def test_synthetic_generator_is_deterministic_and_matches_schema(tmp_path: Path) -> None:
    first = tmp_path / "first.csv"
    second = tmp_path / "second.csv"

    count_a, sidecar_a = generate_synthetic_business_data(
        first, start_month="2024-04", months=2, seed=42
    )
    count_b, _ = generate_synthetic_business_data(
        second, start_month="2024-04", months=2, seed=42
    )

    assert count_a == count_b == 120
    assert first.read_bytes() == second.read_bytes()
    metadata = json.loads(sidecar_a.read_text(encoding="utf-8"))
    assert metadata["extra"]["synthetic"] is True
    assert metadata["sha256"] == sha256_file(first)


def test_normalizer_removes_duplicate_and_invalid_rows(tmp_path: Path) -> None:
    generated = tmp_path / "generated.csv"
    generate_synthetic_business_data(generated, months=1, seed=11)
    source = pl.read_csv(generated)
    duplicate = source.head(1)
    invalid = source.head(1).with_columns(pl.lit(13, dtype=pl.Int64).alias("MonthNo"))
    messy = tmp_path / "messy.csv"
    pl.concat([source, duplicate, invalid]).write_csv(messy)

    output = tmp_path / "normalized.parquet"
    result = normalize_business_sales(messy, output)
    normalized = pl.read_parquet(output)

    assert result["rows_before"] == 62
    assert result["rows_after_validation"] == 61
    assert result["duplicate_rows_removed"] == 1
    assert result["invalid_rows_removed"] == 1
    assert result["row_count"] == 60
    assert normalized["MonthNo"].min() == 4
    assert normalized["MonthNo"].max() == 4
    assert output.with_suffix(".parquet.manifest.json").is_file()


def test_wdi_source_allows_analytics_but_blocks_pretraining() -> None:
    source = assert_source_allowed("world-bank-wdi", "analytics")
    assert source["enabled_by_default"] is True
    with pytest.raises(PermissionError):
        assert_source_allowed("world-bank-wdi", "llm_pretraining")


def test_world_bank_collector_handles_pagination() -> None:
    pages = {
        1: [
            {"page": 1, "pages": 2},
            [
                {
                    "countryiso3code": "IND",
                    "country": {"value": "India"},
                    "indicator": {"value": "GDP (current US$)"},
                    "source": {"id": "2", "value": "World Development Indicators"},
                    "date": "2001",
                    "value": 480000000000,
                    "unit": "",
                    "obs_status": "",
                }
            ],
        ],
        2: [
            {"page": 2, "pages": 2},
            [
                {
                    "countryiso3code": "IND",
                    "country": {"value": "India"},
                    "indicator": {"value": "GDP (current US$)"},
                    "source": {"id": "2", "value": "World Development Indicators"},
                    "date": "2000",
                    "value": 460000000000,
                    "unit": "",
                    "obs_status": "",
                }
            ],
        ],
    }
    requested_pages: list[int] = []

    def fake_opener(request, timeout=30):
        page = int(parse_qs(urlparse(request.full_url).query)["page"][0])
        requested_pages.append(page)
        return BytesIO(json.dumps(pages[page]).encode("utf-8"))

    rows = fetch_indicator(
        "IND",
        "NY.GDP.MKTP.CD",
        2000,
        2001,
        per_page=1,
        opener=fake_opener,
    )
    assert requested_pages == [1, 2]
    assert [row["year"] for row in rows] == ["2001", "2000"]
    assert rows[0]["country_name"] == "India"
    assert rows[0]["license"] == "CC BY 4.0"


def test_wikidata_parser_keeps_structured_labels_only() -> None:
    payload = {
        "results": {
            "bindings": [
                {
                    "item": {"value": "http://www.wikidata.org/entity/Q668"},
                    "labelEn": {"value": "India"},
                    "labelTa": {"value": "இந்தியா"},
                    "descriptionEn": {"value": "country in South Asia"},
                }
            ]
        }
    }
    rows = parse_sparql_bindings(payload)
    assert rows == [
        {
            "entity_id": "Q668",
            "entity_url": "http://www.wikidata.org/entity/Q668",
            "label_en": "India",
            "label_ta": "இந்தியா",
            "description_en": "country in South Asia",
            "provider": "Wikidata",
            "license": "CC0-1.0",
            "intended_use": "metadata and taxonomy; not natural-language pretraining",
        }
    ]


def test_wikidata_query_limit_is_bounded() -> None:
    query = build_country_query(50)
    assert "LIMIT 50" in query
    with pytest.raises(ValueError):
        build_country_query(501)
