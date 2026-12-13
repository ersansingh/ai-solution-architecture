# AI Algorithm & Model Recommendation Report: Enterprise Network Intrusion & Zero-Day Anomaly Detection

> **Paradigm**: Unsupervised Learning (Anomaly / Novelty Detection on streaming tabular telemetry), evolving to Hybrid Semi-Supervised
> **Problem Statement**: `lab-ai-algorithm-selection/network-anomaly-detection/network-anomaly-detection.md`
> **Skill**: `.agents/skills/ai-algorithm-selector/SKILL.md`
> **Reference Matrix**: `.agents/skills/ai-algorithm-selector/references/algorithm-taxonomy-and-selection-matrix.md`
> **Template**: `.agents/skills/ai-algorithm-selector/templates/algorithm-recommendation-template.md`

---

## 1. Executive Summary

A global telecom and enterprise security provider needs to find zero-day intrusions, unauthorized access and data exfiltration on a backbone that produces **500,000 NetFlow/IPFIX flow events per second** (about 43 billion records and 2.5 TB per day). Today's Snort/Suricata signatures and fixed bandwidth thresholds cannot see new attacks, and more than 90% of their alerts are false positives. There are **no labels for new attacks**, and the estimated contamination rate is **0.05%–0.1%**. Each flow must be scored in **under 10 ms** on CPU/GPU edge nodes at perimeter routers. Every alert must name its **top 3 contributing features** so SOC analysts can read it.

The recommended design is a **streaming unsupervised anomaly detector**. **Isolation Forest (iForest)** is the main scoring model. It is trained on rolling, per-network-segment baselines of normal traffic. Apache Flink adds **per-entity behavioural window features** to each flow. The model is exported to **ONNX** and served on **Triton Inference Server (ONNX Runtime, CPU)**. The top 3 attribution features come from **TreeSHAP**. TreeSHAP runs **asynchronously and only for flows above the alert threshold** (about 0.01%–0.1% of traffic), so it never uses the 10 ms scoring budget. A **shallow dense Autoencoder** is the Rank-2 alternative and the planned second member of a score ensemble. It catches correlated, multi-feature deviations that axis-parallel trees can miss, and its per-feature reconstruction error gives attribution directly. A **robust statistical baseline** sets the performance floor and is the always-on fallback for the 99.99% availability target. The baseline uses MAD-based robust z-scores and EWMA per-entity thresholds. Once SOC analysts start labelling triaged alerts, a **LightGBM alert re-ranker** trained on their decisions is added on top of the unsupervised score. This semi-supervised step is the main lever for cutting false positives by 65% or more.

Expected outcome: MTTD falls from 48 hours to **under 30 seconds**, and alert noise drops by **65% or more** after alerts are grouped into incidents. Batched P99 scoring latency should be about **1–3 ms per flow**, well inside the 10 ms SLA. **Confidence: Medium-High.** The algorithms are mature and fit the constraints. Two things lower confidence. First, without labels, the KPIs depend on how good the audit and red-team evaluation sets are. Second, the stated targets contain **two arithmetic conflicts**: Precision@Top-1% against the contamination rate, and per-flow FPR against the event volume. The SOC and CISO must restate these targets before the acceptance gates are fixed (see Sections 10 and 15).

---

## 2. Business Problem Analysis

* **Business Objective**: Detect new (zero-day) network threats, intrusions and data exfiltration in real time, without depending on known signatures or historical threat labels, and automate first-line threat isolation for the SOC.
* **Current Process**: Static Snort/Suricata signature rules, fixed bandwidth threshold alerts, manual firewall log review, and forensics after exfiltration has already happened.
* **Pain Points**:
  * Signature systems cannot see polymorphic malware, new exploit variants or encrypted C2 channels.
  * Fixed single-feature thresholds ignore context such as host role, time of day and peer group, so more than 90% of alerts are false positives.
  * Zero-day MTTD is about 48 hours, so detection comes after the breach rather than during it.
  * 500K events/s is far beyond what people can review, so analysts are fatigued and real threats get missed.
* **Expected Outcome**: Detection within 10 s of onset; at least 65% fewer false-positive alerts; prevention of high-severity exfiltration; automated first-stage isolation (quarantine VLAN or firewall block, gated by policy).
* **Success Criteria**:
  * *Business KPIs*: MTTD under 30 s (from 48 h); SOC alert noise down by at least 65%; 99.99% monitoring availability.
  * *Technical KPIs*: Precision@K (top 1% of scores) of at least 88% on historical audit sets; FPR of at most 0.5%; under 10 ms streaming scoring latency per flow; ingestion of at least 500K flow records/s.
