"""Log-scale normalized row and count-weighted totals by rule."""

from .plot_experiment_4_datasets_2 import PANELS
from ._plot_common import plot_rule_counts_grid


def plot_experiment_4_datasets_2_normalized_logy():
    return plot_rule_counts_grid(
        PANELS,
        "plot_experiment_4_datasets_2_normalized.png",
        normalized=True,
        log_y=True,
    )


if __name__ == "__main__":
    plot_experiment_4_datasets_2_normalized_logy()
