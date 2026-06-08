"""Reads and writes trajectories as JSON files on disk.

Generation writes trajectories and judging reads them back to score them, so the
persistence lives here once rather than being copied into either module.
"""

from __future__ import annotations

from pathlib import Path

from trajectories.schema import Trajectory


def save_trajectory(trajectory: Trajectory, directory: Path | str = Path("data")) -> Path:
    """Write a trajectory to <directory>/<id>.json and return the path it was written to.

    The directory is created if missing, and paths are relative to the working directory.
    """
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{trajectory.id}.json"
    path.write_text(trajectory.model_dump_json(indent=2), encoding="utf-8")
    return path


def load_trajectory(path: Path | str) -> Trajectory:
    """Read a trajectory back from a JSON file, re-validating it against the schema."""
    return Trajectory.model_validate_json(Path(path).read_text(encoding="utf-8"))


def load_all_trajectories(directory: Path | str = Path("data")) -> list[Trajectory]:
    """Load every trajectory JSON in a directory, sorted by id for stable output.

    A missing directory yields an empty list, so a summary can run before the first
    trajectory has ever been saved.
    """
    directory = Path(directory)
    trajectories = [load_trajectory(path) for path in directory.glob("*.json")]
    return sorted(trajectories, key=lambda trajectory: trajectory.id)
