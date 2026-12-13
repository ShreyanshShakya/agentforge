# AgentForge — Local Multi-Agent Software Engineering System

> A local-first, multi-agent coding pipeline that plans software projects, generates files, validates execution, repairs failures, and coordinates specialized agents using Ollama.

<p align="left">
  <img src="https://img.shields.io/badge/Runtime-Ollama%20Local-111827" alt="Ollama local runtime"/>
  <img src="https://img.shields.io/badge/Language-Python-3776AB?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Agents-Multi--Agent-6C5CE7" alt="Multi-agent"/>
  <img src="https://img.shields.io/badge/Deployment-Docker-2496ED?logo=docker&logoColor=white" alt="Docker"/>
</p>

## Project at a glance

## Project scope and validation boundaries

- The standard workflow is a structured, multi-agent generation pipeline; autonomous goal execution is a separate opt-in mode enabled with `--autonomous`.
- The core generation repair path performs Python-specific syntax, import, and pytest checks. Do not assume the same validation depth for JavaScript, TypeScript, Go, Rust, Java, or C# projects.
- Dependency installation, generated-project startup checks, and FastAPI/Flask endpoint probes run only when `--integration` is enabled.
- AgentForge orchestrates local model calls through Ollama. Output quality depends on the selected model and still requires human review.
- The optional team memory server is configured with authentication disabled by default. Do not expose it to an untrusted network without configuring and verifying authentication and deployment security.


| Area | Implementation |
|---|---|
| Orchestration | Specialized planning, analysis, architecture, coding, critique, and validation agents |
| Model runtime | Local Ollama models, selectable at runtime |
| Generation | Dependency-aware and parallel file generation |
| Quality loop | Compilation, import, test, API, and runtime validation with repair |
| Memory | Persistent repair memory and semantic project memory |
| Interfaces | CLI and monitoring web UI |
| Deployment | Docker and Docker Compose |

## ⭐ Highlights

- **Fully local multi-agent software engineering system**
- **Generates complete project structures from natural language requirements**
- **Self-healing pipeline with automated code repair**
- **Compilation, import, and test validation loops**
- **Local execution using Ollama — choose any model at runtime**
- **Context-aware file generation using dependency graphs**
- **Parallel file generation** with wave-based dependency scheduling
- **Persistent repair memory** across runs
- **Agent output caching** for rapid iteration, with `--no-cache` / `--clear-cache` flags
- **Docker + AWS deployable** out of the box
- **Runtime integration testing** — runs generated projects and validates they start cleanly
- **API endpoint validation** — auto-discovers and hits FastAPI/Flask routes, asserts HTTP 2xx
- **Dependency resolution** — installs `requirements.txt` into an isolated venv before tests
- **🆕 Autonomous agent** — continuous goal-driven operation with self-decomposition
- **🆕 Multi-language support** — Python, JavaScript, TypeScript, Go, Rust, Java, C#
- **🆕 Long-term project memory** — vector embeddings with semantic search across runs

AgentForge provides two distinct workflows: a structured project-generation pipeline and an opt-in autonomous goal loop. The structured pipeline uses specialized agents to analyze requirements, design an architecture, plan files, and generate code. For Python files, it can run syntax, import, and pytest checks and send failures through a bounded repair loop. Runtime startup and API endpoint checks are a separate opt-in integration phase (`--integration`). These checks do not guarantee that generated projects are secure, correct, or production-ready; review and test generated code before use.

---

## 🛠️ Example

**Input:**
```bash
python main.py "Build a FastAPI Todo API with JWT authentication."
```

**Generated Output:**
```
output/project/
├── requirements.txt
├── app/main.py
├── app/auth/
│   └── routers/login.py
├── app/todos/
│   └── routers/v1/todos.py
└── tests/
    ├── test_login.py
    └── test_todos.py
```

---

## 🚀 Quick Start

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run with default models

```bash
python main.py "Build a FastAPI Todo API with JWT auth"
```

### Choose your models

```bash
python main.py "Build a FastAPI Todo API" \
  --planner-model qwen2.5:7b \
  --coder-model   qwen2.5-coder:14b
```

### List available models

```bash
python main.py --list-models
```

### Other options

