"""AST-based guards for benchmark-generated pytest suites."""

import ast
import json
import subprocess
from pathlib import Path

import config


def boundary_case_guidance(specification: str) -> str:
    if "missing range" not in specification.lower():
        return ""
    return (
        "\nBOUNDARY RULES: inclusive bounds are not shifted by one. "
        "A gap between present p and q is [p + 1, q - 1]; a leading gap ends at v - 1; "
        "a trailing gap begins at v + 1; no in-range values means [lower, upper]. "
        "Ignore out-of-range values and sort/deduplicate when required.\n"
    )


def public_source_symbols(source: str) -> set[str]:
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    return {
        n.name
        for n in tree.body
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and not n.name.startswith("_")
    }


def invalid_source_imports(code: str, path: str, source: str) -> list[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    module = Path(path).with_suffix("").as_posix().replace("/", ".")
    allowed = public_source_symbols(source)
    errors = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            if node.level:
                errors.append(f"relative import at line {node.lineno}")
            elif node.module == module:
                errors.extend(
                    [f"{module} import *"]
                    if any(a.name == "*" for a in node.names)
                    else [
                        f"{module}.{a.name}"
                        for a in node.names
                        if a.name not in allowed
                    ]
                )
    return sorted(set(errors))


def invalid_api_redefinitions(code: str, source: str) -> list[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    public = public_source_symbols(source)
    errors = []
    for node in tree.body:
        if (
            isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and node.name in public
        ):
            errors.append(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            errors.extend(
                n.id
                for t in targets
                for n in ast.walk(t)
                if isinstance(n, ast.Name) and n.id in public
            )
    return sorted(set(errors))


def invalid_parametrize_contract(code: str, benchmark_mode: bool = False) -> list[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    standard = {
        "capsys",
        "capfd",
        "caplog",
        "monkeypatch",
        "tmp_path",
        "tmp_path_factory",
        "tmpdir",
        "tmpdir_factory",
        "request",
        "pytestconfig",
        "recwarn",
    }

    def is_local_fixture(decorator):
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        return (
            isinstance(target, ast.Attribute)
            and isinstance(target.value, ast.Name)
            and target.value.id == "pytest"
            and target.attr == "fixture"
        )

    fixtures = {
        n.name
        for n in tree.body
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        and any(is_local_fixture(d) for d in n.decorator_list)
    }
    errors = []
    for fn in tree.body:
        if not isinstance(
            fn, (ast.FunctionDef, ast.AsyncFunctionDef)
        ) or not fn.name.startswith("test"):
            continue
        args = {
            a.arg
            for a in list(fn.args.posonlyargs)
            + list(fn.args.args)
            + list(fn.args.kwonlyargs)
        }
        params = set()
        for dec in fn.decorator_list:
            if not (
                isinstance(dec, ast.Call)
                and isinstance(dec.func, ast.Attribute)
                and isinstance(dec.func.value, ast.Attribute)
                and isinstance(dec.func.value.value, ast.Name)
                and dec.func.value.value.id == "pytest"
                and dec.func.value.attr == "mark"
                and dec.func.attr == "parametrize"
                and dec.args
            ):
                continue
            try:
                raw = ast.literal_eval(dec.args[0])
            except (ValueError, TypeError):
                errors.append(f"{fn.name}: non-literal parametrize names")
                continue
            if isinstance(raw, str):
                names = [x.strip() for x in raw.split(",")]
            elif isinstance(raw, (list, tuple)):
                names = list(raw)
            else:
                errors.append(f"{fn.name}: invalid parametrize names")
                continue
            if not names or any(
                not isinstance(x, str) or not x.isidentifier() for x in names
            ):
                errors.append(f"{fn.name}: invalid parametrize names")
                continue
            missing = sorted(set(names) - args)
            if missing:
                errors.append(
                    f"{fn.name}: parametrize names missing from signature: {', '.join(missing)}"
                )
            params.update(names)
        if benchmark_mode:
            missing = sorted(args - params - standard - fixtures)
            if missing:
                errors.append(
                    f"{fn.name}: unavailable benchmark fixtures: {', '.join(missing)}"
                )
    return errors


def oracle_correct_literal_expectations(code: str, oracle_code: str) -> str:
    """Correct literal and simple parametrized expected values using the trusted oracle."""
    try:
        tree, oracle_tree = ast.parse(code), ast.parse(oracle_code)
    except SyntaxError:
        return code
    functions = {
        n.name
        for n in oracle_tree.body
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
        and n.name in public_source_symbols(oracle_code)
    }
    line_offsets, offset = [], 0
    for line in code.splitlines(keepends=True):
        line_offsets.append(offset)
        offset += len(line.encode("utf-8"))
    source = code.encode("utf-8")
    runner = (
        "import json,sys\np=json.load(sys.stdin)\nns={}\n"
        "exec(compile(p['source'],'<oracle>','exec'),ns)\n"
        "v=ns[p['name']](*p['args'],**p['kwargs'])\n"
        "def safe(x):\n"
        " if x is None or type(x) in (bool,int,float,str): return x\n"
        " if isinstance(x, list): return [safe(i) for i in x]\n"
        " if isinstance(x, dict) and all(isinstance(k, str) for k in x): return {k:safe(v) for k,v in x.items()}\n"
        " raise TypeError('non-JSON-native oracle result')\n"
        "print(json.dumps(safe(v),ensure_ascii=False))\n"
    )
    edits = []

    def call_oracle(call, environment):
        if (
            not isinstance(call, ast.Call)
            or not isinstance(call.func, ast.Name)
            or call.func.id not in functions
        ):
            return None, False
        try:

            def resolve(node):
                if isinstance(node, ast.Name) and node.id in environment:
                    return environment[node.id]
                return ast.literal_eval(node)

            args = [resolve(arg) for arg in call.args]
            kwargs = {kw.arg: resolve(kw.value) for kw in call.keywords if kw.arg}
            if len(kwargs) != len(call.keywords):
                return None, False
            payload = json.dumps(
                {
                    "source": oracle_code,
                    "name": call.func.id,
                    "args": args,
                    "kwargs": kwargs,
                }
            )
            result = subprocess.run(
                ["python", "-c", runner],
                input=payload,
                capture_output=True,
                text=True,
                timeout=min(config.SUBPROCESS_TIMEOUT, 10),
            )
            if result.returncode:
                return None, False
            return json.loads(result.stdout), True
        except (
            ValueError,
            TypeError,
            OSError,
            subprocess.TimeoutExpired,
            json.JSONDecodeError,
        ):
            return None, False

    def add_edit(node, value):
        start = line_offsets[node.lineno - 1] + node.col_offset
        end = line_offsets[node.end_lineno - 1] + node.end_col_offset
        edits.append((start, end, repr(value).encode("utf-8")))

    # Direct assertions with literal expected values.
    for assertion in ast.walk(tree):
        if not isinstance(assertion, ast.Assert) or not isinstance(
            assertion.test, ast.Compare
        ):
            continue
        cmp = assertion.test
        if len(cmp.ops) != 1 or not isinstance(cmp.ops[0], ast.Eq):
            continue
        expected = cmp.comparators[0]
        try:
            old_value = ast.literal_eval(expected)
        except (ValueError, TypeError):
            continue
        actual, ok = call_oracle(cmp.left, {})
        if ok and actual != old_value:
            add_edit(expected, actual)

    # Simple pytest.mark.parametrize tables where an assertion compares the API
    # call to one parametrized expected-value name.
    for test_fn in tree.body:
        if not isinstance(test_fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        for decorator in test_fn.decorator_list:
            if not (
                isinstance(decorator, ast.Call)
                and isinstance(decorator.func, ast.Attribute)
                and isinstance(decorator.func.value, ast.Attribute)
                and isinstance(decorator.func.value.value, ast.Name)
                and decorator.func.value.value.id == "pytest"
                and decorator.func.value.attr == "mark"
                and decorator.func.attr == "parametrize"
                and len(decorator.args) >= 2
            ):
                continue
            try:
                raw_names = ast.literal_eval(decorator.args[0])
                rows_node = decorator.args[1]
                rows = (
                    rows_node.elts
                    if isinstance(rows_node, (ast.List, ast.Tuple))
                    else []
                )
                names = (
                    [x.strip() for x in raw_names.split(",")]
                    if isinstance(raw_names, str)
                    else list(raw_names)
                )
                if not names or any(not isinstance(x, str) for x in names):
                    continue
            except (ValueError, TypeError):
                continue
            expected_assertions = []
            for statement in ast.walk(test_fn):
                if not isinstance(statement, ast.Assert) or not isinstance(
                    statement.test, ast.Compare
                ):
                    continue
                cmp = statement.test
                if (
                    len(cmp.ops) == 1
                    and isinstance(cmp.ops[0], ast.Eq)
                    and isinstance(cmp.comparators[0], ast.Name)
                ):
                    expected_assertions.append((cmp.left, cmp.comparators[0]))
            for call, expected_name in expected_assertions:
                if expected_name.id not in names:
                    continue
                expected_index = names.index(expected_name.id)
                for row in rows:
                    values = (
                        row.elts if isinstance(row, (ast.Tuple, ast.List)) else [row]
                    )
                    if len(values) != len(names):
                        continue
                    try:
                        environment = {
                            name: ast.literal_eval(value)
                            for name, value in zip(names, values)
                        }
                        old_value = environment[expected_name.id]
                    except (ValueError, TypeError, KeyError):
                        continue
                    actual, ok = call_oracle(call, environment)
                    if ok and actual != old_value:
                        add_edit(values[expected_index], actual)

    for start, end, replacement in sorted(edits, reverse=True):
        source = source[:start] + replacement + source[end:]
    return source.decode("utf-8")
