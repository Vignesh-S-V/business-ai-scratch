# Architecture

## Main request flow

1. Frontend sends a user request to FastAPI.
2. Authentication and tenant permissions are checked before context retrieval or data access.
3. Intent extraction produces a validated task object (analytics, document question, coding help, or general business explanation).
4. Conversation memory returns only relevant, provenance-bearing facts. Unknowns remain unknown.
5. For analytics, the LLM produces a constrained query plan, not an arbitrary executable command.
6. A deterministic compiler validates the plan against the registered schema and generates read-only SQL.
7. DuckDB/Polars executes the query against an authorized dataset.
8. A verifier reconciles every number in the answer with the query result and source metadata.
9. The response includes assumptions, filters, source/query reference, and explicit uncertainty.

## Model lifecycle

- Train a tokenizer from approved corpora.
- Define a decoder-only Transformer with random initialization; no pretrained weights are loaded.
- Pretrain with next-token prediction using an auditable data manifest.
- Run instruction training on properly licensed/owned business task examples.
- Evaluate factual preservation, abstention, SQL execution accuracy, numerical correctness, language coverage, and security.
- Model inference is a separate service from data ingestion and training.

## Reliability boundary

The model is not the source of truth. Database results, user messages, and retrieved documents are the source of truth. A deterministic validator checks claims before a response is returned. An LLM-based critic can be added as a secondary signal but cannot replace deterministic checks.

## Deployment boundary

The training pipeline and large data assets never run on Render Free. A final Render deployment is only for a lightweight demonstration UI/API after Step 10. The service must not claim to host the scratch-trained model unless an actual compatible model artifact is available and memory/CPU tests pass.
