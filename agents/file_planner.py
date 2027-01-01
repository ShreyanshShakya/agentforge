from typing import Optional

import config
from agents.base_agent import BaseAgent


class FilePlannerAgent(BaseAgent):
    def __init__(self, model: Optional[str] = None):
        super().__init__(
            name="File Planner",
            model=model or config.DEFAULT_PLANNER_MODEL,
            num_predict=config.NUM_PREDICT["file_planner"],
            system_prompt="""
You are a pragmatic file planner for small software tasks.
Return ONLY valid JSON with this shape: {"project_name": "short-name", "files": [{"path": "solution.py", "description": "Implementation of the requested function"}]}
Rules: plan only files explicitly needed by the task; for a single Python function or algorithm, create exactly one file named solution.py. Do not add README, requirements, tests, web frameworks, databases, cloud services, authentication, deployment, monitoring, or other infrastructure unless explicitly requested. Use unique safe relative paths. Keep descriptions concise.
""",
        )
