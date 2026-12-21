import math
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


def test_experiment_5_normalizes_all_a_values_to_one_profile_share(
    tmp_path, monkeypatch
):
    method = "approval_ic_profile_generator"
    candidates = 3
    n_voters = 12
    for _, file_name in DATASETS2_PANELS:
        pd.DataFrame(
            [
                {
                    "file": f"results_gen_{method}_candidates.csv",
                    "a": str(subset_size / n_voters),
                    "y_r": "0.5",
                    "count": candidates * math.comb(n_voters, subset_size),
                    "candidates": candidates,
                    "n_voters": n_voters,
                }
                for subset_size in range(1, n_voters + 1)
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
    normalized_profile_total = math.fsum(panel_data[0][1]["heatmap"].values())
    assert (
        normalized_profile_total
        * _experiment_5_common.N_PROFILE_CONFIGURATIONS
        == pytest.approx(1)
    )


def test_rules_log_plot_keeps_highest_value_label_inside_axes(monkeypatch):
    panel_data = [
        ("Small total", {"heatmap": {"value": 1e-180}}),
        ("Largest total", {"heatmap": {"value": 1e-6}}),
    ]
    monkeypatch.setattr(
        _experiment_5_common,
        "_read_normalized_data",
        lambda: (panel_data, []),
    )
    label_bounds = {}

    def capture_figure(fig, _file_name):
        fig.canvas.draw()
        ax = fig.axes[0]
        renderer = fig.canvas.get_renderer()
        label = next(text for text in ax.texts if text.get_text() == "1.0e-06")
        label_bounds["top"] = label.get_window_extent(renderer).y1
        label_bounds["axes_top"] = ax.get_window_extent(renderer).y1
        _experiment_5_common.plt.close(fig)

    monkeypatch.setattr(_experiment_5_common, "_save_figure", capture_figure)

    _experiment_5_common.plot_rule_total_sums()

    assert label_bounds["top"] <= label_bounds["axes_top"]
