# Step 3 — Data collection and normalization

This step builds reproducible source collectors. It does not commit raw data to Git.

## 1. Generate synthetic textile/manufacturing sales data

    python -m data.collectors.synthetic_business_data --start-month 2023-04 --months 24 --seed 20261226

Default output:
- data/raw/synthetic_business_sales.csv
- data/raw/synthetic_business_sales.csv.manifest.json

The generator creates six fictional textile products, five fictional sales territories with two area codes each, and 24 months of synthetic monthly sales. All quantities and values are fabricated. The generator is deterministic for a fixed seed. It is not real company data and must never be presented as actual sales.

## 2. Normalize to Parquet with Polars

    python -m data.process.normalize_business_sales --input data/raw/synthetic_business_sales.csv --output data/processed/business_sales.parquet

The normalizer checks the project's explicit business-sales schema; casts dimensions/measures to consistent types; rejects null/blank dimensions, invalid month numbers, negative quantities and negative values; removes exact duplicate rows; sorts by financial year, month, geography and item; and writes Parquet plus a provenance sidecar with input/output SHA-256 hashes and row-count changes.

It does not invent Profit, Cost, customer, invoice or transaction-date columns.

## 3. Retrieve the approved World Bank WDI sample

The World Bank Data Catalog identifies WDI dataset ID 0037712 as CC BY 4.0. The collector is approved for retrieval/analytics only, not general LLM pretraining.

    python -m data.collectors.world_bank_indicators --country IND --start-year 2000 --end-year 2025

The request uses the official Indicators API v2 and follows all response pages. Indicator codes are allowlisted in the code; arbitrary indicator URLs cannot be passed in.

## 4. Retrieve the Wikidata structured sample

The collector requests up to 100 country entities from the Wikidata SPARQL v2/QLever endpoint. It keeps entity IDs, English/Tamil labels where available, and English descriptions. This is structured metadata, not a corpus of prose.

    python -m data.collectors.wikidata_countries --limit 100

## 5. Run the complete Step 3 pipeline

Synthetic data only:

    python -m data.pipeline.collect_step3

Synthetic plus approved public structured data:

    python -m data.pipeline.collect_step3 --include-public-data

The data-source registry is checked before each collector runs. A source cannot be used for a purpose that is not listed in data/manifests/sources.yaml.

## 6. Files and provenance

All generated raw and processed data is under data/raw/ and data/processed/. Those paths are Git-ignored. Each generated/downloaded data file has a JSON provenance sidecar. The sidecar contains dataset ID, URL, licence, attribution, intended purpose, retrieval timestamp, row count, file size and SHA-256.

A manual GitHub Actions workflow named **Collect Step 3 sample data** runs the same pipeline and publishes its output as a short-lived workflow artifact. It does not commit datasets to the repository and does not deploy anything.

## Source references

- World Bank WDI dataset ID 0037712: https://datacatalog.worldbank.org/search/dataset/0037712/world-development-indicators
- World Bank Indicators API v2: https://datahelpdesk.worldbank.org/knowledgebase/articles/889392
- Wikidata structured-data access: https://www.wikidata.org/wiki/Wikidata:Data_access
- Wikidata SPARQL API: https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service/API
- Wikidata CC0 licensing details: https://www.wikidata.org/wiki/Wikidata:Licensing

## Verified first collection run — 2026-12-26

The first successful GitHub Actions sample contains 1,440 synthetic sales rows, 130 World Bank India WDI rows, 100 Wikidata country entities, and 1,440 normalized Parquet rows. Every output's SHA-256 matches its provenance sidecar.

- Collection workflow: https://github.com/Vignesh-S-V/business-ai-scratch/actions/runs/51938493597
- CI: https://github.com/Vignesh-S-V/business-ai-scratch/actions/runs/51938493586
- Artifact name: `business-ai-step3-sample-data`
- Artifact retention: 7 days; expires January 2, 2027.
