"""Summarize a folder of trajectories into dataset-level stats.

A pile of per-trajectory JSON files only becomes a dataset once you can see its shape
at a glance: how many were kept, revised or discarded, and how good the real ones are.
Synthetic negatives -- deliberately bad examples that exercise the judge -- are counted
apart and kept out of the quality mean, since blending them in would understate the
real work. Computation and formatting live apart so the numbers can be tested without
parsing text.
"""

from __future__ import annotations

from collections import Counter

from pydantic import BaseModel

from trajectories.schema import Trajectory, Verdict

# Verdicts always render in this order, best to worst, so the output is stable.
VERDICT_ORDER = (Verdict.KEEP, Verdict.REVISE, Verdict.DISCARD)


def is_synthetic(trajectory: Trajectory) -> bool:
    """True for a deliberately-authored negative example.

    Synthetic negatives carry a marker in `generator_model` (see the neg-* files) so
    they can be filtered out of the quality mean. Keeping the test here, in one place,
    means promoting it to a real schema field later would touch only this function.
    """
    return "synthetic" in (trajectory.generator_model or "").lower()


class DatasetSummary(BaseModel):
    """Dataset-level counts, plus the quality mean of the real (non-synthetic) work."""

    total: int
    unscored: int
    real_verdicts: dict[Verdict, int]
    synthetic_verdicts: dict[Verdict, int]
    real_mean: float | None

    @property
    def scored(self) -> int:
        return self.total - self.unscored

    @property
    def real_count(self) -> int:
        return sum(self.real_verdicts.values())

    @property
    def synthetic_count(self) -> int:
        return sum(self.synthetic_verdicts.values())


def summarize(trajectories: list[Trajectory]) -> DatasetSummary:
    """Reduce trajectories to dataset-level stats; only real scores drive the mean."""
    scored = [t for t in trajectories if t.quality is not None]
    real = [t for t in scored if not is_synthetic(t)]
    synthetic = [t for t in scored if is_synthetic(t)]

    real_scores = [t.quality.score for t in real]
    real_mean = sum(real_scores) / len(real_scores) if real_scores else None

    return DatasetSummary(
        total=len(trajectories),
        unscored=len(trajectories) - len(scored),
        real_verdicts=dict(Counter(t.quality.verdict for t in real)),
        synthetic_verdicts=dict(Counter(t.quality.verdict for t in synthetic)),
        real_mean=real_mean,
    )


def format_summary(summary: DatasetSummary) -> str:
    """Render a summary as a short, ASCII-only block for the terminal.

    The real/synthetic split is shown only when synthetic trajectories are present;
    a real-only dataset collapses to a single mean, so nothing needs removing later.
    """
    overall: Counter[Verdict] = Counter()
    overall.update(summary.real_verdicts)
    overall.update(summary.synthetic_verdicts)

    lines = [
        f"{summary.total} trajectories ({summary.scored} scored, {summary.unscored} unscored)",
        f"verdicts: {_all_verdicts(overall)}",
        "",
    ]
    if summary.synthetic_count == 0:
        lines.append(f"mean: {_mean(summary.real_mean)}")
    else:
        lines.append(
            f"{'real':<11}{summary.real_count} | mean {_mean(summary.real_mean)} "
            f"| {_present_verdicts(summary.real_verdicts)}"
        )
        lines.append(
            f"{'synthetic':<11}{summary.synthetic_count} | excluded from mean "
            f"| {_present_verdicts(summary.synthetic_verdicts)}"
        )
    return "\n".join(lines)


def _all_verdicts(counts: dict[Verdict, int]) -> str:
    """Every verdict in fixed order, e.g. '6 keep | 1 revise | 2 discard'."""
    return " | ".join(f"{counts.get(verdict, 0)} {verdict.value}" for verdict in VERDICT_ORDER)


def _present_verdicts(counts: dict[Verdict, int]) -> str:
    """Only the verdicts actually present, e.g. '1 revise, 2 discard'."""
    present = [f"{counts[verdict]} {verdict.value}" for verdict in VERDICT_ORDER if counts.get(verdict)]
    return ", ".join(present) if present else "none"


def _mean(mean: float | None) -> str:
    return f"{mean:.1f}/10" if mean is not None else "n/a"
