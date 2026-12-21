"""Stacked normalized record-count bars by voter bins (datasets_2)."""

from .plot_experiment_3_datasets_2_voters import DATASETS2_PANELS
from ._plot_common import plot_stacked_hist_grid


def plot_experiment_3_datasets_2_voters_normalized():
    return plot_stacked_hist_grid(
        DATASETS2_PANELS,
        "plot_experiment_3_datasets_2_voters_normalized.png",
        group_col="n_voters",
        xlabel="Voters",
        ylabel="Normalized record count",
        normalization="records",
    )


if __name__ == "__main__":
    plot_experiment_3_datasets_2_voters_normalized()
