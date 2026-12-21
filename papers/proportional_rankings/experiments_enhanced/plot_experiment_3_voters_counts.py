"""Stacked count-weighted bars by voter count bins and generation method."""

from .plot_experiment_3_voters import PANELS
from ._plot_common import plot_stacked_hist_grid


def plot_experiment_3_voters_counts():
    return plot_stacked_hist_grid(
        PANELS,
        "plot_experiment_3_voters.png",
        group_col="n_voters",
        xlabel="Voters",
        use_counts=True,
        log_y=True,
    )


if __name__ == "__main__":
    plot_experiment_3_voters_counts()
