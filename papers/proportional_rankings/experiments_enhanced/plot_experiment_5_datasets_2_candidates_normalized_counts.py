"""Plot datasets_2 normalized violation counts grouped by candidate count."""

from ._experiment_5_common import plot_feature_histograms


def plot_experiment_5_datasets_2_candidates_normalized_counts():
    return plot_feature_histograms("candidates")


if __name__ == "__main__":
    plot_experiment_5_datasets_2_candidates_normalized_counts()
