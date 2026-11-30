"""Stacked count bars by candidate count and generation method (base rules)."""

from ._plot_common import plot_stacked_hist_grid

BASE_PANELS = [
    ("AV", "experiment_1_av.csv"),
    ("Greedy CC", "experiment_1_greedycc.csv"),
    ("Phragmén", "experiment_1_phragmen.csv"),
    ("5/4-Geometric Rule", "experiment_1_5-4-geometric.csv"),
    ("2-Geometric Rule", "experiment_1_2-geometric.csv"),
    ("10-Geometric Rule", "experiment_1_10-geometric.csv"),
    ("SeqPAV", "experiment_1_seqpav.csv"),
    ("Reverse SeqPAV", "experiment_1_revseqpav.csv"),
    ("Best-of", "experiment_1_bestof.csv"),
]


def plot_experiment_3_candidates():
    return plot_stacked_hist_grid(
        BASE_PANELS,
        "plot_experiment_3_candidates.png",
        group_col="candidates",
        xlabel="Candidates",
    )


if __name__ == "__main__":
    plot_experiment_3_candidates()