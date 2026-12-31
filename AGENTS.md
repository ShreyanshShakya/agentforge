# AgentForge — Agent Instructions

Local multi-agent software engineering system under evaluation. This file is repo-specific guidance for `agentforge/`. Workspace-level policies are in `../AGENTS.md`.

## Architecture (verified from source)

**Entry point:** `main.py` — argparse CLI with two modes:
- Structured pipeline (default): `python main.py "<task>"`
- Autonomous goal loop: `python main.py --autonomous "<goal>" --max-iterations N`

**Pipeline flow:** Analyst → Architect → Critic → Planner → Consensus → FilePlanner → Coder → (Fixer on failure) → TestGenerator → Pytest. Optional `--integration` phase adds dependency install, runtime startup, and API endpoint checks.

**Agent modules:** `agents/` — analyst, architect, critic, planner, consensus, file_planner, polyglot_file_planner, coder, fixer, import_validator, test_generator, dependency_agent, validator, autonomous_agent, base_agent, execution_agent.

**Pipeline modules:** `pipeline/` — generator.py, tester.py, integration.py, benchmark_test_hardening.py.

**Config:** `config.py` — all settings. Key defaults:
- `DEFAULT_PLANNER_MODEL = "qwen2.5:3b"`, `DEFAULT_CODER_MODEL = "qwen2.5-coder:7b"`
- `MAX_RETRIES = 3` (Fixer attempts per file; 0 disables source-code repair)
- `MAX_WORKERS = 4` (parallel generation); pilot uses 1
- `SUBPROCESS_TIMEOUT = 60`
- `OUTPUT_DIR = ./output` (gitignored)

**Models:** Ollama-backed. `AVAILABLE_MODELS` in `config.py`. Defaults listed in README LLM Engine section.

**Output directories:** `output/`, `output/cache/`, `output/errors/`, `output/project/`, `output/repair_history/`, `output/memory/` — all gitignored. Never commit.

## How to Run

Install dependencies:
```
pip install -r requirements.txt
```

Run the structured pipeline:
```
python main.py "Build a FastAPI Todo API with JWT auth"
```

Choose models:
```
python main.py "..." --planner-model qwen2.5:7b --coder-model qwen2.5-coder:14b
```

Disable cache (use `--no-cache` for benchmark runs to prevent contamination):
```
python main.py "..." --no-cache
```

List available models:
```
python main.py --list-models
```

Run with integration testing (opt-in — NOT part of the function-level benchmark):
```
python main.py "..." --integration
```

## Testing

Focused test suite (recommended):
```
pytest -q tests/
```

Full `pytest` from repo root collects unrelated example-project tests under `example/` and is not a clean signal. Use the focused suite.

Run a single test file:
```
pytest -q tests/test_af007_test_hardening.py
pytest -q tests/test_benchmark_validation_hooks.py
```

Python compilation check:
```
py_compile main.py config.py pipeline/*.py agents/*.py utils/*.py
```

## Git Policy (repo-specific)

- Branch: `main`. Feature branches for all changes.
- Current branches include `eval/af007-test-hardening-2026-12-31` (remote).
- Never commit directly to `main`. Never force-push.
- Working tree must be clean before benchmark runs; the runner records `working_tree_dirty`.
- `output/`, `*.log`, `*.zip`, `venv/`, `.env` are gitignored — never commit runtime artifacts.

## Agent Responsibilities and Interfaces (do not break)

- `base_agent.py`: `BaseAgent.run(task, use_cache=True)` — Ollama call wrapper with MD5 caching.
- `coder.py`, `fixer.py`, `import_validator.py`, `test_generator.py`: code-generation agents using the coder model.
- `analyst.py`, `architect.py`, `critic.py`, `planner.py`, `consensus.py`: design-phase agents using the planner model.
- `pipeline/generator.py`: `generate_all_files()` — parallel generation + stateful fixer loop. Returns per-file `success`, `attempts`, `error`.
- `pipeline/tester.py`: import validation, test generation, pytest execution.
- `pipeline/integration.py`: dependency resolution + runtime + API endpoint validation.

## Benchmark-Relevant Facts

- The benchmark pilot targets single-module Python function tasks (`benchmarks/agentforge/tasks.json` in the sibling `Portfolio-evaluations` repo).
- `config.MAX_RETRIES = 0` disables the source-code Fixer loop (used for the multi-agent/no-repair arm).
- `config.MAX_WORKERS = 1` is used in the pilot to reduce scheduling variability.
- `--no-cache` and fresh output directories prevent cache/repair-history contamination between arms.
- Integration testing is excluded from the function-level pilot.
- AF007 task: `find_missing_ranges(nums, lower, upper)` — see `evaluation-config/MODEL_CONFIG.md` and historical notes below.

## Historical AF007 Context (single-seed pilots — verify against repo contents, do not modify)

- Task: `find_missing_ranges(nums, lower, upper)`
- Single-agent configuration: 5/5 in the latest controlled smoke test
- Multi-agent without repair: 1/5
- Multi-agent with repair: 4/5
- Three Fixer attempts repeated the same faulty inverted-bounds condition
- The repair-enabled configuration did not complete the task
- These are single-seed pilot results, not general performance claims
- AF007 test-hardening work was developed on branch `eval/af007-test-hardening-2026-12-31`

Do not modify these historical results.

## Rules for Modifying AgentForge

1. Understand the existing architecture before modifying it.
2. Preserve existing agent responsibilities and interfaces.
3. Separate implementation changes from evaluation experiments.
4. Run focused tests (`pytest -q tests/`) before broad regression tests.
5. Record the exact source commit used for each benchmark.
6. Keep model prompts, parameters, seeds, and test cases versioned.
7. Do not change benchmark acceptance criteria to improve scores.
8. Preserve original generated artifacts.
9. Document changes to the Planner, Coder, Fixer, Validator, and repair orchestration independently.
10. Avoid unrelated refactoring during benchmark remediation.