```bash
# Skip cache — force fresh LLM calls
python main.py "..." --no-cache

# Wipe all cached outputs then run
python main.py "..." --clear-cache

# Control parallelism
python main.py "..." --workers 4

# Write output to a custom directory
python main.py "..." --output-dir /path/to/my/output

# Adjust log verbosity
python main.py "..." --log-level DEBUG
```

### 🆕 v1.0: Autonomous Mode

Run continuously, decomposing high-level goals into tasks and executing them:

```bash
# Autonomous mode with initial goal
python main.py --autonomous "Build and maintain a REST API with auth" --max-iterations 50

# With custom project ID for memory isolation
python main.py --autonomous "Build a TODO app" --project-id my-todo-app --max-iterations 100
```

### 🆕 v1.0: Multi-Language Support

Generate projects in any supported language (auto-detected or explicit):

```bash
# Explicit language
python main.py --language go "Create a Go HTTP server"
python main.py --language typescript "Build a React dashboard"
python main.py --language rust "Create a CLI tool"
python main.py --language java "Build a Spring Boot REST API"
python main.py --language csharp "Create a .NET Web API"
python main.py --language javascript "Build a Node.js Express server"

# Polyglot: multi-language project (e.g. frontend + backend)
python main.py --polyglot --language typescript "Build a full-stack app with React frontend and Go backend"

# List supported languages
python main.py --list-languages
```

### 🆕 v1.0: Long-Term Memory

Persist and query project knowledge across runs:

```bash
# Show memory stats
python main.py --memory-stats --project-id my-project

# Export memory for backup/sharing
python main.py --memory-export backup.json --project-id my-project

# Import memory into new project
python main.py --memory-import backup.json --project-id new-project

# Clear memory
python main.py --memory-clear --project-id my-project
```

---

## 🐳 Docker / AWS Deployment

A full Docker Compose setup ships with the project. It runs Ollama and AgentForge as two containers, wired together automatically. The Docker image includes all language runtimes (Node.js, Go, Rust, Java, .NET) for multi-language support.

### Run locally with Docker Compose

```bash
# Standard pipeline (default: FastAPI Hello World)
export AGENTFORGE_TASK="Build a REST API."
export AGENTFORGE_PLANNER_MODEL="qwen2.5:3b"
export AGENTFORGE_CODER_MODEL="qwen2.5-coder:7b"

docker compose up --build
```

### 🆕 v1.0: Docker with Autonomous Mode

```bash
# Autonomous agent
export AGENTFORGE_AUTONOMOUS=true
export AGENTFORGE_TASK="Build and maintain a REST API"
export AGENTFORGE_MAX_ITERATIONS=50
export AGENTFORGE_PROJECT_ID=my-api-project

docker compose up --build
```

### 🆕 v1.0: Docker with Multi-Language

```bash
# Go project
export AGENTFORGE_TASK="Create a Go HTTP server with JSON API"
export AGENTFORGE_LANGUAGE=go

docker compose up --build

# TypeScript project
export AGENTFORGE_TASK="Build a React dashboard with TypeScript"
export AGENTFORGE_LANGUAGE=typescript

docker compose up --build

# Polyglot (multi-language) project
export AGENTFORGE_POLYGLOT=true
export AGENTFORGE_LANGUAGE=typescript
export AGENTFORGE_TASK="Build a full-stack app with React frontend and Go backend"

docker compose up --build
```

### 🆕 v1.0: Docker with Integration Testing

```bash
export AGENTFORGE_INTEGRATION=true
export AGENTFORGE_TASK="Build a FastAPI Todo API with JWT auth"

docker compose up --build
```

Generated files appear in `./output/project/` on the host (volume-mounted).

---

## 🆕 v1.1: Web UI, Git Integration & Team Memory

### 🌐 Web UI Dashboard

Real-time monitoring interface for autonomous agent progress:

```bash
# Start all services (includes Web UI at http://localhost:8080)
docker compose up --build

# Or run Web UI standalone
python -m uvicorn webui.main:app --host 0.0.0.0 --port 8080
```

