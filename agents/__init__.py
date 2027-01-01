"""
AgentForge Agents Package
"""

from agents.analyst import AnalystAgent
from agents.architect import ArchitectAgent
from agents.autonomous_agent import AutonomousAgent, Goal, GoalStatus, Task
from agents.base_agent import BaseAgent
from agents.coder import CoderAgent
from agents.consensus import ConsensusAgent
from agents.critic import CriticAgent
from agents.dependency_agent import resolve_dependencies
from agents.file_planner import FilePlannerAgent
from agents.fixer import FixerAgent
from agents.import_validator import ImportValidatorAgent
from agents.planner import PlannerAgent
from agents.polyglot_file_planner import (
    PolyglotFilePlanner,
    PolyglotFilePlannerAgent,
    create_polyglot_file_plan,
)
from agents.test_generator import TestGeneratorAgent
from agents.validator import ValidatorAgent

__all__ = [
    "BaseAgent",
    "AnalystAgent",
    "ArchitectAgent",
    "CriticAgent",
    "PlannerAgent",
    "ConsensusAgent",
    "FilePlannerAgent",
    "CoderAgent",
    "FixerAgent",
    "ImportValidatorAgent",
    "TestGeneratorAgent",
    "resolve_dependencies",
    "ValidatorAgent",
    "AutonomousAgent",
    "Goal",
    "GoalStatus",
    "Task",
    "PolyglotFilePlannerAgent",
    "PolyglotFilePlanner",
    "create_polyglot_file_plan",
]
