from fastapi import FastAPI

from app.schemas import (
    AnnotationRequest,
    AnnotationResult,
    BatchAnnotationRequest,
    BatchAnnotationResult,
    BatchEvaluationRequest,
    BatchEvaluationResult,
    DatasetValidationRequest,
    DatasetValidationResult,
    EvaluationRequest,
    EvaluationResult,
)
from app.services.annotation import suggest_annotation
from app.services.evaluation import evaluate_response
from app.services.metrics import get_metrics, record_event
from app.services.validation import validate_dataset

app = FastAPI(
    title="AI Response Evaluation & Data Quality API",
    summary="A transparent API for response quality signals, annotation suggestions, and dataset validation.",
    description=(
        "A human-in-the-loop quality assurance API. Its built-in evaluators are "
        "deterministic heuristics, not a factuality verifier or a substitute for "
        "qualified human review. See the README for methodology and limitations."
    ),
    version="1.0.0",
    openapi_tags=[
        {"name": "Evaluation", "description": "Heuristic quality signals for AI-generated responses."},
        {"name": "Annotation", "description": "Keyword-baseline annotation suggestions for human review."},
        {"name": "Data quality", "description": "Schema and consistency checks for labelled datasets."},
        {"name": "Operations", "description": "Health and lightweight usage metrics."},
    ],
)

API_PREFIX = "/api/v1"


@app.get("/", tags=["Operations"])
def root() -> dict:
    return {
        "name": "AI Response Evaluation & Data Quality API",
        "version": app.version,
        "documentation": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["Operations"])
def health() -> dict:
    return {"status": "ok", "service": "ai-quality-api", "version": app.version}


@app.get(f"{API_PREFIX}/metrics", tags=["Operations"])
def metrics() -> dict[str, int]:
    return get_metrics()


@app.post(
    f"{API_PREFIX}/evaluate",
    response_model=EvaluationResult,
    tags=["Evaluation"],
    summary="Evaluate one AI-generated response",
)
def evaluate(request: EvaluationRequest) -> EvaluationResult:
    record_event("evaluate")
    return EvaluationResult(**evaluate_response(request))


@app.post(
    f"{API_PREFIX}/batch-evaluate",
    response_model=BatchEvaluationResult,
    tags=["Evaluation"],
    summary="Evaluate a batch of AI-generated responses",
)
def batch_evaluate(request: BatchEvaluationRequest) -> BatchEvaluationResult:
    record_event("batch_evaluate")
    return BatchEvaluationResult(
        processed=len(request.items),
        results=[EvaluationResult(**evaluate_response(item)) for item in request.items],
    )


@app.post(
    f"{API_PREFIX}/annotate",
    response_model=AnnotationResult,
    tags=["Annotation"],
    summary="Suggest a label for one text record",
)
def annotate(request: AnnotationRequest):
    record_event("annotate")
    return suggest_annotation(request)


@app.post(
    f"{API_PREFIX}/batch-annotate",
    response_model=BatchAnnotationResult,
    tags=["Annotation"],
    summary="Suggest labels for multiple text records",
)
def batch_annotate(request: BatchAnnotationRequest) -> BatchAnnotationResult:
    record_event("batch_annotate")
    return BatchAnnotationResult(
        processed=len(request.records),
        results=[suggest_annotation(item) for item in request.records],
    )


@app.post(
    f"{API_PREFIX}/validate-dataset",
    response_model=DatasetValidationResult,
    tags=["Data quality"],
    summary="Validate identifiers, text, and annotation labels",
)
def validate(request: DatasetValidationRequest) -> DatasetValidationResult:
    record_event("validate_dataset")
    return DatasetValidationResult(**validate_dataset(request.records))
