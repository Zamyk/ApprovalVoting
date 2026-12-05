import os
from . import RESULTS_DIRECTORY_PATH, DATASETS_DIRECTORY_PATH
from ..proportional_rankings import experiment_1_one_rule, Seq_Thile


PARAMS = {
    "path_to_results": RESULTS_DIRECTORY_PATH / "experiment_1_10-geometric.csv",
    "path_to_profiles": DATASETS_DIRECTORY_PATH,
    "rule": Seq_Thile,
    "rule_args": {"w": "10-Geometric"},
    "n_profiles_per_file": -8,
    "n_jobs": -3,
    "verbose": True
}



def run_experiment_1_10_geometric():
    print(f"Starting experiment_1_10_geometric")
    experiment_1_one_rule(**PARAMS)
    print(f"Completed experiment_1_10_geometric")


if __name__ == "__main__":
    run_experiment_1_10_geometric()