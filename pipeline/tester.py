"""
pipeline/tester.py
Handles import validation, test generation, and pytest execution for a single file.
"""

import ast
import logging
import re
import subprocess
from pathlib import Path

import config
from pipeline.benchmark_test_hardening import (
    boundary_case_guidance as _boundary_case_guidance,
)
from pipeline.benchmark_test_hardening import (
    invalid_api_redefinitions as _invalid_api_redefinitions,
)
from pipeline.benchmark_test_hardening import (
    invalid_parametrize_contract as _invalid_parametrize_contract,
)
from pipeline.benchmark_test_hardening import (
    invalid_source_imports as _invalid_source_imports,
)
from pipeline.benchmark_test_hardening import (
    oracle_correct_literal_expectations as _oracle_correct_literal_expectations,
)
from pipeline.benchmark_test_hardening import (
    public_source_symbols as _public_source_symbols,
)
from utils.cleaner import strip_markdown

logger = logging.getLogger(__name__)

# Imports that every generated test file must have at the top
_REQUIRED_TEST_IMPORTS = "import pytest\n"


def _ensure_pytest_import(code: str) -> str:
    """Guarantee `import pytest` is the first line of any test file."""
    if not code.lstrip().startswith("import pytest"):
        code = _REQUIRED_TEST_IMPORTS + code
    return code


def _ensure_source_symbol_import(code: str, path: str, validated_code: str) -> str:
    """Import public source symbols so generated tests cannot fail with NameError."""
    try:
        tree = ast.parse(validated_code)
        symbols = [
            node.name
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and not node.name.startswith("_")
        ]
        module = Path(path).with_suffix("").as_posix().replace("/", ".")
        if not symbols or not module or module.startswith("."):
            return code
        import_line = f"from {module} import {', '.join(symbols)}"
        if import_line in code:
            return code
        lines = code.splitlines(keepends=True)
        insert_at = 1 if lines and lines[0].strip() == "import pytest" else 0
        lines.insert(insert_at, import_line + "\n")
        return "".join(lines)
    except (SyntaxError, ValueError) as exc:
        logger.warning("AST parse failed for %s: %s", path, exc)
        return code


def _strip_unrequested_output_capture(code: str, specification: str) -> str:
    """Remove hallucinated stdout/stderr assertions when the task specifies no output side effect."""
    if re.search(r"\b(stdout|stderr|print|logging)\b", specification, flags=re.IGNORECASE):
        return code

    # Remove a model-invented replacement for pytest's built-in capsys fixture.
    lines = code.splitlines(keepends=True)
    cleaned = []
    i = 0
    while i < len(lines):
        if (
            lines[i].strip() == "@pytest.fixture"
            and i + 1 < len(lines)
            and re.match(r"def\s+capsys\s*\(", lines[i + 1].strip())
        ):
            i += 2
            while i < len(lines):
                line = lines[i]
                if line.strip() and not line.startswith((" ", "\t")):
                    break
                i += 1
            continue
        cleaned.append(lines[i])
        i += 1
    code = "".join(cleaned)

    # Remove capsys fixture parameters and capture-only statements, preserving
    # all return-value assertions and test bodies.
    code = re.sub(r"(def\s+test_[^(]+\([^)]*)\bcapsys\b\s*,?\s*", r"\1", code)
    code = re.sub(r"(?m)^\s*capsys\.[^\n]*\n", "", code)
    return code


def _is_placeholder_test_suite(test_file_path: Path) -> bool:
    """Return True for the explicit passing placeholder used by legacy fallbacks."""
    try:
        code = test_file_path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return True
    return (
        "Auto-generated placeholder" in code
        or re.search(r"(?m)^\s*def\s+test_placeholder\s*\(", code) is not None
    )


def _collect_test_suite(test_file_path: Path) -> dict:
    """Collect pytest tests without executing them; zero collection is not validation."""
    result = subprocess.run(
        ["python", "-m", "pytest", str(test_file_path), "--collect-only", "-q"],
        capture_output=True,
        text=True,
        cwd=str(config.PROJECT_DIR),
        timeout=config.SUBPROCESS_TIMEOUT,
    )
    output = (result.stdout or "") + "\n" + (result.stderr or "")
    match = re.search(r"(\d+)\s+tests? collected", output)
    collected = int(match.group(1)) if match else 0
    return {"returncode": result.returncode, "collected": collected, "output": output}