* **Stakeholders**: SOC analysts (Tier 1–3), incident response, CISO and security leadership, Network Operations (NOC), compliance and internal audit (ISO 27001, SOC 2), and platform/MLOps engineering.
* **Constraints**:
  * **Latency**: Under 10 ms per flow at the scoring service.
  * **Compute**: Edge CPU/GPU nodes at perimeter routers. Models must be small, ONNX-exportable, deterministic and quick to load.
  * **Explainability**: Every alert must carry a top-3 feature attribution that analysts can read.
  * **Compliance**: ISO 27001, SOC 2 Type II, and non-intrusive inspection. Only flow metadata is used; payload content is never inspected or kept. "Payload entropy" must be computed at the exporter as a single number.
  * **Availability**: 99.99%. Failure must be graceful: fall back to the statistical baseline plus the existing signatures.

---

## 3. AI Suitability Assessment

* **Alternatives Considered**:

| Alternative | Verdict | Reasoning |
| :--- | :--- | :--- |
| Signature IDS (Snort/Suricata) | **Keep as complementary layer** | Precise and cheap for *known* threats, but cannot detect zero-days by definition. |
| Fixed thresholds / business rules | **Reject as primary** | Single-feature limits are what cause today's 90%+ false-positive rate. They cannot model the joint distribution of 42 interacting features or per-host baselines. |
| SQL / BI dashboards | **Reject for detection** | Retrospective threat hunting only. Not real time and not multivariate. |
| Supervised classifier (XGBoost on labelled attacks) | **Reject as primary; adopt later as re-ranker** | There are no labels for new attacks, and a supervised model only learns attacks it has already seen, which defeats the zero-day goal. It becomes useful once analyst feedback exists (Phase 11). |
| RAG / Generative AI | **Reject for scoring path** | Hundreds of ms of latency and very high cost at 500K events/s. An optional later use is summarising alerts for triage, off the critical path. |
| Graph analytics / GNN | **Defer to later phase** | Valuable for lateral movement and multi-stage campaigns, but too heavy for per-flow scoring under 10 ms. |
| Mathematical optimization | **Not applicable** | No allocation or scheduling decision to optimise. |

* **Why ML Is Recommended**: The goal is to model the *normal* multivariate behaviour of high-volume, non-stationary traffic and flag deviations from it. Rules cannot express that, and labels for it do not exist. Unsupervised isolation and reconstruction methods are the proven way to surface "unknown unknowns" at this scale. They turn 500K events/s into a ranked, explained alert stream that the SOC can act on.
* **Where ML Is NOT Recommended**: ML should **not replace** signature IDS for known threats. It should also **not enforce irreversible blocks on its own**. Automated isolation starts with reversible, low-blast-radius actions (rate-limiting, quarantine VLAN with auto-expiry) behind a SOAR policy gate, plus human approval for critical assets.

---

## 4. Problem Classification

* **ML Task Category**: Anomaly / Novelty Detection (primary). There is also a secondary **ranking** task (prioritising alerts for SOC triage) and an **attribution** task (top-3 feature explanation).
* **Data Modality**: Structured tabular streaming events (NetFlow/IPFIX, 42 attributes) with time-series behaviour per entity. There is an implicit graph (host-to-host communication), which is used through aggregated features rather than graph models in Phase 1.
* **Learning Paradigm**: Unsupervised, moving to Hybrid Semi-Supervised (unsupervised detector plus a supervised re-ranker trained on analyst feedback).
* **Execution Mode**: Real-time streaming (Kafka → Flink → Triton) at perimeter edge nodes, with offline daily retraining.
* **Classification Reasoning**: Labels are absent and the target is defined as *deviation from the baseline distribution* (problem statement §6). That is the definition of novelty detection. The required output (a continuous score from 0 to 1, a binary flag and top-3 attribution) maps directly to anomaly scoring, threshold calibration and feature attribution.

---

## 5. Data Assessment

### Data Type
* Structured streaming telemetry (NetFlow v9 / IPFIX), numerical and categorical, keyed by entity (source IP, destination IP, port, ASN, segment).

### Data Quality

