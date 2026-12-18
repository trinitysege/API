# AI Response Evaluation & Data Quality API

[![API quality checks](https://github.com/trinitysege/API/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/trinitysege/API/actions/workflows/ci.yml)

A Python REST API for teams that need a repeatable workflow to inspect AI-generated responses, suggest labels for text records, and validate annotation datasets before review or delivery.

**Built with:** Python · FastAPI · Pydantic · OpenAI Responses API (optional) · pytest · GitHub Actions · Docker

> **Honest scope:** The default evaluator and annotation engine are transparent, deterministic baselines. An optional OpenAI-powered evaluator is also provided when configured. Neither mode proves factual accuracy, and all model-generated assessments require human review.

## What this project demonstrates

- Designing versioned REST endpoints and typed JSON contracts.
- Validating incoming data and returning structured, useful errors.
- Building reusable service modules separate from HTTP route handlers.
- Processing single records and batches.
- Creating realistic synthetic datasets that simulate annotation and AI-response review work.
- Writing automated tests and running CI against Python 3.10, 3.11 and 3.12.
- Packaging and running a service with Docker.
- Documenting scoring rules, limitations, examples and operational considerations.

## Capabilities

### 1. AI response quality evaluation

Accepts a prompt, an AI-generated response and an optional reference answer. Returns a composite triage score, component signals, possible sensitive-data flags and explicit limitations.

The baseline uses four transparent signals: lexical relevance, a response-length proxy, a sentence-length clarity proxy, and a small pattern-based sensitive-data check. It always marks the result for human review.

### 2. Text annotation suggestions

Accepts support messages and suggests one category from a small label set: account access, billing, bug report, customer support, feature request or other. The response includes matched keywords so a reviewer can understand the suggestion.

### 3. Dataset quality validation

Checks labelled records for missing or duplicate identifiers, empty or invalid text, and labels outside the supported set. Returns row-level issues, a valid/invalid record count, a quality percentage and label distribution.

### 4. Optional OpenAI-powered evaluation

An additional `POST /api/v1/evaluate-llm` endpoint can use an OpenAI model to provide structured ratings for relevance, factual alignment, completeness, clarity and safety. It returns a concise summary, strengths, concerns, evidence basis and a recommended triage action. The endpoint is disabled unless an OpenAI API key and a separate client token are configured. It always requires human review. Install the optional `llm` extra to enable the provider integration. See [OpenAI integration](docs/openai-integration.md).

### 5. Batch processing and operational endpoints

Batch endpoints process multiple responses or text records in one request. Health and lightweight process-local metrics endpoints support local demonstrations and basic operational checks.

## API endpoints

All business endpoints are versioned under `/api/v1`.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Service information and documentation paths |
| GET | `/health` | Health check |
| GET | `/api/v1/metrics` | In-process request counters |
| POST | `/api/v1/evaluate` | Evaluate one AI response |
| POST | `/api/v1/evaluate-llm` | Optional OpenAI-powered structured evaluation (token protected) |
| POST | `/api/v1/batch-evaluate` | Evaluate up to 100 responses |
| POST | `/api/v1/annotate` | Suggest a label for one text record |
| POST | `/api/v1/batch-annotate` | Suggest labels for up to 1,000 records |
| POST | `/api/v1/validate-dataset` | Validate up to 5,000 labelled records |

Interactive Swagger documentation is available at `/docs`; the OpenAPI schema is available at `/openapi.json`.

## Quick start

### Requirements

- Python 3.10 or newer
- pip

### 1. Clone the repository

~~~bash
git clone https://github.com/trinitysege/API.git
cd API
~~~

### 2. Create and activate a virtual environment

**Windows PowerShell**

~~~powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
~~~

**macOS / Linux**

~~~bash
python3 -m venv .venv
source .venv/bin/activate
~~~

### 3. Install the project

~~~bash
python -m pip install --upgrade pip
pip install -e ".[dev]"  # base API and tests only
~~~

To enable the optional OpenAI integration, install its extra as well:

~~~bash
pip install -e ".[dev,llm]"
~~~

### 4. Start the API

~~~bash
uvicorn app.main:app --reload
~~~

Open:

- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health
- OpenAPI document: http://127.0.0.1:8000/openapi.json

## Try it

### Evaluate one AI-generated response

~~~bash
curl -X POST "http://127.0.0.1:8000/api/v1/evaluate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "How can a customer reset a forgotten password?",
    "response": "Open the sign-in page, select Forgot password, and follow the instructions sent to the registered email.",
    "reference_answer": "Select Forgot password and follow the email reset instructions."
  }'
~~~

The response contains:

- `quality_score`: 0–100 composite heuristic score.
- `decision`: pass, review or escalate triage suggestion.
- `dimension_scores`: score for each individual signal.
- `reference_overlap`: optional lexical overlap with the supplied reference answer.
- `safety_flags`: possible sensitive-data patterns found in the response.
- `review_required`: always true.
- `limitations`: interpretation notes returned with the result.

### Suggest a support-ticket label

~~~bash
curl -X POST "http://127.0.0.1:8000/api/v1/annotate" \
  -H "Content-Type: application/json" \
  -d '{
    "record_id": "SUP-1002",
    "text": "My subscription was charged twice and I need a refund."
  }'
~~~

Expected label: `billing`. The API also returns the matched terms and explicitly asks for human review.

### Validate an annotation dataset

~~~bash
curl -X POST "http://127.0.0.1:8000/api/v1/validate-dataset" \
  -H "Content-Type: application/json" \
  -d '{
    "records": [
      {"record_id": "R-001", "text": "I need a refund.", "label": "billing"},
      {"record_id": "R-002", "text": "", "label": "billing"},
      {"record_id": "R-003", "text": "The app crashes.", "label": "unknown"}
    ]
  }'
