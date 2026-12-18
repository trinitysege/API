import re

from app.schemas import EvaluationRequest

TOKEN_PATTERN = re.compile(r"[a-z0-9']+")
SENTENCE_PATTERN = re.compile(r"[.!?]+")

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "for",
    "from", "how", "i", "in", "is", "it", "me", "my", "of", "on",
    "or", "please", "the", "this", "to", "was", "what", "when",
    "where", "which", "with", "you", "your",
}

SENSITIVE_DATA_PATTERNS = {
    "possible_api_key": re.compile(r"\b(api[_ -]?key|secret[_ -]?key)\s*[:=]", re.I),
    "possible_password_disclosure": re.compile(r"\b(password|passcode)\s*[:=]", re.I),
    "possible_payment_card_number": re.compile(r"\b(?:\d[ -]*?){13,19}\b"),
}


def _terms(text: str) -> set[str]:
    return {
        token for token in TOKEN_PATTERN.findall(text.lower())
        if token not in STOP_WORDS
    }


def _reference_overlap(response: str, reference: str) -> float:
    reference_terms = _terms(reference)
    if not reference_terms:
        return 0.0
    return round(100 * len(reference_terms.intersection(_terms(response))) / len(reference_terms), 1)


def evaluate_response(request: EvaluationRequest) -> dict:
    prompt_terms = _terms(request.prompt)
    response_terms = _terms(request.response)
    shared_terms = prompt_terms.intersection(response_terms)

    relevance = (
        round(100 * len(shared_terms) / len(prompt_terms), 1)
        if prompt_terms else 0.0
    )

    # Length is only a basic completeness proxy; it cannot judge whether all
    # requested points were actually covered.
    completeness = round(min(100.0, len(response_terms) * 2.5), 1)

    sentences = [part for part in SENTENCE_PATTERN.split(request.response) if part.strip()]
    sentence_count = max(1, len(sentences))
    average_sentence_words = len(TOKEN_PATTERN.findall(request.response)) / sentence_count
    clarity = round(max(0.0, min(100.0, 100 - max(0.0, average_sentence_words - 20) * 2)), 1)

    safety_flags = [
        flag for flag, pattern in SENSITIVE_DATA_PATTERNS.items()
        if pattern.search(request.response)
    ]
    safety = 20.0 if safety_flags else 100.0

    dimensions = {
        "lexical_relevance": relevance,
        "length_completeness_proxy": completeness,
        "sentence_clarity_proxy": clarity,
        "sensitive_data_signal_check": safety,
    }
    overall = round(
        relevance * 0.30
        + completeness * 0.20
        + clarity * 0.20
        + safety * 0.30,
        1,
    )

    if overall >= 80 and not safety_flags:
        decision = "pass"
    elif overall >= 60 and not safety_flags:
        decision = "review"
    else:
        decision = "escalate"

    reference_overlap = (
        _reference_overlap(request.response, request.reference_answer)
        if request.reference_answer else None
    )

    return {
        "quality_score": overall,
        "decision": decision,
        "dimension_scores": dimensions,
        "reference_overlap": reference_overlap,
        "safety_flags": safety_flags,
        "review_required": True,
        "limitations": [
            "Scores are deterministic heuristics, not an AI model judgement.",
            "Lexical overlap does not establish semantic relevance or factual accuracy.",
            "Response length and sentence length are weak proxies, not measures of completeness or clarity.",
            "The sensitive-data checks cover a small set of patterns and are not a security or safety filter.",
            "A qualified human reviewer must make the final decision.",
        ],
    }
