"""
AgentForge Utils Package
"""

from utils.cleaner import strip_markdown
from utils.compiler import check_python_file
from utils.file_writer import save_generated_project
from utils.git_integration import (
    GitAgentCallbacks,
    GitConfig,
    GitIntegration,
    GitStatus,
    auto_commit_generated,
)
from utils.json_parser import parse_json
from utils.language import (
    LANGUAGE_CONFIGS,
    detect_language,
    get_build_command,
    get_file_template,
    get_language_agent_prompt,
    get_language_config,
    get_package_install_command,
    get_run_command,
    get_test_command,
    get_validator_command,
)
from utils.memory import (
    MemoryEntry,
    MemoryStore,
    get_memory_store,
    recall_relevant,
    remember_architecture,
    remember_code_pattern,
    remember_decision,
    remember_error_fix,
    remember_requirement,
)

__all__ = [
    "strip_markdown",
    "check_python_file",
    "parse_json",
    "save_generated_project",
    "detect_language",
    "get_language_config",
    "get_validator_command",
    "get_test_command",
    "get_build_command",
    "get_run_command",
    "get_package_install_command",
    "get_language_agent_prompt",
    "get_file_template",
    "LANGUAGE_CONFIGS",
    "MemoryStore",
    "MemoryEntry",
    "get_memory_store",
    "remember_decision",
    "remember_code_pattern",
    "remember_error_fix",
    "remember_architecture",
    "remember_requirement",
    "recall_relevant",
    "GitIntegration",
    "GitConfig",
    "GitStatus",
    "auto_commit_generated",
    "GitAgentCallbacks",
]
