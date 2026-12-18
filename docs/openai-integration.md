# Optional OpenAI evaluation

The API can use either its local deterministic evaluator or an optional OpenAI model evaluator.

## Install the optional dependency

~~~bash
pip install -e ".[llm]"
~~~

The standard installation remains independent of the OpenAI SDK. Existing endpoints continue to work without an OpenAI account or API key.

## Configure environment variables

~~~bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_MODEL="gpt-6-luna"
export LLM_EVALUATION_TOKEN="a-long-random-client-token"
~~~

On Windows PowerShell:

~~~powershell
$env:OPENAI_API_KEY = "your-api-key"
$env:OPENAI_MODEL = "gpt-6-luna"
$env:LLM_EVALUATION_TOKEN = "a-long-random-client-token"
~~~

Do not commit real secrets to GitHub. Use a local .env file (which is ignored by Git) for development, or configure secrets in your hosting provider's environment settings.

The client token must contain at least 32 characters. Generate a strong token locally with:

~~~bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
~~~

## Request

The OpenAI-backed endpoint is protected because requests incur provider usage charges. The endpoint is disabled unless both the server's OpenAI API key and LLM evaluation token are configured.

~~~bash
curl -X POST "http://127.0.0.1:8000/api/v1/evaluate-llm" \
  -H "Content-Type: application/json" \
  -H "X-LLM-Evaluation-Token: YOUR_CLIENT_TOKEN" \
  -d '{
    "prompt": "How can a customer request a refund?",
    "response": "Contact the billing team with the transaction reference and explain the duplicate charge.",
    "reference_answer": "A customer should contact billing, provide the transaction reference and ask the team to review the duplicate charge."
  }'
~~~

## Response

The response includes:
- provider and selected model;
- a 20–100 aggregate score calculated from five model-provided 1–5 dimension ratings;
- relevance, factual alignment, completeness, clarity and safety ratings;
- evidence basis (reference answer, general knowledge or insufficient context);
- a concise summary, strengths, concerns and suggested next action;
- an explicit human-review requirement and limitations.

The score is a triage aid. It is not proof of truth, safety or correctness.

## Security and privacy

- The endpoint requires X-LLM-Evaluation-Token, checked with a constant-time comparison.
- The server-side OpenAI key is read from OPENAI_API_KEY; it is never accepted in the request body or returned.
- The OpenAI SDK is imported only when the optional provider is called.
- Requests sent to this endpoint are transmitted to OpenAI for evaluation. Do not submit confidential, regulated or personally identifiable information unless the applicable privacy, consent and data-handling requirements have been reviewed.
- Keep the LLM access token private and rotate it if it is exposed.
- Add client-level authentication, rate limiting, usage monitoring and quotas before allowing broad public access.

## Model configuration

The default model is gpt-6-luna, selected as a cost-sensitive model starting point. You can override it with OPENAI_MODEL when deploying. Model availability and API billing depend on the OpenAI project associated with your API key.

## Error behaviour

| HTTP status | Meaning |
|---|---|
| 401 | Missing or invalid LLM evaluation access token |
| 503 | Optional endpoint disabled, OpenAI API key absent, or optional SDK missing |
| 502 | The upstream provider did not complete a valid structured assessment |
| 422 | Request payload failed validation |

No network call is made by automated tests. The tests mock the provider response and verify access control, configuration and response shape.
