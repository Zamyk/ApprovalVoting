"""Stacked count bars by voter count bins and generation method (base rules)."""

from ._plot_common import plot_stacked_hist_grid
from .plot_experiment_3_candidates import BASE_PANELS


def plot_experiment_3_voters():
    return plot_stacked_hist_grid(
        BASE_PANELS,
        "plot_experiment_3_voters.png",
        group_col="n_voters",
        xlabel="Voters",
    )


if __name__ == "__main__":
    plot_experiment_3_voters()