| Attribute | Assessment |
| :--- | :--- |
| **Dataset Size** | About 43 B records/day, 2.5 TB/day. A 14-day training window is about 600 B records. **Training uses stratified subsampling** (iForest needs only 256 to 4,096 samples per tree; the AE trains on 50–200 M sampled flows). |
| **Features** | 42 raw attributes: flow duration, packet/byte rates, byte ratios, TCP window, SYN/ACK ratios, payload entropy, port frequencies, inter-arrival statistics. Mostly continuous and heavy-tailed, plus a few categorical fields (protocol, port, TCP flags). |
| **Label Availability** | Unlabelled. *Assumption*: a small historical audit set of confirmed incidents exists (the problem statement refers to "historical audit sets"), and signature/threat-intelligence hits can serve as weak labels for evaluation only. |
| **Missing Values** | Mostly *structural*, not random. TCP-only fields are empty for UDP/ICMP, and some exporters do not populate optional IPFIX fields. Expected 5–20% on protocol-specific fields. |
| **Class Imbalance** | Severe: 0.05%–0.1% contamination, about 1:1,000 to 1:2,000. |
| **Outliers** | Many benign outliers (backups, patch distribution, CDN bursts, scanner appliances). These are the main source of false positives and need allow-listing or segment-level modelling. |
| **Historical Depth** | *Assumption*: at least 30–90 days of flow logs kept in the data lake. That covers weekly seasonality and month-end patterns. |
| **Overall Data Quality** | **Medium-High**. Telemetry is machine-generated and consistent. The weaknesses are exporter heterogeneity, sampling (1:N sampled NetFlow skews rates), clock skew, and the lack of labels. |

---

## 6. Recommended Learning Paradigm

* **Selected Paradigm**: **Unsupervised anomaly detection** trained on rolling baselines of normal traffic. It evolves into **Hybrid Semi-Supervised**, in which a supervised re-ranker learns from SOC triage outcomes.
* **Justification**:
  * There are no labels for the target class (zero-day attacks), so supervised learning would only ever learn yesterday's attacks.
  * The anomaly definition is explicitly distributional: a deviation from baseline behaviour.
  * Contamination below 0.1% means models trained on raw traffic learn "normal" well. Contamination is trimmed further by removing flows that the previous model and the signatures flagged.
  * The semi-supervised step lets FP reduction keep improving without giving up zero-day coverage, because the unsupervised score is still a required input.
* **Alternatives Considered**:
  * *Supervised only*: rejected, since it cannot generalise to new attacks.
  * *Self-supervised sequence models (Transformer over flow sequences)*: strong research results, but they break the edge latency and compute constraints and are hard to explain. Revisit for offline threat hunting.
  * *Reinforcement Learning for automated response*: premature and risky. Policy-gated SOAR playbooks are safer and can be audited.
  * *Graph ML (GNN on host communication graph)*: deferred to a later phase for lateral-movement and campaign detection.

---

## 7. Top Three Algorithms

### Rank 1 (Recommended): Isolation Forest
* **Model Category**: Ensemble of random isolation trees (unsupervised, tree-based).
* **Specific Implementation**: `scikit-learn` `IsolationForest` (n_estimators 100–300, max_samples 256–4,096, max_features 0.7–1.0), exported with `skl2onnx` to ONNX (`ai.onnx.ml` TreeEnsemble ops) and served on the **Triton ONNX Runtime backend (CPU)**. Use one model per network segment (DMZ, data centre, user LAN, partner links), because "normal" differs sharply between segments. Attribution comes from `shap.TreeExplainer` (TreeSHAP supports iForest), with DIFFI as a cheaper fallback.
* **Why Recommended**:
  * **Business and data fit**: Designed for unlabelled, low-contamination tabular data. It isolates rare points in few splits, which matches sparse attacks among 42 mixed-scale features. It needs no feature scaling and handles heavy tails well.
  * **Latency and scale**: Scoring is about 200 trees × depth ~8–12 comparisons, roughly 5–20 µs per flow in batched ONNX Runtime on one CPU core. The 10 ms SLA is easily met on CPU-only edge nodes, so the GPU stays free for the AE. Training on subsamples takes minutes, which allows daily per-segment retraining. *(Throughput estimates must be benchmarked on the target edge hardware in Phase 5.)*
  * **Explainability and production readiness**: TreeSHAP gives exact per-feature contributions, which map directly to the required "top-3 features" output (for example, *"SYN/ACK ratio +0.21, outbound payload entropy +0.14, distinct dst ports in 60 s +0.09"*). The tooling (sklearn → ONNX → Triton) is mature and deterministic, which suits ISO 27001 change control.
