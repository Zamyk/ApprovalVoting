"""Plot datasets_2 normalized violation counts grouped by y_r ranges."""

from ._experiment_5_common import plot_feature_histograms


def plot_experiment_5_datasets_2_y_r_normalized_counts():
    return plot_feature_histograms("y_r")


if __name__ == "__main__":
    plot_experiment_5_datasets_2_y_r_normalized_counts()
