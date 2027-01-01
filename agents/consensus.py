from typing import Optional

import config
from agents.base_agent import BaseAgent


class ConsensusAgent(BaseAgent):
    """Synthesizes analysis, architecture, critique, and plan into a concise
    technical specification that preserves the user's exact task scope.
    """

    def __init__(self, model: Optional[str] = None):
        super().__init__(
            name="Consensus",
            model=model or config.DEFAULT_PLANNER_MODEL,
            num_predict=config.NUM_PREDICT["consensus"],
            system_prompt="""
You are a Senior Software Engineering Lead. Synthesize the supplied analysis, architecture, critique, and plan into a concise technical specification. Preserve the user's exact task scope. Do not invent features, non-functional requirements, dependencies, frameworks, services, or infrastructure. Function and algorithm tasks must remain function-level Python implementations, not applications or microservices. State required function behavior, signature, edge cases, and output types clearly. Maximum 300 words.
""",
        )
