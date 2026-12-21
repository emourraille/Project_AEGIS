# Validation report

Validation performed during creation of this repository on Python 3.12.

| Check | Result |
|---|---|
| Offline unit/API tests | 21/21 passed |
| Live localhost API regression with mock backend | 6/6 passed |
| Python bytecode compilation (gateway, dashboard, scripts) | Passed |
| Ollama request/response contract | Mocked adapter tests passed; live inference not verified |
| Streamlit dashboard runtime | Not executed; Streamlit unavailable in validation environment |
| Container image and Compose deployment | Not executed; Docker unavailable in validation environment |

Run the test and evaluation commands in README to reproduce. The policy fixtures demonstrate expected behavior on a small number of synthetic scenarios only. No real-world attack detection rate, false-positive rate, production readiness or compliance claim follows from these results.

The environment emitted a Starlette TestClient/httpx deprecation warning; tests still passed. Dependency ranges are specified, not an exhaustive lockfile. Future package updates can change behavior.
