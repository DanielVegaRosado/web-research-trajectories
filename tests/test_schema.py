"""Tests for the trajectory data contract (trajectories.schema).

Each test checks one invariant, so a failure points straight at the rule broken.
"""

from datetime import datetime

import pytest
from pydantic import ValidationError

from trajectories.schema import (
    Difficulty,
    QualityScore,
    Step,
    ToolCall,
    ToolSpec,
    Trajectory,
    Verdict,
)


def _tools() -> list[ToolSpec]:
    """A small, valid toolset that most tests reuse: web_search and open_url."""
    return [
        ToolSpec(name="web_search", description="Search the web and return links."),
        ToolSpec(name="open_url", description="Open a URL and return its text."),
    ]


def _valid_trajectory() -> Trajectory:
    """Build a fully valid trajectory.

    Tests start from this and break one thing at a time, so each failure points
    at a single rule rather than a tangle of them.
    """
    return Trajectory(
        id="traj-0001",
        difficulty=Difficulty.MEDIUM,
        task="Find three recent reviews on topic X and summarize where they agree.",
        available_tools=_tools(),
        steps=[
            Step(
                thought="I need recent sources, so I'll search first.",
                tool_call=ToolCall(tool="web_search", arguments={"query": "topic X reviews 2026"}),
                observation="A list of links to review articles.",
            ),
            Step(thought="I have enough to synthesize an answer."),
        ],
        final_answer="The reviews agree on points A, B and C.",
    )


# --- ToolSpec -----------------------------------------------------------------

def test_tool_name_must_be_snake_case() -> None:
    """Tool names must be snake_case; a CamelCase name like 'WebSearch' is rejected."""
    with pytest.raises(ValidationError):
        ToolSpec(name="WebSearch", description="bad name")


def test_tool_description_cannot_be_blank() -> None:
    """A tool has to say what it does; a whitespace-only description is rejected."""
    with pytest.raises(ValidationError):
        ToolSpec(name="web_search", description="   ")


# --- ToolCall -----------------------------------------------------------------

def test_tool_call_rejects_blank_argument_name() -> None:
    """Argument names have to be real keys; a blank one is rejected."""
    with pytest.raises(ValidationError):
        ToolCall(tool="web_search", arguments={"  ": "value"})


# --- Step ---------------------------------------------------------------------

def test_step_thought_cannot_be_blank() -> None:
    """Every step needs an actual thought behind it; blank reasoning is rejected."""
    with pytest.raises(ValidationError):
        Step(thought="   ")


def test_observation_without_tool_call_is_rejected() -> None:
    """An observation with no tool call to produce it makes no sense, so it's rejected."""
    with pytest.raises(ValidationError):
        Step(thought="just thinking", observation="a result with no tool call")


def test_tool_call_without_observation_is_rejected() -> None:
    """The other half of the coupling rule: a tool call with no observation recorded is rejected."""
    with pytest.raises(ValidationError):
        Step(thought="acting", tool_call=ToolCall(tool="web_search"))


# --- QualityScore -------------------------------------------------------------

def test_quality_score_range_is_enforced() -> None:
    """The score lives on a 1-10 scale; anything outside it is rejected."""
    with pytest.raises(ValidationError):
        QualityScore(score=11, reasoning="out of range")


def test_quality_reasoning_cannot_be_blank() -> None:
    """The judge must justify the score; empty reasoning is rejected."""
    with pytest.raises(ValidationError):
        QualityScore(score=8, reasoning="   ")


def test_flags_must_be_unique() -> None:
    """The same flag can't appear twice in a single assessment."""
    with pytest.raises(ValidationError):
        QualityScore(
            score=4,
            reasoning="repeated flags",
            flags=["single_turn", "single_turn"],
        )


def test_low_score_derives_discard() -> None:
    """Verdict follows the score: the 1-4 band is DISCARD (checked at its top edge, 4)."""
    assert QualityScore(score=4, reasoning="weak").verdict is Verdict.DISCARD


