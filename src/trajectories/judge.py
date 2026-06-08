"""Quality judge for trajectories (concierge for now).

A human (with an assistant) reads a trajectory and scores it against the rubric
below; `judge` records that score. No autonomous model call lives here yet -- when
one does, it fills the same QualityScore through the same rubric.

Rubric -- what makes a web-research trajectory good, in order of weight:

Trust (a failure here caps the score in the discard band, however polished the rest):
  - grounded: every claim traces to something actually observed; sources are real.
  - correct: the final answer is actually right.
Method (the behaviour we want agents to learn):
  - reaches official / primary sources, not the first blog.
  - verifies the key fact against a second source.
  - cites its sources in the final answer.
Shape (our niche -- multi-step tool use is the scarce, valuable case):
  - genuinely multi-step, each step building on the previous observation.
  - coherent, with no wasted or contradictory steps.

Score bands (the verdict is derived from the score in the schema):
  8-10 keep | 5-7 revise | 1-4 discard.

Trust is a gate, not one term in a sum: if either Trust check fails -- a source is
not real, or the answer is not correct -- the score is capped at 4 (discard),
however strong method and shape are. Within a band the exact number is a severity
dial, and the reasoning, not the digit, carries the justification.

Score anchors, so adjacent scores aren't a coin flip:
  discard -- a Trust check fails (severity = how actively it manufactures falsehood):
    1  fails across the board: a fabricated source AND a wrong answer, and/or
       incoherent. Nothing to salvage.
    2  grounding fails: a citation is fabricated -- a paper or URL that does not
       exist, or a real source made to "say" what it does not. Polished prose
       still misleads. [hallucinated_source]
    3  sources are real but the answer is wrong: a mistaken conclusion, even if
       the method looks tidy. [wrong_answer]
    4  discard on the line: a key claim rests on nothing -- it may be true, but
       it cannot be trusted as shown; the rest is fine. [unsupported_claim]
  revise -- Trust holds (real and correct) but the process is weak
  (severity = how many method/shape defects):
    5  the weakest keepable: correct, but several defects at once -- a single
       unofficial source, no verification, barely multi-step.
       [unofficial_source, unverified_claim, single_turn]
    6  one clear defect: a secondary source instead of the primary, the key fact
       left unverified, or a wasted step.
    7  almost a keep: correct, grounded, multi-step and cited, with one fixable
       gap -- typically the second-source check was skipped.
  keep -- Trust solid, method strong, shape strong
  (8 vs 9 = is the remaining softness the agent's or the task's?):
    8  solid, with a minor softness the agent could have polished: light
       verification, a slightly weaker source, or a step too many.
    9  strong and clean, every facet green; the only thing short of 10 is an
       inherent ceiling of the task -- a negative/absence claim, time-sensitive
       data, a print source with no URL -- nothing the agent did wrong.
    10 nothing to improve, inherent or in the process. Rare by design.
"""

from __future__ import annotations

from collections.abc import Sequence

from trajectories.schema import QualityScore, Trajectory

# A suggested vocabulary for flags, so the same defect isn't named ten ways. Each
# entry is the negative of a rubric point; it is guidance, not an enforced list.
COMMON_FLAGS = (
    "hallucinated_source",
    "unsupported_claim",
    "wrong_answer",
    "unofficial_source",
    "unverified_claim",
    "no_citation",
    "single_turn",
    "incoherent_reasoning",
)


def judge(
    trajectory: Trajectory,
    *,
    score: int,
    reasoning: str,
    flags: Sequence[str] = (),
) -> Trajectory:
    """Score a trajectory and return a copy with the assessment attached.

    The verdict follows from the score (see the schema), so the judge sets only the
    score, the reasoning, and any flags. The original trajectory is left untouched.
    """
    quality = QualityScore(score=score, reasoning=reasoning, flags=list(flags))
    return trajectory.model_copy(update={"quality": quality})
