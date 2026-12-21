"""Plot datasets_2 total normalized violation counts by voting rule."""

from ._experiment_5_common import plot_rule_total_sums


def plot_experiment_5_datasets_2_rules_normalized_counts_logy():
    return plot_rule_total_sums()


if __name__ == "__main__":
    plot_experiment_5_datasets_2_rules_normalized_counts_logy()
