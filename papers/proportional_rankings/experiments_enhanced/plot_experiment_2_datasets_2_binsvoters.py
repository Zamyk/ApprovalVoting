"""Plot scatter grids of `a` vs `y_r` split into voter bins for `datasets-2`."""

from ._plot_common import DEFAULT_VOTER_BINS, plot_scatter_bins_grid


def plot_experiment_2_datasets_2_binsvoters():
    return plot_scatter_bins_grid(
        bins=DEFAULT_VOTER_BINS,
        bin_col="n_voters",
        bin_label_prefix="Voters",
        file_prefix="experiment_1_datasets-2",
        out_name_template="plot_experiment_2_dataset_2_{suffix}_binsvoters.png",
        x_col="a",
        y_col="y_r",
        point_size=10,
        color="gray",
        nrows=2,
        ncols=3,
        figsize=(15, 9),
    )


if __name__ == "__main__":
    plot_experiment_2_datasets_2_binsvoters()