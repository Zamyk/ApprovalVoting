import os
from . import RESULTS_DIRECTORY_PATH, DATASETS_2_DIRECTORY_PATH
from functools import partial
from ..proportional_rankings import experiment_1_one_rule, Seq_Thile

PARAMS = {
    "path_to_results": RESULTS_DIRECTORY_PATH / "experiment_1_datasets-2_5-4-geometric.csv",
    "path_to_profiles": DATASETS_2_DIRECTORY_PATH,
    "rule": Seq_Thile,
    "rule_args": {"w": "5/4-Geometric"},
    "n_profiles_per_file": 1,
    "n_jobs": -3,
    "verbose": True
}
 



def run_experiment_1_datasets_2_5_4_geometric():
    print(f"Starting experiment_1_datasets_2_2_geometric")
    experiment_1_one_rule(**PARAMS)
    print(f"Completed experiment_1_datasets_2_2_geometric")


if __name__ == "__main__":
    run_experiment_1_datasets_2_5_4_geometric()
