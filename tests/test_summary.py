"""Tests for dataset-level summarizing (trajectories.summary).

Covers telling synthetic negatives from real work, the counts and the real-only mean,
and that the real/synthetic split shows only when synthetic trajectories are present.
"""

from trajectories.generate import build_trajectory, think
from trajectories.judge import judge
from trajectories.schema import Verdict
from trajectories.summary import format_summary, is_synthetic, summarize
from trajectories.tasks import Difficulty, Task

_TASK = Task(id="wr-001", prompt="Find X and cite the source.", difficulty=Difficulty.EASY)


def _scored(trajectory_id: str, score: int, *, synthetic: bool = False):
    """A scored trajectory, marked synthetic via generator_model when asked."""
    trajectory = build_trajectory(
        _TASK,
        [think("done")],
        final_answer="42",
        generator_model="concierge (synthetic negative)" if synthetic else "concierge",
        trajectory_id=trajectory_id,
    )
    return judge(trajectory, score=score, reasoning="ok")


def _unscored(trajectory_id: str):
    """A trajectory the judge has not touched yet (quality is None)."""
    return build_trajectory(_TASK, [think("done")], final_answer="42", trajectory_id=trajectory_id)


# --- Telling synthetic from real ----------------------------------------------

def test_is_synthetic_reads_the_generator_model_marker() -> None:
    """Synthetic negatives are recognized by the marker in generator_model."""
    assert is_synthetic(_scored("neg-001", 2, synthetic=True)) is True
    assert is_synthetic(_scored("wr-001", 9)) is False


def test_is_synthetic_handles_a_missing_generator_model() -> None:
    """A trajectory with no generator_model is treated as real, not synthetic."""
    assert is_synthetic(_unscored("wr-001")) is False


# --- Counts and the mean ------------------------------------------------------

def test_summarize_counts_verdicts_and_unscored() -> None:
    """Real and synthetic verdicts are tallied separately, and unscored are set apart."""
    summary = summarize([
        _scored("wr-001", 9),
        _scored("wr-002", 6),
        _scored("neg-001", 2, synthetic=True),
        _unscored("wr-003"),
    ])
    assert summary.total == 4
    assert summary.unscored == 1
    assert summary.real_verdicts == {Verdict.KEEP: 1, Verdict.REVISE: 1}
    assert summary.synthetic_verdicts == {Verdict.DISCARD: 1}


def test_mean_is_over_real_scored_trajectories_only() -> None:
    """The synthetic negatives are excluded from the quality mean."""
    summary = summarize([
        _scored("wr-001", 8),
        _scored("wr-002", 9),
        _scored("neg-001", 2, synthetic=True),
    ])
    assert summary.real_mean == 8.5  # not (8 + 9 + 2) / 3


def test_mean_is_none_without_real_trajectories() -> None:
    """With nothing real to average, the mean is absent rather than zero."""
    assert summarize([_scored("neg-001", 2, synthetic=True)]).real_mean is None


# --- Formatting ---------------------------------------------------------------

def test_format_splits_real_and_synthetic_when_synthetic_present() -> None:
    """When negatives exist, the report separates real from synthetic."""
    text = format_summary(summarize([_scored("wr-001", 9), _scored("neg-001", 2, synthetic=True)]))
    assert "real" in text
    assert "synthetic" in text
    assert "excluded from mean" in text


def test_format_collapses_to_one_mean_without_synthetic() -> None:
    """A real-only dataset shows a single mean and no synthetic line."""
    text = format_summary(summarize([_scored("wr-001", 9), _scored("wr-002", 8)]))
    assert "synthetic" not in text
    assert "mean: 8.5/10" in text
