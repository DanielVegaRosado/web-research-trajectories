"""Tests for reading and writing trajectories (trajectories.storage)."""

from trajectories.generate import act, build_trajectory, think
from trajectories.schema import Trajectory
from trajectories.storage import load_all_trajectories, load_trajectory, save_trajectory
from trajectories.tasks import Difficulty, Task


def _trajectory(trajectory_id: str = "wr-001") -> Trajectory:
    """A small valid trajectory the storage tests can write and read back."""
    task = Task(id="wr-001", prompt="Find X and cite the source.", difficulty=Difficulty.EASY)
    return build_trajectory(
        task,
        [act("search", "web_search", {"query": "x"}, "links"), think("answer")],
        final_answer="42",
        trajectory_id=trajectory_id,
    )


def test_save_writes_named_json_file(tmp_path) -> None:
    """A trajectory is written as <id>.json inside the target directory."""
    path = save_trajectory(_trajectory(), tmp_path)
    assert path == tmp_path / "wr-001.json"
    assert path.exists()


def test_save_then_load_round_trips(tmp_path) -> None:
    """What we save is what we load back: the trajectory survives the JSON round-trip unchanged."""
    original = _trajectory()
    path = save_trajectory(original, tmp_path)
    assert load_trajectory(path) == original


def test_load_all_returns_every_trajectory_sorted_by_id(tmp_path) -> None:
    """load_all reads the whole folder and orders it by id, regardless of write order."""
    save_trajectory(_trajectory("wr-002"), tmp_path)
    save_trajectory(_trajectory("wr-001"), tmp_path)
    assert [trajectory.id for trajectory in load_all_trajectories(tmp_path)] == ["wr-001", "wr-002"]


def test_load_all_of_a_missing_directory_is_empty(tmp_path) -> None:
    """Summarizing before the first save should not blow up; a missing folder is empty."""
    assert load_all_trajectories(tmp_path / "missing") == []
