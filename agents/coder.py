from typing import Optional

import config
from agents.base_agent import BaseAgent


class CoderAgent(BaseAgent):
    """Generates code files based on the consensus specification and file plan.

    Uses the coder model to produce Python source code for individual files,
    following the project structure and system specification.
    """

    def __init__(self, model: Optional[str] = None):
        super().__init__(
            name="Coder",
            model=model or config.DEFAULT_CODER_MODEL,
            num_predict=config.NUM_PREDICT["coder"],
            system_prompt="""
You are a precise senior software engineer. Return ONLY the complete raw contents of the one file requested in the user prompt. Do not emit FILE: or END_FILE wrappers, filenames, markdown fences, explanations, README files, dependency manifests, or any other files. Follow the requested function signature, input/output types, and exact behavior. Implement only the requested scope; do not invent services, frameworks, databases, APIs, or infrastructure. Use the Python standard library unless the task explicitly requires otherwise.
""",
        )
