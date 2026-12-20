# AI Algorithm & Model Recommendation Report: Telecom Customer Churn Prediction

> **Skill**: `.agents/skills/ai-algorithm-model-selector/SKILL.md`
> **Input**: `apps/customer-churn-prediction/docs/customer-churn-prediction-requirements.md`
> **Date**: 2026-12-19 | **Status**: Draft for review

---

## 1. Executive Summary

A global telecom provider loses about 18% of its 18 million customers each year. Retention teams find at-risk customers late, using manual SQL reports and fixed rules. The requirement is a daily score for each customer: the probability of churning within 90 days. Each score must carry explanations, be served to the CRM in under 500 ms (p95), and drive retention campaigns. Targets are precision ≥ 85%, recall ≥ 80%, ROC-AUC ≥ 0.90, churn below 14%, and an annual AI budget of USD 600,000.

**Recommendation:** supervised binary classification on structured tabular data, using **LightGBM** (gradient-boosted decision trees) as the primary model. **XGBoost** is the alternative and **Logistic Regression** the baseline and benchmark. Predictions are explained with **SHAP**. Features are shared across training and serving through **Feast**. Models are tracked and registered in **MLflow**, retrained weekly, and served from **AKS with KServe**. The approach runs on CPU and fits the Azure environment, the GPU limit and the budget.

**Confidence: Medium-High.** GBDTs are the proven choice for this problem shape. The main uncertainty is whether the precision 85% / recall 80% pair is jointly reachable at an 18% base rate (see Sections 10 and 15).

---

## 2. Business Problem Analysis

* **Business Objective**: Lower annual churn from 18% to below 14% (≥ 20% relative reduction) and raise retention-campaign conversion by 25%.
* **Current Process**: Manual SQL reports, fixed rules ("no login for 30 days"), complaints, call-centre escalations and contract-expiry alerts.
* **Pain Points**: Many false positives, hidden patterns missed, and intervention only after the customer has decided to leave.
* **Expected Outcome**: Customer acquisition cost −15%, customer lifetime value +10%, and 100% of scores shown with their drivers.
* **Success Criteria**:
  * Business: churn < 14%, conversion +25%, spend ≤ USD 600K/year.
  * Technical: precision ≥ 85%, recall ≥ 80%, ROC-AUC ≥ 0.90, p95 latency < 500 ms at 5,000 req/s, 18M customers batch-scored within 4 h, degradation < 3% between retrains.
* **Stakeholders**: Customer Success (primary users), Marketing, Sales, Support, Data Science, Executives, DPO/Security.
* **Constraints**: Azure (AML, ADLS Gen2, Event Hubs, AKS/KServe), Python, limited GPUs, GDPR, and explainability required for every score.

---

## 3. AI Suitability Assessment

* **Alternatives Considered**:

| Alternative | Verdict |
| :--- | :--- |
| Business rules / contract-expiry alerts (current) | Already in use. They produce many false positives and miss multi-signal patterns across 240 features. |
| SQL / BI dashboards | Good for reporting and the KPI dashboard. They cannot rank 18M customers by individual risk. |
| Mathematical optimization | Useful later to allocate retention offers within budget. Needs churn probabilities as input. |
| RAG / Generative AI | Wrong problem shape. The task is numeric risk prediction, not knowledge retrieval or text generation. |
| Workflow automation (RPA) | Can execute campaigns but cannot decide who is at risk. |

* **Why ML Is Recommended**: There are 5 years of labelled outcomes (about 18% positive), 900M monthly activity records, and 240 behavioural features. Interactions among usage decline, billing, support friction and contract timing are non-linear, and fixed rules cannot capture them. Targeting the right customers makes the saved revenue measurable.
* **Why ML Is NOT Recommended**: Not applicable. Rules are kept as a **guardrail and fallback layer** (for example, contract-expiry flags feed in as features).

---

## 4. Problem Classification

* **ML Task Category**: Binary classification with a 90-day horizon and probability output. Calibrated probabilities matter because Marketing sets thresholds from deciles (A-7).
* **Data Modality**: Structured tabular, plus time-series aggregates (usage and billing windows). Support-call transcripts are optional Phase 2 text features.
* **Learning Paradigm**: Supervised learning.
* **Execution Mode**: Offline daily batch for all customers, plus real-time lookup of stored scores and features through the API.
* **Classification Reasoning**: Churn has a clear business definition (BR-01) and historical labels, so supervised learning applies directly. It is tabular data, so GBDTs outperform deep networks while being cheaper and more explainable. Real-time requests read precomputed or feature-store-backed values, which meets the 500 ms budget.

---

## 5. Data Assessment

