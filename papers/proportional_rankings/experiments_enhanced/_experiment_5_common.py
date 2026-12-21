"""Shared data and plotting helpers for experiment 5."""

import csv
import math
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm

from . import PLOTS_DIRECTORY_PATH, RESULTS_DIRECTORY_PATH
from ._plot_common import (
    _annotate_bar,
    _format_log_proportion_axis,
    extract_gen_method,
)
from .plot_experiment_4_datasets_2 import PANELS


N_PARAMETER_BINS = 20
N_PROFILE_CONFIGURATIONS = 599 * 14 * 4
VOTER_BINS = [(2, 50)] + [
    (start, start + 49) for start in range(51, 601, 50)
]
FEATURES = {
    "candidates": {
        "labels": [str(value) for value in range(2, 16)],
    },
    "voters": {
        "labels": [f"{low}-{high}" for low, high in VOTER_BINS],
    },
    "y_r": {
        "labels": [
            f"{index / 20:.2f}-{(index + 1) / 20:.2f}"
            for index in range(N_PARAMETER_BINS)
        ],
    },
    "a": {
        "labels": [
            f"{index / 20:.2f}-{(index + 1) / 20:.2f}"
            for index in range(N_PARAMETER_BINS)
        ],
    },
}


@lru_cache(maxsize=None)
def _rounded_approving_voters(a_text, n_voters):
    return int(
        (Decimal(a_text) * n_voters).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )
    )


@lru_cache(maxsize=None)
def _choose(n_voters, approving_voters):
    return math.comb(n_voters, approving_voters)


@lru_cache(maxsize=None)
def _parameter_bin(value_text):
    value = Decimal(value_text)
    if not Decimal(0) <= value <= Decimal(1):
        raise ValueError(f"Expected a parameter in [0, 1], got {value_text!r}.")
    return min(int(value * N_PARAMETER_BINS), N_PARAMETER_BINS - 1)


def _new_panel_data():
    return {
        "rows": 0,
        "features": {
            feature: defaultdict(list) for feature in FEATURES
        },
        "heatmap": defaultdict(list),
    }


def _read_normalized_data():
    required_columns = {
        "file",
        "a",
        "y_r",
        "count",
        "candidates",
        "n_voters",
    }
    panel_data = []
    methods = set()

    for title, file_name in PANELS:
        file_path = RESULTS_DIRECTORY_PATH / file_name
        data = _new_panel_data()
        if not file_path.exists():
            raise FileNotFoundError(f"Experiment results file not found: {file_path}")
        with file_path.open(newline="", encoding="utf-8") as csv_file:
            reader = csv.DictReader(csv_file)
            missing_columns = required_columns - set(reader.fieldnames or [])
            if missing_columns:
                missing = ", ".join(sorted(missing_columns))
                raise ValueError(f"{file_path} is missing columns: {missing}")

            for row in reader:
                n_voters = int(row["n_voters"])
                candidates = int(row["candidates"])
                count = int(row["count"])
                if not 2 <= n_voters <= 600:
                    raise ValueError(
                        f"{file_path} has n_voters outside [2, 600]: {n_voters}"
                    )
                if not 2 <= candidates <= 15:
                    raise ValueError(
                        f"{file_path} has candidates outside [2, 15]: {candidates}"
                    )
                if count < 0:
                    raise ValueError(
                        f"{file_path} has a negative violation count: {count}"
                    )

                method = extract_gen_method(row["file"])
                methods.add(method)
                approving_voters = _rounded_approving_voters(
                    row["a"], n_voters
                )
                denominator = (
                    N_PROFILE_CONFIGURATIONS
                    * n_voters
                    * candidates
                    * _choose(n_voters, approving_voters)
                )
                normalized_count = count / denominator
                if count > 0 and normalized_count == 0:
                    raise ArithmeticError(
                        "A positive normalized count underflowed to zero "
                        f"in {file_path}."
                    )

                candidate_bin = candidates - 2
                voter_bin = (
                    0
                    if n_voters <= 50
                    else 1 + (n_voters - 51) // 50
                )
                y_r_bin = _parameter_bin(row["y_r"])
                a_bin = _parameter_bin(row["a"])

                data["features"]["candidates"][
                    (candidate_bin, method)
                ].append(normalized_count)
                data["features"]["voters"][
                    (voter_bin, method)
                ].append(normalized_count)
                data["features"]["y_r"][
                    (y_r_bin, method)
                ].append(normalized_count)
                data["features"]["a"][
                    (a_bin, method)
                ].append(normalized_count)
                data["heatmap"][
                    (a_bin, y_r_bin, method)
                ].append(normalized_count)
                data["rows"] += 1

        data["features"] = {
            feature: {
                key: math.fsum(values)
                for key, values in groups.items()
            }
            for feature, groups in data["features"].items()
        }
        data["heatmap"] = {
            key: math.fsum(values)
            for key, values in data["heatmap"].items()
        }
        panel_data.append((title, data))

    if not methods:
        raise ValueError("No experiment records were found in the results CSV files.")
    return panel_data, sorted(methods)


