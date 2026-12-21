# Architecture and trust boundaries

AEGIS is a single-machine reference architecture for experimenting with AI policy enforcement. Its default dataset is a fictional public benefits policy and a fictional restricted planning record. There is no vector database, agent, external tool invocation, or classified integration.

```mermaid
flowchart TD
  U[User / Streamlit / API client] -->|Bearer token + prompt + context ID| A[FastAPI: schema and authentication]
  A --> B[Server-side context authorization]
  B -->|authorized| C[Input inspection: prompt + DLP rules]
  C -->|allowed| D[Backend adapter]
  D --> E[Local Ollama or mock]
  E --> F[Output DLP inspection]
  F -->|allowed| G[Release response]
  B -->|denied| H[Withhold response]
  C -->|detected| H
  D -->|error| H
  F -->|detected| H
  G --> I[(SQLite decision metadata)]
  H --> I
  I -->|audit succeeded| U
  I -->|audit failed| J[503 response withheld]
  K[Admin audit request] --> A
  A -->|admin-only audit read| I
```

## Interfaces

| Interface | Trust boundary | Enforcement |
|---|---|---|
| Browser/CLI → API | Untrusted client | Static role bearer credentials, strict schema, max prompt length |
| API → reference context | Authorization | Server-owned context allowlist; user cannot assert role |
| API → model | Untrusted model output | Input inspection first; fixed local URL; no agent tools |
| Model → client | Output boundary | Pattern-based DLP; no response streaming; withhold on match |
| API → storage | Local filesystem | Only decision metadata; bounded retention |
| Audit → dashboard | Administrative | Separate admin token, read-only API |

## Request decision contract

- Auth errors: HTTP 401; audit access without admin: 403.
- Invalid request: HTTP 422 with generic error.
- Authenticated policy decisions: HTTP 200 with decision enum, opaque request ID, reason codes and nullable answer. Consumers must check the decision rather than treat HTTP 200 as permission.
- Audit persistence failure: HTTP 503, answer withheld.
- Model timeout or invalid upstream response: backend_error, no answer.

## Data flow and persistence

Prompts and responses are not stored by the gateway. Model requests include system instructions, authorized synthetic context and user prompt. Ollama, the browser, client libraries, operating system, reverse proxies and model runtime may retain information independently; no claim of end-to-end non-retention. Only authenticated chat decisions are stored in SQLite; rejected authentication and schema-validation requests are not logged in this starter. The retention cap is 2,000 events; not an immutable security log. Audit stores request ID, role, selected context ID, UTC timestamp, decision, reason codes and latency. SQLite is neither encrypted nor tamper-resistant here.

## Architecture decisions

1. **No live external tools:** removing execution capability is stronger than asking a model not to execute commands.
2. **Authorization outside inference:** context selection occurs before model invocation.
3. **Non-streaming output:** inspection happens before response release, avoiding partially streamed sensitive strings.
4. **Local-only defaults:** loopback ports; Compose does not publish Ollama. A local actor with host access can bypass the gateway; use network isolation and production authentication before any shared use.
5. **Mock adapter:** deterministic evaluation without model download; do not present mock output as LLM behavior.