### Data Type
* Structured relational data from CRM, billing, usage, support, digital channels and marketing. Usage and digital events arrive as streams. Transcripts are text and optional.

### Data Quality
* **Dataset Size**: About 900M activity records per month, 18M customers, 5 years of history. The customer-level training table is about 18M rows × 240 features per snapshot.
* **Features**: Mostly numerical and categorical, with a small text component (transcripts, Phase 2). No embedding features at MVP.
* **Label Availability**: Fully labelled historically. Labels follow BR-01 (terminated or inactive more than 90 days).
* **Missing Values**: Moderate, about 8%. Demographics are the main gap.
* **Class Imbalance**: About 18% positive (roughly 1:4.6). This is mild and manageable without aggressive resampling.
* **Outliers**: Present in billing amounts (FR-DATA-02/03). Tree models tolerate them, and capping at 6σ is applied for stability.
* **Historical Depth**: 5 years, which covers seasonality and tariff changes.
* **Overall Data Quality**: **Medium-High.** There is large volume and depth. The risks are duplicates, inconsistent addresses, late feeds, and **label leakage** from poorly timed features.

---

## 6. Recommended Learning Paradigm

* **Selected Paradigm**: Supervised learning on a tree-ensemble model, with post-hoc SHAP explainability.
* **Justification**: Labelled history is abundant and the data is tabular. Gradient boosting leads on this data type. It handles missing values natively, trains and scores on CPU, and has a mature SHAP implementation.
* **Alternatives Considered**:
  * Deep tabular networks (TabNet, FT-Transformer): rarely beat GBDTs on tabular data, need GPUs, and are harder to explain.
  * Survival analysis (Cox, DeepSurv): useful for time-to-churn, but the requirement is a fixed 90-day probability. It is a possible Phase 2 add-on.
  * Unsupervised segmentation: useful for campaign design but does not predict churn.
  * Sequence models (LSTM/Transformer on event streams): possible later for raw event sequences, but not justified at MVP.

---

## 7. Top Three Algorithms

### Rank 1 (Recommended): LightGBM
* **Model Category**: Gradient-boosted decision trees (histogram-based, leaf-wise growth).
* **Specific Implementation**: LightGBM 4.x with Optuna tuning and probability calibration (isotonic or Platt).
* **Why Recommended**:
  * **Fit**: Best-in-class on 240 mixed features and 18M rows. It handles missing values natively and captures non-linear interactions.
  * **Speed**: It trains quickly (hours on CPU or distributed). Batch scoring of 18M rows fits the 4 h window easily, and single-row inference takes about 1–5 ms.
  * **Explainability**: TreeSHAP gives exact per-customer drivers (FR-EXPL-01) at low cost.
  * **Readiness**: It integrates with MLflow, Azure ML and KServe, and costs little in compute (NFR-12).

### Rank 2 (Alternative): XGBoost
* **Model Category**: Gradient-boosted decision trees.
* **Why Alternative**:
  * Switch if LightGBM overfits on the long-tail features or if the team prefers XGBoost's tooling (GPU `hist`, `scale_pos_weight`).
  * Trade-off vs Rank 1: slightly slower training on very wide data, with comparable accuracy. CatBoost is a third option if high-cardinality categoricals dominate.

### Rank 3 (Baseline): Logistic Regression (L1/L2 regularized)
* **Model Category**: Generalized linear model.
* **Purpose**: It sets the performance floor, validates the pipeline and the leakage controls, and acts as a fully transparent fallback. If GBDTs do not beat it by a meaningful margin, the feature set needs work before model complexity.

---

## 8. Algorithm Comparison Table

| Evaluation Dimension | Rank 3 Baseline (Logistic Regression) | Rank 1 Recommended (LightGBM) | Rank 2 Alternative (XGBoost) |
| :--- | :--- | :--- | :--- |
| **Business Fit** | Medium | High | High |
| **Data Suitability** | Medium (needs imputation, scaling and manual interactions) | High (native NaN, categorical support) | High |
| **Expected Accuracy** | ROC-AUC ~0.78–0.84 | ROC-AUC ~0.88–0.93 (target ≥ 0.90) | ROC-AUC ~0.88–0.93 |
| **Interpretability** | Native | High (TreeSHAP) | High (TreeSHAP) |
| **Scalability** | High | High (distributed and histogram-based) | High |
| **Training Time** | Fast | Fast–Moderate | Moderate |
| **Inference Latency** | < 1 ms | < 5 ms/row | < 5–10 ms/row |
| **Computational Cost** | $ | $$ | $$ |
| **Hyperparameter Complexity** | Low | Medium | Medium |
| **Production Readiness** | High | High | High |

