"""`python -m trajectories`: print a summary of the trajectory dataset.

The thin command layer -- it loads the dataset, summarizes it, and prints it. All the
logic lives in `summary`, so this file just wires input to output.
"""

from __future__ import annotations

import sys
from pathlib import Path

from trajectories.storage import load_all_trajectories
from trajectories.summary import format_summary, summarize


def main(argv: list[str] | None = None) -> int:
    """Summarize the dataset in the given directory (default 'data') and print it."""
    argv = sys.argv[1:] if argv is None else argv
    directory = Path(argv[0]) if argv else Path("data")

    summary = summarize(load_all_trajectories(directory))
    print(f"Trajectory dataset: {directory}/")
    print()
    print(format_summary(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
