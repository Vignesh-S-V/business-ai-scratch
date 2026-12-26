# Step 3 completion record — Data collection and normalization

**Status: Complete**

## Actual sample collected

The GitHub Actions workflow generated the first reproducible data bundle on December 26, 2026.

| Output | Rows | SHA-256 |
|---|---:|---|
| Synthetic textile/manufacturing CSV | 1,440 | `036ba896ac18f0640c272b050f470ae9ddc6df00d07caab8626f2387e2e05e06` |
| World Bank WDI India JSONL | 130 | `d193c4217f877d5d6df7da8a1600b1abab711991ef229bfd18a88fb77866c2eb` |
| Wikidata country entities JSONL | 100 | `379f12c9c63ca056bbeb1aaaecaf40f09df25569628f0db0acb2b64c856c1646` |
| Normalized synthetic sales Parquet | 1,440 | `f44335504392eba08b7a4a9fe6813c2914301b66cfca940e9d81b4051eb7457b` |

The synthetic source contains six fictional textile products, ten state/area combinations, and 24 months of monthly rows. It contains no real company, customer, or invoice records.

## Source and purpose boundaries

- Synthetic business data: project-generated, explicitly synthetic, CC0; available for structured business-task experiments and analytics.
- World Bank WDI dataset ID 0037712: CC BY 4.0; this collector is restricted to retrieval/analytics. It is not approved for general language-model pretraining.
- Wikidata structured country entities: CC0 structured metadata; for entity/taxonomy metadata only, not a general prose corpus.
- SEC company facts remain a separate live-retrieval connector and were not downloaded in this Step 3 sample.
- Samanantar, IndicCorp, Wikipedia, Spider training use, BIRD, and sources with unresolved rights remain blocked or restricted under the source manifest.

## Pipeline and provenance

- Deterministic synthetic data generator with fixed random seed.
- World Bank API v2 collector with an allowlisted indicator set and pagination.
- Wikidata QLever v2 SPARQL collector with a bounded result limit.
- Polars normalizer with schema checks, invalid-row filtering, exact-duplicate removal, deterministic sorting and Parquet output.
- Each data file has a JSON provenance sidecar with source, licence, attribution, intended use, retrieval timestamp, row count, file size and SHA-256.
- Manifest permission checks run before collectors.
- Raw and processed files are excluded from Git.

## Validation

- Latest GitHub Actions CI run: https://github.com/Vignesh-S-V/business-ai-scratch/actions/runs/51938493586
  - Pytest: **15 passed**.
  - Ruff: **All checks passed**.
- Latest GitHub Actions collection run: https://github.com/Vignesh-S-V/business-ai-scratch/actions/runs/51938493597
  - Source manifest validation: passed.
  - Collection and Polars normalization: passed.
  - SHA-256 sidecar verification: passed.
  - Artifact upload: passed.
- Temporary artifact: `business-ai-step3-sample-data`, 33,548 bytes, SHA-256 `992d5bfa3d35f38d3a6571e2ea464eba1e8d14baa08e7626aba83d593f770f24`.
- Artifact expiry: January 2, 2027. Download from the collection run's **Artifacts** section.

## Not done in Step 3

- No real company/private business data was used.
- No raw dataset files or model weights were committed to Git.
- No tokenizer training or LLM pretraining was performed.
- No Render service was created and no deployment was attempted.

Step 4 begins data quality controls, PII checks, exact/near-duplicate analysis, and leak-resistant train/validation/test splitting. Only the synthetic project-owned dataset and separately approved data types may enter training splits.
