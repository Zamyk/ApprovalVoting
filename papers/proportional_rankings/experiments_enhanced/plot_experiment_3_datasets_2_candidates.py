"""Stacked count bars by candidate count and generation method (datasets_2, all 12 rules)."""

from ._plot_common import plot_stacked_hist_grid

DATASETS2_PANELS = [
    ("AV", "experiment_1_datasets-2_av.csv"),
    ("Greedy CC", "experiment_1_datasets-2_greedycc.csv"),
    ("Phragmén", "experiment_1_datasets-2_phragmen.csv"),
    ("MES", "experiment_1_datasets-2_mes.csv"),
    ("5/4-Geometric Rule", "experiment_1_datasets-2_5-4-geometric.csv"),
    ("2-Geometric Rule", "experiment_1_datasets-2_2-geometric.csv"),
    ("10-Geometric Rule", "experiment_1_datasets-2_10-geometric.csv"),
    ("PAV", "experiment_1_datasets-2_pav.csv"),
    ("SeqPAV", "experiment_1_datasets-2_seqpav.csv"),
    ("Reverse SeqPAV", "experiment_1_datasets-2_revseqpav.csv"),
    ("Best-of", "experiment_1_datasets-2_bestof.csv"),
    ("Peters", "experiment_1_datasets-2_peters.csv"),
]


def plot_experiment_3_datasets_2_candidates():
    return plot_stacked_hist_grid(
        DATASETS2_PANELS,
        "plot_experiment_3_datasets_2_candidates.png",
        group_col="candidates",
        xlabel="Candidates",
    )


if __name__ == "__main__":
    plot_experiment_3_datasets_2_candidates()