def _save_figure(fig, file_name):
    output_path = PLOTS_DIRECTORY_PATH / file_name
    fig.savefig(output_path, bbox_inches="tight", dpi=300)
    plt.close(fig)
    print(f"Plot saved as '{file_name}'")
    return output_path


def _method_colors(methods):
    palette = matplotlib.colormaps.get_cmap("tab10").resampled(
        max(len(methods), 1)
    )
    return {
        method: palette(index) for index, method in enumerate(methods)
    }


def _plot_histogram_grid(
    panel_data,
    methods,
    feature,
    *,
    log_y,
    independent_log_y=False,
):
    config = FEATURES[feature]
    labels = config["labels"]
    n_bins = len(labels)
    method_colors = _method_colors(methods)
    panel_totals = []
    for _, data in panel_data:
        totals = [
            math.fsum(
                data["features"][feature].get((bin_index, method), 0.0)
                for method in methods
            )
            for bin_index in range(n_bins)
        ]
        panel_totals.append(totals)

    positive_totals = [
        total for totals in panel_totals for total in totals if total > 0
    ]
    log_reference = min(positive_totals, default=1.0)
    panel_log_references = [
        min((total for total in totals if total > 0), default=1.0)
        for totals in panel_totals
    ]
    display_totals = [
        [
            1
            + math.log10(
                total
                / (
                    panel_log_references[index]
                    if independent_log_y
                    else log_reference
                )
            )
            if total > 0 else 0
            for total in totals
        ]
        for index, totals in enumerate(panel_totals)
    ]
    panel_display_maxima = [
        max(totals, default=0) for totals in display_totals
    ]
    max_display_total = max(
        (total for totals in display_totals for total in totals),
        default=0,
    )

    fig, axes = plt.subplots(3, 3, figsize=(16, 12), squeeze=False)
    positions = list(range(n_bins))

    for index, (title, data) in enumerate(panel_data):
        ax = axes.flat[index]
        ax.set_title(title.replace("\n", " "), fontsize=12, pad=8)
        ax.set_xticks(positions)
        ax.set_xticklabels(
            labels,
            rotation=50 if n_bins > 8 else 0,
            ha="right" if n_bins > 8 else "center",
            fontsize=7 if n_bins > 8 else 8,
        )
        ax.grid(True, axis="y", linestyle=":", color="gray", alpha=0.55)
        if log_y:
            axis_max = (
                panel_display_maxima[index]
                if independent_log_y
                else max_display_total
            )
            axis_min = (
                panel_log_references[index]
                if independent_log_y
                else log_reference
            )
            ax.set_ylim(
                0,
                axis_max / 0.65 if axis_max else 1,
            )
            _format_log_proportion_axis(
                ax,
                axis_max,
                min_value=axis_min,
            )

        if not data["rows"]:
            ax.text(
                0.5,
                0.5,
                "No data",
                ha="center",
                va="center",
                transform=ax.transAxes,
                color="gray",
            )
            continue

        bottoms = [0.0] * n_bins
        for method_index, method in enumerate(methods):
            method_totals = [
                data["features"][feature].get((bin_index, method), 0.0)
                for bin_index in range(n_bins)
            ]
            if log_y:
                heights = [
                    display_total * method_total / total
                    if total > 0 else 0.0
                    for method_total, total, display_total in zip(
                        method_totals,
                        panel_totals[index],
                        display_totals[index],
                    )
                ]
            else:
                heights = method_totals
            ax.bar(
                positions,
                heights,
                width=0.75,
                bottom=bottoms,
                color=method_colors[method],
                edgecolor="none",
            )
            bottoms = [
                bottom + height
                for bottom, height in zip(bottoms, heights)
            ]

        if log_y:
            for bin_index, total in enumerate(panel_totals[index]):
                if total > 0:
                    _annotate_bar(
                        ax,
                        bin_index,
                        display_totals[index][bin_index],
                        f"{total:.1e}",
                        fontsize=7,
                    )
        else:
            max_total = max(panel_totals[index], default=0.0)
            ax.set_ylim(0, max_total * 1.12 if max_total > 0 else 1)

    handles = [
        matplotlib.patches.Patch(color=method_colors[method], label=method)
        for method in methods
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=min(4, len(methods)),
        title="Generation method",
        frameon=False,
        fontsize=10,
    )
    fig.tight_layout(rect=(0, 0.08, 1, 1))

    suffix = (
        "_logy_independent"
        if log_y and independent_log_y
        else "_logy" if log_y else ""
    )
    return _save_figure(
        fig,
        f"plot_experiment_5_datasets_2_{feature}_normalized_counts{suffix}.png",
    )


