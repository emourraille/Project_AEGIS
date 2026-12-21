# Threat model

## Scope and assumptions

This is a learning environment for local, synthetic requests only. The operator is trusted; bearer credentials and host filesystem are sensitive assets. The model and client prompts are untrusted. The app has no access to real enterprise records, secrets, classified networks, remote targets, or executable tools.

| Threat | Mitigation in this starter | Residual risk |
|---|---|---|
| Direct instruction override | Unicode normalization, pattern matching, separated user/system messages | Paraphrases, novel languages, encodings and indirect attacks may evade rules |
| Sensitive information transfer | Input and output pattern rules; synthetic canaries | False positives/negatives; no contextual DLP, semantic detection or complete secret coverage |
| User obtains restricted context | Server-side role authorization before inference | Shared token theft, local filesystem access, misconfiguration |
| Model returns unexpected/sensitive text | Withhold matched strings; no streaming; no rendering as executable HTML | Hallucinations, arbitrary sensitive strings, model prompt leakage not matching a rule |
| Model unavailable | Timeouts and error decision; no direct fallback | Resource exhaustion still possible |
| Audit tampering | Parameterized SQL, minimal metadata, admin endpoint | Local file tampering, deletion, no cryptographic integrity |
| Denial of service | Prompt length and generation limit, timeout and bounded audit | No rate limiting, request-body cap, concurrency quotas or upstream byte-stream cap |
| Compromised dependency/model | Local model selection, constrained adapter | No SBOM, signed model enforcement or dependency lock yet |

## Production blockers

Use enterprise OIDC and per-user identities, TLS, dedicated service network, strict egress, secret rotation, upstream response limits, request-size/rate limits, safe log collection, immutable audit storage, model provenance, SBOM and pinned dependency/image digests. Add broader contextual detection, independent red-team evaluation, monitoring for false positives and drift, and data-owner review. Never deploy this starter to a classified, sensitive or internet-facing environment.

## Testing scope

The fixtures intentionally exercise simple policy hits and authorization boundaries. They are not a representative attack corpus and cannot establish robustness. Only evaluate systems and models that you own or are authorized to test. Do not use real secrets or personal data.
