import config
import pipeline.generator as generator
import pipeline.tester as tester


def test_placeholder_suite_is_not_meaningful(tmp_path):
    test_file = tmp_path / "test_solution.py"
    test_file.write_text(
        "# Auto-generated placeholder\ndef test_placeholder():\n    pass\n",
        encoding="utf-8",
    )
    assert tester._is_placeholder_test_suite(test_file)


def test_pytest_collection_counts_real_tests(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "PROJECT_DIR", tmp_path)
    test_file = tmp_path / "test_solution.py"
    test_file.write_text(
        "def test_contract():\n    assert 2 + 2 == 4\n",
        encoding="utf-8",
    )
    result = tester._collect_test_suite(test_file)
    assert result["returncode"] == 0
    assert result["collected"] == 1


def test_independent_acceptance_failure_enters_repair_path(tmp_path, monkeypatch):
    source = tmp_path / "solution.py"
    source.write_text("def solve(): return 0\n", encoding="utf-8")
    monkeypatch.setattr(generator, "check_python_file", lambda _path: (True, None))
    monkeypatch.setattr(
        generator, "run_test_pipeline", lambda *a, **k: (True, None, None)
    )
    monkeypatch.setattr(
        config,
        "BENCHMARK_ACCEPTANCE_VALIDATOR",
        lambda _path, _full_path: {
            "all_tests_pass": False,
            "failed_cases": [{"case": 1, "error": "expected 1"}],
        },
        raising=False,
    )
    try:
        valid, error, error_type = generator._validate(
            "solution.py",
            source.read_text(),
            "solution.py",
            source,
            "spec",
            "description",
            None,
            None,
            False,
        )
    finally:
        monkeypatch.delattr(config, "BENCHMARK_ACCEPTANCE_VALIDATOR", raising=False)
    assert not valid
    assert error_type == "BENCHMARK_FAILURE"
    assert "expected 1" in error


def test_no_benchmark_hook_preserves_normal_validation(tmp_path, monkeypatch):
    source = tmp_path / "solution.py"
    source.write_text("def solve(): return 1\n", encoding="utf-8")
    monkeypatch.setattr(generator, "check_python_file", lambda _path: (True, None))
    monkeypatch.setattr(
        generator, "run_test_pipeline", lambda *a, **k: (True, None, None)
    )
    monkeypatch.delattr(config, "BENCHMARK_ACCEPTANCE_VALIDATOR", raising=False)
    result = generator._validate(
        "solution.py",
        source.read_text(),
        "solution.py",
        source,
        "spec",
        "description",
        None,
        None,
        False,
    )
    assert result == (True, None, None)


def test_rejects_imports_for_undefined_source_helpers():
    code = "from solution import find_missing_ranges, find_missing, find_range\n"
    source = "def find_missing_ranges(nums, lower, upper):\n    return []\n"
    assert tester._invalid_source_imports(code, "solution.py", source) == [
        "solution.find_missing",
        "solution.find_range",
    ]


def test_test_generation_retries_with_public_api_feedback():
    class FakeGenerator:
        def __init__(self):
            self.prompts = []

        def run(self, prompt, use_cache=True):
            self.prompts.append(prompt)
            if len(self.prompts) == 1:
                return (
                    "import pytest\n"
                    "from solution import find_missing_ranges, find_missing\n"
                    "def test_ranges():\n"
                    "    assert find_missing_ranges([], 1, 2) == [[1, 2]]\n"
                    "    assert find_missing([], 1, 2) == [[1, 2]]\n"
                )
            return (
                "import pytest\n"
                "from solution import find_missing_ranges\n"
                "def test_ranges():\n"
                "    assert find_missing_ranges([], 1, 2) == [[1, 2]]\n"
            )

    fake = FakeGenerator()
    source = (
        "def find_missing_ranges(nums, lower, upper):\n    return [[lower, upper]]\n"
    )
    generated = tester._generate_test_code(
        "solution.py",
        source,
        "solution.py",
        "Return inclusive ranges.",
        "find missing ranges",
        fake,
        use_cache=True,
    )
    assert len(fake.prompts) == 2
    assert "solution.find_missing are NOT defined" in fake.prompts[1]
    assert "find_missing_ranges" in generated
    assert "find_missing(" not in generated
