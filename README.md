# Business AI Scratch

A research and engineering project for a business-focused AI assistant with an independently trained small language model, deterministic analytics tools, traceable conversation memory, retrieval-augmented document search, and claim verification.

> **Status:** Step 3/10 — repository foundation, source/licensing gate, and first reproducible data sample are complete. Not deployed. No pretrained model weights or raw third-party dataset files are committed to Git.

## Non-negotiable design rules

1. **No invented user facts.** Every stored fact records its source message and whether it was explicit, inferred, corrected, or unknown.
2. **Unknown stays unknown.** Missing values remain `null`/unknown; the system must not fill them by guessing.
3. **Numbers come from tools.** SQL engines and Python calculate business metrics. The language model explains results; it does not fabricate figures.
4. **Trace every claim.** Answers about company data must link to query results, document chunks, or user-provided facts.
5. **Least privilege.** Analytics connections are read-only by default; tenant and row-level access checks happen before query execution.
6. **Data provenance.** Each external dataset has a source URL, version/date, license, attribution text, and permitted-use decision.
7. **No deployment before Step 10.** Render configuration will be added only after the ten build gates pass.

## What this project is — and is not

- It is a business AI platform project with its own experimental tokenizer and decoder-only Transformer trained from random initialization.
- It is **not** a claim that a small scratch-trained model will match ChatGPT. A small model is a learning/research baseline; business accuracy will come from verified tools, not model size alone.
- The training pipeline runs separately from the web application. Render Free is not a GPU training environment and is not suitable for hosting model checkpoints.

## Ten-step build gates

| Step | Scope | Gate before moving on | Status |
|---:|---|---|---|
| 1 | Repository foundation, architecture, contracts, tests | App imports, health endpoint and baseline tests pass | Complete |
| 2 | Data-source registry, license review, download manifests | Every enabled source has provenance, an approved reuse status, and explicit allowed purposes | Complete |
| 3 | Data ingestion and normalization | Reproducible sample collected; provenance checksums and CI pass | Complete |
| 4 | Data quality, deduplication, PII filtering, train/valid/test split | Leakage and quality checks pass | Pending |
| 5 | Tokenizer training and evaluation (Tamil/English/business/SQL) | Tokenizer metrics and sample tests documented | Pending |
| 6 | PyTorch decoder-only Transformer from random initialization | Shape, causal-mask, loss and overfit tests pass | Pending |
| 7 | Pretraining and checkpoint pipeline | Small reproducible training run completes and checkpoint reloads | Pending |
| 8 | Business analytics engine (Polars/DuckDB) and SQL safety | Golden SQL and numerical tests pass | Pending |
| 9 | Memory, RAG, verification, auth and security tests | Fact provenance, abstention, source citations and access tests pass | Pending |
| 10 | Full integration, regression, load and deployment-readiness review | All release gates pass; user reviews final free-tier limitations | Pending |

**Deployment rule:** no Render service is created and no deploy is triggered before Step 10 is complete.

## Step 3 data sample

The first successful collection run produced:

| Dataset | Rows | Allowed purpose |
|---|---:|---|
| Synthetic textile/manufacturing sales | 1,440 | Structured business-task experiments; analytics |
| World Bank WDI — India | 130 | Retrieval and analytics only |
| Wikidata country entities | 100 | CC0 metadata/taxonomy |
| Normalized synthetic sales Parquet | 1,440 | Analytics |

All four data files have provenance sidecars with SHA-256 hashes. GitHub Actions verified the hashes before publishing the sample as a temporary artifact. Raw and processed datasets remain outside Git.

- [Step 3 guide](docs/STEP_3_GUIDE.md)
- [Step 3 completion record](docs/STEP_3_COMPLETE.md)
- [Dataset source/licence decisions](docs/DATA_SOURCE_DECISIONS.md)
- [Collection workflow](.github/workflows/collect-step3-data.yml)
- [Latest collection run](https://github.com/Vignesh-S-V/business-ai-scratch/actions/runs/51938493597)
- [Latest CI test run](https://github.com/Vignesh-S-V/business-ai-scratch/actions/runs/51938493586)

The workflow artifact is temporary and expires on **January 2, 2027**. Download it from the collection run's **Artifacts** section. It is not a permanent data store.

## Initial local setup

Python 3.11+ is recommended.

```bash
python -m venv .venv
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements-api.txt
uvicorn app.main:app --app-dir backend --reload
```

Health check: `http://127.0.0.1:8000/health`

Run tests:

```bash
pip install -r requirements-dev.txt
pytest -q
```

Run the Step 3 sample pipeline:

```bash
pip install -r requirements-data.txt
python -m data.pipeline.collect_step3
# Add --include-public-data to collect the approved WDI and Wikidata samples.
```

## Training dependencies are separate

Do not install GPU/training dependencies into the lightweight API environment. See `requirements-training.txt`. Training data and checkpoints stay outside Git (see `.gitignore`).

## Data policy

See:
- `data/manifests/sources.yaml`
- `data/validate_manifest.py`
- `docs/DATA_SOURCE_DECISIONS.md`
- `docs/DATA_POLICY.md`
- `docs/ARCHITECTURE.md`

External datasets are downloaded only by explicit, reproducible scripts after the license gate has been reviewed. Dataset licences remain separate from this repository's MIT licence.

## Planned hosting

Render is reserved for the final demonstration deployment after Step 10. Its free web services sleep after inactivity and have ephemeral filesystems; free Render Postgres expires after 30 days. Do not put training datasets, model checkpoints, or long-lived user memory on a Render Free filesystem/database.

## License

The original code in this repository is licensed under the MIT License. Third-party datasets, documents and derived materials retain their own terms. See `NOTICE.md` and each source record before use.