* **Known weakness**: Axis-parallel splits can miss anomalies that exist only as *correlations* between features (for example, normal byte count and normal duration in an abnormal ratio). This is mitigated by explicit ratio features (Section 9) and by the Rank-2 Autoencoder in the ensemble.

### Rank 2 (Alternative / Ensemble Member): Shallow Dense Autoencoder
* **Model Category**: Neural reconstruction-based anomaly detector.
* **Specific Implementation**: PyTorch MLP autoencoder (for example 42→32→16→8→16→32→42, ReLU/GELU, dropout 0.1) trained on contamination-trimmed baseline traffic, exported to ONNX, with optional INT8 quantization or TensorRT on edge GPU. The anomaly score is the reconstruction error, normalised with an ECDF against a rolling reference window.
* **When to choose it**:
  * When iForest misses correlated, multi-feature deviations in red-team testing, such as low-and-slow exfiltration that is normal on every single axis.
  * As the **second ensemble member** from Phase 2 onward. The final score is the rank-normalised maximum (or weighted mean) of iForest and AE scores.
* **Key trade-offs vs Rank 1**: Attribution is native and cheap (the per-feature reconstruction error *is* the explanation), but it measures reconstruction failure, not causal contribution. Training needs GPU, scaling and more tuning. The model is more sensitive to training contamination (it can learn to reconstruct attacks) and to drift. Latency is still under 1 ms per batched flow.

### Rank 3 (Baseline): Robust Statistical Profiling
* **Model Category**: Statistical baseline (per-feature robust z-scores plus per-entity EWMA thresholds).
* **Specific Implementation**: Median/MAD robust z-score per feature per segment; EWMA mean and variance per entity (source host, service) kept in Flink keyed state. The score combines the per-feature tail probabilities; HBOS (Histogram-Based Outlier Score) is an optional variant.
* **Purpose**:
  * Sets the **performance floor**: Rank 1 must beat it on Precision@K and incident-level FPR to justify ML.
  * Acts as the **always-on fallback**. Flink runs it natively with no model server dependency, so if Triton or an edge node degrades, detection continues and the 99.99% availability target is protected.
  * Validates the pipeline end to end (Kafka → Flink → Feast → alerting) before any model is deployed.

### Candidates evaluated and not shortlisted

| Algorithm | Reason not selected |
| :--- | :--- |
| Local Outlier Factor | k-NN density needs neighbour search against a reference set at inference. That cannot reach 500K events/s under 10 ms without heavy approximation, and it has weak streaming support. |
| One-Class SVM | Training cost grows roughly O(n²) with samples. RBF kernel inference cost grows with support vectors. It is sensitive to `nu`/`gamma`, and attribution is poor. |
| Deep SVDD | Prone to hypersphere collapse, more tuning, weaker attribution than AE, and no accuracy advantage on tabular flow features. |
| Extended Isolation Forest | Removes iForest's axis-parallel bias, but has no mainstream ONNX export path and no TreeSHAP support. It can serve as an offline benchmark only. |
| Streaming forests (Half-Space Trees, RRCF) | Attractive for online adaptation, but less mature tooling (River/Python only, no ONNX path). Keep as a research option if daily retraining proves too slow for drift. |
| Supervised GBDT (XGBoost/LightGBM) | Not viable as a detector because there are no labels. Adopted in Phase 11 as an *alert re-ranker* trained on analyst feedback. |

---

## 8. Algorithm Comparison Table

