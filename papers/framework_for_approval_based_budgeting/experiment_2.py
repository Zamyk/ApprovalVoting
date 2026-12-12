"""Experiment 2: each cheap item is approved by its 5 closest voters, each expensive item by
its x closest voters.

Run: uv run python -m papers.framework_for_approval_based_budgeting.experiment_2 [compute|plot] [--shuffle]
"""

import sys
from pathlib import Path

import numpy as np

from .something import (
  approve_k_nearest_voters,
  load_results,
  make_scenario,
  plot_histogram_grid,
  run_parameter_sweep,
  save_results,
  uniform_disk,
)

DIR = Path(__file__).resolve().parent
NAME = "experiment_2"

N_VOTERS = 100
VOTERS_CENTER, VOTERS_RADIUS = (0.5, 0.5), 0.3
N_CHEAP, CHEAP_CENTER, CHEAP_RADIUS, CHEAP_COST = 50, (0.3, 0.5), 0.2, 10
N_EXPENSIVE, EXPENSIVE_CENTER, EXPENSIVE_RADIUS, EXPENSIVE_COST = 50, (0.7, 0.5), 0.2, 100
BUDGET = 200
CHEAP_K = 5
XS = [0, 10, 50, 70, 100]
N_ELECTIONS = 100


def generate(x):
  def scenario(rng):
    voters = uniform_disk(N_VOTERS, VOTERS_CENTER, VOTERS_RADIUS, rng)
    items = np.vstack([
      uniform_disk(N_CHEAP, CHEAP_CENTER, CHEAP_RADIUS, rng),
      uniform_disk(N_EXPENSIVE, EXPENSIVE_CENTER, EXPENSIVE_RADIUS, rng),
    ])
    costs = np.concatenate([np.full(N_CHEAP, CHEAP_COST), np.full(N_EXPENSIVE, EXPENSIVE_COST)])
    k_per_item = np.concatenate([np.full(N_CHEAP, CHEAP_K), np.full(N_EXPENSIVE, x)])
    votes = approve_k_nearest_voters(voters, items, k_per_item)
    return make_scenario(items, costs, BUDGET, votes)

  return scenario


def paths(shuffle):
  name = f"{NAME}_shuffled" if shuffle else NAME
  return DIR / "results" / f"{name}.npz", DIR / "plots" / f"{name}.png"


def compute(shuffle=False):
  results = run_parameter_sweep(generate, XS, n_elections=N_ELECTIONS, shuffle=shuffle)
  save_results(paths(shuffle)[0], results)


def plot(shuffle=False):
  results_path, plot_path = paths(shuffle)
  plot_histogram_grid(load_results(results_path), XS, plot_path, param_label="x")


if __name__ == "__main__":
  args = sys.argv[1:]
  shuffle = "--shuffle" in args
  commands = [a for a in args if a != "--shuffle"] or ["compute", "plot"]
  for command in commands:
    {"compute": compute, "plot": plot}[command](shuffle=shuffle)
