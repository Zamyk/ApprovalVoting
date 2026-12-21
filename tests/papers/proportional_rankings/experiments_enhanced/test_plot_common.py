from fractions import Fraction

import pandas as pd
import pytest

from papers.proportional_rankings.experiments_enhanced._plot_common import (
    _summarize_normalized_record_counts,
)
from papers.proportional_rankings.experiments_enhanced import _experiment_5_common
from papers.proportional_rankings.experiments_enhanced.plot_experiment_4_datasets_2 import (
    PANELS as DATASETS2_PANELS,
)


def test_summarize_normalized_record_counts_with_large_counts():
    df = pd.DataFrame(
        {
            "candidates": [3, 4, 5, 6],
            "n_voters": [12, 14, 16, 18],
            "count": [120_000, 240_000, 360_000, 480_000],
        }
    )

    normalized_rows, normalized_counts = _summarize_normalized_record_counts(df)

    expected_rows = sum(
        (Fraction(1, 4 * candidates * voters)
         for candidates, voters in zip(df["candidates"], df["n_voters"])),
        Fraction(),
    )
    expected_counts = sum(
        (
            Fraction(count, 4 * candidates * (2**voters - 1))
            for candidates, voters, count in zip(
                df["candidates"], df["n_voters"], df["count"]
            )
        ),
        Fraction(),
    )

    assert normalized_rows == pytest.approx(float(expected_rows), rel=1e-12)
    assert normalized_counts == pytest.approx(float(expected_counts), rel=1e-12)
    assert normalized_counts > 1


def test_summarize_normalized_record_counts_defaults_missing_counts_to_one():
    df = pd.DataFrame(
        {
            "candidates": [4, 5],
            "n_voters": [12, 16],
            "count": [None, 250_000],
        }
    )

    normalized_rows, normalized_counts = _summarize_normalized_record_counts(df)

    expected_rows = Fraction(1, 4 * 4 * 12) + Fraction(1, 4 * 5 * 16)
    expected_counts = (
        Fraction(1, 4 * 4 * (2**12 - 1))
        + Fraction(250_000, 4 * 5 * (2**16 - 1))
    )

    assert normalized_rows == pytest.approx(float(expected_rows), rel=1e-12)
    assert normalized_counts == pytest.approx(float(expected_counts), rel=1e-12)


def test_experiment_5_reads_datasets_2_result_files(tmp_path, monkeypatch):
    method = "approval_ic_profile_generator"
    expected_count = 1 / (599 * 14 * 4)
    for _, file_name in DATASETS2_PANELS:
        pd.DataFrame(
            [
                {
                    "file": f"results_gen_{method}_candidates.csv",
                    "a": "0.5",
                    "y_r": "0.5",
                    "count": 3 * 924,
                    "candidates": 3,
                    "n_voters": 12,
                }
            ]
        ).to_csv(tmp_path / file_name, index=False)
    monkeypatch.setattr(
        _experiment_5_common, "RESULTS_DIRECTORY_PATH", tmp_path
    )

    panel_data, methods = _experiment_5_common._read_normalized_data()

    assert [title for title, _ in panel_data] == [
        title for title, _ in DATASETS2_PANELS
    ]
    assert methods == [method]
    assert panel_data[0][1]["features"]["candidates"][(1, method)] == pytest.approx(
        expected_count
    )
