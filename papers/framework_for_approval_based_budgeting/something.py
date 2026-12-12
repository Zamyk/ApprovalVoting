"""Shared code for the histogram experiments of "A Framework for Approval-based Budgeting
Methods" (Talmon & Faliszewski, AAAI 2019): 2D Euclidean scenarios, approval functions,
funds histograms and plotting."""

from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import matplotlib

matplotlib.use("Agg")  # only saves figures, never opens a window

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from votekit.elections import SatisfactionBudgeting
from votekit.pref_profile.approval_profile import ApprovalProfile

METHODS = ("max", "greedy", "proportional_greedy")
SATISFACTIONS = ("card", "any", "cost")
# grouped by satisfaction, then by method: R^m_card, R^g_card, R^p_card, R^m_any, ...
RULES = [(method, sat) for sat in SATISFACTIONS for method in METHODS]
METHOD_SYMBOLS = {"max": "m", "greedy": "g", "proportional_greedy": "p"}


def rule_label(method, sat):
  """Mathtext label, e.g. R^m_card for max satisfaction with cardinality satisfaction."""
  return rf"$R^{{{METHOD_SYMBOLS[method]}}}_{{\mathrm{{{sat}}}}}$"


# ---- sampling --------------------------------------------------------------


def uniform_disk(n, center, radius, rng):
  """``n`` points uniformly distributed on the (filled) disk."""
  r = radius * np.sqrt(rng.random(n))
  theta = rng.uniform(0, 2 * np.pi, n)
  return np.column_stack([r * np.cos(theta), r * np.sin(theta)]) + np.asarray(center)


# ---- approval functions: positions -> votes (voters x items, bool) ----------


def _distances(voters, items):
  return np.linalg.norm(voters[:, None, :] - items[None, :, :], axis=2)


def approve_k_nearest_items(voters, items, k):
  """Each voter approves the ``k`` items closest to them."""
  d = _distances(voters, items)
  k = min(k, items.shape[0])
  votes = np.zeros(d.shape, dtype=bool)
  nearest = np.argpartition(d, k - 1, axis=1)[:, :k] if k > 0 else np.empty((len(d), 0), int)
  np.put_along_axis(votes, nearest, True, axis=1)
  return votes


def approve_k_nearest_voters(voters, items, k_per_item):
  """Item ``j`` is approved by the ``k_per_item[j]`` voters closest to it."""
  d = _distances(voters, items)
  rank = np.argsort(np.argsort(d, axis=0), axis=0)  # rank of each voter for each item
  return rank < np.asarray(k_per_item)[None, :]


# ---- scenario --------------------------------------------------------------


@dataclass
class Scenario:
  """One sampled budgeting election."""

  items: np.ndarray  # (m, 2) item positions
  costs: np.ndarray  # (m,)
  budget: float
  profile: ApprovalProfile


def make_scenario(items, costs, budget, votes):
  n_voters, n_items = votes.shape
  profile = ApprovalProfile(
    candidates=tuple(f"i{j}" for j in range(n_items)),
    votes=votes,
    weights=np.ones(n_voters),
    voter_sets=np.array([frozenset()] * n_voters, dtype=object),
  )
  return Scenario(items=items, costs=np.asarray(costs, dtype=float), budget=budget, profile=profile)


def shuffle_scenario(scenario, rng):
  """The same scenario with items in a random order (positions, costs and approvals permuted
  together). Without tie-breaking, ties go to the first item, so this makes them random."""
  perm = rng.permutation(len(scenario.costs))
  return make_scenario(
    scenario.items[perm], scenario.costs[perm], scenario.budget, scenario.profile.votes[:, perm]
  )


def selected_mask(scenario, method, satisfaction):
  election = SatisfactionBudgeting(
    scenario.profile, scenario.costs, scenario.budget, satisfaction=satisfaction, method=method
  )
  chosen = set().union(*election.get_elected())
  return np.array([c in chosen for c in scenario.profile.candidates])


# ---- histogram experiment ---------------------------------------------------


def funds_histogram(scenario, selected, bins=50):
  """Funds spent on selected items, binned by item position over the unit square."""
  hist, _, _ = np.histogram2d(
    scenario.items[:, 0],
    scenario.items[:, 1],
    bins=bins,
    range=[[0, 1], [0, 1]],
    weights=scenario.costs * selected,
  )
  return hist


