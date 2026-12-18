# Deploying on Render

The root render.yaml file defines a Docker-based web service named trinitysege-ai-quality-api.

## Deploy with a Render Blueprint

1. Sign in to Render and connect the GitHub account that owns trinitysege/API.
2. In the Render dashboard, choose **New → Blueprint**.
3. Select the trinitysege/API repository and the master branch.
4. Review the service definition from render.yaml.
5. When prompted for LLM_EVALUATION_TOKEN, generate a random value locally using the command below and paste the result into Render. Keep a copy in a password manager; the API caller needs this token in the X-LLM-Evaluation-Token header.

~~~bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
~~~

6. Create the Blueprint and wait for the initial build and deployment to finish.
7. Render assigns the service a public onrender.com URL. Copy the actual URL from the Render dashboard; do not assume the hostname from the service name.
8. Verify the deployment by opening /health and /docs on that public hostname.

## Enable OpenAI-backed evaluation (optional)

The service starts without an OpenAI key, and the rule-based API remains available. To enable the paid LLM evaluation endpoint:

1. Create an API key in your OpenAI Platform project.
2. In Render, open the service's **Environment** page.
3. Add OPENAI_API_KEY with the secret value.
4. Confirm OPENAI_MODEL is set (the Blueprint defaults it to gpt-6-luna).
5. Save and redeploy the service. The Docker image includes the optional OpenAI SDK, but the paid endpoint remains disabled until both the API key and client token are configured.

The caller must also provide the LLM_EVALUATION_TOKEN configured during Blueprint creation.

## Free-instance notes

The Blueprint uses Render's free web-service plan for a public portfolio demonstration. Free services can spin down after inactivity and may have cold-start delays or other resource limitations. This is suitable for a low-traffic demonstration, not a production service or a latency guarantee. Upgrade to a paid instance before depending on continuous availability.

## Public-service safeguards

The standard evaluation and dataset-validation routes are public in this portfolio version. The OpenAI-backed endpoint is separately protected by its client token to prevent anonymous use of the paid provider key. Before processing real customer or sensitive data, add broader API authentication, rate limiting, monitoring and privacy controls.
