"""Collect a small India sample from World Development Indicators (WDI).

WDI dataset ID 0037712 is listed as CC BY 4.0 in the World Bank Data Catalog.
This collector is restricted to retrieval/analytics; it does not create LLM
pretraining text. Raw output and its provenance sidecar are written under
data/raw/, which is intentionally ignored by Git.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from data.collectors.provenance import (
    DEFAULT_MANIFEST,
    assert_source_allowed,
    write_jsonl,
    write_provenance,
)

SOURCE_ID = "world-bank-wdi"
DATASET_ID = "0037712"
DATASET_NAME = "World Development Indicators"
DATASET_URL = (
    "https://datacatalog.worldbank.org/search/dataset/"
    "0037712/world-development-indicators"
)
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
DEFAULT_END_YEAR = datetime.now(timezone.utc).year - 1
DEFAULT_USER_AGENT = (
    "BusinessAIScratch/0.1 "
    "(https://github.com/Vignesh-S-V/business-ai-scratch)"
)

INDICATORS = {
    "NY.GDP.MKTP.CD": "GDP (current US$)",
    "NY.GDP.MKTP.KD.ZG": "GDP growth (annual %)",
    "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
    "NV.IND.MANF.ZS": "Manufacturing, value added (% of GDP)",
    "NE.EXP.GNFS.CD": "Exports of goods and services (current US$)",
}


def _request_page(
    country: str,
    indicator: str,
    start_year: int,
    end_year: int,
    page: int,
    *,
    per_page: int,
    opener: Callable[..., Any] = urlopen,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    params = urlencode(
        {
            "format": "json",
            "per_page": per_page,
            "date": f"{start_year}:{end_year}",
            "page": page,
            "source": 2,
        }
    )
    url = (
        f"https://api.worldbank.org/v2/country/{country}/indicator/"
        f"{indicator}?{params}"
    )
    request = Request(
        url,
        headers={
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "application/json",
        },
    )
    with opener(request, timeout=30) as response:
        payload = json.load(response)

    if (
        not isinstance(payload, list)
        or len(payload) < 2
        or not isinstance(payload[0], dict)
    ):
        raise ValueError(f"Unexpected World Bank API response for {indicator}")
    metadata = payload[0]
    if metadata.get("message"):
        raise ValueError(f"World Bank API error for {indicator}: {metadata['message']}")
    records = payload[1]
    if records is None:
        return metadata, []
    if not isinstance(records, list):
        raise ValueError(f"World Bank records are not a list for {indicator}")
    return metadata, records


def fetch_indicator(
    country: str,
    indicator: str,
    start_year: int,
    end_year: int,
    *,
    per_page: int = 200,
    opener: Callable[..., Any] = urlopen,
) -> list[dict[str, Any]]:
    """Fetch every page for one country/indicator pair."""
    country = country.strip().upper()
    if len(country) != 3 or not country.isalpha():
        raise ValueError("country must be a three-letter ISO code, e.g. IND")
    if indicator not in INDICATORS:
        raise ValueError(f"Indicator is not on the approved allowlist: {indicator}")
    if start_year > end_year:
        raise ValueError("start_year must be less than or equal to end_year")
    if not 1 <= per_page <= 500:
        raise ValueError("per_page must be between 1 and 500")

    rows: list[dict[str, Any]] = []
    page = 1
    total_pages = 1
    while page <= total_pages:
        metadata, records = _request_page(
            country,
            indicator,
            start_year,
            end_year,
            page,
            per_page=per_page,
            opener=opener,
        )
        total_pages = int(metadata.get("pages") or 1)
        for item in records:
            country_meta = item.get("country") or {}
            indicator_meta = item.get("indicator") or {}
            source_meta = item.get("source") or {}
            rows.append(
                {
                    "dataset_id": DATASET_ID,
                    "country_code": item.get("countryiso3code") or country,
                    "country_name": country_meta.get("value"),
                    "indicator_code": indicator,
                    "indicator_name": indicator_meta.get("value")
                    or INDICATORS[indicator],
                    "year": item.get("date"),
                    "value": item.get("value"),
                    "unit": item.get("unit"),
                    "source_id": source_meta.get("id"),
                    "source_name": source_meta.get("value"),
                    "source_note": item.get("obs_status"),
                    "provider": "World Bank",
                    "source_url": DATASET_URL,
                    "api_url": (
                        f"https://api.worldbank.org/v2/country/{country}/"
                        f"indicator/{indicator}"
                    ),
                    "license": "CC BY 4.0",
                    "retrieved_at": datetime.now(timezone.utc).isoformat(),
                    "intended_use": "retrieval and analytics; not LLM pretraining",
                }
            )
        page += 1
        if page <= total_pages:
            time.sleep(0.15)

    return rows


def collect_world_bank(
    output_path: Path = Path("data/raw/world_bank_india_wdi.jsonl"),
    *,
    country: str = "IND",
    start_year: int = 2000,
    end_year: int = DEFAULT_END_YEAR,
    indicators: list[str] | None = None,
    manifest_path: Path = DEFAULT_MANIFEST,
    opener: Callable[..., Any] = urlopen,
) -> tuple[int, Path]:
    """Download allowlisted WDI indicator data and write a SHA-256 sidecar."""
    source = assert_source_allowed(SOURCE_ID, "analytics", manifest_path)
    selected = indicators or list(INDICATORS)
    unknown = sorted(set(selected) - set(INDICATORS))
    if unknown:
        raise ValueError(f"Indicators are not approved: {', '.join(unknown)}")
    if not selected:
        raise ValueError("At least one indicator must be selected")

    rows: list[dict[str, Any]] = []
    for index, indicator in enumerate(selected):
        if index:
            time.sleep(0.15)
        rows.extend(
            fetch_indicator(
                country,
                indicator,
                start_year,
                end_year,
                opener=opener,
            )
        )
    if not rows:
        raise RuntimeError("World Bank returned no records for the requested sample")

    row_count = write_jsonl(output_path, rows)
    sidecar = write_provenance(
        output_path,
        source_id=SOURCE_ID,
        source_url=DATASET_URL,
        dataset_name=f"{DATASET_NAME} ({DATASET_ID})",
        license_name=source["license"],
        license_url=source["terms_url"],
        attribution=source["attribution"],
        intended_use="analytics",
        row_count=row_count,
        collector="data/collectors/world_bank_indicators.py",
        extra={
            "country": country.upper(),
            "start_year": start_year,
            "end_year": end_year,
            "indicators": selected,
            "api_base": "https://api.worldbank.org/v2/",
        },
    )
    return row_count, sidecar


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--country", default="IND", help="Three-letter ISO code")
    parser.add_argument("--start-year", type=int, default=2000)
    parser.add_argument("--end-year", type=int, default=DEFAULT_END_YEAR)
    parser.add_argument(
        "--indicators",
        default=",".join(INDICATORS),
        help="Comma-separated indicator codes from the built-in allowlist",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/world_bank_india_wdi.jsonl"),
    )
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()
    selected = [code.strip() for code in args.indicators.split(",") if code.strip()]
    count, sidecar = collect_world_bank(
        args.output,
        country=args.country,
        start_year=args.start_year,
        end_year=args.end_year,
        indicators=selected,
        manifest_path=args.manifest,
    )
    print(f"Saved {count} World Bank rows to {args.output}")
    print(f"Provenance: {sidecar}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
