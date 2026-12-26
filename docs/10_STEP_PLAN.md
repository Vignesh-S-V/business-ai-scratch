# 10-step build and release plan

## Step 1 — Foundation (complete)
- Establish project scope, package boundaries, data policy, model policy and test conventions.
- Create the FastAPI health endpoint and baseline tests.
- Keep deployment disabled.

## Step 2 — Source registry and licensing (complete)
- Record exact source, licence/terms URL, intended use, attribution, commercial-use decision and permitted purpose.
- Separate retrieval, analytics, evaluation, ASR and model-training permissions.
- Block ambiguous, non-commercial, share-alike-pending and source-rights-unverified corpora.
- Enforce the registry with `data/validate_manifest.py` and regression tests.
- See `docs/DATA_SOURCE_DECISIONS.md` and `docs/STEP_2_COMPLETE.md`.

## Step 3 — Collect and normalize a tiny reproducible sample
- Generate a small synthetic manufacturing/business corpus from original project-owned templates.
- Retrieve a small sample of Wikidata CC0 structured entities and taxonomy data.
- Select a specific World Bank catalog item only after its item page confirms CC BY 4.0; preserve its item-level terms and provenance.
- Treat SEC company facts as live retrieval/analytics only, not LLM pretraining.
- Use Spider only as an evaluation benchmark if its exact release and split are verified; do not train on it by default.
- Add India OGD resources only after per-resource terms are recorded.

## Step 4 — Data quality and splits
- Deduplicate exact and near-identical records.
- Filter malformed rows and personal data.
- Create train/validation/test sets with no leakage.

## Step 5 — Train tokenizer
- Train a tokenizer on approved English, Tamil and business corpus samples.
- Evaluate unknown-token rate, fertility, code/SQL preservation and language balance.

## Step 6 — Implement model
- Implement a small decoder-only Transformer from random initialization.
- Add unit tests for shapes, causal masking, loss, gradients and checkpoint round-trip.

## Step 7 — Pretrain experiment
- Run a small reproducible CPU/GPU experiment.
- Track tokens seen, training loss, validation loss, throughput, hardware and checkpoint hashes.
- No claims of useful general intelligence based solely on loss reduction.

## Step 8 — Business execution engine
- Implement schema registry, constrained query plan, SQL compiler, read-only execution, Polars/DuckDB calculations and golden tests.
- Add query row limits, timeouts and tenant filtering.

## Step 9 — Memory, RAG and verification
- Store facts with source-message references and explicit/unknown/corrected state.
- Implement document chunks with file/page references.
- Validate every returned number against tool output; abstain when facts are missing.
- Run security and prompt-injection tests.

## Step 10 — Integration and release gate
- Run full automated tests, regression tests, resource tests and dependency/security checks.
- Confirm no secrets or datasets are in Git.
- Review Render Free limitations and persistence plan.
- Only after the gate passes, create the Render service(s) and perform the first deployment.
