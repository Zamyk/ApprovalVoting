"""Stacked count bars by voter count bins and generation method (datasets_2, all 12 rules)."""

from ._plot_common import plot_stacked_hist_grid
from .plot_experiment_3_datasets_2_candidates import DATASETS2_PANELS


def plot_experiment_3_datasets_2_voters():
    return plot_stacked_hist_grid(
        DATASETS2_PANELS,
        "plot_experiment_3_datasets_2_voters.png",
        group_col="n_voters",
        xlabel="Voters",
    )


if __name__ == "__main__":
    plot_experiment_3_datasets_2_voters()