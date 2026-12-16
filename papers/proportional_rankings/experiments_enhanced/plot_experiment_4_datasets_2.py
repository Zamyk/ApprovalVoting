"""Compare row counts and count-weighted totals by voting rule (datasets_2)."""

from ._plot_common import plot_rule_counts_grid

PANELS = [
    ("AV", "experiment_1_datasets-2_av.csv"),
    ("Greedy CC", "experiment_1_datasets-2_greedycc.csv"),
    ("Phragmén", "experiment_1_datasets-2_phragmen.csv"),
    ("5/4-Geometric Rule", "experiment_1_datasets-2_5-4-geometric.csv"),
    ("2-Geometric Rule", "experiment_1_datasets-2_2-geometric.csv"),
    ("10-Geometric Rule", "experiment_1_datasets-2_10-geometric.csv"),
    ("SeqPAV", "experiment_1_datasets-2_seqpav.csv"),
    ("Reverse SeqPAV", "experiment_1_datasets-2_revseqpav.csv"),
    ("Best-of", "experiment_1_datasets-2_bestof.csv"),
]


def plot_experiment_4_datasets_2():
    output = plot_rule_counts_grid(PANELS, "plot_experiment_4_datasets_2.png")
    plot_rule_counts_grid(PANELS, "plot_experiment_4_datasets_2.png", log_y=True)
    return output


if __name__ == "__main__":
    plot_experiment_4_datasets_2()
