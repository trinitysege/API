# Deployment guide

The API is packaged as a Docker image so it can run locally or on a hosting platform that accepts OCI/Docker containers.

## Build and run locally

From the repository root:

~~~bash
docker build -t ai-response-evaluation-api:local .
docker run --rm -p 8000:8000 -e PORT=8000 ai-response-evaluation-api:local
~~~

Verify the service:

~~~bash
curl http://127.0.0.1:8000/health
~~~

Expected response:

~~~json
{
  "status": "ok",
  "service": "ai-quality-api",
  "version": "1.0.0"
}
~~~

Alternatively, run Docker Compose:

~~~bash
docker compose up --build
~~~

## Hosting-platform configuration

For a Docker-compatible hosting platform:

1. Connect this GitHub repository and select the Dockerfile build option.
2. Configure the service to listen on the platform-provided PORT environment variable. The image defaults to 8000 when PORT is not supplied.
3. Set the health-check path to /health.
4. Enable HTTPS at the hosting platform or its ingress gateway.
5. Review request size, timeouts, access control, logging and resource limits before allowing external clients.

The application is stateless: submitted records are processed and returned, not saved to a database. Its current metrics are in-process counters and reset when the process restarts.

## Production readiness checklist

This code is suitable for a portfolio demonstration and controlled testing. Before processing real customer records or exposing the API publicly, add:

- API authentication and per-client authorization.
- Rate limiting, request quotas and body-size limits at an ingress/API gateway.
- Privacy and retention rules for submitted text, including redaction of personal data.
- Centralized logs, durable metrics, alerts and tracing.
- Load, security and failure-mode tests.
- A documented incident and key-rotation process.

The repository update includes Docker packaging and a CI image-build check. It does **not** create a live public deployment or provision a hosting account.


The Render Blueprint is stored at the repository root in `render.yaml`. See [Render deployment configuration](render-deployment.md) for the Blueprint workflow and optional OpenAI configuration.
