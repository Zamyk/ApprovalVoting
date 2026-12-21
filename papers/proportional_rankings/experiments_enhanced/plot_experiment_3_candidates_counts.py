"""Stacked count-weighted bars by candidate count and generation method."""

from .plot_experiment_3_candidates import PANELS
from ._plot_common import plot_stacked_hist_grid


def plot_experiment_3_candidates_counts():
    return plot_stacked_hist_grid(
        PANELS,
        "plot_experiment_3_candidates.png",
        group_col="candidates",
        xlabel="Candidates",
        use_counts=True,
        log_y=True,
    )


if __name__ == "__main__":
    plot_experiment_3_candidates_counts()
