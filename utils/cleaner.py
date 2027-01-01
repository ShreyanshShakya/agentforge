"""
utils/cleaner.py
Centralises all regex-based LLM output cleaning so agents don't duplicate it.
"""

import ast
import re


def strip_markdown(code: str) -> str:
    """Remove markdown code fences and FILE:/END_FILE markers from LLM output."""
    code = re.sub(r"FILE:.*?\n", "", code)
    code = code.replace("END_FILE", "")
    code = re.sub(r"```[a-zA-Z]*\n?", "", code)
    code = re.sub(r"```\n?", "", code)
    return code.strip()


def extract_python_code(raw: str) -> tuple[str | None, str]:
    """Extract one valid Python fence, or accept plain Python only if it parses."""
    if not isinstance(raw, str) or not raw.strip():
        return None, "empty_output"
    blocks = re.findall(
        r"```(?:python|py)\s*\n(.*?)```", raw, flags=re.IGNORECASE | re.DOTALL
    )
    if len(blocks) == 1:
        candidate, mode = blocks[0].strip(), "python_fence"
    elif len(blocks) > 1:
        return None, "multiple_python_blocks"
    else:
        candidate, mode = raw.strip(), "plain_python"
    candidate = re.sub(r"(?m)^FILE:.*\n?", "", candidate)
    candidate = re.sub(r"(?m)^END_FILE\s*$", "", candidate).strip()
    try:
        ast.parse(candidate)
    except SyntaxError as exc:
        return None, f"syntax_error:{exc.msg}:line_{exc.lineno}"
    return candidate, mode
