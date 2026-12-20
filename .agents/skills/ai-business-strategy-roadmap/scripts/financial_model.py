#!/usr/bin/env python3
"""Deterministic, location-aware financial model for the ai-business-strategy-roadmap skill.

Usage:
    python financial_model.py INPUT.json [--rate-card PATH] [--json] [--out FILE]
    python financial_model.py --example > input.json      # print a filled example input

Reads a JSON input (see --example), builds a month-by-month cost and benefit
model over `horizon_months`, and prints Capex, Opex, TCO, benefits, ROI, r-ROI,
EMV, payback, NPV, IRR, cost per transaction, break-even volume, scenarios,
a +/-20% sensitivity table, the stage-gate split and an ASSUMPTIONS register.

Anything not supplied falls back to references/rate_card.json and is recorded as
ASSUMED. LLM token prices are never defaulted: they are required inputs.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

DEFAULT_RATE_CARD = Path(__file__).resolve().parent.parent / "references" / "rate_card.json"

EXAMPLE = {
    "project": "Customer support triage agent",
    "currency": "USD",
    "horizon_months": 36,
    "discount_rate": 0.10,
    "location": {
        "cloud_provider": "aws", "cloud_region": "ap-south-1", "dr_region": "ap-southeast-1",
        "llm_provider": "anthropic-api", "llm_model": "claude-sonnet-5-5",
        "engineering_location": "INDIA", "ops_staff_location": "INDIA"
    },
    "llm": {
        "input_usd_per_mtok": None, "output_usd_per_mtok": None,
        "cache_hit_rate": 0.0, "cache_read_price_ratio": 0.10,
        "regional_premium_pct": 0.0, "retry_overhead_pct": 0.05,
        "_note": "Fill input/output prices from the provider's CURRENT price list."
    },
    "workload": {
        "transactions_per_month": 200000, "annual_growth_pct": 0.20, "peak_to_avg": 3.0,
        "llm_calls_per_transaction": 2, "avg_input_tokens": 3500, "avg_output_tokens": 400,
        "documents_per_month": 40000, "avg_doc_pages": 6, "avg_doc_mb": 0.8,
        "initial_corpus_gb": 150, "embedding_tokens_per_page": 600, "embedding_usd_per_mtok": 0.10,
        "retention_months": 24, "vector_index_overhead": 1.5, "vector_footprint_ratio": 0.04, "egress_gb_per_month": 300
    },
    "infra": {
        "app_compute_tier": "medium", "availability": "99.9", "environments": "prod_plus_staging",
        "gpu_hours_per_month": 0, "gpu_class": "a10", "unit_prices": {}
    },
    "engineering": {
        "roles": [
            {"role": "architect", "fte": 0.5, "months": 6}, {"role": "ml_engineer", "fte": 2, "months": 6},
            {"role": "backend_engineer", "fte": 2, "months": 6}, {"role": "data_engineer", "fte": 1, "months": 6},
            {"role": "devops_engineer", "fte": 1, "months": 6}, {"role": "qa_engineer", "fte": 1, "months": 5},
            {"role": "product_manager", "fte": 0.5, "months": 6}
        ],
        "monthly_rate_override": {}, "onshore_share": 0.0, "onshore_location": "US",
        "contingency_pct": 0.15, "compliance": "gdpr", "run_team_fte": None,
        "change_mgmt_training_usd": 40000, "licences_tools_usd_per_year": 24000
    },
    "benefits": {
        "go_live_month": 7, "ramp_months": 6, "automation_rate": 0.55, "hitl_share_of_remaining": 0.0,
        "manual_minutes_per_transaction": 6.0, "loaded_hourly_rate_usd": None, "productive_hours_per_fte_month": 140,
        "realisation": "redeploy_capacity",
        "error_cost": {"baseline_error_rate": 0.03, "reduction_pct": 0.40, "cost_per_error_usd": 18},
        "other_annual_benefits_usd": {"churn_reduction": 120000}
    },
    "feasibility": {"technical": 8, "data": 7, "operational": 7, "regulatory": 7}
}


# ----------------------------------------------------------------------------- helpers
class Assumptions:
    def __init__(self) -> None:
        self.items: list[tuple[str, str, str]] = []

    def add(self, name: str, value, source: str) -> None:
        self.items.append((name, str(value), source))


def group_for(location: str, card: dict) -> tuple[str, bool]:
    """Map a group name or a cloud-region string to a rate-card group. Returns (group, matched)."""
    if not location:
        return "US", False
    up = location.upper().replace(" ", "_")
    if up in card["location_groups"]:
        return up, True
    low = location.lower()
    # longest substring first so 'eu-west-2' (UK) beats 'eu-west'
    for sub in sorted(card["region_to_group_substrings"], key=len, reverse=True):
        if sub in low:
            return card["region_to_group_substrings"][sub], True
    return "US", False


def irr(cashflows: list[float]) -> float | None:
    if not (any(c < 0 for c in cashflows) and any(c > 0 for c in cashflows)):
        return None
    lo, hi = -0.99, 10.0

    def npv(r: float) -> float:
        return sum(cf / (1 + r) ** i for i, cf in enumerate(cashflows))
    if npv(lo) * npv(hi) > 0:
        return None
    for _ in range(200):
        mid = (lo + hi) / 2
        if npv(lo) * npv(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def need(d: dict, key: str, label: str, missing: list[str]):
    v = d.get(key)
    if v is None:
        missing.append(label)
    return v


# ----------------------------------------------------------------------------- core model
def build(inp: dict, card: dict, scenario: dict | None = None) -> dict:
    """Compute the model. `scenario` may carry multipliers: benefit, cost, volume."""
    sc = {"benefit": 1.0, "cost": 1.0, "volume": 1.0, "ps_delta": 0.0}
    sc.update(scenario or {})
    A = Assumptions()
    missing: list[str] = []

    H = int(inp.get("horizon_months", 36))
    r_annual = inp.get("discount_rate")
    if r_annual is None:
        r_annual = card["default_discount_rate"]
        A.add("discount_rate", r_annual, "rate_card default")
    r_m = (1 + r_annual) ** (1 / 12) - 1

    loc = inp.get("location", {})
    cloud_group, ok = group_for(loc.get("cloud_region", ""), card)
    if not ok:
        A.add("cloud region group", cloud_group, "region not recognised -> US baseline (ASK USER)")
    cloud_mult = card["location_groups"][cloud_group]["cloud_multiplier"]
    eng_group, ok = group_for(loc.get("engineering_location", ""), card)
    if not ok:
        A.add("engineering location group", eng_group, "location not recognised -> US baseline (ASK USER)")
    ops_group, ok = group_for(loc.get("ops_staff_location", ""), card)
    if not ok:
        A.add("ops staff location group", ops_group, "location not recognised -> US baseline (ASK USER)")

    # --- workload
    w = inp["workload"]
    base_vol = need(w, "transactions_per_month", "workload.transactions_per_month", missing)
    growth_m = (1 + w.get("annual_growth_pct", 0.0)) ** (1 / 12) - 1
    calls = w.get("llm_calls_per_transaction", 1)
    t_in, t_out = w.get("avg_input_tokens"), w.get("avg_output_tokens")
    for k in ("avg_input_tokens", "avg_output_tokens"):
        if w.get(k) is None:
            missing.append(f"workload.{k}")

    # --- LLM pricing (never defaulted)
    L = inp["llm"]
    p_in = need(L, "input_usd_per_mtok", "llm.input_usd_per_mtok", missing)
    p_out = need(L, "output_usd_per_mtok", "llm.output_usd_per_mtok", missing)
    if missing:
        raise ValueError("Missing REQUIRED inputs (ask the user): " + ", ".join(missing))
    hit = L.get("cache_hit_rate", 0.0)
    cache_ratio = L.get("cache_read_price_ratio", 0.10)
    prem = L.get("regional_premium_pct", 0.0)
    retry = L.get("retry_overhead_pct", 0.05)
    eff_in = p_in * ((1 - hit) + hit * cache_ratio)
    cost_per_call = (t_in * eff_in + t_out * p_out) / 1e6 * (1 + prem) * (1 + retry)
    cost_per_txn_llm = cost_per_call * calls

    # --- infra unit prices
    up = copy.deepcopy(card["infra_unit_prices_us_base"])
    user_up = inp.get("infra", {}).get("unit_prices", {})
    unit = {}
    infra_in = inp.get("infra", {})
    for k, v in up.items():
        if k == "app_compute_monthly_by_tier" or (k.startswith("gpu_") and not infra_in.get("gpu_hours_per_month")):
            continue
        if k in user_up:
            unit[k] = user_up[k]
        else:
            unit[k] = v * cloud_mult
            A.add(f"infra unit price {k}", f"{unit[k]:.4f}", f"rate_card US base x {cloud_mult} ({cloud_group})")
    infra = inp.get("infra", {})
    tier = infra.get("app_compute_tier", "medium")
    compute_base = user_up.get("app_compute_monthly") or up["app_compute_monthly_by_tier"][tier] * cloud_mult
    if "app_compute_monthly" not in user_up:
        A.add("app compute (monthly)", f"{compute_base:.0f}", f"rate_card tier '{tier}' x {cloud_mult}")
    avail_mult = card["availability_infra_multiplier"].get(str(infra.get("availability", "99.9")), 1.5)
    env_mult = card["environment_multiplier"].get(infra.get("environments", "prod_plus_staging"), 1.35)
    gpu_rate = user_up.get("gpu_hourly") or (
        up["gpu_hourly_a100_class" if infra.get("gpu_class") == "a100" else "gpu_hourly_a10_class"] * cloud_mult)
    gpu_cost = infra.get("gpu_hours_per_month", 0) * gpu_rate
    ovh = card["overhead_pct_of_infra"]
    ovh_pct = sum(ovh.values())
    A.add("infra overhead (observability+security+support)", f"{ovh_pct:.0%}", "rate_card")
    A.add("availability multiplier", avail_mult, f"SLA {infra.get('availability', '99.9')}")
    A.add("environment multiplier", env_mult, infra.get("environments", "prod_plus_staging"))

    # --- ingestion / storage drivers
    pages_pm = w.get("documents_per_month", 0) * w.get("avg_doc_pages", 0)
    emb_tokens_pm = pages_pm * w.get("embedding_tokens_per_page", 600)
    doc_gb_pm = w.get("documents_per_month", 0) * w.get("avg_doc_mb", 0) / 1024
    corpus_gb = w.get("initial_corpus_gb", 0)
    retention = w.get("retention_months", 24)
    vec_over = w.get("vector_index_overhead", 1.5)
    vec_ratio = w.get("vector_footprint_ratio", 0.04)  # extracted text + embeddings as a share of raw document GB
    emb_price = w.get("embedding_usd_per_mtok", 0.10)
    ocr_pp = unit["ocr_per_page"]

    # --- Capex (engineering)
    E = inp["engineering"]
    rc_eng = card["location_groups"][eng_group]["engineer_monthly"]
    onshore_share = E.get("onshore_share", 0.0)
    rc_on = card["location_groups"][group_for(E.get("onshore_location", "US"), card)[0]]["engineer_monthly"]
    eng_rows, eng_total = [], 0.0
    for r in E["roles"]:
        base = E.get("monthly_rate_override", {}).get(r["role"])
        mult = card["role_multiplier"].get(r["role"], 1.0)
        if base is None:
            base = (rc_eng * (1 - onshore_share) + rc_on * onshore_share) * mult
            A.add(f"rate {r['role']}", f"{base:,.0f}/month", f"rate_card {eng_group}"
                  + (f" blended {onshore_share:.0%} {E.get('onshore_location', 'US')}" if onshore_share else "") + f" x role {mult}")
        cost = base * r["fte"] * r["months"]
        eng_rows.append({"role": r["role"], "fte": r["fte"], "months": r["months"], "monthly_rate": base, "cost": cost})
        eng_total += cost
    build_months = max((r["months"] for r in E["roles"]), default=0)
    contingency = E.get("contingency_pct", card["default_contingency_pct"])
    comp_uplift = card["compliance_capex_uplift_pct"].get(E.get("compliance", "none"), 0.0)
    eng_adj = eng_total * (1 + contingency + comp_uplift) * sc["cost"]
    capex_other = E.get("change_mgmt_training_usd", 0) + 0.0
    corpus_ingest = (corpus_gb * 1024 / max(w.get("avg_doc_mb", 1) or 1, 0.01)) * w.get("avg_doc_pages", 0)  # pages in corpus
    one_time_ingest = corpus_ingest * (ocr_pp + w.get("embedding_tokens_per_page", 600) * emb_price / 1e6)
    capex = eng_adj + capex_other + one_time_ingest

    # --- run team (opex)
    run_fte = E.get("run_team_fte")
    if run_fte is None:
        run_fte = sum(r["fte"] for r in E["roles"]) * card["default_run_team_fte_pct_of_build"]
        A.add("run team FTE", f"{run_fte:.1f}", "25% of build team (rate_card)")
    run_rate = rc_eng * (1 - onshore_share) + rc_on * onshore_share
    run_monthly = run_fte * run_rate
    licences_m = E.get("licences_tools_usd_per_year", 0) / 12

    # --- benefits drivers
    B = inp["benefits"]
    hourly = B.get("loaded_hourly_rate_usd")
    if hourly is None:
        hourly = card["location_groups"][ops_group]["ops_staff_monthly"] / B.get("productive_hours_per_fte_month", 140)
        A.add("ops loaded hourly rate", f"{hourly:.2f}", f"rate_card {ops_group} ops staff monthly / productive hours (ASK USER)")
    real_key = B.get("realisation", "redeploy_capacity")
    realisation = B.get("realisation_factor") or card["default_benefit_realisation"].get(real_key, 0.5)
    A.add("benefit realisation factor", realisation, real_key)
    auto = B.get("automation_rate", 0.5)
    go_live = B.get("go_live_month", 7)
    ramp = max(B.get("ramp_months", 6), 1)
    ec = B.get("error_cost", {})
    other_annual = sum(B.get("other_annual_benefits_usd", {}).values())

    rows = []
    cum = -capex
    cashflows = [-capex]
    payback_month = None
    tot = dict(llm=0, ingest=0, storage=0, vector=0, compute=0, gpu=0, network=0, overhead=0, run_team=0, licences=0,
               benefit_labor=0, benefit_error=0, benefit_other=0)
    stored_gb = corpus_gb
    for m in range(1, H + 1):
        live = m >= go_live
        adopt = min((m - go_live + 1) / ramp, 1.0) if live else 0.0
        vol = base_vol * (1 + growth_m) ** (m - 1) * sc["volume"]
        # run costs begin during build at a reduced rate (environments, dev LLM use) -> approximate with 20% pre-go-live
        act = 1.0 if live else 0.2
        llm = vol * adopt * cost_per_txn_llm if live else vol * 0.02 * cost_per_txn_llm
        ingest = (pages_pm * ocr_pp + emb_tokens_pm * emb_price / 1e6) * act
        stored_gb = min(stored_gb + doc_gb_pm * act, corpus_gb + doc_gb_pm * retention)
        storage = stored_gb * unit["object_storage_per_gb_month"] + stored_gb * 0.05 * unit["relational_db_per_gb_month"]
        vector = stored_gb * vec_ratio * vec_over * unit["vector_db_per_gb_month"]
        compute = compute_base * avail_mult * env_mult * act
        gpu = gpu_cost * act
        network = w.get("egress_gb_per_month", 0) * unit["egress_per_gb"] * act
        direct = llm + ingest + storage + vector + compute + gpu + network
        overhead = (storage + vector + compute + gpu + network) * ovh_pct
        run_team = run_monthly * (1.0 if live else 0.0)
        lic = licences_m
        opex = ((direct + overhead) + run_team + lic) * sc["cost"]
        # benefits
        auto_txn = vol * adopt * auto
        hours_saved = auto_txn * B.get("manual_minutes_per_transaction", 0) / 60
        b_labor = hours_saved * hourly * realisation * sc["benefit"]
        b_err = vol * adopt * ec.get("baseline_error_rate", 0) * ec.get("reduction_pct", 0) * ec.get("cost_per_error_usd", 0) * sc["benefit"]
        b_oth = other_annual / 12 * adopt * sc["benefit"]
        ben = b_labor + b_err + b_oth
        net = ben - opex
        cum += net
        cashflows.append(net)
        if payback_month is None and cum >= 0:
            payback_month = m
        for k, v in dict(llm=llm, ingest=ingest, storage=storage, vector=vector, compute=compute, gpu=gpu, network=network,
                         overhead=overhead, run_team=run_team, licences=lic, benefit_labor=b_labor, benefit_error=b_err,
                         benefit_other=b_oth).items():
            tot[k] += v
        rows.append(dict(month=m, volume=vol * adopt, opex=opex, benefit=ben, cum=cum))

    def window(n: int) -> dict:
        rs = rows[:n]
        opex = sum(r["opex"] for r in rs)
        ben = sum(r["benefit"] for r in rs)
        tco = capex + opex
        return dict(opex=opex, benefit=ben, tco=tco, net=ben - tco, roi=(ben - tco) / tco if tco else 0)

    f = inp["feasibility"]
    F = f["technical"] * .3 + f["data"] * .3 + f["operational"] * .2 + f["regulatory"] * .2
    ps = min(max(F / 10 + sc["ps_delta"], 0.01), 0.99)
    out = {"capex": capex, "capex_breakdown": dict(engineering_incl_contingency=eng_adj, change_mgmt=capex_other, corpus_ingestion=one_time_ingest,
                                                    contingency_pct=contingency, compliance_uplift_pct=comp_uplift),
           "engineering_rows": eng_rows, "feasibility_score": F, "ps": ps,
           "unit_economics": dict(llm_cost_per_call=cost_per_call, llm_cost_per_txn=cost_per_txn_llm),
           "windows": {}, "totals_horizon": tot, "payback_month": payback_month, "rows": rows,
           "assumptions": A.items, "groups": dict(cloud=cloud_group, engineering=eng_group, ops=ops_group)}
    for n in (12, 24, H):
        if n <= H:
            w_ = window(n)
            w_["benefit_risk_adj"] = w_["benefit"] * ps
            w_["r_roi"] = (w_["benefit_risk_adj"] - w_["tco"]) / w_["tco"] if w_["tco"] else 0
            w_["emv"] = ps * (w_["benefit"] - w_["tco"]) - (1 - ps) * capex
            out["windows"][n] = w_
    out["npv"] = sum(cf / (1 + r_m) ** i for i, cf in enumerate(cashflows))
    irr_m = irr(cashflows)
    out["irr_annual"] = (1 + irr_m) ** 12 - 1 if irr_m is not None else None
    steady = rows[min(H, 24) - 1]
    out["steady_state_cost_per_txn"] = steady["opex"] / steady["volume"] if steady["volume"] else None
    # simple payback (guide formula) on 12-month window
    w12 = out["windows"].get(12)
    out["simple_payback_months"] = (w12["tco"] / (w12["benefit"] / 12)) if w12 and w12["benefit"] else None
    # break-even adoption volume: month-24 benefit per txn vs opex per txn
    ben_per_txn = steady["benefit"] / steady["volume"] if steady["volume"] else 0
    out["benefit_per_txn"] = ben_per_txn
    out["assumed_missing_flags"] = [a[0] for a in A.items if "ASK USER" in a[2]]
    return out


def sensitivity(inp: dict, card: dict, base: dict) -> list[dict]:
    tests = [("Volume -20%", dict(volume=0.8)), ("Volume +20%", dict(volume=1.2)),
             ("Benefits -20%", dict(benefit=0.8)), ("Benefits +20%", dict(benefit=1.2)),
             ("Costs +20%", dict(cost=1.2)), ("Costs -20%", dict(cost=0.8))]
    res = []
    for name, s in tests:
        m = build(inp, card, s)
        res.append({"case": name, "npv": m["npv"], "roi_12m": m["windows"][12]["roi"], "payback_month": m["payback_month"]})
    return res


def scenarios(inp: dict, card: dict) -> dict:
    return {
        "Conservative (Ps-15pts, benefits -20%, cost +15%)": build(inp, card, dict(benefit=0.8, cost=1.15, ps_delta=-0.15)),
        "Base": build(inp, card),
        "Aggressive (Ps+10pts, benefits +20%)": build(inp, card, dict(benefit=1.2, ps_delta=0.10)),
    }


# ----------------------------------------------------------------------------- output
def usd(x: float | None) -> str:
    return "n/a" if x is None else f"${x:,.0f}"


def pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x * 100:,.0f}%"


def report(inp: dict, card: dict) -> str:
    base = build(inp, card)
    sc = scenarios(inp, card)
    H = int(inp.get("horizon_months", 36))
    cur = inp.get("currency", "USD")
    L = []
    L.append(f"# Financial Model - {inp.get('project', 'AI project')}  ({cur})\n")
    loc = inp["location"]
    L.append(f"Cloud: **{loc.get('cloud_provider')} / {loc.get('cloud_region')}** (group {base['groups']['cloud']}); LLM: **{loc.get('llm_provider')} / {loc.get('llm_model')}**; "
             f"Engineering: **{loc.get('engineering_location')}** (group {base['groups']['engineering']}); Ops staff: **{loc.get('ops_staff_location')}**.\n")
    L.append("## 1. Capex (one-time build)\n")
    L.append("| Role | FTE | Months | Monthly rate | Cost |\n| :--- | ---: | ---: | ---: | ---: |")
    for r in base["engineering_rows"]:
        L.append(f"| {r['role']} | {r['fte']} | {r['months']} | {usd(r['monthly_rate'])} | {usd(r['cost'])} |")
    cb = base["capex_breakdown"]
    L.append(f"\n| Capex item | Amount |\n| :--- | ---: |\n| Engineering incl. {cb['contingency_pct']:.0%} contingency + {cb['compliance_uplift_pct']:.0%} compliance | {usd(cb['engineering_incl_contingency'])} |\n"
             f"| Change mgmt / training | {usd(cb['change_mgmt'])} |\n| Initial corpus ingestion (OCR + embeddings) | {usd(cb['corpus_ingestion'])} |\n| **Total Capex** | **{usd(base['capex'])}** |\n")
    t = base["totals_horizon"]
    L.append(f"## 2. Opex ({H}-month totals)\n")
    L.append("| Cost line | Total |\n| :--- | ---: |")
    for k, label in [("llm", "LLM inference"), ("ingest", "OCR + embeddings (ongoing)"), ("storage", "Object + relational storage"), ("vector", "Vector DB"),
                     ("compute", "App compute (HA/env adjusted)"), ("gpu", "GPU"), ("network", "Network egress"), ("overhead", "Observability + security + support"),
                     ("run_team", "Run team (MLOps/support)"), ("licences", "Licences & tools")]:
        L.append(f"| {label} | {usd(t[k])} |")
    ue = base["unit_economics"]
    L.append(f"\nLLM cost per call {ue['llm_cost_per_call']:.5f}; per transaction {ue['llm_cost_per_txn']:.5f}. Steady-state all-in run cost per processed transaction (month 24): {base['steady_state_cost_per_txn']:.4f}.\n")
    L.append("## 3. Benefits (horizon totals)\n")
    L.append(f"| Benefit line | Total |\n| :--- | ---: |\n| Labor time saved (x realisation) | {usd(t['benefit_labor'])} |\n| Error / rework reduction | {usd(t['benefit_error'])} |\n| Other (loss avoidance, retention) | {usd(t['benefit_other'])} |\n")
    L.append("## 4. Returns\n")
    L.append(f"Weighted feasibility **{base['feasibility_score']:.1f}/10** -> Ps **{base['ps']:.0%}**\n")
    L.append("| Window | TCO | Benefits | Net | ROI | Risk-adj benefits | r-ROI | EMV |\n| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for n, w_ in base["windows"].items():
        L.append(f"| {n} months | {usd(w_['tco'])} | {usd(w_['benefit'])} | {usd(w_['net'])} | {pct(w_['roi'])} | {usd(w_['benefit_risk_adj'])} | {pct(w_['r_roi'])} | {usd(w_['emv'])} |")
    pb = base["payback_month"]
    sp = base["simple_payback_months"]
    disc = inp.get("discount_rate", card["default_discount_rate"])
    L.append(f"\nNPV @ {disc:.0%}: **{usd(base['npv'])}** | IRR: **{pct(base['irr_annual'])}** | "
             f"Cumulative-cash payback: **{'month ' + str(pb) if pb else 'not within horizon'}** | "
             f"Simple payback (12M TCO / avg monthly benefit): **{f'{sp:.1f} months' if sp else 'n/a'}**\n")
    L.append("## 5. Scenarios\n")
    L.append("| Scenario | Ps | 12M r-ROI | 36M NPV | Payback |\n| :--- | ---: | ---: | ---: | ---: |")
    for name, m in sc.items():
        L.append(f"| {name} | {m['ps']:.0%} | {pct(m['windows'][12]['r_roi'])} | {usd(m['npv'])} | {m['payback_month'] or 'n/a'} |")
    L.append("\n## 6. Sensitivity (one driver at a time)\n")
    L.append("| Case | NPV | 12M ROI | Payback month |\n| :--- | ---: | ---: | ---: |")
    for s in sensitivity(inp, card, base):
        L.append(f"| {s['case']} | {usd(s['npv'])} | {pct(s['roi_12m'])} | {s['payback_month'] or 'n/a'} |")
    cap = base["capex"]
    L.append("\n## 7. Stage-gate capital release (of 12M TCO)\n")
    tco12 = base["windows"][12]["tco"]
    L.append("| Gate | % | Amount |\n| :--- | ---: | ---: |")
    for g, p in [("Gate 0 Discovery", .10), ("Gate 1 Seed/POC", .20), ("Gate 2 Pilot", .40), ("Gate 3 Scale", .30)]:
        L.append(f"| {g} | {p:.0%} | {usd(tco12 * p)} |")
    L.append(f"\nDownside capital used in EMV = Capex {usd(cap)}.\n")
    L.append("## 8. Assumptions register (ASSUMED = not supplied by user)\n")
    L.append("| Item | Value | Source |\n| :--- | :--- | :--- |")
    for n, v, s in base["assumptions"]:
        L.append(f"| {n} | {v} | {s} |")
    flags = base["assumed_missing_flags"]
    if flags:
        L.append(f"\n> WARNING: {len(flags)} location-sensitive input(s) defaulted without user confirmation. Label this report **Indicative - not for funding approval** until confirmed.")
    return "\n".join(L) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", nargs="?")
    ap.add_argument("--rate-card", default=str(DEFAULT_RATE_CARD))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out")
    ap.add_argument("--example", action="store_true")
    a = ap.parse_args()
    if a.example:
        print(json.dumps(EXAMPLE, indent=2))
        return 0
    if not a.input:
        ap.error("INPUT.json required (or use --example)")
    card = json.loads(Path(a.rate_card).read_text(encoding="utf-8"))
    inp = json.loads(Path(a.input).read_text(encoding="utf-8"))
    try:
        if a.json:
            res = build(inp, card)
            res.pop("rows", None)
            txt = json.dumps(res, indent=2, default=str)
        else:
            txt = report(inp, card)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 3
    if a.out:
        Path(a.out).write_text(txt, encoding="utf-8")
    else:
        print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