| Evaluation Dimension | Rank 3 Baseline (Robust Statistical Profiling) | Rank 1 Recommended (Isolation Forest) | Rank 2 Alternative (Dense Autoencoder) |
| :--- | :--- | :--- | :--- |
| **Business Fit** | Medium: proven floor and fallback, but multivariate attacks pass undetected | **High**: label-free zero-day detection with native attribution | High: catches correlated deviations; best used in the ensemble |
| **Data Suitability** | Medium: assumes roughly unimodal per-feature distributions | **High**: built for unlabelled, low-contamination, heavy-tailed tabular data | High: needs careful scaling and contamination trimming |
| **Expected Accuracy** | Precision@K ≈ 30–50%; high incident-level FPR | **Precision@K ≈ 75–90%** at a correctly sized K (after enrichment and segmentation) | Precision@K ≈ 75–90%; ensemble with iForest expected +3–8 pts |
| **Interpretability** | Native (per-feature z-scores) | **High** (TreeSHAP / DIFFI top-3) | Medium-High (per-feature reconstruction error) |
| **Scalability** | High (runs inside Flink) | **High** (stateless, embarrassingly parallel) | High (batched ONNX/TensorRT) |
| **Training Time** | Fast (streaming statistics) | **Fast** (minutes on subsamples per segment) | Moderate (1–3 h on GPU per segment) |
| **Inference Latency** | < 0.1 ms | **< 1 ms per flow (batched); P99 end to end ≈ 1–3 ms** | < 1 ms per flow (batched; GPU or INT8 CPU) |
| **Computational Cost** | $ | **$** (CPU only) | $$ (GPU training; optional GPU inference) |
| **Hyperparameter Complexity** | Low (window length, z threshold) | **Low** (n_estimators, max_samples, max_features) | Medium-High (architecture, bottleneck size, learning rate, epochs) |
| **Production Readiness** | High | **High** (sklearn → skl2onnx → Triton ORT) | High (PyTorch → ONNX → Triton) |

*Accuracy figures are planning estimates based on typical results on NetFlow benchmarks and must be confirmed on the client's audit sets in Phase 8.*

---

## 9. Feature Engineering Recommendations

1. **Missing Value Handling**: Treat structural missingness as information, not noise. Use a sentinel value plus a binary indicator for protocol-specific fields (for example, TCP window on UDP flows). Never use median imputation, because it would make UDP flows look like average TCP flows. iForest handles sentinels natively; the AE gets indicator features.
2. **Encoding**:
   * Protocol and TCP-flag combinations: one-hot (low cardinality).
   * Destination port: bucket into well-known (0–1023), registered and ephemeral ranges, plus a **frequency encoding** of how common the port is in the segment baseline. Rare ports are a strong signal.
   * IP addresses: **never used as raw model inputs**, because the model would memorise them. Use them only as entity keys for aggregations and Feast lookups.
3. **Scaling & Normalization**: `log1p` on all byte, packet and duration counts (heavy tails). For the AE, add a `QuantileTransformer` or `RobustScaler` fitted on the baseline window. Embed the scaler in the ONNX graph so training and serving are identical. iForest needs no scaling.
4. **Feature Selection**: Variance threshold, then correlation pruning (|ρ| > 0.95), then attribution stability (drop features with consistently near-zero SHAP over audit sets). Target about 35–50 features after enrichment. Keep every feature an analyst would need to read in an explanation.
5. **Feature Creation** (the highest-value step; computed in Flink keyed state with sliding windows of 10 s, 60 s and 5 min):
   * **Scanning / reconnaissance**: distinct destination ports and hosts per source in the window (fan-out), SYN-without-ACK ratio, RST rate.
   * **Exfiltration**: outbound/inbound byte ratio, outbound bytes against the host's 7-day baseline (EWMA deviation), and payload entropy combined with an unusual destination ASN or geography.
   * **C2 beaconing**: coefficient of variation of inter-arrival times per (source, destination) pair (low CV means periodic), and connection regularity scores.
   * **DNS tunnelling** (if DNS flows exist): query length and entropy, NXDOMAIN rate.
   * **Context**: cyclic time-of-day and day-of-week (sin/cos), host role or segment, and first-seen indicators (new destination for this host, new port for this service).
   * Slow-moving per-entity baselines (7-day profiles) are computed in batch and served from **Feast (Redis online store)**. Fast windows stay in **Flink state**, which avoids a network hop on the hot path.
6. **Outlier Handling**: Do **not** clip outliers at inference, because they are the signal. For AE training only, winsorize at the 99.99th percentile for stability. Allow-list known benign heavy hitters (backup jobs, patch servers, vulnerability scanners) using CMDB-driven entity tags.
7. **Class Balancing / Contamination Control**: Not applicable in the supervised sense. Use **contamination trimming**: remove flows that signatures, threat intelligence or the previous model's top 0.1% flagged from training windows. Calibrate thresholds on score quantiles; do not rely on the sklearn `contamination` parameter.
8. **Data Augmentation (evaluation only)**: Inject synthetic attacks (port scans, slow exfiltration, beaconing, SYN floods, DNS tunnelling) from a cyber range or red-team traffic generators into replayed baseline traffic. Use public NetFlow-format benchmarks (for example NF-UNSW-NB15-v2 and NF-CSE-CIC-IDS2018-v2, which use a NetFlow schema close to the 42 attributes) for offline sanity checks. **Never train on injected attacks.**
9. **Domain-Specific Processing**: Correct for NetFlow sampling rate (rescale counts by 1:N), deduplicate flows seen at multiple exporters, and normalise exporter clock skew (NTP checks; reject flows with timestamps outside tolerance).

