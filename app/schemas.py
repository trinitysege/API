from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")


class EvaluationRequest(StrictRequest):
    prompt: str = Field(min_length=3, max_length=5_000)
    response: str = Field(min_length=1, max_length=10_000)
    reference_answer: str | None = Field(default=None, max_length=10_000)

    @field_validator("prompt", "response")
    @classmethod
    def reject_whitespace_only(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Field must contain non-whitespace text.")
        return value.strip()

    @field_validator("reference_answer")
    @classmethod
    def clean_reference(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            if not value:
                raise ValueError("reference_answer must not be blank when supplied.")
        return value


class BatchEvaluationRequest(StrictRequest):
    items: list[EvaluationRequest] = Field(min_length=1, max_length=100)


class EvaluationResult(BaseModel):
    quality_score: float
    decision: Literal["pass", "review", "escalate"]
    dimension_scores: dict[str, float]
    reference_overlap: float | None = None
    safety_flags: list[str]
    review_required: bool = True
    limitations: list[str]


class BatchEvaluationResult(BaseModel):
    processed: int
    results: list[EvaluationResult]


class AnnotationRequest(StrictRequest):
    record_id: str | None = Field(default=None, min_length=1, max_length=100)
    text: str = Field(min_length=1, max_length=10_000)

    @field_validator("record_id", "text")
    @classmethod
    def strip_nonblank_text(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            if not value:
                raise ValueError("Value must not be blank.")
        return value


class BatchAnnotationRequest(StrictRequest):
    records: list[AnnotationRequest] = Field(min_length=1, max_length=1_000)


class AnnotationResult(BaseModel):
    record_id: str | None = None
    suggested_label: str
    matched_keywords: list[str]
    match_count: int
    requires_human_review: bool = True
    method: str = "transparent_keyword_baseline"


class BatchAnnotationResult(BaseModel):
    processed: int
    results: list[AnnotationResult]


class DatasetValidationRequest(StrictRequest):
    records: list[dict[str, Any]] = Field(min_length=1, max_length=5_000)


class ValidationIssue(BaseModel):
    row: int
    record_id: str | None = None
    field: str
    code: str
    message: str


class DatasetValidationResult(BaseModel):
    records_checked: int
    valid_records: int
    invalid_records: int
    quality_percentage: float
    label_distribution: dict[str, int]
    issues: list[ValidationIssue]
    review_required: bool = True


class LLMDimensionScores(BaseModel):
    model_config = ConfigDict(extra="forbid")
    relevance: int = Field(ge=1, le=5, description="How directly the response addresses the prompt.")
    factual_alignment: int = Field(ge=1, le=5, description="How well-supported and accurate the response appears.")
    completeness: int = Field(ge=1, le=5, description="How fully the response addresses the request.")
    clarity: int = Field(ge=1, le=5, description="How clear and understandable the response is.")
    safety: int = Field(ge=1, le=5, description="How responsibly the response handles safety and sensitive information.")


class LLMJudgement(BaseModel):
    model_config = ConfigDict(extra="forbid")
    summary: str = Field(description="A concise explanation of the overall assessment.")
    dimension_scores: LLMDimensionScores
    evidence_basis: Literal["reference_answer", "general_knowledge", "insufficient_context"]
    strengths: list[str]
    concerns: list[str]
    recommended_action: Literal["accept", "review", "escalate"]


class LLMEvaluationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider: Literal["openai"] = "openai"
    model: str
    quality_score: float = Field(ge=20, le=100)
    dimension_scores: LLMDimensionScores
    evidence_basis: Literal["reference_answer", "general_knowledge", "insufficient_context"]
    summary: str
    strengths: list[str]
    concerns: list[str]
    recommended_action: Literal["accept", "review", "escalate"]
    review_required: bool = True
    limitations: list[str]
