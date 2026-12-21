"""Stacked normalized count-weighted bars by candidate count (datasets_2)."""

from .plot_experiment_3_datasets_2_candidates import DATASETS2_PANELS
from ._plot_common import plot_stacked_hist_grid


def plot_experiment_3_datasets_2_candidates_normalized_counts():
    return plot_stacked_hist_grid(
        DATASETS2_PANELS,
        "plot_experiment_3_datasets_2_candidates_normalized_counts.png",
        group_col="candidates",
        xlabel="Candidates",
        ylabel="Normalized count total",
        normalization="counts",
    )


if __name__ == "__main__":
    plot_experiment_3_datasets_2_candidates_normalized_counts()