**Features:**
- **Live agent status** — iterations, goals, tasks, memory stats
- **Real-time logs** — WebSocket stream of agent activity
- **Goal/Task management** — add goals, view progress, inspect task details
- **File browser** — explore generated project files with syntax highlighting
- **Memory explorer** — search and view project memory entries
- **One-click controls** — start/stop agent, add goals, refresh files

<!-- Add a real Web UI screenshot here when a current dashboard capture is available. -->

### 🔧 Git Integration

Automatic commit/push of generated code:

```python
from utils.git_integration import auto_commit_generated, GitIntegration, GitConfig

# Simple one-liner
success, msg = auto_commit_generated(
    message="feat: add user authentication",
    push=True,
    repo_url="git@github.com:user/repo.git"
)

# Or use the full API for autonomous agent callbacks
git = GitIntegration(project_dir, GitConfig(
    repo_url="git@github.com:user/repo.git",
    branch="main",
    auto_push=True
))

callbacks = GitAgentCallbacks(git, commit_on_goal=True, commit_on_iteration=5)
# Attach to autonomous agent...
```

**Features:**
- Auto-commit on goal completion
- Periodic commits during long-running autonomous sessions
- Configurable commit messages with templates
- SSH key support for private repos
- Branch management (create, checkout, merge)
- Diff viewing and conflict detection

### 🧠 Team Memory Server

### Security note

The memory server's current settings default to `enable_auth=False` and a placeholder secret key. Treat the service as a local/development component unless you have explicitly configured authentication, replaced secrets, restricted network access, and reviewed the deployment. The example Compose configuration publishes service ports; do not expose the memory server publicly in its default configuration.


Centralized memory sharing across team members and CI/CD pipelines:

```bash
# Start memory server (runs on port 8081)
docker compose up memory-server

# Or standalone
python -m uvicorn memory_server.main:app --host 0.0.0.0 --port 8081
```

**REST API:**
```bash
# Create memory entry
curl -X POST http://localhost:8081/api/projects/my-project/entries \
  -H "Content-Type: application/json" \
  -d '{"category": "decision", "content": "Use PostgreSQL for persistence", "metadata": {"author": "alice"}}'

# Search memories
curl -X POST http://localhost:8081/api/projects/my-project/search \
  -H "Content-Type: application/json" \
  -d '{"query": "database decision", "top_k": 5}'

# Sync from local (for offline-first clients)
curl -X POST http://localhost:8081/api/projects/my-project/sync \
  -H "Content-Type: application/json" \
  -d '{"entries": [...], "project_id": "my-project"}'
```

**WebSocket Real-time Sync:**
```javascript
const ws = new WebSocket('ws://localhost:8081/ws/my-project');
ws.onmessage = (event) => {
  const msg = JSON.parse(event.data);
  if (msg.type === 'entry_created') {
    console.log('New memory:', msg.entry);
  }
};
```

**Features:**
- Multi-project isolation
- Vector embedding search (nomic-embed-text via Ollama)
- Real-time WebSocket subscriptions
- Conflict detection & resolution for distributed sync
- Offline-first sync protocol
- Role-based access control (planned)

### 🐳 v1.1: Full Docker Compose Stack

```bash
# Start everything: Ollama + AgentForge + Web UI + Memory Server
docker compose up --build

# Services:
# - http://localhost:11434  — Ollama API
# - http://localhost:8080   — Web UI Dashboard
# - http://localhost:8081   — Memory Server API
# - AgentForge runs as batch job
```

**Environment Variables:**
```bash
# Web UI
AGENTFORGE_WEBUI_PORT=8080

# Memory Server
AGENTFORGE_MEMORY_SERVER_PORT=8081
AGENTFORGE_MEMORY_SERVER_DATA_DIR=/app/memory_data

# Git (for auto-commit)
AGENTFORGE_GIT_REPO_URL=git@github.com:user/repo.git
AGENTFORGE_GIT_BRANCH=main
AGENTFORGE_GIT_AUTO_PUSH=true
```

### Deploy to AWS EC2 (v1.1)

```bash
# The deploy.sh script now syncs all v1.1 services
bash deploy.sh "Build a full-stack app with React and Go"
```

The EC2 instance will run all four containers (ollama, agentforge, webui, memory-server) with persistent volumes for outputs and memory data.

