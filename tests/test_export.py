"""Tests for exporting the dataset to JSON Lines (trajectories.export)."""

from trajectories.export import to_jsonl
from trajectories.generate import build_trajectory, think
from trajectories.judge import judge
from trajectories.schema import Trajectory
from trajectories.tasks import Difficulty, Task

_TASK = Task(id="wr-001", prompt="Find X and cite the source.", difficulty=Difficulty.EASY)


def _scored(trajectory_id: str, score: int, *, synthetic: bool = False) -> Trajectory:
    """A scored trajectory, marked synthetic via generator_model when asked."""
    trajectory = build_trajectory(
        _TASK,
        [think("done")],
        final_answer="42",
        generator_model="concierge (synthetic negative)" if synthetic else "concierge",
        trajectory_id=trajectory_id,
    )
    return judge(trajectory, score=score, reasoning="ok")


def test_each_trajectory_is_one_line_of_valid_json() -> None:
    """JSONL means one trajectory per line, and each line round-trips through the schema."""
    text = to_jsonl([_scored("wr-001", 9), _scored("wr-002", 8)])
    lines = text.splitlines()
    assert len(lines) == 2
    assert [Trajectory.model_validate_json(line).id for line in lines] == ["wr-001", "wr-002"]


def test_synthetic_negatives_are_excluded_by_default() -> None:
    """The published artifact is the real work; synthetic negatives are dropped."""
    text = to_jsonl([_scored("wr-001", 9), _scored("neg-001", 2, synthetic=True)])
    assert text.count("\n") == 1
    assert "neg-001" not in text


def test_synthetic_negatives_are_kept_when_asked() -> None:
    """Including the negatives is available for callers that want the full set."""
    text = to_jsonl(
        [_scored("wr-001", 9), _scored("neg-001", 2, synthetic=True)],
        include_synthetic=True,
    )
    assert text.count("\n") == 2
    assert "neg-001" in text


def test_empty_dataset_exports_nothing() -> None:
    """No trajectories yields an empty file, not a stray blank line."""
    assert to_jsonl([]) == ""
