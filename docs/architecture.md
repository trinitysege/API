# Architecture and API design

The service uses a small layered design to keep HTTP concerns separate from the quality rules.

~~~mermaid
flowchart TD
    C[Client application or evaluator] --> H[FastAPI HTTP layer]
    H --> S[Pydantic request validation]
    S --> R{Requested operation}
    R --> E[Response evaluation service]
    R --> A[Annotation suggestion service]
    R --> D[Dataset validation service]
    E --> O[Structured JSON result + review note]
    A --> O
    D --> O
    O --> C
~~~

## Responsibilities

| Layer | Responsibility |
|---|---|
| app/main.py | HTTP routes, API metadata, operation counters |
| app/schemas.py | Request and response contracts, input constraints |
| app/services/evaluation.py | Deterministic response-quality heuristics |
| app/services/annotation.py | Explainable keyword-based label suggestions |
| app/services/validation.py | Identifier, text and label validation |
| app/services/metrics.py | Lightweight process-local request counters |
| tests/ | Contract, service behaviour and validation regression tests |

## Design decisions

- **REST and JSON:** each operation is available through a documented HTTP endpoint.
- **Versioned routes:** business endpoints use the /api/v1 prefix.
- **Stateless requests:** client records are processed in the request and are not stored.
- **Strict input contracts:** unknown request fields and invalid values are rejected with HTTP 422.
- **Human-in-the-loop:** all automated outputs explicitly retain a human-review requirement.
- **Replaceable services:** quality logic is separate from FastAPI routes and can later be replaced by a model-backed service without redesigning the HTTP contract.

## Production considerations

This repository is a portfolio-grade reference implementation, not a claim of production certification. A production deployment should add authenticated clients, rate limits, request-size limits at the gateway, structured audit logs, durable metrics, monitoring, secrets management, privacy retention controls and load testing. The included counters are process-local and will reset when the process restarts.