See `infra/user-data.sh` for the EC2 bootstrap script (installs Docker, sets up the project).

Use `deploy.sh` to sync local code changes and re-run on an existing instance:

```bash
bash deploy.sh "Build a REST API with authentication"
```

---

## 🏗️ System Architecture

AgentForge is a local-first software engineering system built around two execution modes: a **structured generation pipeline** and an **autonomous goal loop**. Both use specialized agents backed by Ollama and share project output, validation utilities and persistent memory.

### 1. Structured generation pipeline

```mermaid
flowchart TD
  USER["Natural-language project request"] --> CLI["CLI / configuration"]
  CLI --> ANALYST["Analyst\nrequirements"]
  ANALYST --> ARCH["Architect\nsystem design"]
  ARCH --> CRITIC["Critic\nsecurity + design review"]
  CRITIC --> PLAN["Planner\nimplementation roadmap"]
  PLAN --> CONS["Consensus\nconsolidated specification"]
  CONS --> SPEC[("specification.md")]
  CONS --> FP["File Planner"]
  FP --> FJSON[("file_plan.json\nfiles + dependencies")]
  FJSON --> WAVE["Dependency-wave scheduler"]
  WAVE --> CODER["Parallel Coder agents"]
  CODER --> COMPILE{"Python syntax check"}
  COMPILE -->|Fail| FIX["Fixer agent"]
  COMPILE -->|Pass| IMPORT["Import Validator"]
  IMPORT -->|Fail| FIX
  IMPORT -->|Pass| TG["Test Generator"]
  TG --> TESTSYNTAX["Test syntax validation"]
  TESTSYNTAX --> PYTEST["Pytest execution"]
  PYTEST -->|Fail| FIX
  PYTEST -->|Pass| OUTPUT[("output/project/\nvalidated files")]
  FIX -->|Retry up to configured limit| COMPILE
  OUTPUT --> OPT{"--integration enabled?"}
  OPT -->|Yes| DEPS["Dependency resolution"]
  DEPS --> RUN["Runtime smoke test"]
  RUN --> API["FastAPI / Flask endpoint checks"]
  OPT -->|No| DONE["Generation summary"]
  API --> DONE
  OUTPUT --> DONE
```

**Design phase:** Analyst, Architect, Critic and Planner run sequentially. Consensus consolidates their outputs into a specification. The File Planner converts that specification into a dependency-aware JSON file plan. The polyglot planner can be selected for multi-language projects.

**Generation phase:** Files with satisfied dependencies are grouped into waves and generated concurrently using a `ThreadPoolExecutor`. Python files pass through syntax compilation, import validation, generated-test syntax validation and pytest. Failed files enter a bounded Fixer loop; repair history is persisted so later attempts can avoid repeating known failures.

**Optional integration phase:** `--integration` enables dependency installation into an isolated environment, a runtime startup check and automatic FastAPI/Flask endpoint validation. This phase is opt-in; it is not run by the standard pipeline unless requested.

### 2. File validation and self-healing loop

```mermaid
sequenceDiagram
  participant C as Coder
  participant CP as Python Compiler
  participant IV as Import Validator
  participant TG as Test Generator
  participant TS as Test Syntax Check
  participant PT as Pytest
  participant F as Fixer
  participant RH as Repair History

  C->>CP: Generate and write source file
  CP-->>C: Syntax result
  alt Syntax error
    CP->>F: Error + current source
  else Syntax valid
    CP->>IV: Validate imports
    alt Imports invalid
      IV->>F: Import diagnostics
    else Imports valid
      IV->>TG: Request unit tests if missing
      TG->>TS: Write generated tests
      TS-->>TG: Compile-check (regenerate up to 3 times)
      TS->>PT: Execute pytest
      alt Tests fail
        PT->>F: Failure output
        F->>RH: Persist repair context
        RH-->>F: Previous failed attempts
      else Tests pass
        PT-->>C: File accepted
      end
    end
  end
  F->>CP: Repaired source (bounded retries)
```

The per-file pipeline applies to Python source files. Non-Python files currently bypass this Python-specific compile/import/pytest validation path; language-specific runtime support is handled through the language utilities and optional integration mechanisms.

