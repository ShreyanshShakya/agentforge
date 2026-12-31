import pytest

from utils.cleaner import extract_python_code

from pipeline.benchmark_test_hardening import (
    boundary_case_guidance,
    invalid_api_redefinitions,
    invalid_parametrize_contract,
    invalid_source_imports,
    oracle_correct_literal_expectations,
)


def test_boundary_guidance_explains_inclusive_missing_range_edges():
    guidance = boundary_case_guidance(
        "Return missing ranges with inclusive lower and upper bounds."
    )
    assert "[p + 1, q - 1]" in guidance
    assert "[lower, upper]" in guidance
    assert "inclusive bounds are not shifted by one" in guidance


def test_relative_and_wildcard_source_imports_are_rejected():
    source = "def solve(value): return value\\n"
    assert invalid_source_imports("from .solution import solve\\n", "solution.py", source)
    assert invalid_source_imports("from solution import *\\n", "solution.py", source)


def test_undefined_source_imports_are_rejected():
    source = "def solve(value): return value\\n"
    errors = invalid_source_imports(
        "from solution import solve, guessed_helper\\n", "solution.py", source
    )
    assert errors == ["solution.guessed_helper"]


def test_test_module_cannot_redefine_public_source_api():
    source = "def solve(value): return value\\n"
    generated = "def solve(value): return 0\\ndef test_solve(): assert solve(1) == 1\\n"
    assert invalid_api_redefinitions(generated, source) == ["solve"]


def test_parametrize_names_must_match_test_signature():
    generated = (
        "import pytest\\n"
        "@pytest.mark.parametrize('value, expected', [(1, 1)])\\n"
        "def test_value(value): assert value == 1\\n"
    )
    assert invalid_parametrize_contract(generated) == [
        "test_value: parametrize names missing from signature: expected"
    ]


def test_benchmark_test_functions_cannot_request_unknown_fixtures():
    assert invalid_parametrize_contract(
        "def test_value(database): assert database is not None\\n",
        benchmark_mode=True,
    ) == ["test_value: unavailable benchmark fixtures: database"]


def test_oracle_corrects_only_literal_expected_value():
    oracle = "def solve(value): return value + 1\\n"
    generated = (
        "from solution import solve\\n"
        "def test_solve():\\n"
        "    assert solve(2) == 99\\n"
    )
    corrected = oracle_correct_literal_expectations(generated, oracle)
    assert "solve(2) == 3" in corrected
    assert "solve(2)" in corrected


def test_oracle_correction_leaves_nonliteral_expected_values_untouched():
    oracle = "def solve(value): return value + 1\\n"
    generated = (
        "from solution import solve\\n"
        "def test_solve(expected):\\n"
        "    assert solve(2) == expected\\n"
    )
    assert oracle_correct_literal_expectations(generated, oracle) == generated


def test_fixer_output_extraction_accepts_one_python_fence():
    code, mode = extract_python_code(
        "Explanation\\n\u0060\u0060\u0060python\\ndef solve():\\n    return 1\\n\u0060\u0060\u0060\\n"
    )
    assert code == "def solve():\\n    return 1"
    assert mode == "python_fence"


def test_fixer_output_extraction_rejects_invalid_or_multiple_blocks():
    code, reason = extract_python_code("Here is the fix: def solve(:")
    assert code is None
    assert reason.startswith("syntax_error:")
    code, reason = extract_python_code(
        "\u0060\u0060\u0060python\\nx = 1\\n\u0060\u0060\u0060\\n\u0060\u0060\u0060python\\ny = 2\\n\u0060\u0060\u0060"
    )
    assert code is None
    assert reason == "multiple_python_blocks"


def test_oracle_corrects_simple_parametrized_expected_values():
    oracle = "def solve(value): return value + 10\\n"
    generated = (
        "import pytest\\n"
        "from solution import solve\\n"
        "@pytest.mark.parametrize('value, expected', [(1, 0), (2, 0)])\\n"
        "def test_solve(value, expected):\\n"
        "    assert solve(value) == expected\\n"
    )
    corrected = oracle_correct_literal_expectations(generated, oracle)
    assert "(1, 11)" in corrected
    assert "(2, 12)" in corrected


def test_benchmark_mode_allows_local_and_builtin_pytest_fixtures():
    code = (
        "import pytest\\n"
        "@pytest.fixture\\n"
        "def local_value(): return 1\\n"
        "def test_value(local_value, tmp_path): assert local_value == 1\\n"
    )
    assert invalid_parametrize_contract(code, benchmark_mode=True) == []