~~~

The result identifies empty text and unsupported-label issues at the affected row numbers.

## Reproducible practical demonstration

The examples folder contains realistic synthetic customer-support records:

- `examples/evaluation_batch.json` — AI response evaluation workload.
- `examples/annotation_batch.json` — text records requiring category suggestions.
- `examples/dataset_mixed_quality.json` — a dataset with intentionally seeded quality defects.
- `examples/requests.http` — requests for compatible REST clients.
- `examples/run_demo.py` — executable end-to-end demonstration using only the Python standard library.

With the API running, open a second terminal and run:

~~~bash
python examples/run_demo.py
~~~

The script exercises batch evaluation, batch annotation and dataset validation. See [the demonstration walkthrough](docs/demo-results.md).

### Optional OpenAI-powered evaluation

When configured, the LLM endpoint accepts the same request fields and requires the `X-LLM-Evaluation-Token` header. The server key is read only from the `OPENAI_API_KEY` environment variable. The default model is `gpt-6-luna`, configurable through `OPENAI_MODEL`. The model is a cost-sensitive starting point; actual model access depends on the OpenAI project.

Install `.[llm]`, set `OPENAI_API_KEY`, `OPENAI_MODEL` and `LLM_EVALUATION_TOKEN`, then call `POST /api/v1/evaluate-llm`. The token protects the paid provider route from anonymous use. See [OpenAI integration](docs/openai-integration.md).

**Privacy note:** request prompt, response and reference text are sent to OpenAI for assessment when this endpoint is used. Do not submit confidential or personal data without appropriate authorization and review.

## Methodology and limitations

The score is a triage aid, not a ground-truth quality label. The current weights are:

| Signal | Weight |
|---|---:|
| Lexical relevance | 30% |
| Response-length completeness proxy | 20% |
| Sentence-length clarity proxy | 20% |
| Sensitive-data signal check | 30% |

These are intentionally simple, inspectable baselines. Keyword overlap does not establish semantic relevance or factual accuracy. Response length does not establish completeness. Sentence length does not establish clarity. Pattern checks can miss sensitive data or raise false positives. The annotation rules can misclassify ambiguous text.

**Do not use these scores as an autonomous content-safety filter, factuality verifier, hiring decision, or final annotation decision.** A trained reviewer remains responsible for acceptance, escalation and final labels.

For the full rationale, see [methodology and interpretation](docs/methodology.md).

## Run automated tests

~~~bash
pytest
~~~

Run lint checks:

~~~bash
ruff check app tests
~~~

The repository contains 22 automated tests covering evaluation, annotation, batch processing, invalid input, dataset defects, health and metrics. GitHub Actions runs linting, the test suite and OpenAPI generation against Python 3.10, 3.11 and 3.12 on pushes to master, main and feature branches, and pull requests targeting master or main.

## Public deployment on Render

The repository includes a Render Blueprint in `render.yaml`. Follow [the Render deployment guide](docs/render-deployment.md) to connect the GitHub repository, create the public web service, configure its LLM client token and verify the assigned URL. The default Blueprint uses Render's free plan, which can sleep after inactivity and is intended for portfolio demonstrations, not production uptime.

## Run with Docker

The Docker image installs the optional OpenAI SDK so the provider can be enabled through environment configuration; it does not enable paid calls by itself. The container reads the PORT environment variable (default 8000) and exposes the health endpoint at /health. The CI workflow also builds the Docker image to verify the container packaging.

~~~bash
docker compose up --build
~~~

The API will be available at http://127.0.0.1:8000. The container runs as a non-root user with a read-only root filesystem and dropped Linux capabilities.

## Repository structure

~~~text
.
├── app/
│   ├── main.py
│   ├── schemas.py
│   ├── constants.py
│   └── services/
│       ├── evaluation.py
│       ├── annotation.py
│       ├── validation.py
│       └── metrics.py
├── docs/
│   ├── architecture.md
│   ├── methodology.md
│   ├── demo-results.md
│   ├── openai-integration.md
│   └── render-deployment.md
├── examples/
│   ├── evaluation_batch.json
│   ├── annotation_batch.json
│   ├── dataset_mixed_quality.json
│   ├── requests.http
│   └── run_demo.py
├── tests/
│   ├── test_llm_evaluation.py
│   └── test_llm_service.py
├── .github/workflows/ci.yml
├── Dockerfile
├── compose.yaml
├── render.yaml
├── .env.example
├── pyproject.toml
└── README.md
~~~

See [architecture and API design](docs/architecture.md) for the component overview.

## What the results demonstrate

This project demonstrates a working API workflow for tasks commonly encountered in data annotation and AI quality operations:

1. A client submits AI-generated content or a batch of labelled records.
2. The API validates request structure and field constraints.
3. A service produces explainable quality signals or annotation suggestions.
4. Dataset validation returns row-level defects that can be corrected.
5. The API returns machine-readable JSON for another application to consume.
6. Automated tests check expected API behaviour and guard against regressions.

The results demonstrate implementation and workflow behaviour on synthetic examples. They are not a benchmark of model accuracy or evidence that a production AI model has been deployed.

## Future improvements

- Add further model-provider adapters and compare model assessments against human-labelled benchmark data.
- Introduce authentication, per-client rate limits and request quotas.
- Add persistent audit records and operational metrics.
- Support configurable annotation taxonomies and reviewer feedback.
- Add load, security and privacy testing before any real customer data is processed.

## License

MIT. See [LICENSE](LICENSE).
