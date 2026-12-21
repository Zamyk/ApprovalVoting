import csv
from pathlib import Path


RESULTS_FILE = (
    Path(__file__).resolve().parent
    / "papers"
    / "proportional_rankings"
    / "experiments_enhanced"
    / "results"
    / "experiment_1_datasets-2_5-4-geometric.csv"
)
CANDIDATE_COUNTS = range(2, 16)
GENERATION_METHODS = (
    "approval_ic_profile_generator",
    "approval_k_groups_generator",
    "approval_spatial_model_with_districts_generator",
    "approval_urn_model_generator",
)


def main():
    record_counts = {
        method: {candidates: 0 for candidates in CANDIDATE_COUNTS}
        for method in GENERATION_METHODS
    }
    weighted_counts = {
        method: {candidates: 0 for candidates in CANDIDATE_COUNTS}
        for method in GENERATION_METHODS
    }

    with RESULTS_FILE.open(newline="", encoding="utf-8") as results:
        reader = csv.DictReader(results)
        for row in reader:
            candidates = int(row["candidates"])
            if candidates not in CANDIDATE_COUNTS:
                continue

            generation_method = row["file"].split("gen_", 1)[1].split("_candidates", 1)[0]
            if generation_method not in record_counts:
                continue

            record_counts[generation_method][candidates] += 1
            count = row["count"]
            weighted_counts[generation_method][candidates] += int(count) if count else 1

    for method in GENERATION_METHODS:
        print(f"\nMetoda generowania: {method}")
        print("Kandydaci | Rekordy | Suma count")
        for candidates in CANDIDATE_COUNTS:
            print(
                f"{candidates:>10} | "
                f"{record_counts[method][candidates]:>7} | "
                f"{weighted_counts[method][candidates]}"
            )

    print("\nUdział procentowy metod dla każdej liczby kandydatów:")
    for candidates in CANDIDATE_COUNTS:
        total_records = sum(record_counts[method][candidates] for method in GENERATION_METHODS)
        total_count = sum(weighted_counts[method][candidates] for method in GENERATION_METHODS)
        print(f"\n{candidates} kandydatów:")
        for method in GENERATION_METHODS:
            records_percentage = (
                record_counts[method][candidates] / total_records * 100
                if total_records else 0
            )
            count_percentage = (
                weighted_counts[method][candidates] / total_count * 100
                if total_count else 0
            )
            print(
                f"{method}: rekordy {records_percentage:.1f}%, "
                f"count {count_percentage:.1f}%"
            )


if __name__ == "__main__":
    main()
