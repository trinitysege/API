"""Run a short end-to-end demo against a locally running API."""

import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

BASE_URL = "http://127.0.0.1:8000"
EXAMPLES = Path(__file__).resolve().parent


def post_json(path: str, payload: dict) -> dict:
    request = Request(
        f"{BASE_URL}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"API returned HTTP {error.code}: {detail}") from error
    except URLError as error:
        raise RuntimeError(
            "Could not reach the API. Start it first with: uvicorn app.main:app --reload"
        ) from error


def load_example(filename: str) -> dict:
    return json.loads((EXAMPLES / filename).read_text(encoding="utf-8"))


def main() -> None:
    evaluation = post_json("/api/v1/batch-evaluate", load_example("evaluation_batch.json"))
    print("\nRESPONSE EVALUATION")
    for index, item in enumerate(evaluation["results"], start=1):
        print(
            f"{index}. score={item['quality_score']} "
            f"decision={item['decision']} review_required={item['review_required']}"
        )

    annotations = post_json("/api/v1/batch-annotate", load_example("annotation_batch.json"))
    print("\nANNOTATION SUGGESTIONS")
    for item in annotations["results"]:
        print(
            f"{item['record_id']}: {item['suggested_label']} "
            f"(matched={item['match_count']}, human_review={item['requires_human_review']})"
        )

    validation = post_json(
        "/api/v1/validate-dataset", load_example("dataset_mixed_quality.json")
    )
    print("\nDATASET VALIDATION")
    print(
        f"checked={validation['records_checked']} valid={validation['valid_records']} "
        f"invalid={validation['invalid_records']} "
        f"quality={validation['quality_percentage']}%"
    )
    for issue in validation["issues"]:
        print(f"row {issue['row']}: {issue['code']} - {issue['message']}")


if __name__ == "__main__":
    main()
