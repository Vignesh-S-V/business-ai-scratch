# Data collectors and sample pipeline

See docs/STEP_3_GUIDE.md for complete commands.

## Quick start

    pip install -r requirements-data.txt
    python -m data.pipeline.collect_step3

The default run produces synthetic textile/manufacturing sales data and normalizes it with Polars. To include the approved public structured-data samples:

    python -m data.pipeline.collect_step3 --include-public-data

### World Bank WDI

WDI dataset ID 0037712 is explicitly marked CC BY 4.0 in the official World Bank Data Catalog. The collector uses the official Indicators API v2 and retrieves India data for a small allowlist of indicators.

    python -m data.collectors.world_bank_indicators --country IND --start-year 2000 --end-year 2025

This dataset is enabled for analytics/retrieval only. Do not use it as broad language-model pretraining text.

### Wikidata

The collector obtains up to 100 country entities from the QLever-based v2 SPARQL endpoint. It retains structured entity identifiers, labels and descriptions only.

    python -m data.collectors.wikidata_countries --limit 100

The data is CC0 structured information. It is metadata/taxonomy, not a general-language corpus.

### SEC company facts

SEC remains a separate, optional live-retrieval connector. It is not downloaded by the Step 3 bulk sample pipeline and is not approved for LLM pretraining.

    export SEC_USER_AGENT="BusinessAIScratch contact@example.org"
    python -m data.collectors.sec_companyfacts --cik 320193

Respect SEC fair-access rules. Review source filing rights separately.

## Data safety

- Raw and processed data live under Git-ignored data/raw/ and data/processed/.
- Every data file is accompanied by a provenance JSON sidecar and SHA-256 checksum.
- The manifest permission gate is checked before a collector runs.
- Never commit customer/company data, personal data, credentials, raw third-party datasets or model checkpoints.
