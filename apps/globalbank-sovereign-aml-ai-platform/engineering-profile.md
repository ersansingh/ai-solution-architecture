# Engineering profile: globalbank-sovereign-aml-ai-platform

| Item | Choice | Source |
| :-- | :-- | :-- |
| Language / runtime | Python 3.12, FastAPI + uvicorn | ADR-1, repo conventions |
| Packaging | uv workspace member, hatchling | repo conventions |
| One image, many services | `AML_SERVICE` selects the entry point (only `gateway` exists) | ADR-1 |
| Policy as code | OPA/Rego, tested with `opa test`; Python mirror kept in parity by T-03 | ADR-7 |
| Cells | `na`, `eu`, `apac` (jurisdictions). PRC absent by construction | plan section 1, Q-5 |
| Pilot | NA, us-east-1 (DR us-west-2) | OD-8 / ADR-10 default, ASSUMED |
| Cloud for the pilot cell | AWS (EKS, Network Firewall, KMS) | plan page 3 |
| Lint / types / tests | ruff (E,F,W,I,B,UP,S,N,SIM,RUF, 120), mypy strict, pytest, coverage >= 80% | repo root config |
| Logging | JSON to stdout; PII-bearing keys dropped | BR-02, NFR-14 |
| Forbidden | `claude-fable-5-2` (30-day retention), endpoints without zero-retention attestation, static cloud keys, PRC region | plan section 1 |
