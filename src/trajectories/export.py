"""Export the dataset to one JSON Lines file, the shape publishing tools expect.

The per-trajectory JSON files are how we author and review the dataset; a single
JSONL file -- one trajectory per line -- is how it travels to Hugging Face and the
like. This builds that file from the folder, leaving the source files untouched.

Synthetic negatives are left out by default: the published artifact is the real
work, and a deliberately-bad example would need explaining rather than consuming.
"""

from __future__ import annotations

import sys
from pathlib import Path

from trajectories.schema import Trajectory
from trajectories.storage import load_all_trajectories
from trajectories.summary import is_synthetic

DEFAULT_OUTPUT = Path("data/trajectories.jsonl")


def to_jsonl(trajectories: list[Trajectory], *, include_synthetic: bool = False) -> str:
    """Render trajectories as JSON Lines: one compact JSON object per line.

    Order follows the input, so loading a folder (sorted by id) and exporting it
    yields a stable file. Synthetic negatives are dropped unless asked for.
    """
    rows = trajectories if include_synthetic else [t for t in trajectories if not is_synthetic(t)]
    return "".join(trajectory.model_dump_json() + "\n" for trajectory in rows)


def main(argv: list[str] | None = None) -> int:
    """Export data/ (default) to a JSONL file and report how many lines it holds."""
    argv = sys.argv[1:] if argv is None else argv
    output = Path(argv[0]) if argv else DEFAULT_OUTPUT

    text = to_jsonl(load_all_trajectories())
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")

    print(f"Exported {text.count(chr(10))} trajectories to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
