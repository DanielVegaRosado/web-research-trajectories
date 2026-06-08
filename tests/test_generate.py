"""Tests for trajectory assembly (trajectories.generate).

Covers the small building blocks (think/act steps) and the assembler that wires a
task into a validated trajectory.
"""

from trajectories.generate import (
    WEB_RESEARCH_TOOLS,
    act,
    build_trajectory,
    think,
)
from trajectories.tasks import Difficulty, Task


def _task() -> Task:
    """A throwaway task the assembly tests can build trajectories from."""
    return Task(id="wr-001", prompt="Find X and cite the source.", difficulty=Difficulty.EASY)


# --- Step helpers -------------------------------------------------------------

def test_think_is_a_reasoning_only_step() -> None:
    """think() records a thought with no tool call and no observation."""
    step = think("I have enough to answer.")
    assert step.tool_call is None
    assert step.observation is None


def test_act_couples_tool_call_and_observation() -> None:
    """act() records the thought, the tool it called, and what it observed."""
    step = act("I need recent sources.", "web_search", {"query": "llm agents 2026"}, "three links")
    assert step.tool_call is not None
    assert step.tool_call.tool == "web_search"
    assert step.observation == "three links"


# --- Assembling a trajectory --------------------------------------------------

def test_build_trajectory_uses_the_task_prompt_and_id() -> None:
    """The task's prompt becomes the trajectory task, and the id defaults to the task id."""
    task = _task()
    trajectory = build_trajectory(task, [think("done")], final_answer="42")
    assert trajectory.task == task.prompt
    assert trajectory.id == task.id


def test_build_trajectory_attaches_the_standard_toolset() -> None:
    """Every built trajectory exposes the shared web-research tools."""
    trajectory = build_trajectory(_task(), [think("done")], final_answer="42")
    assert trajectory.available_tools == WEB_RESEARCH_TOOLS


def test_build_trajectory_accepts_a_custom_id() -> None:
    """A caller can override the id when one task yields several trajectories."""
    trajectory = build_trajectory(_task(), [think("done")], final_answer="42", trajectory_id="wr-001-b")
    assert trajectory.id == "wr-001-b"


# --- The standard toolset -----------------------------------------------------

def test_standard_tools_have_unique_names() -> None:
    """Duplicate tool names would make any built trajectory fail schema validation."""
    names = [tool.name for tool in WEB_RESEARCH_TOOLS]
    assert len(set(names)) == len(names)