---

## 10. Evaluation Metrics

* **Primary Optimization Metric**: **Precision@K** on historical audit sets plus red-team injection sets, with **K sized to the analyst triage capacity** (alerts per hour). It should not be set as a fixed share of all flows; see the target conflicts below.
* **Secondary Metrics**:
  * **Incident-level FPR** (after grouping flows into entity incidents) and per-flow FPR.
  * **Recall on injected attacks** by attack family (scan, exfiltration, beacon, tunnelling).
  * ROC-AUC / PR-AUC on labelled audit subsets.
  * **Detection latency** (attack onset to alert), MTTD.
  * **Attribution fidelity**: analyst agreement that the top-3 features explain the alert (target ≥ 80% on a sampled review).
  * Operational: P50/P99 scoring latency, throughput per node, Kafka consumer lag, score distribution PSI.
* **⚠ KPI Target Conflicts (must be resolved with the SOC and CISO before acceptance gates are set)**:
  1. **Precision@Top-1% ≥ 88% is impossible at the stated contamination.** With only 0.05%–0.1% of flows malicious, the top 1% of flows can contain at most 0.1% / 1% = **10% malicious flows**, even with a perfect model. *Recommended restatement*: Precision@K where K ≤ the expected contamination (for example, the top 0.05% of scores), or Precision@K on audit sets with a known attack fraction, or Precision at the **incident** level.
  2. **Per-flow FPR ≤ 0.5% means about 2,500 false alerts per second** at 500K events/s, which contradicts the 65% noise-reduction goal. *Recommended restatement*: per-flow alert rate ≤ 0.01% (about 50 flows/s), grouped by entity and time window into **≤ N incidents per analyst-hour**, with FPR ≤ 0.5% measured at the **incident** level.
* **Cross-Validation Strategy**: **Strict temporal splits.** Train on days D−14 to D−1 and evaluate on day D, rolling forward over several weeks so that weekday, weekend and month-end patterns are all covered. Evaluate each segment separately. Do not use random K-fold, because temporal leakage would inflate results.
* **Hyperparameter Tuning Framework**: **Optuna**, maximising Precision@K on the audit plus injection validation sets, with latency as a constraint (reject trials whose P99 is above 2 ms per batched flow on reference edge hardware).

---

## 11. Production Architecture & MLOps

```
Routers/Exporters ──NetFlow/IPFIX──► Kafka (raw-flows, partitioned by src segment)
        │
        ▼
Apache Flink (edge cluster)
  ├─ parse, dedupe, sampling-rate correction
  ├─ keyed windows (10s/60s/5m) → behavioural features
  ├─ Feast online lookup (Redis) → 7-day entity baselines
  ├─ Rank-3 statistical score (in-process, always on)
  └─ async gRPC (dynamic batching) ──► Triton Inference Server
                                         ├─ iForest (ONNX Runtime CPU)  ← per-segment
                                         └─ Autoencoder (ONNX / TensorRT)
        │
        ▼
Score fusion + ECDF calibration → anomaly_score [0,1], alert_flag
        │  (only alert_flag = 1, ~0.01–0.1%)
        ▼
Kafka (alerts) → Attribution worker (TreeSHAP / AE per-feature error, top-3)
        → incident correlation (entity + time window) → SIEM/SOAR
        → policy-gated isolation playbooks → SOC console (feedback labels)
```

