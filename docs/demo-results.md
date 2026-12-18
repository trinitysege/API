# Demonstration walkthrough

This demonstration uses only synthetic customer-support text. It can be reproduced locally.

## 1. Start the API

~~~bash
uvicorn app.main:app --reload
~~~

Open the interactive API documentation at http://127.0.0.1:8000/docs.

## 2. Run all three workflows

In a second terminal:

~~~bash
python examples/run_demo.py
~~~

The script sends:
1. three example AI responses to the batch-evaluation endpoint;
2. five support messages to the batch-annotation endpoint;
3. six dataset rows to dataset validation, including deliberately seeded duplicate and invalid data.

## 3. What to inspect

- Evaluation returns a composite score, component scores, a triage decision and explicit limitations.
- Annotation returns the suggested category and matched keywords, with human review required.
- Dataset validation returns valid/invalid counts, a quality percentage, label distribution and row-level issues.

The exact evaluation values are derived by the documented deterministic rules. They should be interpreted as workflow signals, not benchmark accuracy or evidence of model performance.
