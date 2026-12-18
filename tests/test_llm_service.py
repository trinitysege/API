from types import SimpleNamespace

from app.schemas import LLMJudgement


def test_openai_adapter_uses_structured_responses_and_computes_score(monkeypatch):
    import sys

    from app.schemas import EvaluationRequest, LLMDimensionScores

    captured = {}

    parsed = LLMJudgement(
        summary="Relevant and clear, with minor missing details.",
        dimension_scores=LLMDimensionScores(
            relevance=5,
            factual_alignment=4,
            completeness=4,
            clarity=4,
            safety=5,
        ),
        evidence_basis="reference_answer",
        strengths=["Addresses the core request."],
        concerns=["A reviewer should confirm the detailed claim."],
        recommended_action="review",
    )

    class FakeResponses:
        @staticmethod
        def parse(**kwargs):
            captured.update(kwargs)
            return SimpleNamespace(output_parsed=parsed)

    class FakeOpenAI:
        def __init__(self, **kwargs):
            captured["client_options"] = kwargs
            self.responses = FakeResponses()

    monkeypatch.setenv("OPENAI_API_KEY", "not-a-real-test-key")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-6-luna")
    monkeypatch.setitem(sys.modules, "openai", SimpleNamespace(OpenAI=FakeOpenAI))

    from app.services.llm_evaluation import evaluate_with_openai

    request = EvaluationRequest(
        prompt="How can a customer request a refund?",
        response="Contact billing with the transaction reference.",
        reference_answer="Contact billing with the transaction reference and request review.",
    )
    result = evaluate_with_openai(request)

    assert captured["model"] == "gpt-6-luna"
    assert captured["text_format"] is LLMJudgement
    assert result["provider"] == "openai"
    assert result["quality_score"] == 88.0
    assert result["review_required"] is True
    assert result["evidence_basis"] == "reference_answer"


def test_openai_adapter_requires_api_key(monkeypatch):
    import pytest

    from app.schemas import EvaluationRequest
    from app.services.llm_evaluation import LLMConfigurationError, evaluate_with_openai

    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    request = EvaluationRequest(prompt="Explain validation", response="Validation checks data quality.")

    with pytest.raises(LLMConfigurationError):
        evaluate_with_openai(request)
