# Methodology and interpretation

## Response evaluation

The evaluation endpoint returns a 0–100 composite score built from four transparent signals:

| Signal | Weight | Calculation |
|---|---:|---|
| Lexical relevance | 30% | Share of meaningful prompt terms also present in the response |
| Length completeness proxy | 20% | Response meaningful-token count, capped at 100 |
| Sentence clarity proxy | 20% | A simple penalty for average sentence length above 20 words |
| Sensitive-data signal check | 30% | Pattern-based flag for a few possible secret/password/card-number disclosures |

When a reference answer is supplied, reference_overlap reports the percentage of meaningful reference terms found in the response. It is a lexical overlap score, not semantic similarity.

The endpoint returns pass, review or escalate as a triage suggestion. The decision does not replace a human review. Any flagged pattern leads to escalate.

## Annotation suggestions

The annotation endpoint looks for explicit keyword phrases associated with a small customer-support label set. It returns matched keywords so a reviewer can understand why a label was suggested. Ties are resolved alphabetically for reproducibility. Records without matches are assigned other.

The baseline is intentionally simple. It is not a trained classifier and does not infer intent beyond the configured phrases.

## Dataset validation

The validator checks:
- presence and uniqueness of record_id;
- that text is a non-empty string;
- that label belongs to the allowed label set.

A record with any issue is counted as invalid. The quality percentage is valid records divided by records submitted.

## Important limitations

These metrics cannot prove a response is true, safe, complete, unbiased or contextually appropriate. A long response can still be wrong; lexical overlap can reward copied terms; pattern checks can miss or incorrectly flag sensitive data; and keyword annotation can mislabel ambiguous text. Keep human reviewers responsible for acceptance, escalation and final labels.
