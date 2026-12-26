"""Fetch a small, reproducible sample from the World Bank Indicators API.

This collector stores structured indicator data for retrieval/analytics. It is not
intended to turn indicator rows into general language-model pretraining text.
"""

from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

INDICATORS = {
    "NY.GDP.MKTP.CD": "GDP (current US$)",
    "NY.GDP.MKTP.KD.ZG": "GDP growth (annual %)",
    "FP.CPI.TOTL.ZG": "Inflation, consumer prices (annual %)",
    "SL.UEM.TOTL.ZS": "Unemployment, total (% of total labor force)",
}


def fetch_indicator(country: str, indicator: str, start: int, end: int) -> list[dict]:
    params = urlencode({"format": "json", "per_page": 200, "date": f"{start}:{end}"})
    url = f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?{params}"
    headers = {"User-Agent": "business-ai-scratch/0.1 (research data collector)"}
    request = Request(url, headers=headers)
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
        return []

    retrieved_at = datetime.now(timezone.utc).isoformat()
    rows = []
    for item in payload[1]:
        rows.append({
            "country_code": country,
            "country_name": (item.get("country") or {}).get("value"),
            "indicator_code": indicator,
            "indicator_name": (item.get("indicator") or {}).get("value") or INDICATORS[indicator],
            "year": item.get("date"),
            "value": item.get("value"),
            "source_url": url,
            "provider": "World Bank",
            "retrieved_at": retrieved_at,
            "intended_use": "structured retrieval and analytics; not language pretraining",
        })
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--country", default="IND", help="ISO-3 country code, default: IND")
    parser.add_argument("--start", type=int, default=2000)
    parser.add_argument("--end", type=int, default=datetime.now(timezone.utc).year - 1)
    parser.add_argument("--output", default="data/raw/world_bank_india.jsonl")
    args = parser.parse_args()
    if args.start > args.end:
        parser.error("--start must be <= --end")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    for index, indicator in enumerate(INDICATORS):
        if index:
            time.sleep(0.2)
        rows.extend(fetch_indicator(args.country, indicator, args.start, args.end))

    with output.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(f"Wrote {len(rows)} rows to {output}")


if __name__ == "__main__":
    main()
