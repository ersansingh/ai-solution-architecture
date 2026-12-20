# Enterprise AI Solution Architecture, Agent Skills & MCP Integration

Welcome to the **Enterprise AI Solution Architecture** repository! This repository provides an end-to-end framework, production-grade lab modules, custom AI agent skills, and Model Context Protocol (MCP) server integrations for designing, building, monitoring, and governing enterprise-grade Artificial Intelligence (AI), Machine Learning (ML), Retrieval-Augmented Generation (RAG), and Large Language Model (LLM) platforms.

---

## 🗂️ Mono-repo Layout

```text
apps/<use-case>/          one folder per use case: docs/ (requirements, algorithm, design, strategy, plan); code when implemented
  customer-churn-prediction/, invoice-po-reconciliation/, ai-observability/, idp-insurance-claims/, ...
libs/                     shared libraries (common-<concern>) - add as a second app needs shared code
qe/                       integration / e2e / non-functional / A-B suites per use case
deploy/<use-case>/        that app's deployment assets (Terraform, Helm, compose); shared modules added when needed
build-logic/, settings.gradle.kts, build.gradle.kts, gradlew   Gradle build (auto-discovers apps/*, libs/*, qe/*/*)
pyproject.toml, ruff.toml, mypy.ini, .python-version            uv workspace + shared Python tooling (3.12)
docs/                     training material and requirement samples
.agents/skills/           agent skills that produce each stage's artifacts
```

Each use case moves through: algorithm selection -> system design -> business strategy -> engineering plan -> implementation, all inside its `apps/<use-case>/` folder. See `CLAUDE.md` for build commands.

---

## 🤖 Custom Agent Skills (`.agents/skills/`)

This repository exposes specialized AI skills for AI coding assistants (Gemini CLI, Antigravity IDE, Cursor, Claude):

1. **`ai-algorithm-model-selector`** ([`SKILL.md`](file:///c:/Users/dell/IdeaProjects/ai-solution-architecture/.agents/skills/ai-algorithm-model-selector/SKILL.md)): Analyzes problem statements and outputs standard 15-section algorithm recommendation reports.
2. **`ai-system-design-architect`** ([`SKILL.md`](file:///c:/Users/dell/IdeaProjects/ai-solution-architecture/.agents/skills/ai-system-design-architect/SKILL.md)): Generates complete 10-view enterprise system designs, Terraform IaC, CI/CD YAML, and multi-page `.drawio` XML files.
3. **`ai-business-strategy-roadmap`** ([`SKILL.md`](file:///c:/Users/dell/IdeaProjects/ai-solution-architecture/.agents/skills/ai-business-strategy-roadmap/SKILL.md)): Generates quantitative AI business cases, multi-factor feasibility, risk-adjusted ROI (r-ROI, EMV), and stage-gate funding roadmaps.
4. **`ai-strategy-transformation-governance`** ([`SKILL.md`](file:///c:/Users/dell/IdeaProjects/ai-solution-architecture/.agents/skills/ai-strategy-transformation-governance/SKILL.md)): Guides enterprise Target Operating Models (TOM), AI Capability Maturity Assessments (ACMA), EU AI Act / NAIC Model Risk Management (MRM), ADKAR change management, and 36-month multi-horizon adoption roadmaps.
5. **`ai-ml-observability-architect`** ([`SKILL.md`](file:///c:/Users/dell/IdeaProjects/ai-solution-architecture/.agents/skills/ai-ml-observability-architect/SKILL.md)): Generates multi-cloud OTel Gateway configurations, Observe Inc. OPAL queries, Prometheus alert rules, Grafana dashboards, and Step Functions remediation workflows.

---

## 🔌 Model Context Protocol (MCP) Integration

The repository includes root-level [`mcp.json`](ai-solution-architecture/mcp.json) and editor-level [`.vscode/mcp.json`](ai-solution-architecture/.vscode/mcp.json) configurations for:

- **Draw.io MCP Server** (`@drawio/mcp`): Programmatically renders, views, and modifies architecture diagrams.
- **GitHub MCP Server** (`@modelcontextprotocol/server-github`): Enables GitHub repository searches, pull request reviews, issue management, and code inspection.

### `mcp.json` / `.vscode/mcp.json` Configuration
```json
{
  "$schema": "https://json.schemastore.org/mcp-config.json",
  "mcpServers": {
    "drawio": {
      "command": "npx",
      "args": [
        "-y",
        "@drawio/mcp"
      ],
      "env": {}
    },
    "github": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-github"
      ],
      "env": {
        "GITHUB_PERSONAL_ACCESS_TOKEN": "${env:GITHUB_PERSONAL_ACCESS_TOKEN}"
      }
    }
  }
}
```

> **Security Note**: Environment variable expansion (`"${env:GITHUB_PERSONAL_ACCESS_TOKEN}"`) automatically extracts your token from Windows without hardcoding secret keys into git-tracked files.

---

## 🛠️ Gemini CLI Commands

Use the local `gemini` CLI command in your terminal to launch interactive AI sessions and inspect active MCP servers:

```bash
# Launch interactive Gemini CLI session
gemini

# List configured MCP servers
gemini mcp list

# Add a new MCP server
gemini mcp add github npx -y @modelcontextprotocol/server-github

# Enable or disable an MCP server
gemini mcp enable github
gemini mcp disable github
```

---

## 📂 Repository Directory Structure

```
ai-solution-architecture/
├── .agents/
│   └── skills/
│       ├── ai-algorithm-model-selector/             # Algorithm Selection Skill
│       ├── ai-system-design-architect/         # System Design & Draw.io Skill
│       └── ai-ml-observability-architect/      # Multi-Cloud Observability Skill
├── lab1-ai-algorithm-selection/
│   ├── templates/                             # Problem & Recommendation Templates
│   └── use-cases/                             # 5 Industry Machine Learning Use Cases
├── lab2-ai-system-designs/
│   ├── templates/                             # System Design Templates
│   └── lab2.1 - lab2.6/                       # Enterprise AI Architecture Designs & Diagrams
├── lab5-model-training-serving/
│   └── lab5.1-aws-sagemaker/                  # SageMaker MLOps Pipeline & Sample Data
├── lab6-observability-governance/
│   ├── lab6.1-observability-aws/              # 5-Part AWS Observability Implementation
│   └── lab6.3-enterprise-muti-cloud-ai-observability/ # Multi-Cloud AI Observability Framework
├── templates/
│   ├── cloud_architecture.drawio              # Cloud Architecture Draw.io Template
│   └── ai_rag_pipeline.drawio                 # RAG Pipeline Draw.io Template
├── .vscode/mcp.json                           # Editor MCP Configuration
├── mcp.json                                   # Root MCP Configuration
├── package.json                               # Dependencies (@drawio/mcp)
└── README.MD                                  # Main Documentation Guide
```

---

## 📜 License

MIT License.
