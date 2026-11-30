"""Plot scatter grids of `a` vs `y_r` split into candidate bins for `datasets-2`."""

from ._plot_common import plot_scatter_bins_grid


def plot_experiment_2_datasets_2_binscandidates():
    return plot_scatter_bins_grid(
        bin_col="candidates",
        bin_label_prefix="Candidates",
        file_prefix="experiment_1_datasets-2",
        out_name_template="plot_experiment_2_dataset_2_{suffix}_binscandidates.png",
        x_col="a",
        y_col="y_r",
        point_size=10,
        color="gray",
        nrows=2,
        ncols=3,
        figsize=(15, 9),
    )


if __name__ == "__main__":
    plot_experiment_2_datasets_2_binscandidates()