* **Inference Mode**: Streaming. Flink calls Triton with **dynamic batching** (`max_queue_delay` 1–2 ms, preferred batch 256–1,024) to reach 500K events/s while P99 stays well under 10 ms. Size the edge cluster as N+1 per site for 99.99% availability.
* **Training Mode**: Offline **daily** retraining per segment on a rolling 14-day contamination-trimmed window (Spark or Databricks over the flow lake). Score calibration (ECDF) refreshes **hourly**.
* **Feature Store**: **Feast**. The offline store (lake/parquet) serves training; the online store (**Redis**) serves 7-day entity baselines. Fast window features stay in Flink state and are written to the offline store for training/serving parity.
* **Model Registry**: **MLflow Model Registry**. Each version stores the ONNX artifact, the scaler, the per-segment calibration ECDF, the training window hash and the evaluation report (this audit trail supports ISO 27001 and SOC 2 change management).
* **Experiment Tracking**: **MLflow** (or W&B).
* **Model Serving**: **Triton Inference Server** with the ONNX Runtime backend (CPU for iForest; GPU or TensorRT optional for the AE). The model repository is synced from the registry with immutable versions.
* **CI/CD Pipeline**: GitHub Actions / GitLab CI. Steps: unit tests, ONNX parity test (sklearn and ONNX scores identical within 1e‑6), latency benchmark gate, then audit-set and injection-set evaluation gate, then a signed artifact.
* **Monitoring & Drift Detection**: **Prometheus + Grafana**. Track PSI per input feature and on the anomaly score distribution, alert rate per segment, P99 latency, Kafka lag, and the fallback-mode flag. Use **ADWIN / Page-Hinkley** on alert rate for fast detection of sudden shifts. Add Evidently AI reports for the weekly drift review.
* **Deployment Strategy**: **Shadow first** (new model scores in parallel with no alerts for 7 days), then **canary** by segment or site, then full rollout. Roll back automatically if alert rate or latency leaves its bounds.
* **Retraining Strategy**: Scheduled daily, plus drift-triggered retraining when feature PSI > 0.2 or alert rate moves more than 3σ. **Anti-poisoning guard**: keep a **frozen long-horizon reference model** (monthly), alert when the daily and frozen models disagree a lot on the same entities, and cap how far the training distribution can shift between consecutive versions.
* **Semi-Supervised Evolution (Phase 11)**: Analyst dispositions (true positive, benign-expected, false positive) feed a **LightGBM re-ranker**. Its inputs are the anomaly scores, top attributions and context. It **re-orders** alerts and never suppresses a high unsupervised score alone, so zero-day coverage is preserved.

---

## 12. Risks and Mitigation

| Risk | Likelihood | Impact | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **KPI targets unachievable as written** (Precision@1%, per-flow FPR) | High | High | Restate the KPIs before Phase 5 (Section 10): K sized to analyst capacity, incident-level FPR. Get the restatement signed off by the CISO and SOC lead. |
| **Benign anomalies flood the SOC** (backups, patching, new apps) | High | High | Per-segment models, CMDB-driven allow-lists, incident grouping, change-calendar suppression windows, and the analyst-feedback re-ranker. |
| **Concept drift** (new services, seasonality, M&A network changes) | High | Medium | Daily rolling retraining, hourly ECDF recalibration, PSI and ADWIN monitoring, drift-triggered retraining. |
| **Baseline poisoning / "boiling frog"** (attacker slowly shifts normal) | Medium | High | Contamination trimming, a frozen long-horizon reference model, limits on distribution shift per retrain, signature and threat-intelligence cross-checks. |
| **Adversarial evasion** (attacker mimics normal flow statistics) | Medium | High | Ensemble (iForest + AE + statistical), behavioural window features that are hard to fake over time, signatures kept in place, and graph-based lateral-movement detection in a later phase. |
| **No ground truth for evaluation** | High | Medium | Curated audit sets, red-team and cyber-range injection, public NetFlow benchmarks for sanity, analyst review sampling. |
| **Latency or throughput SLA breach at peak** | Medium | High | Triton dynamic batching, CPU-only iForest, N+1 edge sizing with 2× peak headroom, back-pressure in Flink, automatic fallback to the in-Flink statistical score. |
| **Explainability gap** (SHAP cost or unclear attributions) | Medium | Medium | SHAP only on alerted flows, asynchronously. Templated, analyst-readable explanations. Attribution fidelity reviewed monthly. |
| **Unsafe automated isolation** (blocking a critical business system) | Medium | High | Reversible actions with auto-expiry first; SOAR policy gates on asset criticality; human approval for Tier-0 assets; full audit log. |
| **Compliance / privacy** (ISO 27001, SOC 2, non-intrusive inspection) | Low | High | Metadata only, no payload kept; RBAC on IP-level data; retention policies; registry-backed change control and model cards. |
| **Exporter / data-quality issues** (sampling, clock skew, duplicates) | Medium | Medium | Sampling-rate correction, deduplication, data contracts and schema validation at Kafka ingest, exporter health dashboards. |