### 3. Autonomous goal-driven mode

Autonomous mode is a separate execution path, enabled with `--autonomous`. It maintains prioritized goals and tasks, selects a registered specialist agent for each task, retrieves relevant project memory, and iterates until the stop condition or iteration limit.

```mermaid
flowchart TD
  GOAL["User goal"] --> QUEUE["Prioritized goal queue"]
  QUEUE --> DECOMP["Planner decomposes goal into tasks"]
  DECOMP --> TQ["Task queue"]
  TQ --> SELECT["Select next pending task"]
  SELECT --> AGENT["Dispatch to registered specialist agent"]
  MEM[("Project memory")] --> CONTEXT["Retrieve relevant context"]
  CONTEXT --> AGENT
  AGENT --> RESULT["Execute task"]
  RESULT --> STATUS{"Task result"}
  STATUS -->|Success| LEARN["Store decisions / patterns"]
  STATUS -->|Failure| ERR["Record error / repair knowledge"]
  LEARN --> CHECK["Update goal + iteration state"]
  ERR --> CHECK
  CHECK --> MORE{"Pending tasks / goals?"}
  MORE -->|Yes| SELECT
  MORE -->|No, idle threshold reached| PROPOSE["Analyst proposes follow-up goals"]
  PROPOSE --> QUEUE
  MORE -->|Stop / max iterations| SUMMARY["Execution summary"]
```

The autonomous loop has its own task execution and goal lifecycle. It should not be confused with the structured pipeline's dependency-wave file generator. Autonomous mode uses the registered agents directly and can propose follow-up goals when idle.

### 4. Local model runtime, memory and interfaces

```mermaid
flowchart LR
  subgraph APP["AgentForge application"]
    CLI["CLI / pipeline"]
    AUTO["Autonomous agent"]
    WEB["Web UI · FastAPI"]
    CLI --> AGENTS["Specialized agents"]
    AUTO --> AGENTS
    WEB --> AUTO
    AUTO <--> LOCALMEM[("Local project memory\nJSONL + embeddings")]
  end
  AGENTS <-->|"local inference"| OLLAMA["Ollama runtime"]
  OLLAMA --- MODELS["Planner / coder / embedding models"]
  WEB <-->|"WebSocket status updates"| BROWSER["Browser dashboard"]
  WEB <-->|"HTTP / WebSocket"| MS["Optional team memory server"]
  MS <--> TEAMMEM[("Shared project memory\nJSONL files")]
  DOCKER["Docker Compose"] -. "runs services" .-> OLLAMA
  DOCKER -.-> WEB
  DOCKER -.-> MS
  DOCKER -.-> APP
```

| Component | Responsibility |
|---|---|
| Ollama | Local inference for planner, coder and embedding models |
| CLI pipeline | Structured design, file planning, generation and validation |
| Autonomous agent | Goal/task queues, specialist dispatch and iterative execution |
| Local project memory | Project-scoped JSONL entries with Ollama embeddings and keyword fallback |
| Web UI | FastAPI dashboard, agent controls and WebSocket status broadcasts |
| Team memory server | Optional separate FastAPI service for shared project memory and WebSocket synchronization |
| Docker Compose | Runs Ollama, AgentForge batch job, Web UI and memory server as separate services |

The Web UI and memory server are separate services. The team memory server is an optional shared-memory service; the local autonomous agent's own project memory remains a distinct store. The README's Docker Compose stack starts the batch pipeline, dashboard and memory server alongside Ollama.

### 5. Execution and persistence boundaries

- **LLM calls:** handled through the Ollama-backed agent layer; planner and coder models can be selected independently.
- **Agent output cache:** stores reusable model responses unless cache reads are disabled.
- **Generated artifacts:** specification, file plan, generated project and error logs are written beneath the configured output directory.
- **Repair history:** persisted per generated file under the repair-history directory.
- **Long-term memory:** project-scoped entries are stored locally with optional vector embeddings; the separate memory server stores shared project entries.
- **Execution checks:** generated code is compiled and tested through subprocesses with configured timeouts. Optional integration tests execute the generated entry point and probe discovered API routes.


## 🧠 LLM Engine

