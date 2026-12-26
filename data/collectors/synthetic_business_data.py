"""Generate deterministic, explicitly synthetic textile/manufacturing sales rows."""

from __future__ import annotations

import argparse
import csv
import random
from datetime import datetime
from pathlib import Path
from typing import Any

from data.collectors.provenance import (
    DEFAULT_MANIFEST,
    assert_source_allowed,
    write_provenance,
)

SOURCE_ID = "synthetic-business-sales"
FIELDNAMES = [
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
    "MonthNo",
    "FYYear",
    "QTY",
    "VALUE",
]

PRODUCTS = [
    {
        "ItemCode": "TXT001",
        "ItemName": "Cotton Crew Neck T-Shirt",
        "ProductName": "Cotton T-Shirt",
        "SUBGRP": "T-Shirts",
        "GroupName": "Apparel",
        "Category": "Casual Wear",
        "base_price": 299,
    },
    {
        "ItemCode": "TXT002",
        "ItemName": "Sports Performance T-Shirt",
        "ProductName": "Sports T-Shirt",
        "SUBGRP": "Sportswear",
        "GroupName": "Apparel",
        "Category": "Sports Wear",
        "base_price": 449,
    },
    {
        "ItemCode": "TXT003",
        "ItemName": "School Uniform Shirt",
        "ProductName": "Uniform Shirt",
        "SUBGRP": "Uniforms",
        "GroupName": "Institutional",
        "Category": "School Uniform",
        "base_price": 375,
    },
    {
        "ItemCode": "TXT004",
        "ItemName": "Traditional Cotton Dhoti",
        "ProductName": "Dhoti",
        "SUBGRP": "Traditional Wear",
        "GroupName": "Traditional",
        "Category": "Dhoti",
        "base_price": 525,
    },
    {
        "ItemCode": "TXT005",
        "ItemName": "Cotton Polo T-Shirt",
        "ProductName": "Polo T-Shirt",
        "SUBGRP": "Polos",
        "GroupName": "Apparel",
        "Category": "Casual Wear",
        "base_price": 399,
    },
    {
        "ItemCode": "TXT006",
        "ItemName": "School Sports Track Pant",
        "ProductName": "Track Pant",
        "SUBGRP": "Sportswear",
        "GroupName": "Institutional",
        "Category": "Sports Uniform",
        "base_price": 499,
    },
]

LOCATIONS = [
    ("TN", "Tamil Nadu", "TPR01"),
    ("TN", "Tamil Nadu", "CBE01"),
    ("KA", "Karnataka", "BLR01"),
    ("KA", "Karnataka", "MYS01"),
    ("MH", "Maharashtra", "MUM01"),
    ("MH", "Maharashtra", "PUN01"),
    ("GJ", "Gujarat", "AHD01"),
    ("GJ", "Gujarat", "SRT01"),
    ("DL", "Delhi", "DEL01"),
    ("DL", "Delhi", "DEL02"),
]


def _month_at(start: datetime, offset: int) -> datetime:
    absolute_month = (start.month - 1) + offset
    year = start.year + absolute_month // 12
    month = absolute_month % 12 + 1
    return datetime(year, month, 1)


def _financial_year(value: datetime) -> str:
    start_year = value.year if value.month >= 4 else value.year - 1
    return f"{start_year}-{str(start_year + 1)[-2:]}"


def generate_synthetic_business_data(
    output_path: Path = Path("data/raw/synthetic_business_sales.csv"),
    *,
    start_month: str = "2023-04",
    months: int = 24,
    seed: int = 20261226,
    manifest_path: Path = DEFAULT_MANIFEST,
) -> tuple[int, Path]:
    """Create a reproducible, fake sales dataset matching the project schema."""
    source = assert_source_allowed(SOURCE_ID, "structured_training", manifest_path)
    if not 1 <= months <= 120:
        raise ValueError("months must be between 1 and 120")
    try:
        start = datetime.strptime(start_month, "%Y-%m")
    except ValueError as exc:
        raise ValueError("start_month must use YYYY-MM format") from exc

    rng = random.Random(seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    row_count = 0
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        for offset in range(months):
            period = _month_at(start, offset)
            # This is a deterministic seasonal perturbation, not measured demand.
            seasonal_factor = 1.12 if period.month in {10, 11, 12} else 1.0
            for product in PRODUCTS:
                for state_code, state_name, area_code in LOCATIONS:
                    quantity = max(
                        1,
                        round(rng.randint(18, 90) * seasonal_factor),
                    )
                    unit_price = product["base_price"] + rng.randint(-25, 35)
                    row: dict[str, Any] = {
                        key: product[key]
                        for key in (
                            "ItemCode",
                            "ItemName",
                            "ProductName",
                            "SUBGRP",
                            "GroupName",
                            "Category",
                        )
                    }
                    row.update(
                        {
                            "StateCode": state_code,
                            "State": state_name,
                            "AreaCode": area_code,
                            "Month": period.strftime("%B"),
                            "MonthNo": period.month,
                            "FYYear": _financial_year(period),
                            "QTY": quantity,
                            "VALUE": round(quantity * unit_price, 2),
                        }
                    )
                    writer.writerow(row)
                    row_count += 1

    sidecar = write_provenance(
        output_path,
        source_id=SOURCE_ID,
        source_url="https://github.com/Vignesh-S-V/business-ai-scratch",
        dataset_name="Synthetic textile and manufacturing sales sample",
        license_name=source["license"],
        license_url=source["terms_url"],
        attribution=source["attribution"],
        intended_use="structured_training",
        row_count=row_count,
        collector="data/collectors/synthetic_business_data.py",
        extra={
            "synthetic": True,
            "random_seed": seed,
            "start_month": start_month,
            "number_of_months": months,
            "products": len(PRODUCTS),
            "state_area_pairs": len(LOCATIONS),
            "warning": (\n                "All values are fabricated and must never be represented as real company sales."\n            ),
        },
    )
    return row_count, sidecar


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-month", default="2023-04")
    parser.add_argument("--months", type=int, default=24)
    parser.add_argument("--seed", type=int, default=20261226)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/synthetic_business_sales.csv"),
    )
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()
    count, sidecar = generate_synthetic_business_data(
        args.output,
        start_month=args.start_month,
        months=args.months,
        seed=args.seed,
        manifest_path=args.manifest,
    )
    print(f"Generated {count} synthetic rows at {args.output}")
    print(f"Provenance: {sidecar}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
