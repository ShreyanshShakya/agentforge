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
    return {n.name for n in tree.body
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            and not n.name.startswith("_")}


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
                    [f"{module} import *"] if any(a.name == "*" for a in node.names)
                    else [f"{module}.{a.name}" for a in node.names if a.name not in allowed]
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
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.name in public:
            errors.append(node.name)
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            errors.extend(n.id for t in targets for n in ast.walk(t)
                          if isinstance(n, ast.Name) and n.id in public)
    return sorted(set(errors))


def invalid_parametrize_contract(code: str, benchmark_mode: bool = False) -> list[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    standard = {"capsys", "capfd", "caplog", "monkeypatch", "tmp_path", "tmp_path_factory",
                "tmpdir", "tmpdir_factory", "request", "pytestconfig", "recwarn"}
    fixtures = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                and any(isinstance(d, ast.Call) and isinstance(d.func, ast.Attribute)
                        and isinstance(d.func.value, ast.Name) and d.func.value.id == "pytest"
                        and d.func.attr == "fixture" for d in n.decorator_list)}
    errors = []
    for fn in tree.body:
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or not fn.name.startswith("test"):
            continue
        args = {a.arg for a in list(fn.args.posonlyargs) + list(fn.args.args) + list(fn.args.kwonlyargs)}
        params = set()
        for dec in fn.decorator_list:
            if not (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute)
                    and isinstance(dec.func.value, ast.Attribute)
                    and isinstance(dec.func.value.value, ast.Name)
                    and dec.func.value.value.id == "pytest" and dec.func.value.attr == "mark"
                    and dec.func.attr == "parametrize" and dec.args):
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
            if not names or any(not isinstance(x, str) or not x.isidentifier() for x in names):
                errors.append(f"{fn.name}: invalid parametrize names")
                continue
            missing = sorted(set(names) - args)
            if missing:
                errors.append(f"{fn.name}: parametrize names missing from signature: {', '.join(missing)}")
            params.update(names)
        if benchmark_mode:
            missing = sorted(args - params - standard - fixtures)
            if missing:
                errors.append(f"{fn.name}: unavailable benchmark fixtures: {', '.join(missing)}")
    return errors


def oracle_correct_literal_expectations(code: str, oracle_code: str) -> str:
    """Correct direct literal expected values using trusted source; preserve assertion inputs."""
    try:
        tree, oracle_tree = ast.parse(code), ast.parse(oracle_code)
    except SyntaxError:
        return code
    funcs = {n.name for n in oracle_tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
             and n.name in public_source_symbols(oracle_code)}
    lines, offset = [], 0
    for line in code.splitlines(keepends=True):
        lines.append(offset)
        offset += len(line.encode("utf-8"))
    source = code.encode("utf-8")
    runner = ("import json,sys\np=json.load(sys.stdin)\nns={}\n"
              "exec(compile(p['source'],'<oracle>','exec'),ns)\n"
              "print(json.dumps(ns[p['name']](*p['args'],**p['kwargs'])))\n")
    edits = []
    for item in ast.walk(tree):
        if not isinstance(item, ast.Assert) or not isinstance(item.test, ast.Compare):
            continue
        cmp = item.test
        if len(cmp.ops) != 1 or not isinstance(cmp.ops[0], ast.Eq):
            continue
        call, expected = cmp.left, cmp.comparators[0]
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Name) or call.func.id not in funcs:
            continue
        try:
            args = [ast.literal_eval(a) for a in call.args]
            kwargs = {k.arg: ast.literal_eval(k.value) for k in call.keywords if k.arg}
            if len(kwargs) != len(call.keywords):
                continue
            old = ast.literal_eval(expected)
            payload = json.dumps({"source": oracle_code, "name": call.func.id, "args": args, "kwargs": kwargs})
            result = subprocess.run(["python", "-c", runner], input=payload, capture_output=True,
                                    text=True, timeout=min(config.SUBPROCESS_TIMEOUT, 10))
            if result.returncode:
                continue
            new = json.loads(result.stdout)
        except (ValueError, TypeError, OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
            continue
        if old != new:
            start = lines[expected.lineno - 1] + expected.col_offset
            end = lines[expected.end_lineno - 1] + expected.end_col_offset
            edits.append((start, end, repr(new).encode("utf-8")))
    for start, end, value in sorted(edits, reverse=True):
        source = source[:start] + value + source[end:]
    return source.decode("utf-8")
