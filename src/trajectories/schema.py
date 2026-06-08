"""Data model for agent trajectories.

A trajectory is a step-by-step record of an agent solving a task with tools:
think, act, observe, repeat, then answer. Pydantic validates each one on
construction and handles JSON serialization, so an invalid trajectory never
reaches the rest of the system. Only the data contract lives here -- generation
and scoring build on these types.
"""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Annotated, Any

from pydantic import BaseModel, Field, StringConstraints, computed_field, field_validator, model_validator

# Reusable field types, defined once and shared by the models below.
NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
ToolName = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[a-z][a-z0-9_]*$")]  # snake_case, e.g. web_search
Slug = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[A-Za-z0-9._-]+$")]  # url/file-safe id slug

# Score bounds, and the bands that map a score to its verdict: 1-4 discard, 5-7 revise, 8-10 keep.
MIN_SCORE = 1
MAX_SCORE = 10
MAX_DISCARD_SCORE = 4
MAX_REVISE_SCORE = 7


class ToolSpec(BaseModel):
    """A tool the agent may use while solving a task."""

    name: ToolName = Field(description="Identifier the agent uses to call the tool, e.g. 'web_search'.")
    description: NonEmptyText = Field(description="What the tool does, as shown to the agent.")


class ToolCall(BaseModel):
    """A single tool invocation. Whether the tool is actually available is checked on the Trajectory."""

    tool: ToolName = Field(description="Name of the tool invoked; must match an available ToolSpec.name.")
    arguments: dict[str, Any] = Field(default_factory=dict, description="Arguments passed to the tool.")

    @field_validator("arguments")
    @classmethod
    def _reject_blank_argument_names(cls, arguments: dict[str, Any]) -> dict[str, Any]:
        if any(not name.strip() for name in arguments):
            raise ValueError("argument names must be non-empty")
        return arguments


class Step(BaseModel):
    """One step of a trajectory: a thought, an optional tool call, and its result.

    A tool call and its observation go together: either the agent acted and saw a
    result, or it only reasoned (usually the final step). One without the other
    would not make sense.
    """

    thought: NonEmptyText = Field(description="The agent's reasoning before acting this step.")
    tool_call: ToolCall | None = Field(default=None, description="The tool the agent called this step, if any.")
    observation: NonEmptyText | None = Field(default=None, description="The tool's result, if a tool was called.")

    @model_validator(mode="after")
    def _tool_call_and_observation_are_coupled(self) -> Step:
        if (self.tool_call is None) != (self.observation is None):
            raise ValueError("tool_call and observation must both be present or both absent")
        return self


class Verdict(str, Enum):
    """What to do with a trajectory once the judge has scored it."""

    KEEP = "keep"
    REVISE = "revise"
    DISCARD = "discard"


class QualityScore(BaseModel):
    """The judge's assessment of a trajectory.

    The judge sets the score; the verdict is derived from it by fixed bands, so the
    two can never disagree. Reasoning and flags record why.
    """

    score: int = Field(ge=MIN_SCORE, le=MAX_SCORE, description="Overall quality, 1 (worst) to 10 (best).")
    reasoning: NonEmptyText = Field(description="Why the judge gave this score.")
    flags: list[NonEmptyText] = Field(
        default_factory=list,
        description="Specific issues found, e.g. 'hallucinated_source', 'single_turn'.",
    )

    @field_validator("flags")
    @classmethod
    def _flags_are_unique(cls, flags: list[str]) -> list[str]:
        if len(set(flags)) != len(flags):
            raise ValueError("flags must not contain duplicates")
        return flags

    @computed_field
    @property
    def verdict(self) -> Verdict:
        """Keep, revise or discard -- read off the score's band, never set by hand."""
        if self.score <= MAX_DISCARD_SCORE:
            return Verdict.DISCARD
        if self.score <= MAX_REVISE_SCORE:
            return Verdict.REVISE
        return Verdict.KEEP


class Difficulty(str, Enum):
    """How hard a task is. Three coarse buckets on purpose: a finer scale would be
    false precision and slower to label consistently."""

    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class Trajectory(BaseModel):
    """A full record of an agent solving a task, step by step -- the core data unit.

    `quality` stays None until the judge fills it in. The checks here span the
    whole trajectory (unique tool names, every call pointing at an available
    tool), which the smaller models can't see on their own.
    """

    model_config = {"extra": "forbid"}

    id: Slug = Field(description="Unique identifier for this trajectory.")
    domain: NonEmptyText = Field(default="web_research", description="Task domain, e.g. 'web_research'.")
    difficulty: Difficulty = Field(description="How hard the task is: easy, medium or hard.")
    task: NonEmptyText = Field(description="The task the agent was asked to solve.")
    available_tools: list[ToolSpec] = Field(
        min_length=1,
        description="The tools the agent was allowed to use for this task (at least one).",
    )
    steps: list[Step] = Field(min_length=1, description="The ordered steps the agent took (at least one).")
    final_answer: NonEmptyText = Field(description="The agent's final answer to the task.")
    quality: QualityScore | None = Field(
        default=None,
        description="The judge's score; None until the trajectory has been scored.",
    )
    generator_model: NonEmptyText | None = Field(
        default=None,
        description="Model that produced the trajectory, e.g. 'claude-opus-4-8'.",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="When the trajectory was generated (UTC, timezone-aware).",
    )

    @field_validator("created_at")
    @classmethod
    def _created_at_is_timezone_aware(cls, moment: datetime) -> datetime:
        if moment.tzinfo is None:
            raise ValueError("created_at must be timezone-aware (use UTC)")
        return moment

    @model_validator(mode="after")
    def _tool_names_are_unique(self) -> Trajectory:
        names = [tool.name for tool in self.available_tools]
        if len(set(names)) != len(names):
            raise ValueError("available_tools must not contain duplicate names")
        return self

    @model_validator(mode="after")
    def _tool_calls_reference_available_tools(self) -> Trajectory:
        available = {tool.name for tool in self.available_tools}
        for index, step in enumerate(self.steps):
            if step.tool_call is not None and step.tool_call.tool not in available:
                raise ValueError(
                    f"step {index} calls unknown tool {step.tool_call.tool!r}; "
                    f"available tools are {sorted(available)}"
                )
        return self