def run_histogram_experiment(
  generate: Callable[[np.random.Generator], Scenario],
  rules=RULES,
  n_elections=100,
  bins=50,
  seed=0,
  shuffle=False,
):
  """
  Sample ``n_elections`` scenarios and sum, per rule, the funds histograms of the selected
  items. All rules are evaluated on the same scenarios.

  With ``shuffle``, the items of every scenario are put in a random order before the rules
  run. The order comes from a separate generator, so the scenarios are the same as without
  ``shuffle``.

  Returns:
    dict[(method, satisfaction), np.ndarray]: (bins x bins) histogram per rule.
  """
  rng = np.random.default_rng(seed)
  shuffle_rng = np.random.default_rng([seed, 1])
  results = {rule: np.zeros((bins, bins)) for rule in rules}
  for _ in range(n_elections):
    scenario = generate(rng)
    if shuffle:
      scenario = shuffle_scenario(scenario, shuffle_rng)
    for method, sat in rules:
      results[(method, sat)] += funds_histogram(scenario, selected_mask(scenario, method, sat), bins)
  return results


def _run_param(make_generator, param, seed, n_elections, bins, shuffle):
  return run_histogram_experiment(
    make_generator(param), n_elections=n_elections, bins=bins, seed=seed, shuffle=shuffle
  )


def run_parameter_sweep(
  make_generator, params, n_elections=100, bins=50, shuffle=False, workers=None
):
  """
  ``run_histogram_experiment`` for every parameter value, in parallel processes (one per
  value). ``make_generator(param)`` must return the scenario generator and be a module-level
  function, so it can be sent to the worker processes. Parameter ``i`` uses seed ``i``.

  Returns:
    dict[str, dict[(method, satisfaction), np.ndarray]]: histograms per parameter value.
  """
  with ProcessPoolExecutor(max_workers=workers or len(params)) as pool:
    futures = {
      str(param): pool.submit(_run_param, make_generator, param, seed, n_elections, bins, shuffle)
      for seed, param in enumerate(params)
    }
    return {param: future.result() for param, future in futures.items()}


def normalize(hist):
  """arctan(x / (0.0005 * y)) / (pi / 2), with y the total funds spent."""
  total = hist.sum()
  if total == 0:
    return np.zeros_like(hist)
  return np.arctan(hist / (0.0005 * total)) / (np.pi / 2)


# ---- storage and plotting --------------------------------------------------


def _key(param, method, sat):
  return f"{param}|{method}|{sat}"


def save_results(path, results_by_param):
  """``results_by_param``: {param: {(method, sat): hist}}, saved as one .npz file."""
  path = Path(path)
  path.parent.mkdir(parents=True, exist_ok=True)
  arrays = {
    _key(param, method, sat): hist
    for param, results in results_by_param.items()
    for (method, sat), hist in results.items()
  }
  np.savez_compressed(path, **arrays)


def load_results(path):
  results_by_param = {}
  with np.load(path) as data:
    for key in data.files:
      param, method, sat = key.split("|")
      results_by_param.setdefault(param, {})[(method, sat)] = data[key]
  return results_by_param


def plot_histogram_grid(results_by_param, params, path, param_label="x", rules=RULES):
  """Grid of normalized histograms: rows = parameter values, columns = rules."""
  fig, axes = plt.subplots(
    len(params), len(rules), figsize=(1.6 * len(rules), 1.6 * len(params)), squeeze=False
  )
  for i, param in enumerate(params):
    for j, (method, sat) in enumerate(rules):
      ax = axes[i, j]
      hist = results_by_param[str(param)][(method, sat)]
      ax.imshow(normalize(hist).T, origin="lower", extent=(0, 1, 0, 1), cmap="gray", vmin=0, vmax=1)
      ax.set_xticks([])
      ax.set_yticks([])
      if i == 0:
        ax.set_title(rule_label(method, sat), fontsize=10)
      if j == 0:
        ax.set_ylabel(f"{param_label}={param}", fontsize=8)
  fig.tight_layout()
  path = Path(path)
  path.parent.mkdir(parents=True, exist_ok=True)
  fig.savefig(path, dpi=200)
  plt.close(fig)