def _heatmap_matrix(data, methods=None):
    values = np.zeros((N_PARAMETER_BINS, N_PARAMETER_BINS))
    for (a_bin, y_r_bin, method), value in data["heatmap"].items():
        if methods is None or method in methods:
            values[y_r_bin, a_bin] += value
    return values


def _heatmap_occupancy(data, methods=None):
    occupied = np.zeros(
        (N_PARAMETER_BINS, N_PARAMETER_BINS),
        dtype=bool,
    )
    for a_bin, y_r_bin, method in data["heatmap"]:
        if methods is None or method in methods:
            occupied[y_r_bin, a_bin] = True
    return occupied


def _log_heatmap_norm(values):
    positive_values = [
        value for matrix in values for value in matrix.flat if value > 0
    ]
    if not positive_values:
        raise ValueError("No positive normalized values are available for heatmaps.")

    value_max = max(positive_values)
    value_min = value_max / 1e9
    return LogNorm(vmin=value_min, vmax=value_max, clip=True)


def _add_heatmap_colorbar(fig, image, axes):
    ticks = [
        image.norm.vmin * 10**exponent
        for exponent in range(10)
    ]
    colorbar = fig.colorbar(
        image,
        ax=list(axes),
        shrink=0.82,
        ticks=ticks,
    )
    colorbar.set_ticklabels([f"{value:.1e}" for value in ticks])