---

## 13. Implementation Roadmap

| Phase | Activities | Duration |
| :--- | :--- | :--- |
| **1. Business Understanding** | SOC and CISO workshops; **restate the conflicting KPIs**; define alert capacity, incident schema, isolation playbooks and approval gates; network segmentation map | 2 weeks |
| **2. Data Collection** | Exporter inventory; Kafka topics and data contracts; lake retention (≥ 30 days); curate the historical audit set of confirmed incidents | 3 weeks |
| **3. Data Preparation** | Sampling correction, deduplication, clock-skew handling, schema validation; per-segment baseline profiling; contamination-trimming rules | 2 weeks |
| **4. Feature Engineering** | Flink window features; Feast offline and online stores with 7-day baselines; training/serving parity tests; CMDB and allow-list integration | 4 weeks |
| **5. Model Selection** | Deploy the Rank-3 statistical baseline; benchmark iForest, AE, EIF and LOF offline; **latency benchmark on target edge hardware**; red-team injection set | 3 weeks |
| **6. Training** | Per-segment iForest and AE training on rolling windows; ONNX export with parity tests; ECDF calibration | 2 weeks |
| **7. Hyperparameter Tuning** | Optuna search for Precision@K under a latency constraint; ensemble weighting | 2 weeks |
| **8. Evaluation** | Temporal backtests; audit and injection precision/recall by attack family; attribution-fidelity review with analysts; compliance review | 3 weeks |
| **9. Deployment** | Triton on edge clusters; 7-day shadow, then canary by segment; SIEM/SOAR integration; isolation playbooks with policy gates | 3 weeks |
| **10. Monitoring** | Grafana dashboards (PSI, alert rate, latency, lag, fallback); ADWIN/Page-Hinkley alerts; runbooks; anti-poisoning checks | 2 weeks (overlaps Phase 9) |
| **11. Continuous Improvement** | Analyst-feedback loop → LightGBM re-ranker; quarterly red-team cycles; graph-based lateral-movement detection; LLM alert summarisation (off the critical path) | Ongoing |

**Indicative time to first production (shadow-validated) release: about 24–28 weeks.**

---

## 14. Final Recommendation

Deploy a **per-segment Isolation Forest** as the primary zero-day detector. It is enriched with Flink behavioural window features and Feast entity baselines, exported to ONNX, and served on Triton CPU edge nodes with dynamic batching, which keeps P99 at about 1–3 ms against the 10 ms SLA. **Asynchronous TreeSHAP on alerted flows only** provides the mandatory top-3 attribution. Add a **dense Autoencoder** as a second ensemble member to catch correlated-feature attacks, and keep a **robust statistical baseline** in Flink as the performance floor and availability fallback. Group flow alerts into entity incidents. Then add a **LightGBM re-ranker trained on analyst feedback**, which is the main route to the 65% noise reduction. The expected result is MTTD under 30 s and a large cut in SOC alert volume, once the conflicting precision and FPR targets have been restated.

---

## 15. Confidence Level

* **Confidence**: **Medium-High**
* **Reasoning**:
  * *High* for algorithm fit. iForest plus AE is the standard, well-tooled answer for unlabelled, low-contamination, low-latency tabular anomaly detection, and it meets the ONNX/Triton, edge CPU and explainability constraints without exotic components.
  * *High* for latency and throughput feasibility (still to be confirmed by benchmarking on the target edge hardware).
  * *Medium* for reaching the business KPIs. Real-world precision depends mostly on feature enrichment, segmentation and benign-anomaly handling rather than on the algorithm. Without labels, measured performance is only as good as the audit and red-team sets.
* **Key Assumptions**:
  1. A historical audit set of confirmed incidents exists and is representative enough to measure Precision@K.
  2. At least 30 days of flow history is kept for baselines and temporal backtesting.
  3. Edge nodes have at least 16–32 CPU cores per site for the local traffic share (to be validated).
  4. Payload entropy is computed at the exporter as a single number, with no payload kept (non-intrusive inspection).
  5. Stakeholders accept restating the Precision@Top-1% and per-flow FPR targets (Section 10). Without that, the acceptance criteria cannot be met by any model.
  6. A CMDB or asset inventory is available for host roles, criticality and allow-listing.
  7. A SOAR platform exists, or will exist, to carry out policy-gated isolation actions.
