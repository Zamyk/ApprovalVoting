"""Normalized row and count-weighted totals by rule (datasets_2)."""

from .plot_experiment_4_datasets_2 import PANELS
from ._plot_common import plot_rule_counts_grid


def plot_experiment_4_datasets_2_normalized():
    return plot_rule_counts_grid(
        PANELS,
        "plot_experiment_4_datasets_2_normalized.png",
        normalized=True,
    )


if __name__ == "__main__":
    plot_experiment_4_datasets_2_normalized()
