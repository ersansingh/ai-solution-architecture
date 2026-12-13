# Detailed Cost & Benefit Modeling Guide (Practical Use)

How to turn a project's requirements into a defensible, location-aware number. Companion to `financial_formulas_guide.md` (which defines TCO / ROI / r-ROI / EMV). `scripts/financial_model.py` implements everything below; use the script for the arithmetic and use this guide to explain and sanity-check it.

Every figure in the report must be one of: **GIVEN** (user/doc supplied), **DERIVED** (calculated from given figures), or **ASSUMED** (rate card or heuristic). Show the label in the Assumptions Register.

---

## 1. Workload Drivers (from the requirements)

| Driver | Symbol | Derivation |
| :--- | :--- | :--- |
| Transactions / month | $V_m$ | $V_m = V_0 (1+g_m)^{m-1}$, with $g_m = (1+g_{annual})^{1/12}-1$ |
| Adoption ramp | $a_m$ | 0 before go-live, then linear to 1 over `ramp_months` |
| Tokens per call | $T_{in}, T_{out}$ | Prompt + retrieved context + history; answer. If unknown: words × 1.35 ≈ tokens |
| Calls per transaction | $c$ | 1 for single-shot; 3–10 for agent/tool loops |
| Pages ingested / month | $P_m$ | docs/month × avg pages |
| Raw doc GB / month | $D_m$ | docs/month × avg MB ÷ 1024 |
| Stored GB at month m | $S_m$ | corpus + cumulative $D_m$, capped by retention window |

Peak sizing (for infra tier, GPU and rate-limit/provisioned-throughput decisions): $TPS_{peak} = \frac{V_m \times \text{peak\_to\_avg}}{30 \times 86400 \times \text{active\_share}}$ where `active_share` ≈ 0.3 for business-hours workloads.

## 2. Run-Cost (Opex) Lines