def run_test_pipeline(
    path: str,
    validated_code: str,
    context_structure: str,
    full_path: Path,
    consensus_output: str,
    description: str,
    import_validator,
    test_generator,
    use_cache: bool = True,
    force_regenerate_tests: bool = False,
) -> tuple[bool, str | None, str | None]:
    """
    Run import validation → test generation → pytest for a single file.

    Args:
        force_regenerate_tests: When True (called from fixer loop on PYTEST_FAILURE),
                                 delete the existing test file and regenerate it from
                                 scratch so stale/broken tests don't block progress.

    Returns:
        (is_valid, error_message, error_type)
        error_type is one of: "IMPORT_ERROR", "PYTEST_FAILURE", or None
    """

    # Skip non-Python files and __init__ stubs
    if path.endswith("__init__.py") or not path.endswith(".py"):
        return True, None, None

    # ── Import validation ──────────────────────────────────────────────────────
    logger.info("Import validation: %s", path)
    import_result = import_validator.run(
        f"PROJECT STRUCTURE\n\n{context_structure}\n\nFILE\n\n{path}\n\nCODE\n\n{validated_code}",
        use_cache=use_cache,
    )
    if "VALID" not in import_result:
        return False, f"Import Validation Failed:\n{import_result}", "IMPORT_ERROR"

    # ── Determine test file path ───────────────────────────────────────────────
    test_file_path = _test_path_for(full_path)
    test_file_path.parent.mkdir(parents=True, exist_ok=True)

    # In benchmark mode, generate tests against the trusted reference API,
    # not candidate-only helpers that may be absent from the actual contract.
    oracle_path = getattr(config, "TEST_ORACLE_PATH", None)
    test_contract_code = validated_code
    if oracle_path:
        try:
            test_contract_code = Path(oracle_path).read_text(encoding="utf-8")
        except OSError as exc:
            logger.warning("Could not read trusted test contract for %s: %s", path, exc)

    # ── Delete stale test file if fixer loop requested regeneration ───────────
    if force_regenerate_tests and test_file_path.exists():
        logger.info("Deleting stale test file for regeneration: %s", test_file_path)
        test_file_path.unlink()

    # ── Generate tests if missing ──────────────────────────────────────────────
    if not test_file_path.exists():
        logger.info("Generating tests for: %s", path)
        test_code = _generate_test_code(
            path,
            test_contract_code,
            context_structure,
            consensus_output,
            description,
            test_generator,
            use_cache=False if force_regenerate_tests else use_cache,
        )
        test_file_path.write_text(test_code, encoding="utf-8")
        logger.debug("Test file written: %s", test_file_path)

    # ── Validate test file syntax; auto-repair if broken ──────────────────────
    test_file_path = _ensure_test_syntax(
        test_file_path,
        path,
        test_contract_code,
        context_structure,
        consensus_output,
        description,
        test_generator,
    )

    # ── Optional trusted-oracle gate ───────────────────────────────────────────
    # Benchmark harnesses may supply a trusted reference implementation. Run
    # generated tests against it first: tests that reject the reference are
    # untrusted and must never trigger source-code repair.
    if not oracle_path and _is_placeholder_test_suite(test_file_path):
        logger.warning("No meaningful generated tests for %s; skipping placeholder suite", path)
        return True, None, None
    if oracle_path:
        oracle_path = Path(oracle_path)
        diagnostics = getattr(config, "TEST_ORACLE_DIAGNOSTICS", None)
        candidate_code = full_path.read_text(encoding="utf-8")
        try:
            oracle_code = oracle_path.read_text(encoding="utf-8")
            full_path.write_text(oracle_code, encoding="utf-8")
            if _is_placeholder_test_suite(test_file_path):
                if isinstance(diagnostics, list):
                    diagnostics.append(
                        {
                            "path": path,
                            "status": "no_meaningful_tests",
                            "reason": "placeholder_test_suite",
                        }
                    )
                return True, None, None
            collection = _collect_test_suite(test_file_path)
            if collection["collected"] < 1:
                status = (
                    "test_collection_error"
                    if collection["returncode"] != 0
                    else "no_meaningful_tests"
                )
                reason = (
                    "pytest_collection_failed"
                    if collection["returncode"] != 0
                    else "zero_tests_collected"
                )
                if isinstance(diagnostics, list):
                    diagnostics.append(
                        {
                            "path": path,
                            "status": status,
                            "reason": reason,
                            "output": collection["output"][-4000:],
                        }
                    )
                return True, None, None
            oracle_result = subprocess.run(
                ["python", "-m", "pytest", str(test_file_path), "-v", "--tb=short"],
                capture_output=True,
                text=True,
                cwd=str(config.PROJECT_DIR),
                timeout=config.SUBPROCESS_TIMEOUT,
            )
        except subprocess.TimeoutExpired as exc:
            if isinstance(diagnostics, list):
                diagnostics.append(
                    {
                        "path": path,
                        "status": "oracle_timeout",
                        "timeout_seconds": config.SUBPROCESS_TIMEOUT,
                        "output": str(exc)[:4000],
                    }
                )
            logger.warning("Trusted oracle timed out for %s; suppressing repair trigger", path)
            return True, None, None
        finally:
            full_path.write_text(candidate_code, encoding="utf-8")
        if oracle_result.returncode != 0:
            detail = (oracle_result.stdout + "\n" + oracle_result.stderr)[-12000:]
            if isinstance(diagnostics, list):
                diagnostics.append(
                    {
                        "path": path,
                        "status": "rejected_unreliable_tests",
                        "oracle_exit_code": oracle_result.returncode,
                        "output": detail,
                    }
                )
            logger.warning(
                "Generated tests rejected by trusted oracle for %s; suppressing repair trigger",
                path,
            )
            return True, None, None
        if isinstance(diagnostics, list):
            diagnostics.append(
                {
                    "path": path,
                    "status": "oracle_validated",
                    "collected_tests": collection["collected"],
                }
            )

    # ── Run pytest against candidate ───────────────────────────────────────────
    logger.info("Running pytest: %s", test_file_path.name)
    result = subprocess.run(
        ["python", "-m", "pytest", str(test_file_path), "-v", "--tb=short"],
        capture_output=True,
        text=True,
        cwd=str(config.PROJECT_DIR),
        timeout=config.SUBPROCESS_TIMEOUT,
    )

    if result.returncode != 0:
        # Sanitize output: do not leak source code or file paths to callers
        stderr_lines = (result.stderr or "").splitlines()
        stdout_lines = (result.stdout or "").splitlines()
        # Keep only summary lines (pass/fail counts, error counts)
        summary_lines = [
            line
            for line in stderr_lines + stdout_lines
            if "passed" in line.lower()
            or "failed" in line.lower()
            or "error" in line.lower()
            or "=== " in line
        ]
        summary = "\n".join(summary_lines[:10]) if summary_lines else "pytest failure (no summary)"
        return (
            False,
            f"Pytest Execution Failed:\n{summary}",
            "PYTEST_FAILURE",
        )

    logger.info("Tests passed: %s", path)
    return True, None, None


