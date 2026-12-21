# Illustrative security control mapping

These mappings describe design intent and limited evidence, not formal compliance, certification, an ATO, or control assessment.

| AEGIS capability | OWASP LLM Top 10 (2025) | NIST SP 800-53 Rev. 5 relationship | Evidence / gap |
|---|---|---|---|
| Input checks | LLM01 Prompt Injection | SI-10 Information Input Validation | test_injection; regex only |
| Input/output-sensitive data checks | LLM02 Sensitive Information Disclosure | AC-4 Information Flow Enforcement; SI-10 | test_synthetic_ssn, test_output_withheld; no contextual DLP |
| Server-side context access | LLM02; limits excessive access relevant to LLM06 Excessive Agency | AC-3 Access Enforcement; AC-6 Least Privilege; IA-2 Identification and Authentication (Organizational Users) | test_rbac_denied, test_rbac_admin; shared tokens, not unique identities |
| No agent tools | LLM06 Excessive Agency | AC-6 | Architecture; no tool integration |
| Audit metadata | Cross-cutting monitoring | AU-2 Event Logging; AU-3 Content of Audit Records; AU-9 Protection of Audit Information (partial) | test_audit_minimized, test_audit_requires_admin; not immutable, only chat decisions |
| Output held until inspected | LLM05 Improper Output Handling (partial); LLM02 | AC-4, SI-10 | test_output_withheld; no downstream execution or comprehensive sanitization |
| Failure handling | Cross-cutting | SC-24 Fail in Known State (design intent) | test_backend_outage; additional failure tests required |

## NIST AI RMF 1.0

- **GOVERN:** document intended use, limitations and ownership; no implemented organization-wide governance.
- **MAP:** describe context, assets, trust boundaries and threats.
- **MEASURE:** repeatable fixture-based regression tests and audit review; not a validated AI risk measurement methodology.
- **MANAGE:** enforce simple blocking/authorization decisions and withhold output on known failures; production risk treatment remains open.

## MITRE ATLAS

The direct instruction-override fixture is conceptually related to LLM prompt injection. Use the ATLAS knowledge base to inform a future authorized threat evaluation; this project does not claim coverage of the matrix or assign technique IDs without validation.

## References

- OWASP GenAI Security Project, 2025 LLM Top 10: https://genai.owasp.org/llm-top-10/
- NIST SP 800-53 Rev. 5: https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final
- NIST AI RMF 1.0: https://doi.org/10.6028/NIST.AI.100-1
- MITRE ATLAS: https://atlas.mitre.org/