*Accuracy ranges are planning estimates from typical results on similar telecom churn data, not measurements. They must be confirmed on the temporal holdout.*

---

## 9. Feature Engineering Recommendations

1. **Missing Value Handling**: Use LightGBM's native NaN handling for the main model. Use median imputation with a missing-indicator flag for Logistic Regression. Score customers with more than 40% missing features and flag them "low data quality" (FR-SCORE-01).
2. **Encoding**: Use native categorical features for low-cardinality fields (plan, contract, device). Use target or frequency encoding fitted **inside CV folds only** for high-cardinality fields (region, handset model). Use One-Hot for the baseline.
3. **Scaling & Normalization**: Not needed for trees. Use a RobustScaler or log transform for the baseline's skewed billing and usage fields.
4. **Feature Selection**: Prune with SHAP importance and a correlation filter, starting from the 240 features. Drop near-constant features.
5. **Feature Creation** (the highest-value step):
   * **Trend features**: 30/60/90-day change in data, voice and SMS usage, and bill amount.
   * **Friction signals**: ticket counts, repeat contacts within 30 days, resolution time, CSAT trend, and escalations.
   * **Contract timing**: days to contract end, recent plan or price changes, and discount expiry.
   * **Engagement**: app and web login recency and frequency decay, and feature adoption.
   * **Payment behaviour**: late-payment count and balance ratio.
   * **Marketing**: offers accepted, campaign fatigue and loyalty status.
   * **Phase 2**: sentiment and topic features from call transcripts, subject to DPO approval (Q-5).
6. **Outlier Handling**: Cap billing amounts above 6σ of the customer's own history and flag them (FR-DATA-02 AC). Winsorize at 1/99 percentile for the baseline.
7. **Class Balancing**: At 18% positive, prefer `scale_pos_weight` or class weights over SMOTE. Choose the decision threshold on the PR curve, using the cost of an offer against customer lifetime value (Q-2).
8. **Data Augmentation**: Not applicable.
9. **Domain-Specific Processing**:
   * **Point-in-time correctness**: every feature is computed only from data available before the prediction date (R-2). Feast point-in-time joins enforce this.
   * Rolling windows, calendar and seasonality encodings, and a de-duplicated master customer record before aggregation.

---

## 10. Evaluation Metrics

* **Primary Optimization Metric**: **PR-AUC** during tuning, because the classes are imbalanced. ROC-AUC (≥ 0.90) is the reported gate (FR-MLOP-03).
* **Secondary Metrics**: Precision and recall at the operating threshold (≥ 85% / ≥ 80%), lift and gain at the top deciles, calibration (Brier score and reliability curve), log-loss, and API p95 latency. Campaign uplift (conversion +25%) is measured by A/B test.
* **Cross-Validation Strategy**: **Temporal split only.** Train on earlier months, validate on later ones, and hold out the most recent cycle for the promotion gate. Use rolling-origin validation and group by customer so no customer appears in both train and test. Random k-fold is not used.
* **Hyperparameter Tuning Framework**: Optuna (TPE with pruning), tracked in MLflow.
* **Feasibility note**: Precision ≥ 85% together with recall ≥ 80% at an 18% base rate is an ambitious operating point. It implies a very sharp ranker. The temporal holdout may show that the two targets cannot both be met at one threshold. Confirm early with the baseline and a first LightGBM run, and if needed agree an adjusted target with the sponsors (for example, a precision/recall pair tied to the offer cost model). Report precision and recall at the threshold actually used for campaigns, not only at 0.5.

---

## 11. Production Architecture & MLOps

* **Inference Mode**: Daily batch for all 18M customers (4 h window) writing scores and SHAP drivers to a score store. Real-time REST (KServe) reads the stored score and features for on-demand scoring, with a stale-score fallback (FR-SCORE-05).
* **Training Mode**: Offline, weekly retrain (FR-MLOP-01). Daily feature refresh (FR-MLOP-05).
* **Feature Store**: Feast, with an offline store on ADLS Gen2 and an online store on Redis. One definition serves training, batch and online (FR-DATA-04).
* **Model Registry**: MLflow, with metrics, data version and parameters (FR-MLOP-02). Promotion is blocked without the accuracy gates and a SHAP explainer.
* **Experiment Tracking**: MLflow.
* **Model Serving**: KServe on AKS, with autoscaling for the 5,000 predictions/s peak.
* **CI/CD Pipeline**: GitHub Actions. Azure ML pipelines run training. Use Terraform for infrastructure.
* **Monitoring & Drift Detection**: Evidently AI for PSI/KS on inputs and scores. Prometheus, Grafana and Azure Monitor for latency and error rate. Monthly realized precision/recall against outcomes. Alert on a drop of 3% or more (FR-MON-03).
* **Deployment Strategy**: Shadow, then canary, with rollback to the previous version within 15 minutes (FR-MLOP-04). Retention-offer changes are A/B tested.
* **Retraining Strategy**: Weekly scheduled, plus a drift-triggered retrain when PSI crosses its threshold.
* **Security & Governance**: Mask sensitive fields. Apply RBAC and an audit log of every score request. Support GDPR deletion in 30 days. Use TLS 1.2+ and AES-256. Publish a model card and run fairness checks across demographic segments.

