"""Core package for generating and quality-scoring agent trajectories.

The data model lives in :mod:`trajectories.schema` and is the single source of
truth for what a trajectory is. Everything else (task banks, generation, the
quality judge) is built on top of these types.
"""

from trajectories.schema import (
    Difficulty,
    QualityScore,
    Step,
    ToolCall,
    ToolSpec,
    Trajectory,
    Verdict,
)
from trajectories.tasks import (
    SEED_TASKS,
    Task,
)
from trajectories.generate import (
    WEB_RESEARCH_TOOLS,
    act,
    build_trajectory,
    think,
)
from trajectories.storage import (
    load_trajectory,
    save_trajectory,
)
from trajectories.judge import (
    COMMON_FLAGS,
    judge,
)

__all__ = [
    "QualityScore",
    "Step",
    "ToolCall",
    "ToolSpec",
    "Trajectory",
    "Verdict",
    "Difficulty",
    "Task",
    "SEED_TASKS",
    "WEB_RESEARCH_TOOLS",
    "build_trajectory",
    "think",
    "act",
    "load_trajectory",
    "save_trajectory",
    "COMMON_FLAGS",
    "judge",
]
