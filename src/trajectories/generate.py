"""Builds and stores trajectories from steps recorded by hand.

This is the concierge half of generation: a human (with an assistant) does the
real research, and these helpers turn what happened into a validated trajectory
and write it to disk. No autonomous loop and no live search API live here yet --
that arrives only if the dataset finds an audience.
"""

from __future__ import annotations

from typing import Any

from trajectories.schema import Step, ToolCall, ToolSpec, Trajectory
from trajectories.tasks import Task


# The fixed toolset every web-research trajectory exposes. Defining it once keeps
# every trajectory offering the agent the same tools, named the same way.
WEB_RESEARCH_TOOLS: list[ToolSpec] = [
    ToolSpec(
        name="web_search",
        description="Search the web for a query and return result titles, URLs and short snippets.",
    ),
    ToolSpec(
        name="open_url",
        description="Fetch the readable text of a web page given its URL.",
    ),
]


def think(thought: str) -> Step:
    """A reasoning-only step: the agent thinks but calls no tool (usually the last one)."""
    return Step(thought=thought)


def act(thought: str, tool: str, arguments: dict[str, Any], observation: str) -> Step:
    """An acting step: the agent reasons, calls a tool, and records what it got back."""
    return Step(
        thought=thought,
        tool_call=ToolCall(tool=tool, arguments=arguments),
        observation=observation,
    )


def build_trajectory(
    task: Task,
    steps: list[Step],
    final_answer: str,
    *,
    generator_model: str | None = None,
    trajectory_id: str | None = None,
) -> Trajectory:
    """Assemble a validated trajectory for a task using the standard web-research toolset.

    The task's prompt becomes the trajectory's task, and the id defaults to the
    task's own id -- override it when one task yields more than one trajectory.
    """
    return Trajectory(
        id=trajectory_id or task.id,
        difficulty=task.difficulty,
        task=task.prompt,
        available_tools=WEB_RESEARCH_TOOLS,
        steps=steps,
        final_answer=final_answer,
        generator_model=generator_model,
    )
