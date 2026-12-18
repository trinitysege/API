from app.schemas import AnnotationRequest

LABEL_KEYWORDS = {
    "account_access": (
        "login", "log in", "sign in", "password", "locked out", "reset account",
    ),
    "billing": (
        "invoice", "payment", "refund", "charged", "subscription", "receipt",
    ),
    "bug_report": (
        "bug", "error", "crash", "not working", "failed", "exception",
    ),
    "feature_request": (
        "feature", "please add", "would like", "suggestion", "new option",
    ),
    "customer_support": (
        "help", "support", "assistance", "question", "contact your team",
    ),
}


def suggest_annotation(request: AnnotationRequest) -> dict:
    text = request.text.lower()
    scores = {
        label: [keyword for keyword in keywords if keyword in text]
        for label, keywords in LABEL_KEYWORDS.items()
    }
    ranked = sorted(scores.items(), key=lambda item: (-len(item[1]), item[0]))
    suggested_label, matches = ranked[0]

    if not matches:
        suggested_label = "other"

    return {
        "record_id": request.record_id,
        "suggested_label": suggested_label,
        "matched_keywords": matches,
        "match_count": len(matches),
        "requires_human_review": True,
        "method": "transparent_keyword_baseline",
    }
