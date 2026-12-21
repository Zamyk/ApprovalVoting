"""Log-scale stacked normalized count-weighted bars by voter bins."""

from .plot_experiment_3_datasets_2_voters import DATASETS2_PANELS
from ._plot_common import plot_stacked_hist_grid


def plot_experiment_3_datasets_2_voters_normalized_counts_logy():
    return plot_stacked_hist_grid(
        DATASETS2_PANELS,
        "plot_experiment_3_datasets_2_voters_normalized_counts.png",
        group_col="n_voters",
        xlabel="Voters",
        ylabel="Average normalized count total",
        normalization="counts",
        log_y=True,
    )


if __name__ == "__main__":
    plot_experiment_3_datasets_2_voters_normalized_counts_logy()
