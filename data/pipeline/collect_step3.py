"""Run the reproducible Step 3 sample data pipeline.

The default run generates only project-owned synthetic textile data and normalizes
it. Add --include-public-data to fetch the approved World Bank WDI and Wikidata
structured samples. No external raw data is ever committed to Git.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from data.collectors.synthetic_business_data import generate_synthetic_business_data
from data.process.normalize_business_sales import normalize_business_sales


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--include-public-data", action="store_true")
    parser.add_argument("--start-month", default="2023-04")
    parser.add_argument("--months", type=int, default=24)
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument("--start-year", type=int, default=2000)
    parser.add_argument("--end-year", type=int, default=2025)
    parser.add_argument("--wikidata-limit", type=int, default=100)
    parser.add_argument("--output-dir", type=Path, default=Path("data"))
    args = parser.parse_args()

    raw_dir = args.output_dir / "raw"
    processed_dir = args.output_dir / "processed"
    synthetic_path = raw_dir / "synthetic_business_sales.csv"
    normalized_path = processed_dir / "business_sales.parquet"

    row_count, raw_manifest = generate_synthetic_business_data(
        synthetic_path,
        start_month=args.start_month,
        months=args.months,
        seed=args.seed,
    )
    normalized = normalize_business_sales(synthetic_path, normalized_path)
    print(f"Synthetic source: {row_count} rows; provenance: {raw_manifest}")
    print(
        f"Normalized business sample: {normalized['row_count']} rows; "
        f"provenance: {normalized_path}.manifest.json"
    )

    if args.include_public_data:
        from data.collectors.wikidata_countries import collect_wikidata_countries
        from data.collectors.world_bank_indicators import collect_world_bank

        wdi_count, wdi_manifest = collect_world_bank(
            raw_dir / "world_bank_india_wdi.jsonl",
            country="IND",
            start_year=args.start_year,
            end_year=args.end_year,
        )
        wikidata_count, wikidata_manifest = collect_wikidata_countries(
            raw_dir / "wikidata_countries.jsonl",
            limit=args.wikidata_limit,
        )
        print(f"World Bank: {wdi_count} rows; provenance: {wdi_manifest}")
        print(f"Wikidata: {wikidata_count} rows; provenance: {wikidata_manifest}")

    print("Step 3 sample pipeline completed. Raw/processed files are Git-ignored.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
