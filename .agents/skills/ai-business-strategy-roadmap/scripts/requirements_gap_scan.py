#!/usr/bin/env python3
"""Scan requirement / problem-statement documents for the parameters needed by the
ai-business-strategy-roadmap financial model and report what is missing.

Usage:
    python requirements_gap_scan.py PATH [PATH ...] [--json] [--addendum FILE]

PATH may be a file or a directory (searched recursively). Supported: .md .txt .rst
.yaml .yml .json .csv .docx (text extracted with the standard library only).

Exit code: 0 = no P0 gaps, 2 = at least one P0 (blocking) parameter is missing.

Detection is deliberately heuristic (keyword + number proximity). Treat "found" as
"a candidate value exists - confirm with the user", and "missing" as "ask the user".
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

TEXT_EXT = {".md", ".markdown", ".txt", ".rst", ".yaml", ".yml", ".json", ".csv"}
NUM = r"\d[\d,\.]*\s*(?:k|m|mn|million|thousand|lakh|crore|gb|tb|mb|kb|%)?"

# id, label, priority, needs_number, regex, question
PARAMS = [
    ("LOC-01", "Cloud provider", "P0", False,
     r"\b(aws|amazon web services|azure|gcp|google cloud|on[- ]?prem(?:ise)?s?|hybrid cloud|multi[- ]?cloud|oci|oracle cloud)\b",
     "Which cloud provider will host this (AWS / Azure / GCP / on-prem / hybrid)?"),
    ("LOC-02", "Cloud region (primary + DR)", "P0", False,
     r"\b(us-(?:east|west)-\d|eu-(?:west|central|north)-\d|ap-(?:south|southeast|northeast)-\d|sa-east-\d|me-\w+-\d|ca-central-\d|"
     r"east ?us ?2?|west ?us ?\d?|north ?europe|west ?europe|central india|south india|uk ?south|"
     r"asia-(?:south|southeast|northeast)\d|europe-west\d|us-central\d)\b",
     "Which cloud region(s) will it run in (primary and DR)?"),
    ("LOC-03", "LLM provider & model tier", "P0", False,
     r"\b(claude|anthropic|bedrock|vertex|openai|gpt-?\d|gemini|llama|mistral|self[- ]?hosted|open[- ]?weights?|sonnet|opus|haiku)\b",
     "Which LLM provider and model (e.g. Claude via Anthropic API / Bedrock / Vertex, or self-hosted)?"),
    ("LOC-04", "Data residency / in-region inference", "P0", False,
     r"\b(data residency|data sovereignty|in[- ]region|stay (?:in|within)|must remain in|cross[- ]border|gdpr|dpdp|local(?:ization|isation))\b",
     "Must prompts/documents stay inside a country or region? Which one?"),
    ("LOC-05", "Engineering delivery location", "P0", False,
     r"\b(onshore|offshore|nearshore|build team|engineering team|delivery (?:team|centre|center)|team (?:is )?(?:based|located)|"
     r"engineers? (?:in|from|based)|developers? (?:in|from|based))\b",
     "Where will the engineering team sit (country/city) and what is the onshore/offshore mix?"),
    ("LOC-06", "Business-user location & loaded labor cost", "P0", False,
     r"\b(loaded (?:cost|rate)|fully[- ]loaded|cost per (?:fte|hour|agent|analyst)|hourly (?:rate|cost)|salary|ctc|per fte|labou?r cost)\b",
     "Where are the staff whose work is automated, and what is their fully loaded hourly/monthly cost?"),
    ("LOC-07", "Reporting currency", "P2", False,
     r"\b(usd|eur|gbp|inr|jpy|aud|sgd|aed|\$|€|£|₹|currency)\b",
     "Which currency should the model report in?"),

    ("NFR-01", "Transaction / request volume (+ peak)", "P0", True,
     r"\b(transactions?|requests?|tickets?|claims?|invoices?|queries|calls|orders?|cases?|applications?|messages?|users?)\b[^.\n]{0,40}\b(per|/|a|each)\s*(day|month|week|year|hour|second|sec|minute)\b|"
     r"\b(per|/)\s*(day|month|year|second)\b|\b(tps|rps|qps|volumes?)\b",
     "How many transactions per day/month today, and what is the peak-to-average ratio?"),
    ("NFR-02", "Volume growth rate", "P1", True,
     r"\b(growth|growing|cagr|year[- ]over[- ]year|yoy|increase[sd]? by|scale to|expected to grow)\b",
     "What annual (or monthly) volume growth do you expect?"),
    ("NFR-03", "Documents per month & average document size", "P0", True,
     r"\b(documents?|pdfs?|files?|pages?|attachments?|page count|avg(?:erage)? (?:doc|document|file) size)\b",
     "How many documents per month, and what are the average pages and MB per document?"),
    ("NFR-04", "Existing corpus size to ingest", "P1", True,
     r"\b(corpus|knowledge base|historical (?:data|documents|records)|backlog|archive|existing (?:documents|data)|\d+\s*(?:gb|tb|pb))\b",
     "How large is the existing corpus to load at launch (GB / document count)?"),
    ("NFR-05", "Tokens / context length per request", "P1", True,
     r"\b(tokens?|context (?:window|length)|prompt (?:size|length)|max[_ ]tokens|words? per)\b",
     "What are typical prompt+context and answer sizes (tokens or words)?"),
    ("NFR-06", "LLM calls per transaction (agent steps)", "P1", False,
     r"\b(agent(?:ic)? (?:steps|loop|workflow)|multi[- ]step|tool calls?|calls? per (?:transaction|request)|retries|chain of)\b",
     "Is each transaction a single LLM call or a multi-step agent workflow?"),
    ("NFR-07", "Storage volume & retention", "P1", True,
     r"\b(retention|retain(?:ed)? for|stored? for|archiv(?:e|al)|storage|audit logs? (?:kept|retained))\b",
     "How long must data and audit logs be retained, and how much storage is expected?"),
    ("NFR-08", "Latency / throughput / concurrency targets", "P1", True,
     r"\b(latency|p9[059]|response time|concurrent|concurrency|throughput|\d+\s*ms\b|sub[- ]?second)\b",
     "What are the p95 latency and peak concurrency/TPS requirements?"),
    ("NFR-09", "Availability SLA / DR (RTO, RPO)", "P1", True,
     r"\b(sla|uptime|availability|rto|rpo|disaster recovery|multi[- ]az|multi[- ]region|99\.\d+%?)\b",
     "What availability (99.5 / 99.9 / 99.99%) and DR objectives (RTO/RPO) are required?"),
    ("NFR-10", "Environments (dev/test/stage/prod)", "P2", False,
     r"\b(dev(?:elopment)?|staging|stage|uat|qa|test) (?:environment|env)s?\b|\benvironments?\b",
     "How many non-production environments are needed?"),
    ("NFR-11", "Human-in-the-loop share", "P1", False,
     r"\b(human[- ]in[- ]the[- ]loop|hitl|manual review|human review|escalat\w+|approval)\b",
     "What share of outputs must go to human review?"),
    ("NFR-12", "Languages & modalities", "P2", False,
     r"\b(multi[- ]?lingual|languages?|ocr|scanned|image|audio|voice|multimodal|handwritten)\b",
     "Which languages and file types (scanned PDFs, images, audio) must be supported?"),

    ("BIZ-01", "Current handling effort per transaction", "P0", True,
     r"\b(\d+(?:\.\d+)?\s*(?:minutes?|mins?|hours?|hrs?)\b|aht|handling time|turnaround|tat|processing time|cycle time)\b",
     "How long does one transaction take a person today (minutes)?"),
    ("BIZ-02", "Current FTE count / team size", "P0", True,
     r"\b(\d+\s*(?:fte|analysts?|agents?|staff|employees|reviewers?|operators?|people|headcount)|fte|headcount)\b",
     "How many FTEs currently do this work?"),
    ("BIZ-03", "Target automation / STP rate", "P1", True,
     r"\b(stp|straight[- ]through|automation rate|automate[sd]? \d+|\d+\s*%\s*(?:automat|auto[- ]?resol|deflect))\b",
     "What share of transactions should be fully automated?"),
    ("BIZ-04", "Error / rework / penalty cost", "P1", True,
     r"\b(error rate|rework|penalt(?:y|ies)|chargebacks?|write[- ]?offs?|losses|fines?|cost of errors?|false positives?)\b",
     "What is the current error rate and cost per error?"),
    ("BIZ-05", "Revenue or loss at stake", "P1", True,
     r"\b(annual (?:loss|revenue|savings)|revenue (?:at risk|uplift)|churn|fraud loss(?:es)?|leakage|\$\s?\d)\b",
     "What annual loss or revenue does the system influence?"),
    ("BIZ-06", "Benefit realisation (redeploy vs. reduce)", "P1", False,
     r"\b(redeploy|reallocat\w+|headcount reduction|reduce (?:headcount|staff)|attrition|avoid hiring|hiring avoidance|capacity)\b",
     "Is saved time cash savings (fewer hires/contractors) or redeployed capacity?"),
    ("BIZ-07", "Budget ceiling / hurdle rate", "P2", True,
     r"\b(budget|hurdle rate|discount rate|wacc|irr|capex|opex|funding)\b",
     "What is the budget ceiling and company hurdle/discount rate?"),

    ("DEL-01", "Go-live date / timeline / team size", "P1", False,
     r"\b(go[- ]live|launch (?:date|by)|deadline|timeline|q[1-4]\s*20\d\d|within \d+ (?:months?|weeks?)|by (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*)\b",
     "What is the target go-live date and available team size?"),
    ("DEL-02", "Compliance regime", "P1", False,
     r"\b(gdpr|hipaa|pci[- ]?dss|soc ?2|iso ?27001|dpdp|rbi|fedramp|eu ai act|sox|ccpa|compliance|regulat\w+)\b",
     "Which regulations/certifications apply?"),
    ("DEL-03", "Integration landscape", "P1", False,
     r"\b(integrat\w+|erp|crm|sap|salesforce|servicenow|workday|core banking|ehr|epic|api gateway|legacy)\b",
     "How many existing systems must be integrated, and which?"),
    ("DEL-04", "Discounts / existing licences / reserved capacity", "P2", False,
     r"\b(enterprise agreement|committed[- ]use|reserved (?:instances?|capacity)|savings plan|existing licen[cs]es?|volume discount|provisioned throughput)\b",
     "Any committed-spend discount, existing licences or reserved capacity?"),
    ("DEL-05", "Reusable existing platform", "P2", False,
     r"\b(existing (?:platform|data lake|kubernetes|k8s|mlops|warehouse)|reuse|shared platform|data lakehouse|snowflake|databricks)\b",
     "What existing platform components can be reused?"),
]


def read_docx(path: Path) -> str:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml")
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    root = ET.fromstring(xml)
    paras = []
    for p in root.iter("{%s}p" % ns["w"]):
        paras.append("".join(t.text or "" for t in p.iter("{%s}t" % ns["w"])))
    return "\n".join(paras)


def load_docs(paths: list[str]) -> dict[str, str]:
    docs: dict[str, str] = {}
    files: list[Path] = []
    for raw in paths:
        p = Path(raw)
        if p.is_dir():
            files += [f for f in p.rglob("*") if f.is_file() and ".git" not in f.parts and "node_modules" not in f.parts]
        elif p.is_file():
            files.append(p)
        else:
            print(f"warning: {raw} not found", file=sys.stderr)
    for f in files:
        ext = f.suffix.lower()
        try:
            if ext in TEXT_EXT:
                docs[str(f)] = f.read_text(encoding="utf-8", errors="replace")
            elif ext == ".docx":
                docs[str(f)] = read_docx(f)
        except Exception as e:  # noqa: BLE001 - report and continue
            print(f"warning: cannot read {f}: {e}", file=sys.stderr)
    return docs


def scan(docs: dict[str, str]) -> list[dict]:
    results = []
    num_re = re.compile(NUM, re.I)
    for pid, label, prio, needs_num, pattern, question in PARAMS:
        rx = re.compile(pattern, re.I)
        evidence = []
        for name, text in docs.items():
            for lineno, line in enumerate(text.splitlines(), 1):
                m = rx.search(line)
                if not m:
                    continue
                if needs_num and not re.search(r"\d", line):
                    continue
                evidence.append({"file": name, "line": lineno, "text": line.strip()[:160]})
                if len(evidence) >= 3:
                    break
            if len(evidence) >= 3:
                break
        results.append({
            "id": pid, "label": label, "priority": prio, "status": "found" if evidence else "missing",
            "question": question, "evidence": evidence,
        })
    return results


def render_md(results: list[dict], docs: dict[str, str]) -> str:
    out = ["# Requirements Gap Scan", "", f"Scanned {len(docs)} document(s).", ""]
    missing = [r for r in results if r["status"] == "missing"]
    p0 = [r for r in missing if r["priority"] == "P0"]
    out.append(f"**Found:** {len(results) - len(missing)} / {len(results)}  |  **Missing P0 (blocking):** {len(p0)}  |  "
               f"**Missing P1:** {sum(r['priority'] == 'P1' for r in missing)}  |  **Missing P2:** {sum(r['priority'] == 'P2' for r in missing)}")
    out.append("")
    out += ["## Missing - ask the user (P0 first)", "", "| ID | Priority | Parameter | Question |", "| :-- | :-: | :-- | :-- |"]
    for r in sorted(missing, key=lambda x: (x["priority"], x["id"])):
        out.append(f"| {r['id']} | {r['priority']} | {r['label']} | {r['question']} |")
    out += ["", "## Candidate values found - confirm with the user", "", "| ID | Parameter | Evidence |", "| :-- | :-- | :-- |"]
    for r in results:
        if r["status"] == "found":
            ev = "<br>".join(f"`{Path(e['file']).name}:{e['line']}` {e['text']}".replace("|", "\\|") for e in r["evidence"])
            out.append(f"| {r['id']} | {r['label']} | {ev} |")
    return "\n".join(out) + "\n"


def render_addendum(results: list[dict]) -> str:
    """A fill-in section the user can paste into their requirements document."""
    out = ["## Financial Modeling Parameters (added for business-case costing)", "",
           "> Fill every `TBD`. Engineer, cloud and LLM costs are location-sensitive.", ""]
    groups = {"LOC": "Location & Provider", "NFR": "Workload & Non-Functional Requirements",
              "BIZ": "Business Baseline", "DEL": "Delivery & Compliance"}
    for key, title in groups.items():
        out += [f"### {title}", "", "| ID | Parameter | Value | Source / Owner |", "| :-- | :-- | :-- | :-- |"]
        for r in results:
            if r["id"].startswith(key):
                val = "TBD" if r["status"] == "missing" else "(confirm) " + (r["evidence"][0]["text"][:60].replace("|", "/") if r["evidence"] else "")
                out.append(f"| {r['id']} | {r['label']} ({r['priority']}) | {val} | |")
        out.append("")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of markdown")
    ap.add_argument("--addendum", metavar="FILE", help="write a fill-in requirements addendum to FILE")
    args = ap.parse_args()

    docs = load_docs(args.paths)
    if not docs:
        print("No readable documents found. Every parameter is missing - ask the user for all P0 items.", file=sys.stderr)
    results = scan(docs)
    print(json.dumps(results, indent=2) if args.json else render_md(results, docs))
    if args.addendum:
        Path(args.addendum).write_text(render_addendum(results), encoding="utf-8")
        print(f"addendum written to {args.addendum}", file=sys.stderr)
    return 2 if any(r["status"] == "missing" and r["priority"] == "P0" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
