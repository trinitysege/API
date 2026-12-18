# Architecture and API design

The service uses a small layered design to keep HTTP concerns separate from the quality rules. It offers a local deterministic evaluator and an optional, token-protected OpenAI adapter.

~~~mermaid
flowchart TD
    C[Client application or evaluator] --> H[FastAPI HTTP layer]
    H --> S[Pydantic request validation]
    S --> R{Requested operation}
    R --> E[Heuristic evaluation service]
    R --> A[Annotation suggestion service]
    R --> D[Dataset validation service]
    R --> G[Token-protected LLM route]
    G --> L[Optional OpenAI Responses API adapter]
    E --> O[Structured JSON + review note]
    A --> O
    D --> O
    L --> O
    O --> C
~~~

## Responsibilities

| Layer | Responsibility |
|---|---|
| app/main.py | HTTP routes, API metadata, token guard for paid LLM evaluation and operation counters |
| app/schemas.py | Request and response contracts, input constraints and structured LLM output |
| app/services/evaluation.py | Deterministic response-quality heuristics |
| app/services/llm_evaluation.py | Optional OpenAI Responses API adapter and structured assessment |
| app/services/annotation.py | Explainable keyword-based label suggestions |
| app/services/validation.py | Identifier, text and label validation |
| app/services/metrics.py | Lightweight process-local request counters |
| tests/ | Contract, provider-adapter, security and regression tests |

## Design decisions

- **REST and JSON:** each operation is available through a documented HTTP endpoint.
- **Versioned routes:** business endpoints use the /api/v1 prefix.
- **Stateless requests:** client records are processed in the request and are not stored.
- **Strict input contracts:** unknown request fields and invalid values are rejected with HTTP 422.
- **Human-in-the-loop:** all automated outputs explicitly retain a human-review requirement.
- **Optional provider dependency:** the base API starts without the OpenAI SDK or an OpenAI API key. Install the llm extra to enable the provider adapter.
- **Paid-endpoint protection:** /api/v1/evaluate-llm requires a separate X-LLM-Evaluation-Token header before calling the provider. The server-side OpenAI key is read only from the environment.
- **Replaceable services:** quality logic is separate from FastAPI routes and can be replaced or extended without redesigning the HTTP contract.

## Production considerations

This repository is a portfolio-grade reference implementation, not a claim of production certification. Before wider public use, add client authentication for all routes, rate limits, request-size limits at the gateway, structured audit logs, durable metrics, monitoring, secrets management, privacy/retention controls and load testing. The included counters are process-local and will reset when the process restarts. The LLM endpoint transmits the submitted prompt, response and reference text to OpenAI; review data permissions before submitting sensitive content.