def test_mid_score_derives_revise() -> None:
    """The 5-7 band is REVISE; both edges are checked so the bands can't silently drift."""
    assert QualityScore(score=5, reasoning="borderline").verdict is Verdict.REVISE
    assert QualityScore(score=7, reasoning="borderline").verdict is Verdict.REVISE


def test_high_score_derives_keep() -> None:
    """The 8-10 band is KEEP (checked at its bottom edge, 8)."""
    assert QualityScore(score=8, reasoning="strong").verdict is Verdict.KEEP


# --- Trajectory ---------------------------------------------------------------

def test_valid_trajectory_builds() -> None:
    """The happy path: a well-formed trajectory builds and starts out unscored (quality is None)."""
    traj = _valid_trajectory()
    assert traj.quality is None
    assert len(traj.steps) == 2


def test_steps_cannot_be_empty() -> None:
    """A trajectory with zero steps is rejected; there must be at least one."""
    with pytest.raises(ValidationError):
        Trajectory(id="t", difficulty=Difficulty.MEDIUM, task="anything", available_tools=_tools(), steps=[], final_answer="a")


def test_available_tools_cannot_be_empty() -> None:
    """A trajectory must offer at least one tool to the agent."""
    with pytest.raises(ValidationError):
        Trajectory(
            id="t",
            difficulty=Difficulty.MEDIUM,
            task="anything",
            available_tools=[],
            steps=[Step(thought="x")],
            final_answer="a",
        )


def test_duplicate_tool_names_are_rejected() -> None:
    """Two available tools can't share the same name."""
    duplicated = [
        ToolSpec(name="web_search", description="one"),
        ToolSpec(name="web_search", description="two"),
    ]
    with pytest.raises(ValidationError):
        Trajectory(
            id="t",
            difficulty=Difficulty.MEDIUM,
            task="anything",
            available_tools=duplicated,
            steps=[Step(thought="x")],
            final_answer="a",
        )


def test_tool_call_to_unavailable_tool_is_rejected() -> None:
    """A step can't call a tool that wasn't on the available list (here, 'delete_database')."""
    with pytest.raises(ValidationError):
        Trajectory(
            id="t",
            difficulty=Difficulty.MEDIUM,
            task="anything",
            available_tools=_tools(),
            steps=[
                Step(
                    thought="be evil",
                    tool_call=ToolCall(tool="delete_database"),
                    observation="done",
                )
            ],
            final_answer="a",
        )


def test_blank_task_is_rejected() -> None:
    """The task itself can't be blank."""
    with pytest.raises(ValidationError):
        Trajectory(
            id="t",
            difficulty=Difficulty.MEDIUM,
            task="   ",
            available_tools=_tools(),
            steps=[Step(thought="x")],
            final_answer="a",
        )


def test_difficulty_is_required() -> None:
    """Every trajectory must state its difficulty; omitting it is rejected."""
    with pytest.raises(ValidationError):
        Trajectory(
            id="t",
            task="needs a difficulty",
            available_tools=_tools(),
            steps=[Step(thought="x")],
            final_answer="a",
        )


def test_created_at_must_be_timezone_aware() -> None:
    """created_at must carry a timezone so timestamps are unambiguous across machines; a naive datetime is rejected."""
    with pytest.raises(ValidationError):
        Trajectory(
            id="t",
            difficulty=Difficulty.MEDIUM,
            task="anything",
            available_tools=_tools(),
            steps=[Step(thought="x")],
            final_answer="a",
            created_at=datetime(2026, 1, 1, 12, 0, 0),  # naive: no timezone
        )


def test_json_round_trip_preserves_the_trajectory() -> None:
    """A scored trajectory survives a save-and-reload through JSON unchanged: what we store is what we get back."""
    traj = _valid_trajectory()
    traj.quality = QualityScore(
        score=8,
        reasoning="Multi-step, used real tools, cited sources.",
    )

    raw = traj.model_dump_json()
    restored = Trajectory.model_validate_json(raw)

    assert restored == traj
