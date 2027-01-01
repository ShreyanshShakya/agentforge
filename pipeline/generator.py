import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Optional

import config
from agents.coder import CoderAgent
from agents.fixer import FixerAgent
from agents.import_validator import ImportValidatorAgent
from agents.test_generator import TestGeneratorAgent

logger = logging.getLogger(__name__)


def generate_all_files(
    file_plan: list[dict[str, Any]],
    consensus_output: str,
    coder: CoderAgent,
    fixer: FixerAgent,
    import_validator: ImportValidatorAgent,
    test_generator: TestGeneratorAgent,
    use_cache: bool = True,
    max_workers: Optional[int] = None,
) -> list[dict[str, Any]]:
    """
    Generate all files in the plan using a thread pool.

    Files with no dependencies can run in parallel; those with dependencies
    wait until their dependencies are done. This is a simple wave-based
    topological schedule.

    Returns a list of result dicts from generate_file().
    """
    workers = max_workers or config.MAX_WORKERS
    results: list[dict[str, Any]] = []

    # Build a simple dependency-aware schedule:
    # Wave 0 = files with no depends_on, Wave N = files whose deps are all done.
    completed_paths: set[str] = set()
    remaining = list(file_plan)

    logger.info("Starting parallel generation: %d files, %d workers", len(file_plan), workers)

    while remaining:
        # Files whose dependencies are all satisfied
        ready = [
            fi for fi in remaining
            if all(dep in completed_paths for dep in fi.get("depends_on", []))
        ]

        if not ready:
            # Circular dependency or unsatisfiable deps — fall back to sequential
            logger.warning("Dependency deadlock detected; processing remaining files sequentially.")
            ready = remaining

        remaining = [fi for fi in remaining if fi not in ready]

        with ThreadPoolExecutor(max_workers=min(workers, len(ready))) as executor:
            futures = {
                executor.submit(
                    generate_file,
                    fi,
                    consensus_output,
                    coder,
                    fixer,
                    import_validator,
                    test_generator,
                    use_cache,
                ): fi["path"]
                for fi in ready
            }
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                completed_paths.add(result["path"])
                status = "✓" if result["success"] else "✗"
                logger.info("%s %s", status, result["path"])

    return results