Powered entirely locally via **Ollama**. Any model available in your Ollama installation can be used.

**Default models:**
- Planner agents (design phase): `qwen2.5:3b`
- Coder agents (generation phase): `qwen2.5-coder:7b`

**Override at runtime:**
```bash
python main.py "..." --planner-model llama3.1:8b --coder-model deepseek-coder:6.7b
```

Built-in model list (`--list-models`):
```
qwen2.5:3b          qwen2.5:7b          qwen2.5:14b
qwen2.5-coder:7b    qwen2.5-coder:14b   llama3.1:8b
llama3.2:3b         mistral:7b          deepseek-coder:6.7b
codellama:7b        gemma2:9b
```

Add any Ollama model name directly — the list is a suggestion, not a constraint.

---

## ⚙️ Configuration

All settings live in `config.py`. Key tunables:

| Setting | Default | Description |
|---|---|---|
| `DEFAULT_PLANNER_MODEL` | `qwen2.5:3b` | Model for design-phase agents |
| `DEFAULT_CODER_MODEL` | `qwen2.5-coder:7b` | Model for code-generation agents |
| `MAX_RETRIES` | `3` | Fixer retry attempts per file |
| `MAX_WORKERS` | `4` | Parallel file-generation threads |
| `SUBPROCESS_TIMEOUT` | `60` | Seconds before a test subprocess is killed |
| `OUTPUT_DIR` | `./output` | Root output directory |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

### 🆕 v1.0 Configuration

| Setting | Default | Description |
|---|---|---|
| `AUTONOMOUS_MAX_ITERATIONS` | `50` | Max autonomous loop iterations |
| `AUTONOMOUS_GOAL_TIMEOUT` | `300` | Goal timeout in seconds |
| `AUTONOMOUS_IDLE_THRESHOLD` | `3` | Idle cycles before proposing new goals |
| `SUPPORTED_LANGUAGES` | 7 langs | Python, JS, TS, Go, Rust, Java, C# |
| `DEFAULT_LANGUAGE` | `python` | Default language for generation |
| `MEMORY_DIR` | `./output/memory` | Memory persistence directory |
| `MEMORY_EMBEDDINGS_MODEL` | `nomic-embed-text` | Ollama embedding model |
| `MEMORY_MAX_ENTRIES` | `10000` | Max memory entries per project |
| `MEMORY_SIMILARITY_THRESHOLD` | `0.75` | Min cosine similarity for recall |
| `MEMORY_TTL_DAYS` | `90` | Entry time-to-live |

---

## 🆕 v1.0: Autonomous Software Engineering Agent

The `AutonomousAgent` runs a continuous loop that:
1. **Decomposes goals** into executable tasks using the Planner agent
2. **Executes tasks** with appropriate specialized agents (coder, tester, etc.)
3. **Learns from results** — stores successful patterns and error fixes in memory
4. **Proposes new goals** when idle (technical debt, missing tests, documentation)
5. **Persists state** across iterations for resumable operation

**Architecture:**
```
Goal Queue → Decompose → Task Queue → Execute → Validate → Learn → Repeat
                    ↓                              ↑
              Memory Store ←←←←←←←←←←←←←←←←←←←←←←←←←
```

**Key features:**
- Priority-based goal scheduling
- Persistent repair memory (prevents repeating failed fixes)
- Cross-run learning via vector embeddings
- Configurable iteration limits and timeouts
- Callbacks for monitoring progress

---

## 🆕 v1.0: Multi-Language Support

Language-aware planning utilities are configured for seven languages. The `--language` and `--polyglot` options help select language-specific project layouts and generation prompts. Validation coverage is not equivalent across languages: the main file-generation repair pipeline's syntax/import/pytest checks are Python-specific, and the repository does not establish equivalent end-to-end test automation for every listed language.

| Language | Extensions | Test Framework | Package Manager | Config Files |
|---|---|---|---|---|
| **Python** | `.py` | pytest | pip | `requirements.txt`, `pyproject.toml` |
| **JavaScript** | `.js`, `.jsx`, `.mjs` | jest | npm | `package.json` |
| **TypeScript** | `.ts`, `.tsx` | jest | npm | `package.json`, `tsconfig.json` |
| **Go** | `.go` | go test | go mod | `go.mod`, `go.sum` |
| **Rust** | `.rs` | cargo test | cargo | `Cargo.toml` |
| **Java** | `.java` | junit | maven/gradle | `pom.xml`, `build.gradle` |
| **C#** | `.cs` | dotnet test | nuget | `*.csproj`, `*.sln` |