def _plot_scalar_heatmap_grid(
    panel_data,
    norm,
    file_name,
    methods=None,
):
    fig, axes = plt.subplots(
        3,
        3,
        figsize=(14, 12),
        squeeze=False,
        constrained_layout=True,
    )
    colormap = matplotlib.colormaps["magma"].copy()
    colormap.set_bad("white")
    image = None

    for index, (title, data) in enumerate(panel_data):
        ax = axes.flat[index]
        ax.set_title(title.replace("\n", " "), fontsize=12, pad=8)
        values = _heatmap_matrix(data, methods)
        occupied = _heatmap_occupancy(data, methods)
        if data["rows"]:
            image = ax.imshow(
                np.ma.array(
                    np.maximum(values, norm.vmin),
                    mask=~occupied,
                ),
                origin="lower",
                extent=(0, 1, 0, 1),
                interpolation="nearest",
                aspect="auto",
                cmap=colormap,
                norm=norm,
            )
        else:
            ax.text(
                0.5,
                0.5,
                "No data",
                ha="center",
                va="center",
                transform=ax.transAxes,
                color="gray",
            )
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
        ax.grid(False)

    if image is not None:
        _add_heatmap_colorbar(fig, image, axes.flat)
    return _save_figure(fig, file_name)


def _composition_corners(methods, method_colors):
    if len(methods) != 4:
        raise ValueError(
            "The generation-method composition heatmap requires exactly "
            f"four methods; found {len(methods)}."
        )
    corners = np.array(
        [(-1, 1), (1, 1), (-1, -1), (1, -1)],
        dtype=float,
    )
    return corners, np.array(
        [method_colors[method][:3] for method in methods],
        dtype=float,
    )


def _composition_color(x, y, corners, method_colors):
    anchors = np.vstack((corners, (0, 0)))
    colors = np.vstack((method_colors, (1, 1, 1)))
    distances = np.sum((anchors - (x, y)) ** 2, axis=1)
    closest = int(np.argmin(distances))
    if distances[closest] < 1e-12:
        return colors[closest]
    weights = 1 / distances
    return np.average(colors, axis=0, weights=weights)


def _composition_color_key(ax, methods, corners, method_colors):
    coordinates = np.linspace(-1, 1, 101)
    image = np.empty((len(coordinates), len(coordinates), 3))
    for row, y in enumerate(coordinates):
        for column, x in enumerate(coordinates):
            image[row, column] = _composition_color(
                x, y, corners, method_colors
            )
    ax.imshow(
        image,
        origin="lower",
        extent=(-1, 1, -1, 1),
        interpolation="bilinear",
    )
    ax.set_title("Generation-method contribution", fontsize=12, pad=8)
    ax.set_xlim(-1.55, 1.55)
    ax.set_ylim(-1.5, 1.5)
    ax.set_aspect("equal")
    ax.axis("off")

    labels = [
        method.removeprefix("approval_")
        .removesuffix("_generator")
        .replace("_", " ")
        for method in methods
    ]
    for (x, y), label in zip(corners, labels):
        ax.text(
            x * 1.08,
            y * 1.08,
            label,
            ha="right" if x < 0 else "left",
            va="bottom" if y > 0 else "top",
            fontsize=6,
        )
    ax.text(
        0,
        0,
        "equal",
        ha="center",
        va="center",
        fontsize=6,
        color="black",
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.7},
    )


def _plot_method_composition_heatmap(panel_data, methods, method_colors):
    corners, corner_colors = _composition_corners(methods, method_colors)

    fig, axes = plt.subplots(
        3,
        4,
        figsize=(17, 12),
        squeeze=False,
        constrained_layout=True,
    )
    for index, (title, data) in enumerate(panel_data):
        ax = axes.flat[index]
        ax.set_title(title.replace("\n", " "), fontsize=12, pad=8)
        method_values = np.stack(
            [_heatmap_matrix(data, {method}) for method in methods]
        )
        totals = method_values.sum(axis=0)
        rgba = np.empty((N_PARAMETER_BINS, N_PARAMETER_BINS, 4))
        rgba[:] = (1, 1, 1, 1)
        for y_bin, a_bin in zip(*np.nonzero(totals > 0)):
            shares = method_values[:, y_bin, a_bin] / totals[y_bin, a_bin]
            x, y = shares @ corners
            rgba[y_bin, a_bin, :3] = _composition_color(
                x, y, corners, corner_colors
            )

        ax.imshow(
            rgba,
            origin="lower",
            extent=(0, 1, 0, 1),
            interpolation="nearest",
            aspect="auto",
        )
        if not data["rows"]:
            ax.text(
                0.5,
                0.5,
                "No data",
                ha="center",
                va="center",
                transform=ax.transAxes,
                color="gray",
            )
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
        ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
        ax.grid(False)

    _composition_color_key(axes.flat[9], methods, corners, corner_colors)
    for ax in axes.flat[10:]:
        ax.axis("off")
    return _save_figure(
        fig,
        "plot_experiment_5_datasets_2_heatmaps_normalized_counts_method_composition.png",
    )