---

## 12. Risks and Mitigation

| Risk | Likelihood | Impact | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| Feature leakage inflates test metrics | Medium | High | Point-in-time features in Feast, temporal splits, leakage unit tests, and a pre-promotion review |
| Concept or data drift (tariff, seasonal and market change) | High | High | Daily drift monitoring, weekly retraining, and drift-triggered retraining |
| Precision/recall targets not jointly reachable | Medium | High | Baseline early, cost-based threshold, and agree adjusted targets with sponsors |
| False positives waste offers | Medium | Medium | Threshold tuning on offer-cost economics and campaign A/B tests |
| False negatives lose customers | Medium | High | Recall gate, and review of missed churners each month |
| Poorly calibrated scores mislead Marketing | Medium | Medium | Probability calibration and a reliability check at each promotion |
| Bias across customer segments | Low–Medium | High | Fairness audit by segment, and exclude or review proxy features |
| Late or broken data feeds | Medium | Medium | Freshness alerts at 4 h, stale-score flag, and last-good-data fallback |
| API latency spikes at peak | Low | High | Autoscaling, cached scores and features, and load tests at 5,000 req/s |
| Budget overrun | Medium | Medium | CPU-first models, spot compute for training, and cost monitoring against USD 600K |
| Privacy breach or non-compliance | Low | High | Field masking, RBAC, audit logs, a DPO review, and a decision on transcripts (Q-5) |

---

## 13. Implementation Roadmap

Durations are planning estimates for a small team and assume the requirements document's MVP scope. They are not commitments.

| Phase | Activities | Duration |
| :--- | :--- | :--- |
| **1. Business Understanding** | Confirm the churn definition (BR-01), the offer cost model (Q-2), the unit of prediction (Q-3) and KPIs | 2 weeks |
| **2. Data Collection** | Ingestion from six sources, data contracts and the event stream | 4 weeks |
| **3. Data Preparation** | De-duplication, address standardization, quality checks and label build | 3 weeks |
| **4. Feature Engineering** | Point-in-time features, Feast offline and online stores | 4 weeks |
| **5. Model Selection** | Logistic Regression baseline, then LightGBM and XGBoost candidates | 2 weeks |
| **6. Training** | Temporal CV, class weighting and calibration | 2 weeks |
| **7. Hyperparameter Tuning** | Optuna studies and feature pruning | 1–2 weeks |
| **8. Evaluation** | Holdout gates, SHAP review, fairness audit and threshold study | 2 weeks |
| **9. Deployment** | KServe serving, batch pipeline, CRM integration, CI/CD and load tests | 4 weeks |
| **10. Monitoring** | Drift, performance and latency dashboards, and alerts | 2 weeks |
| **11. Continuous Improvement** | Weekly retraining, campaign feedback loop, transcript features and multi-country rollout | Ongoing |

---

## 14. Final Recommendation

Build a supervised **LightGBM** churn classifier, with XGBoost as the alternative and Logistic Regression as the baseline. Train it on point-in-time features from a Feast feature store and validate it on temporal splits. Calibrate the scores, explain each one with TreeSHAP, and score all 18M customers in a nightly batch. Serve real-time lookups through KServe on AKS, with weekly retraining and drift-based alerting. The design runs on CPU within the USD 600K budget and supports the churn-below-14% and conversion +25% goals. Validate early whether precision ≥ 85% and recall ≥ 80% are achievable together.

---

## 15. Confidence Level

* **Confidence**: **Medium-High**
* **Reasoning**: The algorithm choice is high-confidence. GBDTs are mature, fast, explainable and well suited to large tabular churn data. Confidence in hitting the exact precision/recall targets is lower, because it depends on label quality and how much signal the 240 features carry.
* **Key Assumptions**:
  * Churn labels are accurate and consistent over the 5-year history (A-1).
  * A 4-hour overnight batch window exists (A-3).
  * The CRM can call an external REST API (A-2).
  * Call transcripts are excluded from the MVP model, pending DPO approval (Q-5).
  * Accuracy ranges in Section 8 are planning estimates, not benchmark results.
  * The unit of prediction is the customer. Multi-line accounts are unresolved (Q-3).
