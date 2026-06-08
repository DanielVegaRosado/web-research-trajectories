"""Tests for the quality judge (trajectories.judge).

Covers attaching a score, the verdict derived from it, recorded flags, and that
judging leaves the original trajectory untouched.
"""

from trajectories.generate import build_trajectory, think
from trajectories.judge import COMMON_FLAGS, judge
from trajectories.schema import Verdict
from trajectories.tasks import Difficulty, Task


def _trajectory():
    """An unscored trajectory for the judge to assess."""
    task = Task(id="wr-001", prompt="Find X and cite the source.", difficulty=Difficulty.EASY)
    return build_trajectory(task, [think("done")], final_answer="42")


def test_judge_attaches_score_and_reasoning() -> None:
    """Judging fills in the quality with the score and reasoning given."""
    scored = judge(_trajectory(), score=9, reasoning="Multi-step, official sources, cited.")
    assert scored.quality is not None
    assert scored.quality.score == 9
    assert scored.quality.reasoning == "Multi-step, official sources, cited."


def test_judge_derives_verdict_from_score() -> None:
    """A high score lands in the KEEP band, set by the schema rather than the caller."""
    scored = judge(_trajectory(), score=9, reasoning="strong")
    assert scored.quality.verdict is Verdict.KEEP


def test_judge_records_flags_and_can_discard() -> None:
    """A failing score discards, and the flag explaining why is kept."""
    scored = judge(_trajectory(), score=3, reasoning="Invented a source.", flags=["hallucinated_source"])
    assert scored.quality.verdict is Verdict.DISCARD
    assert "hallucinated_source" in scored.quality.flags


def test_judge_does_not_mutate_the_original() -> None:
    """Judging returns a scored copy and leaves the input trajectory unscored."""
    original = _trajectory()
    judge(original, score=9, reasoning="strong")
    assert original.quality is None


def test_common_flags_are_unique() -> None:
    """The suggested flag vocabulary has no accidental duplicates."""
    assert len(set(COMMON_FLAGS)) == len(COMMON_FLAGS)
