"""Plot datasets_2 normalized violation counts grouped by voter-count ranges."""

from ._experiment_5_common import plot_feature_histograms


def plot_experiment_5_datasets_2_voters_normalized_counts():
    return plot_feature_histograms("voters")


if __name__ == "__main__":
    plot_experiment_5_datasets_2_voters_normalized_counts()
