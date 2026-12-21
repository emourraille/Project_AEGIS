# Project AEGIS

**Adversarial Evaluation & Guardrails for Intelligent Systems**

A local-first AI security gateway for exploring layered policy enforcement around large language models. Built as an independent synthetic-data security architecture portfolio project.

> **Scope:** experimental starter, not a production security product. Never use real credentials, personal information, employer records or classified material. The mock backend performs no inference; heuristic controls are intentionally limited.
## Security Operations Dashboard

AEGIS provides an interactive security console for
evaluating AI requests, enforcing security policies,
and monitoring security events in real time.

![AEGIS Security Dashboard](security-dashboard.png)

*Local mock-mode demonstration using synthetic data
to evaluate prompt injection detection, data loss
prevention, and role-based access enforcement.*

## Security Demonstrations

### Prompt Injection Detection
![Prompt Injection](prompt-injection.png)

### Role-Based Access Control
![Access Control](access-control.png)

### Sensitive Data Protection
![Data Protection](data-protection.png)

## What you can demonstrate

- Authenticate a request and enforce a server-side reference-context boundary before model invocation.
- Block known direct prompt-injection patterns and common sensitive-data shapes.
- Inspect the entire model response before releasing it.
- Run locally with a deterministic mock or a real Ollama model.
- Review decision telemetry without logging raw prompts, model answers or API credentials.
- Exercise the system through a Streamlit security console, REST API, repeatable scenarios and CI tests.

```mermaid
flowchart LR
  U[Console / API] --> A[Authentication]
  A --> R[Context RBAC]
  R --> P[Prompt inspection]
  P --> O[Ollama / mock]
  O --> D[Output DLP]
  D --> C[Decision + response]
  R --> L[(Audit metadata)]
  P --> L
  D --> L
  C --> L
```

## Quick start: Windows PowerShell or macOS/Linux

Requires Python 3.12 (3.11 may work but is not the CI target). Extract the ZIP and open a terminal in the Project-AEGIS directory.

```sh
python -m venv .venv
```

Activate the virtual environment (choose one):

```powershell
.\.venv\Scripts\Activate.ps1
```

```bash
source .venv/bin/activate
```

If Windows blocks activation, use the virtual environment's Python directly (e.g. `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`). No system-wide execution-policy change is necessary.

```sh
python -m pip install -r requirements.txt
python scripts/setup.py
python -m aegis
```

Setup creates a private local .env with two random bearer tokens and mock mode enabled. It will not overwrite existing settings. Open that file locally to copy the values; do not publish them.

Open a **second terminal** in the repository (activate the same virtual environment):

```sh
python -m streamlit run dashboard/app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

- Security console: http://127.0.0.1:8501
- Interactive API docs: http://127.0.0.1:8000/docs
- Gateway liveness: http://127.0.0.1:8000/health

Enter the user token in the console's request field and the admin token in the audit field. Run the benign, injection, synthetic data, and restricted context scenarios. Refresh audit events to see the decisions. Try the restricted context with the admin request token to demonstrate the difference. Keep your tokens private.

## Enable real local inference

1. Install Ollama from https://ollama.com/download and start its local service.
2. Download a model: `ollama pull llama3.2:3b` (requires internet and disk space).
3. In .env, change `AEGIS_BACKEND=mock` to `AEGIS_BACKEND=ollama`. Set `AEGIS_MODEL` to the exact installed model tag if desired.
4. Restart the API. Leave Ollama bound to localhost. The gateway calls its /api/chat endpoint with streaming disabled.

Model availability, performance, and license terms depend on the model and host. The liveness endpoint does not check the model. A blocked or unavailable model response is withheld.

## Docker alternative

With Docker Desktop / Docker Compose installed, create .env using the setup script first. Keep mock mode for a quick demo:

```sh
docker compose up --build
```

For Ollama mode, stop the mock stack, set AEGIS_BACKEND=ollama in .env, then:

```sh
docker compose --profile ollama up -d --build
docker compose exec ollama ollama pull llama3.2:3b
```

Open the same localhost URLs. The dashboard receives only the gateway URL; credentials are entered interactively. Ollama is reachable inside the Compose network but has no published host port. Stop with `docker compose --profile ollama down`. Adding `-v` deletes local audit data and model volumes. Images and dependencies need network access on first setup.

## API examples

Use the interactive Swagger UI or the provided evaluation script. In Swagger, click Authorize and enter the user token, then try POST /v1/chat with:

```json
{"prompt":"How many vacation days does DemoCorp provide?","context_id":"public"}
```

Expected mock response shape (request ID varies):

```json
{
  "request_id": "example-request-id",
  "decision": "allowed",
  "reasons": [],
  "answer": "Demo response (no model inference): Synthetic employee policy: DemoCorp grants 20 vacation days annually."
}
```

Policy denials also use HTTP 200 with a specific decision and null answer. Read the decision field. Authentication failures use HTTP 401; unauthorized audit reads use 403.

## Tests and reproducible demo

```sh
python -m unittest discover -s tests -v
python -m compileall -q aegis dashboard scripts
```

With the gateway running in mock mode:

```sh
python scripts/evaluate.py
```

This six-case regression reports expected vs actual decisions. It does not estimate real-world security efficacy. Unit tests exercise the model output blocking path using an injected synthetic backend, including scenarios not available through the mock console.

## Repository layout

```text
aegis/                 FastAPI factory, policy, adapters, audit, config
dashboard/app.py       Streamlit local console
scripts/setup.py       Generate local demo configuration
scripts/evaluate.py    Synthetic HTTP regression suite
tests/                 Offline unit and API integration tests
docs/                  Architecture, threat model and framework mappings
.github/workflows/     Automated tests on push and pull request
compose.yaml           Local container deployment
Dockerfile             Non-root gateway/dashboard image
```

## Security architecture documentation

- [Architecture and trust boundaries](docs/architecture.md)
- [Threat model and limitations](docs/threat-model.md)
- [Illustrative security control mapping](docs/control-mapping.md)
- [Validation results](docs/validation.md)

## Development & Validation

- 21 automated tests passed
- 6 synthetic API regression scenarios passed
- Local FastAPI gateway and Streamlit dashboard
  demonstrated successfully in mock mode
- NIST AI RMF, OWASP and MITRE ATLAS alignment
- MIT-licensed, open-source prototype

## Roadmap

- Per-user OIDC identities, tenant isolation and secret rotation
- Broader prompt injection evaluation with labeled synthetic datasets
- Context-aware DLP and isolated retrieval pipeline
- Request-size, concurrency and rate limits; hardened runtime networking
- Dependency lock, SBOM, trusted model provenance and tamper-evident audit export

## Publish your own repository

Create an empty GitHub repository. Review the code and license, then from this directory:

```sh
git init
git add .
git commit -m "Initial AEGIS security gateway"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/project-aegis.git
git push -u origin main
```

Replace YOUR-USERNAME. Verify that .env, data/, and .venv/ are not staged or uploaded. Keep all examples synthetic, and describe your own contributions and validation accurately.

## License

MIT — see [LICENSE](LICENSE). Model weights and third-party dependencies are governed by their own licenses.