**Auto-detection** checks for project configuration files and file extensions. Detection and language-specific planning should not be interpreted as proof of full build, test, or runtime validation for every language.

**Polyglot File Planner** generates correct project structure per language:
- Proper directory layouts (e.g., `cmd/` for Go, `src/main/java/` for Java)
- Language-specific config files
- Correct test file naming conventions (`test_*.py`, `*_test.go`, `*.test.ts`)
- Dependency-aware file ordering

---

## 🆕 v1.0: Long-Term Project Memory

Vector-embedding-based memory store for cross-run learning:

**Memory Categories:**
- `decision` — Architecture/design decisions with rationale
- `code_pattern` — Reusable code snippets per language
- `error_fix` — Errors and their successful fixes
- `architecture` — System architecture records
- `requirement` — Project requirements with priority

**How it works:**
1. On each run, relevant memories are retrieved via semantic search (cosine similarity)
2. Context is injected into agent prompts for informed generation
3. Successful patterns and fixes are stored automatically
4. Memories persist in `output/memory/<project_id>.jsonl` with embeddings
5. Export/import for backup and team sharing

**Embedding model:** `nomic-embed-text` (via Ollama) — runs locally, no API keys needed.

---

## 📁 Project Structure

```
agentforge/
├── main.py                   # CLI entry point (argparse)
├── config.py                 # All settings and path definitions
├── requirements.txt
│
├── agents/
│   ├── base_agent.py         # BaseAgent: Ollama calls, MD5 caching, use_cache flag
│   ├── analyst.py
│   ├── architect.py
│   ├── critic.py
│   ├── planner.py
│   ├── consensus.py
│   ├── file_planner.py       # Original Python-only file planner
│   ├── coder.py
│   ├── fixer.py
│   ├── import_validator.py
│   ├── test_generator.py
│   ├── dependency_agent.py   # v0.7: installs requirements.txt into .venv
│   ├── validator.py
│   ├── autonomous_agent.py   # 🆕 v1.0: continuous goal-driven agent
│   └── polyglot_file_planner.py  # 🆕 v1.0: multi-language file planner
│
├── pipeline/
│   ├── generator.py          # Parallel generation + stateful fixer loop
│   ├── tester.py             # Import validation + test gen + pytest execution
│   └── integration.py        # v0.7: runtime test + API endpoint validation
│
├── utils/
│   ├── cleaner.py            # strip_markdown() — centralised LLM output cleaning
│   ├── compiler.py           # py_compile syntax check
│   ├── json_parser.py        # Robust JSON extraction from LLM output
│   ├── file_writer.py
│   ├── executor.py
│   ├── language.py           # 🆕 v1.0: multi-language config & utilities
│   ├── memory.py             # 🆕 v1.0: vector memory store with embeddings
│   └── git_integration.py    # 🆕 v1.1: Git commit/push automation
│
├── webui/                    # 🆕 v1.1: Web UI Dashboard
│   ├── main.py               # FastAPI + WebSocket server
│   ├── templates/index.html  # Real-time dashboard
│   ├── requirements.txt
│   └── entrypoint.sh
│
├── memory_server/            # 🆕 v1.1: Central Memory Server
│   ├── main.py               # FastAPI + WebSocket server
│   ├── requirements.txt
│   └── entrypoint.sh
│
├── infra/
│   ├── user-data.sh          # EC2 bootstrap (Docker install)
│   └── block-devices.json    # EBS volume spec for aws ec2 run-instances
│
├── Dockerfile                # Multi-stage Python 3.13 image (with all language runtimes)
├── docker-compose.yml        # ollama + agentforge + webui + memory-server
├── entrypoint.sh             # Wait for Ollama, pull models, run pipeline
├── deploy.sh                 # Sync + redeploy to existing EC2 instance
└── webui-entrypoint.sh       # Web UI container entrypoint
```