### 2.1 LLM inference — usually the largest variable line
$$C_{call} = \frac{T_{in}\,p_{in}\,\big[(1-h)+h\,\rho\big] + T_{out}\,p_{out}}{10^6}\,(1+\pi)(1+\epsilon)$$
- $p_{in}, p_{out}$ = provider price per million tokens **for the chosen model, provider and region** (never guessed — read the provider's current price list; for Claude models consult the `claude-api` skill).
- $h$ = prompt-cache hit rate, $\rho$ = cached-read price ratio of normal input price.
- $\pi$ = regional / in-region inference premium (some regional or data-residency endpoints are priced above the global endpoint).
- $\epsilon$ = retry/guardrail overhead (default 5%).
- Monthly: $C_{LLM,m} = V_m\, a_m\, c\, C_{call}$.
- Cost levers to quantify as "what-ifs": a smaller model for routing/extraction, caching, batch (asynchronous) pricing, shorter context via better retrieval.

### 2.2 Ingestion (OCR + embeddings)
$C_{ing,m} = P_m\,(\text{ocr\_per\_page} + \tfrac{tok_{page}\,p_{emb}}{10^6})$. One-time corpus load uses the same formula on the whole corpus and is **Capex**.

### 2.3 Storage & data
- Object storage: $S_m \times$ price/GB-month. Relational/metadata: ~5% of $S_m$ × price.
- Vector DB: $S_m \times \text{footprint}(≈4\%)\times\text{index\_overhead}(≈1.5)\times$ price/GB-month — or the managed service's minimum node cost if higher (check minimums; they often dominate at small scale).
- Retention drives growth; add archival-tier pricing after the hot window if retention > 12 months.

### 2.4 Compute & platform
- App/orchestration compute: tier price × availability multiplier × environment multiplier. SLA 99.9% ≈ 1.5×, 99.99% ≈ 2.5×; prod+staging ≈ 1.35×, prod+staging+dev ≈ 1.6×.
- GPU (only if self-hosting models): $hours \times rate$; compare against API cost at the same volume — break-even volume $V^* = \frac{GPU\_monthly}{C_{call}\,c}$.
- Multi-region DR: add the DR region's standby footprint (typically 40–100% of primary) plus cross-region replication egress.
- Overheads: observability 8%, security/compliance tooling 5%, cloud support plan 10% of infra (rate card).

### 2.5 Network
Egress GB × price. Include cross-region replication, inter-AZ traffic and customer-facing responses.

### 2.6 People to run it
Run team ≈ 25% of the build team (MLOps, support, prompt/eval owners) at the **engineering location rate** + licences/tools per year.

## 3. Build Cost (Capex)

$$Capex = \Big(\sum_{roles} FTE \times months \times rate_{loc,role}\Big)(1 + contingency + compliance\_uplift) + change\_mgmt + corpus\_ingestion$$

- $rate_{loc,role}$ = location monthly rate × role multiplier. Blended teams: $rate = (1-s)\,rate_{offshore} + s\,rate_{onshore}$ where $s$ = onshore share.
- Use HR/vendor rate cards if the user has them (`monthly_rate_override`); otherwise the rate-card default is **ASSUMED**.
- Contingency 15% default (20–30% for novel integrations or regulated industries). Compliance uplift per rate card (GDPR 5%, SOC 2 6%, PCI/HIPAA 10%, multiple 15%).
- Typical team shape for a RAG/agent MVP→production: architect 0.5, ML/LLM eng 2, backend 2, data eng 1, DevOps 1, QA 1, PM 0.5 for ~6 months. Scale with the integration count.

## 4. Benefits

$$B_{labor,m} = V_m\,a_m\,\text{auto}\;\frac{\text{minutes}}{60}\;rate_{hr}\;\phi$$
- $\text{auto}$ = automation (STP) rate; residual human-review share is *not* saved.
- $rate_{hr}$ = fully loaded cost of the staff in **their** location (salary + benefits + overhead ÷ productive hours; 140–150 h/month).
- $\phi$ = realisation factor: 0.85 if saving converts to fewer hires/contractors, 0.50 if capacity is redeployed (value it conservatively). State which.
- Error/rework: $V_m a_m \cdot err_{base} \cdot reduction \cdot cost_{err}$.
- Other lines (always sourced from the user's own figures): fraud/loss avoided, churn retained, revenue uplift — each × adoption ramp, each with a named owner and source. Do **not** book soft benefits (NPS, morale) in the financial totals; list them qualitatively.

## 5. Returns & Decision Metrics

Compute for the 12-, 24- and 36-month windows:
- $TCO_n = Capex + \sum_{m\le n} Opex_m$; $ROI_n = (B_n - TCO_n)/TCO_n$
- $r\text{-ROI}_n = (B_n P_s - TCO_n)/TCO_n$; $EMV_n = P_s (B_n - TCO_n) - (1-P_s)\,Capex$
- **Cumulative-cash payback** = first month cumulative (benefits − opex − capex) ≥ 0 (use this as the headline; ramp makes the simple formula optimistic). Simple payback $TCO_{12}/(B_{12}/12)$ is reported alongside.
- $NPV = \sum_t CF_t/(1+r)^t$ at the company hurdle rate (default 10%); IRR from monthly cash flows annualised.
- **Unit economics**: all-in cost per processed transaction (steady state) vs. manual cost per transaction ($\text{minutes}/60 \times rate_{hr}$). The ratio is the single best sanity check: if AI cost per transaction ≥ manual cost, stop and revisit the design.
- **Break-even volume** $V_{BE} = \frac{Capex/N + FixedOpex_m}{\text{benefit per txn} - \text{variable cost per txn}}$.

> A 12-month r-ROI that is negative while the 36-month NPV is strongly positive is normal for build-heavy projects. Say so explicitly instead of hiding the 12-month window.

## 6. Location Sensitivity (always show)

Show how the answer moves with where things are built and run. Re-run the model with alternatives the user is considering and present a table:

| Variant | Capex | 36M Opex | 36M NPV |
| :--- | --: | --: | --: |
| Engineering location A vs B vs blended | | | |
| Primary region A vs B | | | |
| In-region inference / data-residency premium on vs off | | | |
| Self-hosted vs API model | | | |

Typical effects: engineering location swings Capex 2–3×; cloud region swings infra 0–50%; residency-driven regional endpoints add a premium to every token.

## 7. Sanity Checks Before Publishing

1. Sum of line items = reported TCO (script guarantees; manual models must be re-added).
2. LLM cost per transaction is within the plausible band for the use case (extraction/classification ≪ long-document agent).
3. Benefit per transaction ≤ manual cost per transaction.
4. Payback not earlier than go-live + ramp.
5. Capex ≥ 70% of the headcount-months × rate for the stated team (no "free" engineers).
6. Every P0 parameter is GIVEN. If any is ASSUMED, stamp the report **Indicative – not for funding approval**.
7. Conservative scenario still states the funding recommendation (approve a gate / defer / stop).

## 8. Presenting the Numbers

Each financial table in the strategy document needs: (a) the formula or driver in the *Notes* column, (b) GIVEN/DERIVED/ASSUMED tag, (c) a pointer to the Assumptions Register row. Provide the filled `financial_model.py` input JSON next to the report so the model can be re-run when a parameter changes.
