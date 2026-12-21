"""Experiments for plotting grids, for the manager (``uv run python -m manager``).

Each entry names the module that runs or plots it and the data and figures it
reads or writes. Paths are relative to the repository root.
"""

from manager.spec import Task, experiment

PAPER = "proportional_rankings"
TITLE = "Proportional rankings grid plots"
FAMILY_TITLES = {
    "exp1": "Experiment 1: voting rules scatter grids",
    "exp2": "Experiment 2: voting rules scatter grids by bins",
    "exp3": "Experiment 3: stacked record counts by generation method",
    "exp4": "Experiment 4: row counts and count-weighted totals by rule",
    "exp5": "Experiment 5: normalized violation counts by parameter",
}

EXP_MOD = "papers.proportional_rankings.experiments"
EXP_DIR = "papers/proportional_rankings/experiments"
ENH_MOD = "papers.proportional_rankings.experiments_enhanced"
ENH_DIR = "papers/proportional_rankings/experiments_enhanced"

EXP1_RULE_SUFFIXES = [
    "av",
    "greedycc",
    "phragmen",
    "5-4-geometric",
    "2-geometric",
    "10-geometric",
    "seqpav",
    "revseqpav",
    "bestof",
]

EXP1_ADDRULES_SUFFIXES = [
    "av",
    "greedycc",
    "phragmen",
    "mes",
    "5-4-geometric",
    "2-geometric",
    "10-geometric",
    "pav",
    "seqpav",
    "revseqpav",
    "bestof",
    "peters",
]

EXP1_RULE_FILES = [f"experiment_1_{s}.csv" for s in EXP1_RULE_SUFFIXES]
EXP1_DATASETS2_RULE_FILES = [f"experiment_1_datasets-2_{s}.csv" for s in EXP1_RULE_SUFFIXES]

EXP1_ADDRULES_FILES = [f"experiment_1_{s}.csv" for s in EXP1_ADDRULES_SUFFIXES]
EXP1_DATASETS2_ADDRULES_FILES = [f"experiment_1_datasets-2_{s}.csv" for s in EXP1_ADDRULES_SUFFIXES]

EXP2_DATASETS2_BINS_FIGURES = [
    f"plot_experiment_2_dataset_2_{s}_binscandidates.png" for s in EXP1_ADDRULES_SUFFIXES
]

EXP2_DATASETS2_VOTERS_BINS_FIGURES = [
    f"plot_experiment_2_dataset_2_{s}_binsvoters.png" for s in EXP1_ADDRULES_SUFFIXES
]


def _task(family, variant, mod_base, dir_base, run_stem, plot_stem, data, *, figures=None, **kwargs):
    figures = figures or [f"{plot_stem}.png"]
    return experiment(
        PAPER,
        family,
        variant,
        run=f"{mod_base}.{run_stem}",
        plot=f"{mod_base}.{plot_stem}",
        data=[f"{dir_base}/results/{d}" for d in data],
        figures=[f"{dir_base}/plots/{f}" for f in figures],
        **kwargs,
    )


def _plot_task(family, variant, mod_base, dir_base, plot_stem, data, *, figures):
    return [
        Task(
            id=f"{PAPER}/{family}/{variant}:plot",
            kind="plot",
            paper=PAPER,
            family=family,
            variant=variant,
            module=f"{mod_base}.{plot_stem}",
            reads=tuple(f"{dir_base}/results/{d}" for d in data),
            writes=tuple(f"{dir_base}/plots/{f}" for f in figures),
        )
    ]