---

## ⚡ Performance and reproducibility

No reproducible benchmark suite or benchmark report is currently linked from this repository. Generation time depends on the Ollama model, model quantization, available CPU/GPU resources, prompt/cache state, project size, and number of generated files. The historical timing figures previously listed here are therefore omitted rather than presented as independently verified performance results.

To publish meaningful performance numbers, record the hardware and runtime configuration, exact model tags, cache state, task prompt, generated file count, validation outcome, and repeated-run statistics.

---

## ⚙️ Design Philosophy

AgentForge uses a **custom Python orchestration layer** rather than relying on a heavyweight agent framework. This keeps agent roles, execution stages, persistence, and validation logic visible in the repository.

- Full visibility into agent interactions
- Easier debugging
- Lower runtime overhead
- Complete control over state management
- Framework-independent architecture

---

## 🔒 Execution Sandbox

- **Isolated subprocesses**: All test execution via `subprocess` with configurable timeouts.
- **Constrained working directory**: Tests run from `output/project/`, not the project root.
- **Static safeguards**: Code must pass `py_compile` and `ImportValidatorAgent` before any execution.
- **Test syntax validation**: Test files are `py_compile`-checked and auto-regenerated if broken (up to 3x), with a minimal placeholder fallback.

---

## 🎬 Sample Run

See the unedited raw log from the v0.4.5 pipeline run:

👉 [**ToDo FastAPI Generation Log**](example/todo_fastapi.log)

---

## 🔮 Roadmap

The checked-off sections below document implemented project milestones; they are not a statement that a versioned release has been published or that every feature has production-grade validation. The latest milestone documented in this README is v1.1. Future work remains listed separately.

### v0.6 ✅
- [x] CLI with argparse — task as argument, model selection, cache flags
- [x] Configurable models per agent via `config.py`
- [x] Parallel file generation with wave-based dependency scheduling
- [x] Persistent repair memory (`output/repair_history/`)
- [x] Test file syntax validation + auto-regeneration loop
- [x] Stale test deletion on `PYTEST_FAILURE` retry
- [x] `logging` module throughout (replaces `print`)
- [x] `pathlib` throughout (replaces hardcoded string paths)
- [x] `utils/cleaner.py` centralising LLM output stripping
- [x] Docker + Docker Compose deployment
- [x] AWS EC2 deployment scripts

### v0.7 ✅ (implemented milestone)
- [x] Dependency resolution agent — installs `requirements.txt` into a venv before tests run (`agents/dependency_agent.py`)
- [x] Runtime integration testing — runs the generated project entry point as a subprocess and verifies it starts cleanly (`pipeline/integration.py`)
- [x] API endpoint validation — detects FastAPI/Flask, starts the server, discovers routes from decorators, hits each endpoint and asserts HTTP 2xx (`pipeline/integration.py`)

Enable the integration phase with:
```bash
python main.py "Build a FastAPI Todo API" --integration
```

### v1.0 ✅ (implemented milestone)
- [x] Autonomous software engineering agent — continuous goal-driven operation (`agents/autonomous_agent.py`)
- [x] Multi-language support — Python, JS, TS, Go, Rust, Java, C# (`utils/language.py`, `agents/polyglot_file_planner.py`)
- [x] Long-term project memory — vector embeddings with semantic recall (`utils/memory.py`)
- [x] CLI integration — `--autonomous`, `--language`, `--polyglot`, `--memory-*` flags
- [x] Docker support — all language runtimes, v1.0 env vars, embedding model pull

### v1.1 ✅ (implemented milestone)
- [x] Web UI for monitoring autonomous agent progress — real-time dashboard with WebSocket (`webui/`)
- [x] Git integration — auto-commit/push generated code (`utils/git_integration.py`)
- [x] Team memory sharing — central memory server with WebSocket sync (`memory_server/`)
- [x] Docker Compose — multi-service deployment with webui, memory-server, agentforge, ollama

### v1.2 (planned)
- [ ] More languages — PHP, Ruby, Swift, Kotlin
- [ ] Plugin system for custom agents
- [ ] VS Code / JetBrains IDE integration
- [ ] GitHub/GitLab/Gitea webhook integration