def _plot_heatmaps(panel_data, methods):
    method_matrices = [
        _heatmap_matrix(data, {method})
        for _, data in panel_data
        for method in methods
    ]
    norm = _log_heatmap_norm(method_matrices)
    method_colors = _method_colors(methods)
    output_paths = []

    for method in methods:
        output_paths.append(
            _plot_scalar_heatmap_grid(
                panel_data,
                norm,
                f"plot_experiment_5_datasets_2_heatmaps_normalized_counts_{method}.png",
                methods={method},
            )
        )

    totals = [
        _heatmap_matrix(data)
        for _, data in panel_data
    ]
    total_norm = _log_heatmap_norm(totals)
    output_paths.append(
        _plot_scalar_heatmap_grid(
            panel_data,
            total_norm,
            "plot_experiment_5_datasets_2_heatmaps_normalized_counts_all_methods.png",
        )
    )
    output_paths.append(
        _plot_method_composition_heatmap(
            panel_data, methods, method_colors
        )
    )
    return output_paths


def plot_rule_total_sums():
    panel_data, _ = _read_normalized_data()
    totals = [
        math.fsum(data["heatmap"].values())
        for _, data in panel_data
    ]
    positive_totals = [total for total in totals if total > 0]
    if not positive_totals:
        raise ValueError("No positive normalized totals are available by rule.")

    y_min = min(positive_totals)
    y_max = max(positive_totals)
    positions = np.arange(len(panel_data))
    fig, ax = plt.subplots(figsize=(16, 5))
    for index, total in enumerate(totals):
        if total > 0:
            ax.bar(index, total, color="#1f77b4", width=0.75)
            ax.annotate(
                f"{total:.1e}",
                (index, total),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                fontsize=9,
            )
        else:
            ax.text(
                index,
                y_min / 2,
                "0",
                ha="center",
                va="bottom",
                fontsize=8,
            )

    ax.set_yscale("log")
    y_lower = y_min / 3
    log_y_span = math.log10(y_max / y_lower)
    top_padding_decades = max(0.15, 0.08 * log_y_span)
    ax.set_ylim(y_lower, y_max * 10**top_padding_decades)
    ax.set_xticks(positions)
    ax.set_xticklabels(
        [title.replace("\n", " ") for title, _ in panel_data],
        rotation=40,
        ha="right",
        fontsize=10,
    )
    ax.yaxis.set_major_formatter(matplotlib.ticker.LogFormatterSciNotation())
    ax.yaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.grid(True, axis="y", linestyle=":", color="gray", alpha=0.55)
    fig.tight_layout()
    return _save_figure(
        fig,
        "plot_experiment_5_datasets_2_rules_normalized_counts_logy.png",
    )


def plot_feature_histograms(feature):
    panel_data, methods = _read_normalized_data()
    return [
        _plot_histogram_grid(panel_data, methods, feature, log_y=False),
        _plot_histogram_grid(panel_data, methods, feature, log_y=True),
        _plot_histogram_grid(
            panel_data,
            methods,
            feature,
            log_y=True,
            independent_log_y=True,
        ),
    ]


def plot_heatmaps():
    panel_data, methods = _read_normalized_data()
    return _plot_heatmaps(panel_data, methods)
