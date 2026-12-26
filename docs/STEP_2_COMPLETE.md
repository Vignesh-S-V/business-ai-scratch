# Step 2 completion record

## Delivered

- Versioned source/licence manifest: `data/manifests/sources.yaml`.
- Separate permitted-use decisions for retrieval, analytics, internal evaluation, ASR, structured training, instruction training, and general LLM pretraining.
- Dataset-level licence and provenance gate; all ambiguous or restricted text corpora remain disabled.
- Source decisions and official references: `docs/DATA_SOURCE_DECISIONS.md`.
- Manifest validator: `data/validate_manifest.py`.
- Regression tests for duplicate IDs, blocked corpora, and training-use escalation.

## Approved for limited project purposes

- Wikidata structured namespaces: CC0; metadata, retrieval, analytics, and narrowly scoped structured taxonomy tasks only.
- SEC EDGAR company facts: live retrieval and analytics only, with source references and fair-access limits.
- World Bank: a specific catalog item must be confirmed as CC BY 4.0 before it is enabled; no blanket approval for the full catalog.

## Not approved for model pretraining

- Samanantar: conflicting published licence signals and underlying source-text rights not resolved.
- IndicCorp: underlying scraped sources and blanket commercial rights not established.
- Spider: CC BY-SA 4.0 benchmark; internal evaluation only pending model-weight distribution review.
- Wikipedia and Stack Exchange: share-alike obligations not cleared.
- Anuvaad and India OGD: item/source-level rights review required.
- BIRD: dataset-specific terms not cleared.
- Common Voice Tamil: separate ASR-only scope; not general LLM pretraining and no raw dataset re-hosting.

## Validation

- GitHub Actions run: https://github.com/Vignesh-S-V/business-ai-scratch/actions/runs/51937173588
- Pytest: 9 passed.
- Ruff: all checks passed.

## Not done yet

- No external dataset downloaded.
- No training corpus built.
- No tokenizer or model training.
- No Render service created; deployment remains blocked until Step 10.

Step 3 will begin with project-generated synthetic business examples and narrowly scoped public structured data with recorded provenance. Structured tables are not a substitute for a broad natural-language pretraining corpus.
