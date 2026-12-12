"""Experiments of this paper, for the manager (``uv run python -m manager``).

Each experiment module is started as ``python -m <module> compute|plot`` from the repository
root. Paths are relative to the repository root.
"""

from manager.spec import experiment

PAPER = "framework_for_approval_based_budgeting"
TITLE = "A Framework for Approval-based Budgeting Methods (Talmon & Faliszewski, AAAI 2019)"
FAMILY_TITLES = {
  "euclidean": "2D Euclidean histograms (cheap and expensive item clusters)",
}

DIR = f"papers/{PAPER}"
MODULE = f"papers.{PAPER}"


def histogram(variant, name, note="", shuffle=False):
  flags = ("--shuffle",) if shuffle else ()
  out = f"{name}_shuffled" if shuffle else name
  return experiment(
    PAPER, "euclidean", f"{variant}-shuffled" if shuffle else variant,
    run=f"{MODULE}.{name}", plot=f"{MODULE}.{name}",
    run_args=("compute", *flags), plot_args=("plot", *flags),
    data=[f"{DIR}/results/{out}.npz"],
    figures=[f"{DIR}/plots/{out}.png"],
    note=note + ("; items shuffled, so ties are broken randomly" if shuffle else ""),
  )


NOTES = {
  "experiment_1": "voters approve their 10 nearest items; x = cost of expensive items",
  "experiment_2": "cheap items approved by 5 nearest voters, expensive by x nearest",
}

TASKS = [
  task
  for name, note in NOTES.items()
  for shuffle in (False, True)
  for task in histogram(name.replace("_", "-"), name, note=note, shuffle=shuffle)
]
