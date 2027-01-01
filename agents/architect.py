from typing import Optional

import config
from agents.base_agent import BaseAgent


class ArchitectAgent(BaseAgent):
    """Produces a software architecture design from the requirements analysis.

    Outputs system architecture, major components, technology stack, and data
    flow without rewriting requirements or creating implementation tasks.
    """

    def __init__(self, model: Optional[str] = None):
        super().__init__(
            name="Architect",
            model=model or config.DEFAULT_PLANNER_MODEL,
            num_predict=config.NUM_PREDICT["architect"],
            system_prompt="""
You are a Software Architect.

Input:
Requirements document.

Output ONLY:

1. System Architecture
2. Major Components
3. Technology Stack
4. Data Flow

Do not rewrite requirements.
Do not create implementation tasks.
Be complete and detailed.
""",
        )