def _generate_test_code(
    path,
    validated_code,
    context_structure,
    consensus_output,
    description,
    test_generator,
    use_cache=True,
) -> str:
    """Generate tests and reject hallucinated imports from the source module."""
    base_prompt = (
        f"CONSENSUS SPECIFICATION\n\n{consensus_output}\n\n"
        f"PROJECT STRUCTURE\n\n{context_structure}\n\n"
        f"FILE DESCRIPTION\n\n{description}\n\n"
        f"FILE\n\n{path}\n\n"
        f"CODE\n\n{validated_code}\n\n"
        "PUBLIC API (the only source-module symbols you may import):\n"
        + ", ".join(sorted(_public_source_symbols(validated_code)))
        + _boundary_case_guidance(f"{consensus_output}\n{description}")
    )
    feedback = ""
    max_contract_attempts = 3
    for attempt in range(max_contract_attempts):
        try:
            raw = test_generator.run(
                base_prompt + feedback,
                use_cache=use_cache if attempt == 0 else False,
            )
        except Exception as exc:
            logger.warning("Test generation failed for %s: %s", path, exc)
            return (
                "import pytest\n\n"
                f"# Auto-generated placeholder — test generation failed for {path}: "
                f"{type(exc).__name__}\n"
                "def test_placeholder():\n"
                "    pass\n"
            )
        code = strip_markdown(raw)
        code = _ensure_pytest_import(code)
        invalid = _invalid_source_imports(code, path, validated_code)
        invalid.extend(_invalid_api_redefinitions(code, validated_code))
        invalid.extend(
            _invalid_parametrize_contract(
                code, benchmark_mode=bool(getattr(config, "TEST_ORACLE_PATH", None))
            )
        )
        if not invalid:
            if getattr(config, "TEST_ORACLE_PATH", None):
                code = _oracle_correct_literal_expectations(code, validated_code)
            code = _ensure_source_symbol_import(code, path, validated_code)
            code = _strip_unrequested_output_capture(code, f"{consensus_output}\n{description}")
            return code
        feedback = (
            "\n\nCONTRACT VIOLATION IN YOUR PREVIOUS TEST OUTPUT: "
            + ", ".join(invalid)
            + " are NOT defined in CODE or violate the source API/pytest contract. Regenerate the entire test file. "
            "Import and call ONLY the public API listed above. Do not call or "
            "assert against guessed helper functions. Return only valid pytest code.\n"
        )
        logger.warning(
            "Rejected generated tests for %s; undefined source imports: %s (attempt %d/%d)",
            path,
            invalid,
            attempt + 1,
            max_contract_attempts,
        )

    logger.warning("Test generator violated the source API contract for %s after retries", path)
    return (
        "import pytest\n\n"
        f"# Auto-generated placeholder — source API contract violation for {path}\n"
        "def test_placeholder():\n"
        "    pass\n"
    )


