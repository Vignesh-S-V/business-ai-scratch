"""Fetch a small CC0 structured-data sample from Wikidata via SPARQL.

Only country entity identifiers, labels, and short descriptions are retrieved.
This is metadata/taxonomy material, not a general-language text corpus.
The collector uses the QLever-based v2 endpoint to avoid building on the
legacy WDQS endpoint scheduled for retirement in 2027.
"""

from __future__ import annotations

import argparse
import json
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

SOURCE_ID = "wikidata-structured"
ENDPOINT = "https://query-next.wikidata.org/sparql"
DATASET_NAME = "Wikidata structured country entities"
DATASET_URL = "https://www.wikidata.org/wiki/Wikidata:Data_access"
LICENSE_URL = "https://www.wikidata.org/wiki/Wikidata:Licensing"
DEFAULT_USER_AGENT = (
    "BusinessAIScratch/0.1 "
    "(https://github.com/Vignesh-S-V/business-ai-scratch)"
)


def build_country_query(limit: int) -> str:
    if not 1 <= limit <= 500:
        raise ValueError("limit must be between 1 and 500")
    return f"""PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>

SELECT ?item ?labelEn ?labelTa ?descriptionEn WHERE {{
  ?item wdt:P31 wd:Q6256 .
  OPTIONAL {{
    ?item rdfs:label ?labelEn .
    FILTER(LANG(?labelEn) = "en")
  }}
  OPTIONAL {{
    ?item rdfs:label ?labelTa .
    FILTER(LANG(?labelTa) = "ta")
  }}
  OPTIONAL {{
    ?item schema:description ?descriptionEn .
    FILTER(LANG(?descriptionEn) = "en")
  }}
}}
ORDER BY ?item
LIMIT {limit}
"""


def parse_sparql_bindings(payload: Any) -> list[dict[str, Any]]:
    """Convert SPARQL JSON results to a stable, compact JSONL shape."""
    try:
        bindings = payload["results"]["bindings"]
    except (TypeError, KeyError) as exc:
        raise ValueError("Unexpected Wikidata SPARQL JSON response") from exc
    if not isinstance(bindings, list):
        raise ValueError("Wikidata SPARQL results.bindings must be a list")

    rows = []
    for binding in bindings:
        entity_uri = (binding.get("item") or {}).get("value")
        if not entity_uri:
            continue
        rows.append(
            {
                "entity_id": entity_uri.rsplit("/", 1)[-1],
                "entity_url": entity_uri,
                "label_en": (binding.get("labelEn") or {}).get("value"),
                "label_ta": (binding.get("labelTa") or {}).get("value"),
                "description_en": (binding.get("descriptionEn") or {}).get("value"),
                "provider": "Wikidata",
                "license": "CC0-1.0",
                "intended_use": "metadata and taxonomy; not natural-language pretraining",
            }
        )
    return rows


def fetch_countries(
    limit: int = 100,
    *,
    endpoint: str = ENDPOINT,
    opener: Callable[..., Any] = urlopen,
) -> list[dict[str, Any]]:
    query = build_country_query(limit)
    body = urlencode({"query": query}).encode("utf-8")
    request = Request(
        endpoint,
        data=body,
        headers={
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "application/sparql-results+json",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        },
        method="POST",
    )
    with opener(request, timeout=45) as response:
        payload = json.load(response)
    return parse_sparql_bindings(payload)


def collect_wikidata_countries(
    output_path: Path = Path("data/raw/wikidata_countries.jsonl"),
    *,
    limit: int = 100,
    manifest_path: Path = DEFAULT_MANIFEST,
    endpoint: str = ENDPOINT,
    opener: Callable[..., Any] = urlopen,
) -> tuple[int, Path]:
    source = assert_source_allowed(SOURCE_ID, "metadata", manifest_path)
    rows = fetch_countries(limit, endpoint=endpoint, opener=opener)
    if not rows:
        raise RuntimeError("Wikidata returned no country entities")

    row_count = write_jsonl(output_path, rows)
    sidecar = write_provenance(
        output_path,
        source_id=SOURCE_ID,
        source_url=endpoint,
        dataset_name=DATASET_NAME,
        license_name=source["license"],
        license_url=source["terms_url"],
        attribution=source["attribution"],
        intended_use="metadata",
        row_count=row_count,
        collector="data/collectors/wikidata_countries.py",
        extra={
            "limit": limit,
            "query_service": "Wikidata Query Service v2 (QLever)",
            "query_scope": "country entities, English/Tamil labels, English description",
            "query_endpoint_migration_note": (
                "Uses query-next.wikidata.org rather than the legacy query.wikidata.org endpoint"
            ),
        },
    )
    return row_count, sidecar


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/raw/wikidata_countries.jsonl"),
    )
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()
    count, sidecar = collect_wikidata_countries(
        args.output,
        limit=args.limit,
        manifest_path=args.manifest,
    )
    print(f"Saved {count} Wikidata entities to {args.output}")
    print(f"Provenance: {sidecar}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
