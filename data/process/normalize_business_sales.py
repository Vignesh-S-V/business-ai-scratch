"""Normalize business-sales CSV/JSONL files to a clean Parquet dataset with Polars."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import polars as pl

from data.collectors.provenance import sha256_file, utc_now

STRING_COLUMNS = [
    "ItemCode",
    "ItemName",
    "ProductName",
    "SUBGRP",
    "GroupName",
    "StateCode",
    "State",
    "AreaCode",
    "Category",
    "Month",
    "FYYear",
]
REQUIRED_COLUMNS = STRING_COLUMNS + ["MonthNo", "QTY", "VALUE"]
SORT_COLUMNS = ["FYYear", "MonthNo", "StateCode", "AreaCode", "ItemCode"]


def _read_frame(path: Path) -> pl.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pl.read_csv(path, infer_schema_length=10_000)
    if suffix in {".jsonl", ".ndjson"}:
        return pl.read_ndjson(path)
    if suffix == ".parquet":
        return pl.read_parquet(path)
    raise ValueError("Input must be CSV, JSONL/NDJSON, or Parquet")


def normalize_business_sales(
    input_path: Path,
    output_path: Path = Path("data/processed/business_sales.parquet"),
) -> dict[str, Any]:
    """Cast schema, remove invalid rows and exact duplicates, and write Parquet."""
    if not input_path.is_file():
        raise FileNotFoundError(input_path)

    frame = _read_frame(input_path)
    missing = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"Input is missing required business columns: {', '.join(missing)}")

    rows_before = frame.height
    frame = frame.select(REQUIRED_COLUMNS).with_columns(
        [
            pl.col(column).cast(pl.String, strict=False).str.strip_chars().alias(column)
            for column in STRING_COLUMNS
        ]
        + [
            pl.col("MonthNo").cast(pl.Int64, strict=False),
            pl.col("QTY").cast(pl.Int64, strict=False),
            pl.col("VALUE").cast(pl.Float64, strict=False),
        ]
    )

    valid_dimensions = pl.all_horizontal(
        [
            pl.col(column).is_not_null() & (pl.col(column) != "")
            for column in STRING_COLUMNS
        ]
    )
    valid_rows = frame.filter(
        valid_dimensions
        & pl.col("MonthNo").is_between(1, 12)
        & (pl.col("QTY") >= 0)
        & (pl.col("VALUE") >= 0)
        & pl.col("QTY").is_not_null()
        & pl.col("VALUE").is_not_null()
    )
    rows_after_validation = valid_rows.height
    clean = (
        valid_rows.unique(subset=REQUIRED_COLUMNS, keep="first", maintain_order=True)
        .sort(SORT_COLUMNS)
    )
    if clean.is_empty():
        raise ValueError("No valid rows remain after business-sales normalization")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.suffix.lower() == ".parquet":
        clean.write_parquet(output_path, compression="zstd")
    elif output_path.suffix.lower() == ".csv":
        clean.write_csv(output_path)
    else:
        raise ValueError("Output must be Parquet or CSV")

    input_sidecar = input_path.with_suffix(input_path.suffix + ".manifest.json")
    source_metadata: dict[str, Any] = {}
    if input_sidecar.is_file():
        source_metadata = json.loads(input_sidecar.read_text(encoding="utf-8"))

    provenance = {
        "source_id": source_metadata.get("source_id", "unknown-input"),
        "dataset_name": source_metadata.get("dataset_name", input_path.stem),
        "source_url": source_metadata.get("source_url"),
        "license": source_metadata.get("license", "Unverified; review before reuse"),
        "license_url": source_metadata.get("license_url"),
        "attribution": source_metadata.get("attribution"),
        "intended_use": "analytics",
        "transformation": (\n            "Polars type normalization, invalid-row removal, exact deduplication, sorting"\n        ),
        "transformer": "data/process/normalize_business_sales.py",
        "retrieved_at": utc_now(),
        "input_file": input_path.name,
        "input_sha256": sha256_file(input_path),
        "rows_before": rows_before,
        "rows_after_validation": rows_after_validation,
        "invalid_rows_removed": rows_before - rows_after_validation,
        "duplicate_rows_removed": rows_after_validation - clean.height,
        "row_count": clean.height,
        "output_file": output_path.name,
        "output_sha256": sha256_file(output_path),
        "synthetic": bool(source_metadata.get("extra", {}).get("synthetic", False)),
    }
    output_sidecar = output_path.with_suffix(output_path.suffix + ".manifest.json")
    output_sidecar.write_text(
        json.dumps(provenance, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return provenance


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("data/raw/synthetic_business_sales.csv"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/business_sales.parquet"),
    )
    args = parser.parse_args()
    result = normalize_business_sales(args.input, args.output)
    print(
        f"Normalized {result['rows_before']} rows to {result['row_count']} rows "
        f"at {args.output}"
    )
    print(
        f"Removed {result['invalid_rows_removed']} invalid and "
        f"{result['duplicate_rows_removed']} duplicate rows"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