TASKS = [
    # ---- Experiment 1: experiments/ (3x3, 9 reguł) --------------------------
    *_task("exp1", "all-rules", EXP_MOD, EXP_DIR, "experiment_1", "plot_experiment_1", EXP1_RULE_FILES),
    *_task("exp1", "all-rules-candidates", EXP_MOD, EXP_DIR, "experiment_1", "plot_experiment_1_candidates", EXP1_RULE_FILES),
    *_task("exp1", "all-rules-generators", EXP_MOD, EXP_DIR, "experiment_1", "plot_experiment_1_generators", EXP1_RULE_FILES),
    *_task("exp1", "all-rules-voters", EXP_MOD, EXP_DIR, "experiment_1", "plot_experiment_1_voters", EXP1_RULE_FILES),
    # ---- Experiment 1: experiments/ (3x3, 9 reguł, datasets-2) --------------
    *_task("exp1", "datasets-2", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_datasets_2", EXP1_DATASETS2_RULE_FILES),
    *_task("exp1", "datasets-2-candidates", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_datasets_2_candidates", EXP1_DATASETS2_RULE_FILES),
    *_task("exp1", "datasets-2-generators", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_datasets_2_generators", EXP1_DATASETS2_RULE_FILES),
    *_task("exp1", "datasets-2-voters", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_datasets_2_voters", EXP1_DATASETS2_RULE_FILES),
    # ---- Experiment 1: experiments_enhanced/ (3x4, 12 reguł, addrules) ------
    *_task("exp1", "addrules", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_addrules", EXP1_ADDRULES_FILES),
    *_task("exp1", "addrules-candidates", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_addrules_candidates", EXP1_ADDRULES_FILES),
    *_task("exp1", "addrules-generators", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_addrules_generators", EXP1_ADDRULES_FILES),
    *_task("exp1", "addrules-voters", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_addrules_voters", EXP1_ADDRULES_FILES),
    # ---- Experiment 1: experiments_enhanced/ (3x4, 12 reguł, datasets-2 + addrules)
    *_task("exp1", "datasets-2-addrules", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_datasets_2_addrules", EXP1_DATASETS2_ADDRULES_FILES),
    *_task("exp1", "datasets-2-addrules-candidates", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_datasets_2_addrules_candidates", EXP1_DATASETS2_ADDRULES_FILES),
    *_task("exp1", "datasets-2-addrules-generators", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_datasets_2_addrules_generators", EXP1_DATASETS2_ADDRULES_FILES),
    *_task("exp1", "datasets-2-addrules-voters", ENH_MOD, ENH_DIR, "experiment_1", "plot_experiment_1_datasets_2_addrules_voters", EXP1_DATASETS2_ADDRULES_FILES),
    # ---- Experiment 2: przedziały liczby kandydatów (datasets-2) -----------
    *_task(
        "exp2",
        "datasets-2-binscandidates",
        ENH_MOD,
        ENH_DIR,
        "experiment_2",
        "plot_experiment_2_datasets_2_binscandidates",
        EXP1_DATASETS2_RULE_FILES,
        figures=EXP2_DATASETS2_BINS_FIGURES,
    ),
    *_task(
        "exp2",
        "datasets-2-binsvoters",
        ENH_MOD,
        ENH_DIR,
        "experiment_2",
        "plot_experiment_2_datasets_2_binsvoters",
        EXP1_DATASETS2_RULE_FILES,
        figures=EXP2_DATASETS2_VOTERS_BINS_FIGURES,
    ),
    # ---- Experiment 3: liczność rekordów wg metod generowania -------------
    *_plot_task(
        "exp3",
        "original-candidates",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_candidates",
        EXP1_RULE_FILES,
        figures=["plot_experiment_3_candidates.png"],
    ),
    *_plot_task(
        "exp3",
        "original-candidates-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_candidates_counts",
        EXP1_RULE_FILES,
        figures=["plot_experiment_3_candidates_counts_logy.png"],
    ),
    *_plot_task(
        "exp3",
        "original-voters",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_voters",
        EXP1_RULE_FILES,
        figures=["plot_experiment_3_voters.png"],
    ),
    *_plot_task(
        "exp3",
        "original-voters-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_voters_counts",
        EXP1_RULE_FILES,
        figures=["plot_experiment_3_voters_counts_logy.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-candidates",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_candidates",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_candidates.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-candidates-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_candidates_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_candidates_counts_logy.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-voters",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_voters",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_voters.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-voters-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_voters_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_voters_counts_logy.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-candidates-normalized",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_candidates_normalized",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_candidates_normalized.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-candidates-normalized-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_candidates_normalized_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_candidates_normalized_counts.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-voters-normalized",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_voters_normalized",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_voters_normalized.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-voters-normalized-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_voters_normalized_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_voters_normalized_counts.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-candidates-normalized-logy",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_candidates_normalized_logy",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_candidates_normalized_logy.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-candidates-normalized-counts-logy",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_candidates_normalized_counts_logy",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_candidates_normalized_counts_logy.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-voters-normalized-logy",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_voters_normalized_logy",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_voters_normalized_logy.png"],
    ),
    *_plot_task(
        "exp3",
        "datasets-2-voters-normalized-counts-logy",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_3_datasets_2_voters_normalized_counts_logy",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_3_datasets_2_voters_normalized_counts_logy.png"],
    ),
    # ---- Experiment 4: row counts and count-weighted totals ---------------
    *_plot_task(
        "exp4",
        "original",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_4",
        EXP1_RULE_FILES,
        figures=["plot_experiment_4.png"],
    ),
    *_plot_task(
        "exp4",
        "original-logy",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_4_logy",
        EXP1_RULE_FILES,
        figures=["plot_experiment_4_logy.png"],
    ),
    *_plot_task(
        "exp4",
        "datasets-2",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_4_datasets_2",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_4_datasets_2.png"],
    ),
    *_plot_task(
        "exp4",
        "datasets-2-logy",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_4_datasets_2_logy",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_4_datasets_2_logy.png"],
    ),
    *_plot_task(
        "exp4",
        "datasets-2-normalized",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_4_datasets_2_normalized",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_4_datasets_2_normalized.png"],
    ),
    *_plot_task(
        "exp4",
        "datasets-2-normalized-logy",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_4_datasets_2_normalized_logy",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_4_datasets_2_normalized_logy.png"],
    ),
    # ---- Experiment 5: count normalized by voter subsets and candidates ---
    *_plot_task(
        "exp5",
        "datasets-2-candidates-normalized-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_5_datasets_2_candidates_normalized_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=[
            "plot_experiment_5_datasets_2_candidates_normalized_counts.png",
            "plot_experiment_5_datasets_2_candidates_normalized_counts_logy.png",
            "plot_experiment_5_datasets_2_candidates_normalized_counts_logy_independent.png",
        ],
    ),
    *_plot_task(
        "exp5",
        "datasets-2-voters-normalized-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_5_datasets_2_voters_normalized_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=[
            "plot_experiment_5_datasets_2_voters_normalized_counts.png",
            "plot_experiment_5_datasets_2_voters_normalized_counts_logy.png",
            "plot_experiment_5_datasets_2_voters_normalized_counts_logy_independent.png",
        ],
    ),
    *_plot_task(
        "exp5",
        "datasets-2-y-r-normalized-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_5_datasets_2_y_r_normalized_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=[
            "plot_experiment_5_datasets_2_y_r_normalized_counts.png",
            "plot_experiment_5_datasets_2_y_r_normalized_counts_logy.png",
            "plot_experiment_5_datasets_2_y_r_normalized_counts_logy_independent.png",
        ],
    ),
    *_plot_task(
        "exp5",
        "datasets-2-a-normalized-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_5_datasets_2_a_normalized_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=[
            "plot_experiment_5_datasets_2_a_normalized_counts.png",
            "plot_experiment_5_datasets_2_a_normalized_counts_logy.png",
            "plot_experiment_5_datasets_2_a_normalized_counts_logy_independent.png",
        ],
    ),
    *_plot_task(
        "exp5",
        "datasets-2-rules-normalized-counts-logy",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_5_datasets_2_rules_normalized_counts_logy",
        EXP1_DATASETS2_RULE_FILES,
        figures=["plot_experiment_5_datasets_2_rules_normalized_counts_logy.png"],
    ),
    *_plot_task(
        "exp5",
        "datasets-2-heatmaps-normalized-counts",
        ENH_MOD,
        ENH_DIR,
        "plot_experiment_5_datasets_2_heatmaps_normalized_counts",
        EXP1_DATASETS2_RULE_FILES,
        figures=[
            "plot_experiment_5_datasets_2_heatmaps_normalized_counts_approval_ic_profile_generator.png",
            "plot_experiment_5_datasets_2_heatmaps_normalized_counts_approval_k_groups_generator.png",
            "plot_experiment_5_datasets_2_heatmaps_normalized_counts_approval_spatial_model_with_districts_generator.png",
            "plot_experiment_5_datasets_2_heatmaps_normalized_counts_approval_urn_model_generator.png",
            "plot_experiment_5_datasets_2_heatmaps_normalized_counts_all_methods.png",
            "plot_experiment_5_datasets_2_heatmaps_normalized_counts_method_composition.png",
        ],
    ),
]