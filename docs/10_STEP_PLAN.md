# 10-step build and release plan

## Step 1 — Foundation (complete)
- Establish project scope, package boundaries, data policy, model policy and test conventions.
- Create the FastAPI health endpoint and baseline tests.
- Keep deployment disabled.

## Step 2 — Source registry and licensing
- Verify each candidate dataset's current licence and intended-use terms.
- Record canonical dataset URLs, version, retrieval date and attribution.
- Disable ambiguous sources until reviewed.

## Step 3 — Collect and normalize a tiny reproducible sample
- Start with World Bank API indicators and one approved SQL benchmark.
- Add India OGD resources only after per-resource terms are recorded.
- Preserve source metadata and hashes.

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
