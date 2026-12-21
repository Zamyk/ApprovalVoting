"""Log-scale row and count-weighted totals by voting rule."""

from .plot_experiment_4 import PANELS
from ._plot_common import plot_rule_counts_grid


def plot_experiment_4_logy():
    return plot_rule_counts_grid(
        PANELS,
        "plot_experiment_4.png",
        log_y=True,
        powers_only=True,
    )


if __name__ == "__main__":
    plot_experiment_4_logy()
