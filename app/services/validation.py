from collections import Counter
from typing import Any

from app.constants import ALLOWED_LABELS


def validate_dataset(records: list[dict[str, Any]]) -> dict:
    issues: list[dict] = []
    seen_ids: set[str] = set()
    distribution: Counter[str] = Counter()
    invalid_rows: set[int] = set()

    def add_issue(
        row: int,
        record_id: str | None,
        field: str,
        code: str,
        message: str,
    ) -> None:
        issues.append({
            "row": row,
            "record_id": record_id,
            "field": field,
            "code": code,
            "message": message,
        })
        invalid_rows.add(row)

    for row_number, record in enumerate(records, start=1):
        if not isinstance(record, dict):
            add_issue(
                row_number, None, "record", "invalid_record_type",
                "Each dataset row must be a JSON object.",
            )
            continue

        raw_id = record.get("record_id")
        record_id = raw_id.strip() if isinstance(raw_id, str) else None

        if not record_id:
            add_issue(
                row_number, None, "record_id", "missing_record_id",
                "A non-empty string record_id is required.",
            )
        elif record_id in seen_ids:
            add_issue(
                row_number, record_id, "record_id", "duplicate_record_id",
                "record_id must be unique within the submitted dataset.",
            )
        else:
            seen_ids.add(record_id)

        raw_text = record.get("text")
        if not isinstance(raw_text, str):
            add_issue(
                row_number, record_id, "text", "invalid_text",
                "text must be a string.",
            )
        elif not raw_text.strip():
            add_issue(
                row_number, record_id, "text", "empty_text",
                "text must not be empty or whitespace only.",
            )

        raw_label = record.get("label")
        if not isinstance(raw_label, str) or not raw_label.strip():
            add_issue(
                row_number, record_id, "label", "missing_label",
                "A non-empty label is required.",
            )
        elif raw_label.strip() not in ALLOWED_LABELS:
            add_issue(
                row_number, record_id, "label", "unsupported_label",
                f"label must be one of: {', '.join(sorted(ALLOWED_LABELS))}.",
            )
        else:
            distribution[raw_label.strip()] += 1

    total = len(records)
    invalid = len(invalid_rows)
    valid = total - invalid

    return {
        "records_checked": total,
        "valid_records": valid,
        "invalid_records": invalid,
        "quality_percentage": round((valid / total) * 100, 1) if total else 0.0,
        "label_distribution": dict(sorted(distribution.items())),
        "issues": issues,
        "review_required": True,
    }
