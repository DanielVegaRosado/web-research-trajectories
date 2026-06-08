"""Tests for the task bank (trajectories.tasks).

Two groups: the rules a single Task must satisfy, and a few sanity checks on the
seed bank itself so a careless edit can't quietly break it.
"""

import pytest
from pydantic import ValidationError

from trajectories.tasks import SEED_TASKS, Difficulty, Task


# --- A single Task ------------------------------------------------------------

def test_valid_task_builds() -> None:
    """The happy path: a well-formed task builds and keeps its fields."""
    task = Task(id="wr-001", prompt="Find X and cite the source.", difficulty=Difficulty.EASY)
    assert task.id == "wr-001"
    assert task.difficulty is Difficulty.EASY


def test_task_id_cannot_be_blank() -> None:
    """A task needs a real id; a whitespace-only one is rejected."""
    with pytest.raises(ValidationError):
        Task(id="   ", prompt="anything", difficulty=Difficulty.EASY)


def test_task_id_rejects_unsafe_characters() -> None:
    """Ids are slugs meant for filenames and URLs, so spaces and slashes are rejected."""
    with pytest.raises(ValidationError):
        Task(id="wr 001/x", prompt="anything", difficulty=Difficulty.EASY)


def test_task_prompt_cannot_be_blank() -> None:
    """A task with no actual instruction is rejected."""
    with pytest.raises(ValidationError):
        Task(id="wr-001", prompt="   ", difficulty=Difficulty.EASY)


def test_difficulty_rejects_unknown_value() -> None:
    """Difficulty is a closed set; anything outside easy/medium/hard is rejected."""
    with pytest.raises(ValidationError):
        Task(id="wr-001", prompt="anything", difficulty="trivial")


# --- The seed bank ------------------------------------------------------------

def test_seed_bank_is_not_empty() -> None:
    """We ship a starter set, not an empty bank."""
    assert len(SEED_TASKS) > 0


def test_seed_task_ids_are_unique() -> None:
    """No two seed tasks may share an id."""
    ids = [task.id for task in SEED_TASKS]
    assert len(set(ids)) == len(ids)


def test_seed_bank_covers_every_difficulty() -> None:
    """The bank keeps a spread: at least one task at each difficulty level."""
    present = {task.difficulty for task in SEED_TASKS}
    assert present == set(Difficulty)
