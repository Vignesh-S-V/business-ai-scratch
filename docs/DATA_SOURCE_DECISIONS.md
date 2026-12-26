# Dataset source and licensing decisions — 2026-12-26

This is an engineering intake policy, not legal advice. Public access, a free download, or an aggregator's licence badge does not automatically grant commercial model-training rights in all underlying material.

## Sources currently usable for narrow purposes

| Source | Verified scope | Allowed project use |
|---|---|---|
| World Bank Data Catalog | Only individual World Bank-produced catalog items explicitly marked CC BY 4.0. The catalog also contains ODbL and third-party datasets. | Structured retrieval/analytics after an exact item and licence are recorded. No broad text pretraining. |
| Wikidata | Main, Property, Lexeme, and EntitySchema structured-data namespaces are CC0. Other text namespaces have different terms. | Metadata, taxonomy, entity resolution and narrowly scoped structured tasks. |
| SEC EDGAR Company Facts | Public XBRL facts API and submissions API. SEC fair-access limit is 10 requests/second; use a descriptive User-Agent. | On-demand live retrieval and analytics with source references. Not bulk LLM pretraining. |

## Sources kept disabled or restricted

| Source | Decision |
|---|---|
| India OGD | Review each data.gov.in resource for eligibility, GODL-India coverage, privacy exclusions and third-party rights. No bulk crawling. |
| Spider 1.0 | CC BY-SA 4.0 benchmark; internal evaluation only until share-alike implications for distributed weights are reviewed. |
| Samanantar Tamil | Blocked: AI4Bharat's page and the Hugging Face dataset card show conflicting licence signals; source-text rights are not cleared. |
| IndicCorp Tamil | Blocked: corpus description says the corpus was gathered from thousands of news, magazine and book sources; no blanket commercial licence was verified. |
| Anuvaad English-Tamil | Review required: repository states CC BY 4.0, but underlying government reports, procurement documents, circulars and websites need source-level rights review. |
| Common Voice Tamil 28.0 | ASR-only experiment candidate; not general LLM pretraining. Dataset record includes restrictions on speaker identification/voice cloning and re-hosting. |
| Wikipedia | Blocked pending CC BY-SA/GFDL obligations and distributed-model review. |
| Stack Exchange | Blocked pending version-specific CC BY-SA review. No live-site scraping. |
| Project Gutenberg | Book-by-book and country-level copyright checks required; no automated bulk download from the main website. |
| BIRD | Blocked until dataset-specific academic/commercial terms are confirmed. |

## Enforced ingestion rules

1. `data/manifests/sources.yaml` is the sole source allowlist.
2. Each resource must have an exact dataset/release identifier, licence URL, source URL, retrieval time, file SHA-256, attribution, allowed purpose, and approval status.
3. The validator rejects duplicate IDs, missing provenance fields, unknown uses, unsafe approval statuses, and attempts to use retrieval-only sources for training.
4. The initial training allowlist is limited to project-generated material and explicitly scoped CC0 structured data. CC BY-SA, non-commercial, and unresolved corpora remain out.
5. Raw data, source documents, customer datasets, personal information, credentials, and model checkpoints must not be committed to GitHub.
6. Train/validation/test split provenance must be retained; evaluation-only data cannot enter training.
7. Where licences conflict or rights are unclear, the source stays disabled. Do not choose the more permissive interpretation by guesswork.

## Official references

- World Bank public licences: https://datacatalog.worldbank.org/public-licenses
- India Government Open Data License: https://data.gov.in/Godl
- Wikidata licensing: https://www.wikidata.org/wiki/Wikidata:Licensing
- SEC EDGAR API and fair-access guidance: https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data
- Spider 1.0: https://yale-lily.github.io/spider
- Samanantar project: https://indicnlp.ai4bharat.org/samanantar/
- Samanantar Hugging Face dataset card: https://huggingface.co/datasets/ai4bharat/samanantar
- IndicCorp: https://indicnlp.ai4bharat.org/corpora/
- Anuvaad English-Tamil corpus: https://github.com/project-anuvaad/anuvaad-parallel-corpus
- Common Voice dataset documentation: https://common-voice.github.io/common-voice-docs/en/datasets/
- Common Voice Tamil 28.0 dataset: https://mozilladatacollective.com/datasets/cmxnvx9ma00cr06mnmt6qopxz
- Project Gutenberg licence: https://www.gutenberg.org/policy/license
- Project Gutenberg terms: https://www.gutenberg.org/policy/terms_of_use
