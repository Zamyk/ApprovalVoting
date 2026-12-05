import os
from . import RESULTS_DIRECTORY_PATH, DATASETS_TEST_DIRECTORY_PATH
from functools import partial
from itertools import combinations
from collections import defaultdict
from ..proportional_rankings import experiment_1_one_rule, experiment_1_one_rule_BRUTEFORCE, Seq_Thile


PARAMS_2_GEOMETRIC = {
    "path_to_results": RESULTS_DIRECTORY_PATH / "experiment_1_2_geometric_TEST.csv",
    "path_to_profiles": DATASETS_TEST_DIRECTORY_PATH,
    "rule": Seq_Thile,
    "rule_args": {"w": "2-Geometric"},
    "n_jobs": -2,
    "verbose": True
}

PARAMS_5_4_GEOMETRIC = {
    "path_to_results": RESULTS_DIRECTORY_PATH / "experiment_1_5_4_geometric_TEST.csv",
    "path_to_profiles": DATASETS_TEST_DIRECTORY_PATH,
    "rule": Seq_Thile,
    "rule_args": {"w": "5/4-Geometric"},
    "n_jobs": -1,
    "verbose": True
}

PARAMS_10_GEOMETRIC = {
    "path_to_results": RESULTS_DIRECTORY_PATH / "experiment_1_10_geometric_TEST.csv",
    "path_to_profiles": DATASETS_TEST_DIRECTORY_PATH,
    "rule": Seq_Thile,
    "rule_args": {"w": "10-Geometric"},
    "n_jobs": -1,
    "verbose": True
}

PARAMS_GREEDYCC = {
    "path_to_results": RESULTS_DIRECTORY_PATH / "experiment_1_greedycc_TEST.csv",
    "path_to_profiles": DATASETS_TEST_DIRECTORY_PATH,
    "rule": Seq_Thile,
    "rule_args": {"w": "GreedyCC"},
    "n_jobs": -1,
    "verbose": True
}

PARAMS_SEQPAV = {
    "path_to_results": RESULTS_DIRECTORY_PATH / "experiment_1_seqpav_TEST.csv",
    "path_to_profiles": DATASETS_TEST_DIRECTORY_PATH,
    "rule": Seq_Thile,
    "rule_args": {"w": "SeqPav"},
    "n_jobs": -1,
    "verbose": True
}



def run_experiment_1_thile():
    print("Starting experiment_1_thile")
    print("Starting experiment_1_2_geometric")
    # PARAMS_2_GEOMETRIC["path_to_results"] = RESULTS_DIRECTORY_PATH / "experiment_1_2_geometric_BRUTEFORCE_TEST2.csv"
    # res2 = experiment_1_one_rule_BRUTEFORCE(**PARAMS_2_GEOMETRIC)
    PARAMS_2_GEOMETRIC["path_to_results"] = RESULTS_DIRECTORY_PATH / "experiment_1_2_geometric_TEST2.csv"
    res1 = experiment_1_one_rule(**PARAMS_2_GEOMETRIC)
    

    # # Sortowanie wyników według wszystkich pól.
    # res1_sorted = sorted(res1, key=lambda x: (
    #     x["file"],
    #     x["a"],
    #     x["y_r"],
    #     x["k"],
    #     x["count"],
    #     x["rule"],
    #     x["candidates"],
    #     x["n_voters"],
    # ))

    # res2_sorted = sorted(res2, key=lambda x: (
    #     x["file"],
    #     x["a"],
    #     x["y_r"],
    #     x["k"],
    #     x["count"],
    #     x["rule"],
    #     x["candidates"],
    #     x["n_voters"],
    # ))

    # # for row in res1_sorted:
    # #     print(row)

    # if res1_sorted == res2_sorted:
    #     print("Results are equal up to sorting for experiment_1_2_geometric")
    # else:
    #     print("Results are NOT equal up to sorting for experiment_1_2_geometric")

    #     # Wyświetlenie różnic.
    #     set1 = {tuple(sorted(row.items())) for row in res1}
    #     set2 = {tuple(sorted(row.items())) for row in res2}

    #     print(f"Only in optimized: {len(set1 - set2)}")
    #     print(f"Only in brute force: {len(set2 - set1)}")

    #     print("\nExamples only in optimized:")
    #     for row in list(set1 - set2)[:5]:
    #         print(dict(row))

    #     print("\nExamples only in brute force:")
    #     for row in list(set2 - set1)[:5]:
    #         print(dict(row))

    # print("Completed experiment_1_2_geometric")

if __name__ == "__main__":
    run_experiment_1_thile()