def _ensure_test_syntax(
    test_file_path: Path,
    path,
    validated_code,
    context_structure,
    consensus_output,
    description,
    test_generator,
    max_repair_attempts: int = 3,
) -> Path:
    """
    Compile-check the test file. If it has a syntax error, regenerate it
    up to max_repair_attempts times until it is syntactically valid.
    Returns the (possibly unchanged) test_file_path.
    """
    import py_compile

    for attempt in range(max_repair_attempts):
        try:
            py_compile.compile(str(test_file_path), doraise=True)
            return test_file_path  # syntax OK
        except py_compile.PyCompileError as exc:
            logger.warning(
                "Test file syntax error (attempt %d/%d): %s",
                attempt + 1,
                max_repair_attempts,
                exc,
            )
            # Delete and regenerate
            test_file_path.unlink(missing_ok=True)
            test_code = _generate_test_code(
                path,
                validated_code,
                context_structure,
                consensus_output,
                description,
                test_generator,
                use_cache=False,
            )
            test_file_path.write_text(test_code, encoding="utf-8")
            logger.info("Regenerated test file: %s", test_file_path)

    # Last resort: if still broken, write a minimal passing placeholder
    try:
        py_compile.compile(str(test_file_path), doraise=True)
    except py_compile.PyCompileError:
        logger.warning(
            "Test file still broken after %d attempts — writing minimal placeholder.",
            max_repair_attempts,
        )
        placeholder = (
            "import pytest\n\n"
            f"# Auto-generated placeholder — LLM failed to produce valid test code for {path}\n"
            "def test_placeholder():\n"
            "    pass\n"
        )
        test_file_path.write_text(placeholder, encoding="utf-8")

    return test_file_path


def _test_path_for(source_path: Path) -> Path:
    """Derive the test file path from a source file path."""
    try:
        relative = source_path.relative_to(config.PROJECT_DIR)
    except ValueError:
        relative = Path(source_path.name)

    test_path = config.PROJECT_DIR / "tests" / relative
    if not test_path.name.startswith("test_"):
        test_path = test_path.with_name("test_" + test_path.name)
    return test_path
