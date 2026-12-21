from fractions import Fraction

import pandas as pd
import pytest

from papers.proportional_rankings.experiments_enhanced._plot_common import (
    _summarize_normalized_record_counts,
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
