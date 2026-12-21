"""Shared plotting helpers for scatter grid figures."""

import math
import os
import matplotlib
import matplotlib.cm as cm
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, LogLocator, NullLocator
import pandas as pd

from . import PLOTS_DIRECTORY_PATH, RESULTS_DIRECTORY_PATH

DEFAULT_RULES_INFO = [
    {"title": "AV", "suffix": "av"},
    {"title": "Greedy CC", "suffix": "greedycc"},
    {"title": "Phragmén", "suffix": "phragmen"},
    {"title": "MES", "suffix": "mes"},
    {"title": "5/4-Geometric Rule", "suffix": "5-4-geometric"},
    {"title": "2-Geometric Rule", "suffix": "2-geometric"},
    {"title": "10-Geometric Rule", "suffix": "10-geometric"},
    {"title": "PAV", "suffix": "pav"},
    {"title": "SeqPAV", "suffix": "seqpav"},
    {"title": "Reverse SeqPAV", "suffix": "revseqpav"},
    {"title": "Best-of", "suffix": "bestof"},
    {"title": "Peters", "suffix": "peters"},
]

DEFAULT_CANDIDATE_BINS = [
    (2, 3, "2-3"),
    (4, 5, "4-5"),
    (6, 7, "6-7"),
    (8, 9, "8-9"),
    (10, 11, "10-11"),
    (12, 13, "12-13"),
]

DEFAULT_VOTER_BINS = [
    (2, 100, "2-100"),
    (101, 200, "101-200"),
    (201, 300, "201-300"),
    (301, 400, "301-400"),
    (401, 500, "401-500"),
    (501, 600, "501-600"),
]

DEFAULT_VOTER_BINS_3X4 = (
    [(2, 50, "2-50")]
    + [(start + 1, start + 50, f"{start + 1}-{start + 50}") for start in range(50, 600, 50)]
)


def use_black_text():
    plt.rcParams.update({
        "text.color": "black",
        "axes.labelcolor": "black",
        "axes.edgecolor": "black",
        "xtick.color": "black",
        "ytick.color": "black",
        "axes.titlecolor": "black",
    })


def _set_subplot_aspect(ax):
    ax.set_box_aspect(3 / 4)


def _fit_grid_figsize(figsize, nrows, ncols, hspace):
    grid_width, requested_height = figsize
    panel_height = grid_width * 3 / (4 * ncols)
    fitted_height = panel_height * (nrows + (nrows - 1) * hspace)
    grid_height = max(fitted_height, requested_height * 0.9)
    return grid_width, grid_height


def _save(file_name):
    out_path = PLOTS_DIRECTORY_PATH / file_name
    plt.savefig(out_path, bbox_inches="tight", dpi=300)
    print(f"Plot saved as '{file_name}'")
    return out_path


def style_scatter_axis(ax, xlabel):
    _set_subplot_aspect(ax)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ticks = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    labels = ["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"]
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_yticklabels(labels, fontsize=8)
    ax.grid(True, linestyle=":", color="gray", alpha=0.6)
    ax.set_xlabel(xlabel.replace("\n", " "), fontsize=15, labelpad=10)


def _render_status_box(ax, message, bold=False):
    ax.set_facecolor("#ffe6e6")
    ax.text(
        0.5, 0.5, message, color="red",
        ha="center", va="center", transform=ax.transAxes,
        fontsize=12, fontweight="bold" if bold else "normal",
    )


def extract_gen_method(filename, default="unknown"):
    """Extract generation method name from a file string like '...gen_<method>_candidates...'."""
    if not isinstance(filename, str):
        return default
    if "gen_" in filename and "_candidates" in filename:
        return filename.split("gen_", 1)[1].split("_candidates", 1)[0]
    return default


def build_panels_from_rules(rules, file_prefix="experiment_1_datasets-2"):
    """Build (title, filename) panel pairs dynamically from a rules list."""
    return [
        (rule["title"], f"{file_prefix}_{rule['suffix']}.csv")
        for rule in rules
    ]


def _resolve_grid_shape(n_panels, nrows=None, ncols=None, figsize=None):
    """Resolve grid dimensions and a base figure size with 4 inches per column.

- <= 9 panels: 3x3 -> (12, 12)
- 10..12 panels: 3x4 (add column first) -> (16, 12)
- > 12 panels: 4x4 (then add row) -> (16, 16)
    """
    if nrows is None and ncols is None:
        if n_panels <= 9:
            nrows, ncols = 3, 3
        elif n_panels <= 12:
            nrows, ncols = 3, 4
        else:
            nrows, ncols = 4, 4
    elif nrows is None:
        nrows = max(3, math.ceil(n_panels / ncols))
    elif ncols is None:
        ncols = max(3, math.ceil(n_panels / nrows))

    if figsize is None:
        figsize = (4 * ncols, 4 * nrows)

    return nrows, ncols, figsize


def _create_grid_layout(
    nrows,
    ncols,
    grid_figsize,
    bottom_space_inches,
    hspace,
    wspace,
    legend_hspace=0.1,
):
    """Fit 4:3 panels to the supplied grid width and optionally reserve space below."""
    grid_w, grid_h = _fit_grid_figsize(grid_figsize, nrows, ncols, hspace)
    if bottom_space_inches > 0:
        fig = plt.figure(figsize=(grid_w, grid_h + bottom_space_inches))
        gs = gridspec.GridSpec(
            2, 1,
            height_ratios=[grid_h, bottom_space_inches],
            hspace=legend_hspace,
        )
        sub_gs = gridspec.GridSpecFromSubplotSpec(
            nrows, ncols,
            subplot_spec=gs[0],
            hspace=hspace,
            wspace=wspace,
        )
        bottom_spec = gs[1]
    else:
        fig = plt.figure(figsize=(grid_w, grid_h))
        sub_gs = gridspec.GridSpec(
            nrows, ncols, figure=fig, hspace=hspace, wspace=wspace
        )
        bottom_spec = None

    axes = [fig.add_subplot(sub_gs[r, c]) for r in range(nrows) for c in range(ncols)]
    for ax in axes:
        _set_subplot_aspect(ax)
    return fig, axes, bottom_spec


def draw_scatter_panel(ax, file_path, title, *, x_col="a", y_col="y_r",
                       point_size=8, color="gray"):
    """Draw one scatter panel with a single color or a status box."""
    if file_path.exists():
        try:
            df = pd.read_csv(file_path)
            ax.scatter(df[x_col], df[y_col], color=color, s=point_size, edgecolors="none")
        except Exception:
            _render_status_box(ax, "Błąd pliku", bold=False)
    else:
        pass
        #_render_status_box(ax, "Brak danych", bold=True)

    style_scatter_axis(ax, title)


def plot_scatter_grid(panels, out_name, *, nrows=None, ncols=None, figsize=None,
                      x_col="a", y_col="y_r", point_size=8, color="gray",
                      hspace=0.2, wspace=0.3, black_text=False, show=False):
    """Plot a grid of scatter panels with a uniform point color."""
    if black_text:
        use_black_text()

    nrows, ncols, figsize = _resolve_grid_shape(len(panels), nrows, ncols, figsize)
    figsize = _fit_grid_figsize(figsize, nrows, ncols, hspace)
    fig, axes = plt.subplots(nrows, ncols, figsize=figsize)
    axes_flat = axes.flatten() if hasattr(axes, "flatten") else [axes]

    for idx, ax in enumerate(axes_flat):
        if idx < len(panels):
            title, file_name = panels[idx]
            draw_scatter_panel(
                ax,
                RESULTS_DIRECTORY_PATH / file_name,
                title,
                x_col=x_col,
                y_col=y_col,
                point_size=point_size,
                color=color,
            )
        else:
            ax.set_visible(False)

    plt.tight_layout()
    plt.subplots_adjust(hspace=hspace, wspace=wspace)
    out_path = _save(out_name)

    if show:
        plt.show()
    else:
        plt.close(fig)

    return out_path


def plot_scatter_colorbar_grid(panels, out_name, *, color_col, colorbar_label,
                               nrows=None, ncols=None, grid_figsize=None,
                               bottom_space_inches=0.65, x_col="a", y_col="y_r",
                               cmap="viridis", point_size=8, shuffle=True,
                               hspace=0.2, wspace=0.3, black_text=False, show=False):
    """Plot a scatter grid colored by a numeric column with a compact colorbar below."""
    if black_text:
        use_black_text()

    nrows, ncols, grid_figsize = _resolve_grid_shape(len(panels), nrows, ncols, grid_figsize)

    loaded_dfs = {}
    all_values = []

    for idx, (_, file_name) in enumerate(panels):
        file_path = RESULTS_DIRECTORY_PATH / file_name
        if file_path.exists():
            try:
                df = pd.read_csv(file_path)
                if shuffle:
                    df = df.sample(frac=1).reset_index(drop=True)
                vals = pd.to_numeric(df[color_col], errors="coerce").dropna()
                if not vals.empty:
                    all_values.append(vals)
                loaded_dfs[idx] = ("ok", df)
            except Exception:
                loaded_dfs[idx] = ("error", None)
        else:
            loaded_dfs[idx] = ("missing", None)

    vmin = float(pd.concat(all_values).min()) if all_values else None
    vmax = float(pd.concat(all_values).max()) if all_values else None

    has_colorbar = any(status == "ok" for status, _ in loaded_dfs.values())
    fig, axes, bottom_spec = _create_grid_layout(
        nrows,
        ncols,
        grid_figsize,
        bottom_space_inches if has_colorbar else 0,
        hspace,
        wspace,
    )
    scat = None

    for idx, ax in enumerate(axes):
        if idx < len(panels):
            title, _ = panels[idx]
            status, payload = loaded_dfs[idx]
            if status == "ok":
                df = payload
                scat = ax.scatter(
                    df[x_col],
                    df[y_col],
                    c=df[color_col],
                    cmap=cmap,
                    vmin=vmin,
                    vmax=vmax,
                    s=point_size,
                    edgecolors="none",
                )
            elif status == "error":
                _render_status_box(ax, "Błąd pliku", bold=False)
            else:
                pass
                        #_render_status_box(ax, "Brak danych", bold=True)

            style_scatter_axis(ax, title)
        else:
            ax.set_visible(False)

    if scat is not None:
        cbar_sub = gridspec.GridSpecFromSubplotSpec(
            3, 1,
            subplot_spec=bottom_spec,
            height_ratios=[0.2, 0.22, 0.58],
            hspace=0.1,
        )
        cbar_ax = fig.add_subplot(cbar_sub[1, 0])
        cbar = fig.colorbar(scat, cax=cbar_ax, orientation="horizontal")
        cbar.ax.tick_params(labelsize=8, length=3)
        cbar.set_label(colorbar_label, fontsize=11, labelpad=4)

    out_path = _save(out_name)
    if show:
        plt.show()
    else:
        plt.close(fig)

    return out_path


def plot_scatter_methods_grid(panels, out_name, *, file_col="file",
                              legend_title="Generation Method", nrows=None, ncols=None,
                              grid_figsize=None, bottom_space_inches=0.95,
                              x_col="a", y_col="y_r", cmap_name="tab10",
                              point_size=8, shuffle=True, hspace=0.2, wspace=0.3,
                              black_text=False, show=False):
    """Plot a shuffled scatter grid colored by generation method with a compact 2-row legend below."""
    if black_text:
        use_black_text()

    nrows, ncols, grid_figsize = _resolve_grid_shape(len(panels), nrows, ncols, grid_figsize)

    all_methods = set()
    dfs_by_idx = {}

    for idx, (_, file_name) in enumerate(panels):
        file_path = RESULTS_DIRECTORY_PATH / file_name
        if file_path.exists():
            try:
                df = pd.read_csv(file_path)
                if shuffle:
                    df = df.sample(frac=1).reset_index(drop=True)
                if file_col in df.columns:
                    methods = [extract_gen_method(fname) for fname in df[file_col]]
                    df = df.copy()
                    df["_gen_method"] = methods
                    all_methods.update(m for m in methods if m != "unknown")
                dfs_by_idx[idx] = ("ok", df)
            except Exception:
                dfs_by_idx[idx] = ("error", None)
        else:
            dfs_by_idx[idx] = ("missing", None)

    sorted_methods = sorted(all_methods)
    palette = matplotlib.colormaps.get_cmap(cmap_name).resampled(max(len(sorted_methods), 1))
    method_to_color = {m: palette(i) for i, m in enumerate(sorted_methods)}

    fig, axes, bottom_spec = _create_grid_layout(
        nrows,
        ncols,
        grid_figsize,
        bottom_space_inches + 0.15 if sorted_methods else 0,
        hspace,
        wspace,
    )

    for idx, ax in enumerate(axes):
        if idx < len(panels):
            title, _ = panels[idx]
            status, payload = dfs_by_idx[idx]
            if status == "ok":
                df = payload
                if "_gen_method" in df.columns:
                    colors = [method_to_color.get(m, "gray") for m in df["_gen_method"]]
                    ax.scatter(df[x_col], df[y_col], color=colors, s=point_size, edgecolors="none")
                else:
                    ax.scatter(df[x_col], df[y_col], color="gray", s=point_size, edgecolors="none")
            elif status == "error":
                _render_status_box(ax, "Błąd pliku", bold=False)
            else:
                pass
                        #_render_status_box(ax, "Brak danych", bold=True)

            style_scatter_axis(ax, title)
        else:
            ax.set_visible(False)

    if sorted_methods:
        legend_sub = gridspec.GridSpecFromSubplotSpec(1, 1, subplot_spec=bottom_spec)
        legend_ax = fig.add_subplot(legend_sub[0, 0])
        legend_ax.axis("off")

        handles = [
            mpatches.Patch(color=method_to_color[m], label=m)
            for m in sorted_methods
        ]
        ncol_2rows = max(1, math.ceil(len(handles) / 2))
        legend_ax.legend(
            handles=handles,
            loc="center",
            ncol=ncol_2rows,
            title=legend_title,
            fontsize=12,
            title_fontsize=13,
            frameon=False,
            columnspacing=1.5,
            handlelength=1.6,
        )

    out_path = _save(out_name)
    if show:
        plt.show()
    else:
        plt.close(fig)

    return out_path


def _format_bin_subplot(ax, title, xlabel="a", ylabel="y_r", show_ylabel=False):
    _set_subplot_aspect(ax)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ticks = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    labels = ["0.0", "0.2", "0.4", "0.6", "0.8", "1.0"]
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_yticklabels(labels, fontsize=8)
    ax.grid(True, linestyle=":", color="gray", alpha=0.7)
    #ax.set_xlabel(xlabel, fontsize=11)
    # if show_ylabel:
    #     ax.set_ylabel(ylabel, fontsize=11)
    ax.set_title(title, fontsize=12, pad=8)
    ax.tick_params(axis="both", which="major", labelsize=9)


def _with_3x5_suffix(output_name):
    root, ext = os.path.splitext(output_name)
    return f"{root}_3x5{ext or '.png'}"


def _with_3x4_suffix(output_name):
    root, ext = os.path.splitext(output_name)
    return f"{root}_3x4{ext or '.png'}"


def _render_candidates_3x5_grid(
    *,
    title_text,
    output_name,
    status,
    df,
    bin_col,
    bin_label_prefix,
    x_col,
    y_col,
    point_size,
    color,
    show,
):
    """Render 3x5 grid for candidate counts 2..15 on panels 1..14 and 2..15 on panel 15."""
    panels_3x5 = [(c, c, str(c)) for c in range(2, 16)] + [(2, 15, "2-15")]
    fig, axes = plt.subplots(3, 5, figsize=_fit_grid_figsize((20, 12), 3, 5, 0.1))
    axes_flat = axes.flatten()

    for idx, ax in enumerate(axes_flat):
        if idx < len(panels_3x5):
            low, high, label = panels_3x5[idx]
            if status == "ok":
                subset = df[(df[bin_col] >= low) & (df[bin_col] <= high)]
                if not subset.empty:
                    ax.scatter(
                        subset[x_col],
                        subset[y_col],
                        color=color,
                        s=point_size,
                        edgecolors="none",
                    )
                else:
                    ax.set_facecolor("#f9f9f9")
                    # ax.text(
                    #     0.5, 0.5, "Brak danych", color="gray",
                    #     ha="center", va="center", transform=ax.transAxes,
                    #     fontsize=11,
                    # )
            elif status == "error":
                ax.set_facecolor("#ffe6e6")
                ax.text(
                    0.5, 0.5, "Błąd pliku", color="red",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=11,
                )
            else:
                ax.set_facecolor("#ffe6e6")
                ax.text(
                    0.5, 0.5, "Brak pliku", color="red",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=11, fontweight="bold",
                )

            _format_bin_subplot(
                ax,
                title=f"{bin_label_prefix}: {label}",
                xlabel=x_col,
                ylabel=y_col,
                show_ylabel=(idx % 5 == 0),
            )
        else:
            ax.set_visible(False)

    fig.suptitle(title_text, fontsize=16, y=0.95)
    plt.tight_layout(rect=[0, 0, 1, 0.96], w_pad=0.2, h_pad=0.3)
    out_path = _save(_with_3x5_suffix(output_name))

    if show:
        plt.show()
    else:
        plt.close(fig)

    return out_path


def _render_voters_3x4_grid(
    *,
    title_text,
    output_name,
    status,
    df,
    bin_col,
    bin_label_prefix,
    x_col,
    y_col,
    point_size,
    color,
    show,
    voter_bins=None,
):
    """Render 3x4 grid for voter bins (2-50, 51-100, ..., 551-600)."""
    active_bins = voter_bins if voter_bins is not None else DEFAULT_VOTER_BINS_3X4
    fig, axes = plt.subplots(3, 4, figsize=_fit_grid_figsize((16, 12), 3, 4, 0.1))
    axes_flat = axes.flatten()

    for idx, ax in enumerate(axes_flat):
        if idx < len(active_bins):
            low, high, label = active_bins[idx]
            if status == "ok":
                subset = df[(df[bin_col] >= low) & (df[bin_col] <= high)]
                if not subset.empty:
                    ax.scatter(
                        subset[x_col],
                        subset[y_col],
                        color=color,
                        s=point_size,
                        edgecolors="none",
                    )
                else:
                    ax.set_facecolor("#f9f9f9")
                    # ax.text(
                    #     0.5, 0.5, "Brak danych", color="gray",
                    #     ha="center", va="center", transform=ax.transAxes,
                    #     fontsize=11,
                    # )
            elif status == "error":
                ax.set_facecolor("#ffe6e6")
                ax.text(
                    0.5, 0.5, "Błąd pliku", color="red",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=11,
                )
            else:
                ax.set_facecolor("#ffe6e6")
                ax.text(
                    0.5, 0.5, "Brak pliku", color="red",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=11, fontweight="bold",
                )

            _format_bin_subplot(
                ax,
                title=f"{bin_label_prefix}: {label}",
                xlabel=x_col,
                ylabel=y_col,
                show_ylabel=(idx % 4 == 0),
            )
        else:
            ax.set_visible(False)

    fig.suptitle(title_text, fontsize=16, y=0.95)
    plt.tight_layout(rect=[0, 0, 1, 0.96], w_pad=0.2, h_pad=0.3)
    out_path = _save(_with_3x4_suffix(output_name))

    if show:
        plt.show()
    else:
        plt.close(fig)

    return out_path


def plot_scatter_bins_grid(
    rules_info=None,
    bins=None,
    *,
    bin_col="candidates",
    bin_label_prefix="Candidates",
    file_prefix="experiment_2_datasets-2",
    out_name_template="plot_experiment_2_dataset_2_{suffix}_binscandidates.png",
    x_col="a",
    y_col="y_r",
    point_size=10,
    color="gray",
    nrows=2,
    ncols=3,
    figsize=(15, 9),
    black_text=False,
    show=False,
):
    """Plot scatter grid(s) of `x_col` vs `y_col` split into closed numeric bins per rule."""
    if black_text:
        use_black_text()

    rules = rules_info if rules_info is not None else DEFAULT_RULES_INFO
    active_bins = bins if bins is not None else DEFAULT_CANDIDATE_BINS
    os.makedirs(PLOTS_DIRECTORY_PATH, exist_ok=True)
    saved_paths = []
    is_candidate_bins = (bin_col == "candidates")
    is_voter_bins = (bin_col == "n_voters")

    for rule in rules:
        suffix = rule["suffix"]
        title_text = rule["title"].replace("\n", " ")
        file_path = RESULTS_DIRECTORY_PATH / f"{file_prefix}_{suffix}.csv"
        output_name = out_name_template.format(suffix=suffix)

        fitted_figsize = _fit_grid_figsize(figsize, nrows, ncols, 0.1)
        if (nrows, ncols) == (2, 3):
            fitted_figsize = (figsize[0], max(fitted_figsize[1], figsize[1]))
        fig, axes = plt.subplots(nrows, ncols, figsize=fitted_figsize)
        axes_flat = axes.flatten() if hasattr(axes, "flatten") else [axes]

        df = None
        if file_path.exists():
            try:
                df = pd.read_csv(file_path)
                status = "ok"
                for idx, (low, high, label) in enumerate(active_bins):
                    if idx >= len(axes_flat):
                        break
                    ax = axes_flat[idx]
                    subset = df[(df[bin_col] >= low) & (df[bin_col] <= high)]
                    if not subset.empty:
                        ax.scatter(
                            subset[x_col],
                            subset[y_col],
                            color=color,
                            s=point_size,
                            edgecolors="none",
                        )
                    else:
                        ax.set_facecolor("#f9f9f9")
                        # ax.text(
                        #     0.5, 0.5, "Brak danych", color="gray",
                        #     ha="center", va="center", transform=ax.transAxes,
                        #     fontsize=11,
                        # )
                    _format_bin_subplot(
                        ax,
                        title=f"{bin_label_prefix}: {label}",
                        xlabel=x_col,
                        ylabel=y_col,
                        show_ylabel=(idx % ncols == 0),
                    )
                for idx in range(len(active_bins), len(axes_flat)):
                    axes_flat[idx].set_visible(False)
            except Exception as e:
                status = "error"
                for idx, (_, _, label) in enumerate(active_bins):
                    if idx >= len(axes_flat):
                        break
                    ax = axes_flat[idx]
                    ax.set_facecolor("#ffe6e6")
                    ax.text(
                        0.5, 0.5, "Błąd pliku", color="red",
                        ha="center", va="center", transform=ax.transAxes,
                        fontsize=11,
                    )
                    _format_bin_subplot(
                        ax,
                        title=f"{bin_label_prefix}: {label}",
                        xlabel=x_col,
                        ylabel=y_col,
                        show_ylabel=(idx % ncols == 0),
                    )
                print(f"Error reading '{file_path}': {e}")
        else:
            status = "missing"
            for idx, (_, _, label) in enumerate(active_bins):
                if idx >= len(axes_flat):
                    break
                ax = axes_flat[idx]
                ax.set_facecolor("#ffe6e6")
                ax.text(
                    0.5, 0.5, "Brak pliku", color="red",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=11, fontweight="bold",
                )
                _format_bin_subplot(
                    ax,
                    title=f"{bin_label_prefix}: {label}",
                    xlabel=x_col,
                    ylabel=y_col,
                    show_ylabel=(idx % ncols == 0),
                )
            print(f"Missing file: '{file_path}'")

        fig.suptitle(title_text, fontsize=16, y=0.95)
        plt.tight_layout(
            rect=[0, 0, 1, 0.96],
            h_pad=0.6 if (nrows, ncols) == (2, 3) else 0.3,
        )
        out_path = _save(output_name)
        saved_paths.append(out_path)

        if show:
            plt.show()
        else:
            plt.close(fig)

        if is_candidate_bins:
            out_path_3x5 = _render_candidates_3x5_grid(
                title_text=title_text,
                output_name=output_name,
                status=status,
                df=df,
                bin_col=bin_col,
                bin_label_prefix=bin_label_prefix,
                x_col=x_col,
                y_col=y_col,
                point_size=point_size,
                color=color,
                show=show,
            )
            saved_paths.append(out_path_3x5)

        if is_voter_bins:
            out_path_3x4 = _render_voters_3x4_grid(
                title_text=title_text,
                output_name=output_name,
                status=status,
                df=df,
                bin_col=bin_col,
                bin_label_prefix=bin_label_prefix,
                x_col=x_col,
                y_col=y_col,
                point_size=point_size,
                color=color,
                show=show,
            )
            saved_paths.append(out_path_3x4)

    return saved_paths


DEFAULT_VOTER_HIST_BINS = [
    (2, 100, "2-100"),
    (101, 200, "101-200"),
    (201, 300, "201-300"),
    (301, 400, "301-400"),
    (401, 500, "401-500"),
    (501, 600, "501-600"),
]


def _prepare_bar_axis(df, group_col, voter_bins=None):
    """Return (valid_mask, series_of_labels, ordered_labels) for candidates or voter bins."""
    if group_col == "candidates":
        vals = pd.to_numeric(df[group_col], errors="coerce")
        valid_mask = vals.isin(range(2, 16))
        int_vals = vals[valid_mask].astype(int)
        labels = pd.Series([str(v) for v in int_vals], index=int_vals.index)
        return valid_mask, labels, [str(v) for v in range(2, 16)]

    bins = voter_bins if voter_bins is not None else DEFAULT_VOTER_HIST_BINS
    vals = pd.to_numeric(df[group_col], errors="coerce")
    labels = pd.Series(index=df.index, dtype="object")
    ordered = []

    for low, high, label in bins:
        ordered.append(label)
        mask = (vals >= low) & (vals <= high)
        labels.loc[mask] = label

    valid_mask = labels.notna()
    return valid_mask, labels[valid_mask], ordered


def _count_scale_exponent(max_count):
    if max_count <= 0:
        return 0

    exponent = max(0, len(str(max_count)) - 3)
    while max_count * 11 >= 10000 * 10 ** exponent:
        exponent += 1
    return exponent


def _scale_count(value, exponent):
    return value / (10 ** exponent)


def _format_scaled_count_axis(ax, exponent, side="left"):
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.3g}"))
    if exponent:
        ax.text(
            0 if side == "left" else 1,
            1,
            rf"$\times 10^{{{exponent}}}$",
            transform=ax.transAxes,
            ha="left" if side == "left" else "right",
            va="bottom",
            fontsize=8,
            clip_on=False,
        )


def _format_log_count_axis(ax, exponent, *, powers_only=False, allow_negative=False):
    if powers_only:
        lower, upper = ax.get_ylim()
        first_power = math.floor(math.log10(lower) + exponent)
        if not allow_negative:
            first_power = max(0, first_power)
        last_power = math.ceil(math.log10(upper) + exponent)
        power_span = last_power - first_power
        tick_count = min(6, power_span + 1)
        powers = (
            [first_power]
            if tick_count == 1
            else [
                first_power + round(index * power_span / (tick_count - 1))
                for index in range(tick_count)
            ]
        )
        ticks = []
        for power in powers:
            tick = 10.0 ** (power - exponent)
            if tick > 0 and math.isfinite(tick):
                ticks.append(tick)
        ax.set_yticks(ticks)
        ax.yaxis.set_minor_locator(NullLocator())
    else:
        ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1.0,)))
    ax.yaxis.set_major_formatter(
        FuncFormatter(
            lambda value, _: (
                rf"$10^{{{exponent + round(math.log10(value))}}}$"
                if value > 0 else ""
            )
        )
    )


def _format_log_proportion_axis(ax, max_display_total, *, min_value=1):
    last_power = max(0, math.floor(max_display_total - 1))
    axis_height_inches = ax.get_window_extent().height / ax.figure.dpi
    max_tick_count = max(2, math.floor(axis_height_inches / 0.6) + 1)
    tick_count = min(max_tick_count, last_power + 1)
    powers = (
        [0]
        if tick_count == 1
        else [
            round(index * last_power / (tick_count - 1))
            for index in range(tick_count)
        ]
    )
    ax.set_yticks([power + 1 for power in powers])
    if min_value == 1:
        labels = [rf"$10^{{{power}}}$" for power in powers]
    else:
        labels = [f"{min_value * 10**power:.1e}" for power in powers]
    ax.set_yticklabels(labels)
    ax.yaxis.set_minor_locator(NullLocator())


def _format_count_scientific(value):
    value = int(value)
    if value == 0:
        return "0"

    digits = str(abs(value))
    mantissa = digits[0] + ("." + digits[1:3] if len(digits) > 1 else "")
    sign = "-" if value < 0 else ""
    return rf"${sign}{mantissa}\times 10^{{{len(digits) - 1}}}$"


def _annotate_bar(ax, x, height, label, *, fontsize=7):
    if height <= 0:
        return
    y_fraction = ax.transAxes.inverted().transform(
        ax.transData.transform((x, height))
    )[1]
    ax.text(
        x,
        min(y_fraction + 0.015, 0.84),
        label,
        transform=ax.get_xaxis_transform(),
        ha="center",
        va="bottom",
        rotation=90,
        fontsize=fontsize,
        clip_on=True,
    )


def _log_y_limits_with_headroom(values):
    positive = [value for value in values if value > 0]
    if not positive:
        return 0.1, 10

    smallest = min(positive)
    lower = smallest / 2 or smallest
    maximum = max(positive)
    log_lower = math.log(lower)
    log_maximum = math.log(maximum)
    log_upper = log_maximum + (log_maximum - log_lower) * (1 / 0.65 - 1)
    max_float = float.fromhex("0x1.fffffffffffffp+1023")
    return lower, math.exp(min(log_upper, math.log(max_float)))


def _summarize_record_counts(df):
    row_count = len(df)
    if "count" not in df.columns:
        return row_count, row_count

    weighted_count = sum(
        int(value) if pd.notna(value) else 1
        for value in df["count"]
    )
    return row_count, weighted_count


def _summarize_normalized_record_counts(df):
    candidates = pd.to_numeric(df["candidates"], errors="coerce")
    voters = pd.to_numeric(df["n_voters"], errors="coerce")
    counts = (
        df["count"].map(lambda value: int(value) if pd.notna(value) else 1)
        if "count" in df.columns
        else pd.Series(1, index=df.index)
    )
    inverse_options = np.exp2(-voters)
    weighted_counts = counts / candidates * inverse_options / (1 - inverse_options) / 4
    normalized_rows = (1 / (4 * candidates * voters)).sum()
    return normalized_rows, weighted_counts.sum()


def plot_rule_counts_grid(
    panels,
    out_name,
    *,
    log_y=False,
    powers_only=False,
    normalized=False,
    show=False,
):
    """Plot row counts and count-weighted totals with one shared scale per series."""
    if len(panels) != 9:
        raise ValueError("Experiment 4 requires exactly nine rule panels.")

    prepared = []
    for title, file_name in panels:
        file_path = RESULTS_DIRECTORY_PATH / file_name
        if not file_path.exists():
            prepared.append(("missing", title, 0, 0))
            continue

        try:
            df = pd.read_csv(file_path, dtype={"count": "object"})
            if normalized:
                row_count, weighted_count = _summarize_normalized_record_counts(df)
            else:
                row_count, weighted_count = _summarize_record_counts(df)
            prepared.append(("ok", title, row_count, weighted_count))
        except Exception:
            prepared.append(("error", title, 0, 0))

    row_max = max((item[2] for item in prepared), default=0)
    count_max = max((item[3] for item in prepared), default=0)
    row_exponent = 0 if normalized else _count_scale_exponent(row_max)
    count_exponent = 0 if normalized else _count_scale_exponent(count_max)
    row_values = [_scale_count(item[2], row_exponent) for item in prepared if item[0] == "ok"]
    count_values = [_scale_count(item[3], count_exponent) for item in prepared if item[0] == "ok"]
    row_limit = max(_scale_count(row_max, row_exponent) * 1.25, 1)
    count_limit = max(_scale_count(count_max, count_exponent) * 1.25, 1)

    fig, axes = plt.subplots(3, 3, figsize=(12, 10), squeeze=False)
    count_axes = [None] * 9
    for idx, (status, title, row_count, weighted_count) in enumerate(prepared):
        row, col = divmod(idx, 3)
        ax = axes[row][col]
        ax.set_title(title.replace("\n", " "), fontsize=12, pad=8)
        ax.set_xlim(-0.5, 1.5)
        ax.set_xticks([])
        if log_y:
            ax.set_yscale("log")
            ax.set_ylim(*_log_y_limits_with_headroom(row_values))
        elif normalized:
            row_height = _scale_count(row_count, row_exponent)
            ax.set_ylim(0, row_height * 1.25 if row_height > 0 else 1)
        else:
            ax.set_ylim(0, row_limit)
        if log_y:
            _format_log_count_axis(
                ax,
                row_exponent,
                powers_only=powers_only,
                allow_negative=normalized,
            )
        else:
            _format_scaled_count_axis(ax, row_exponent)
        ax.tick_params(axis="y", labelsize=8)

        if status == "ok":
            row_height = _scale_count(row_count, row_exponent)
            ax.bar(
                0,
                row_height,
                width=0.65,
                color="#4C78A8",
                edgecolor="none",
            )
            count_ax = ax.twinx()
            count_axes[idx] = count_ax
            count_ax.patch.set_visible(False)
            if log_y:
                count_ax.set_yscale("log")
                count_ax.set_ylim(*_log_y_limits_with_headroom(count_values))
            elif normalized:
                weighted_height = _scale_count(weighted_count, count_exponent)
                count_ax.set_ylim(
                    0,
                    weighted_height * 1.25 if weighted_height > 0 else 1,
                )
            else:
                count_ax.set_ylim(0, count_limit)
            if log_y:
                _format_log_count_axis(
                    count_ax,
                    count_exponent,
                    powers_only=powers_only,
                    allow_negative=normalized,
                )
            else:
                _format_scaled_count_axis(count_ax, count_exponent, side="right")
            count_ax.tick_params(axis="y", labelsize=8)
            weighted_height = _scale_count(weighted_count, count_exponent)
            count_ax.bar(
                1,
                weighted_height,
                width=0.65,
                color="#F58518",
                edgecolor="none",
            )
            if log_y and not normalized:
                _annotate_bar(
                    ax,
                    0,
                    row_height,
                    _format_count_scientific(row_count),
                    fontsize=8,
                )
                _annotate_bar(
                    count_ax,
                    1,
                    weighted_height,
                    _format_count_scientific(weighted_count),
                    fontsize=8,
                )
        elif status == "error":
            _render_status_box(ax, "Błąd pliku")
        else:
            _render_status_box(ax, "Brak danych")

    legend_handles = [
        mpatches.Patch(
            color="#4C78A8",
            label="normalized unique violations" if normalized else "unique violations",
        ),
        mpatches.Patch(
            color="#F58518",
            label="normalized total violations" if normalized else "total violations",
        ),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        ncol=2,
        frameon=False,
        fontsize=12,
    )
    fig.tight_layout(rect=(0, 0.12, 1, 0.97))

    figure_width, figure_height = fig.get_size_inches()
    panel_positions = []
    for ax in axes.flat:
        position = ax.get_position(original=True)
        panel_height = position.width * figure_width / figure_height * 3 / 4
        panel_positions.append((
            position.x0,
            position.y0 + (position.height - panel_height) / 2,
            position.width,
            panel_height,
        ))

    for ax, count_ax, position in zip(axes.flat, count_axes, panel_positions):
        ax.set_box_aspect(None)
        ax.set_position(position)
        if count_ax is not None:
            count_ax.set_box_aspect(None)
            count_ax.set_position(position)

    if log_y:
        file_stem, extension = os.path.splitext(out_name)
        out_name = f"{file_stem}_logy{extension}"

    out_path = _save(out_name)
    if show:
        plt.show()
    else:
        plt.close(fig)

    return out_path


def _plot_stacked_hist_grid(
    panels,
    out_name,
    *,
    group_col,
    xlabel,
    ylabel="Liczba rekordów",
    file_col="file",
    voter_bins=None,
    legend_title="Generation Method",
    nrows=None,
    ncols=None,
    grid_figsize=None,
    bottom_space_inches=0.95,
    cmap_name="tab10",
    hspace=0.15,
    wspace=0.24,
    black_text=False,
    show=False,
    use_counts=False,
    log_y=False,
    normalization=None,
):
    """Plot stacked bars, optionally normalizing each record before aggregation."""
    if black_text:
        use_black_text()

    nrows, ncols, grid_figsize = _resolve_grid_shape(len(panels), nrows, ncols, grid_figsize)
    if (nrows, ncols) == (2, 3):
        hspace = max(hspace, 0.3)

    prepared = []
    all_methods = set()

    for _, file_name in panels:
        file_path = RESULTS_DIRECTORY_PATH / file_name
        if file_path.exists():
            try:
                df = pd.read_csv(file_path, dtype={"count": "object"})
                if file_col in df.columns:
                    methods = pd.Series([extract_gen_method(fname) for fname in df[file_col]], index=df.index)
                else:
                    methods = pd.Series(["unknown"] * len(df), index=df.index)

                valid_mask, group_labels, ordered_groups = _prepare_bar_axis(df, group_col, voter_bins)
                sub_df = df.loc[valid_mask].copy()
                sub_df["_group"] = group_labels.loc[valid_mask]
                sub_df["_gen_method"] = methods.loc[valid_mask]
                if normalization == "records":
                    candidates = pd.to_numeric(df["candidates"], errors="coerce")
                    voters = pd.to_numeric(df["n_voters"], errors="coerce")
                    weights = 1 / (4 * candidates * voters)
                    sub_df["_weight"] = weights.loc[valid_mask]
                elif normalization == "counts":
                    candidates = pd.to_numeric(df["candidates"], errors="coerce")
                    voters = pd.to_numeric(df["n_voters"], errors="coerce")
                    counts = (
                        df["count"].map(
                            lambda value: int(value) if pd.notna(value) else 1
                        )
                        if "count" in df.columns
                        else pd.Series(1, index=df.index)
                    )
                    inverse_options = np.exp2(-voters)
                    weights = counts / candidates * inverse_options / (1 - inverse_options) / 4
                    if group_col == "n_voters":
                        bins = voter_bins if voter_bins is not None else DEFAULT_VOTER_HIST_BINS
                        bin_widths = {
                            label: high - low + 1 for low, high, label in bins
                        }
                        widths = group_labels.map(bin_widths)
                        weights = weights / widths
                    sub_df["_weight"] = weights.loc[valid_mask]
                elif use_counts and "count" in df.columns:
                    weights = df["count"].map(
                        lambda value: int(value) if pd.notna(value) else 1
                    )
                    sub_df["_weight"] = weights.loc[valid_mask]
                else:
                    sub_df["_weight"] = 1

                all_methods.update(m for m in sub_df["_gen_method"].unique() if m != "unknown")
                prepared.append(("ok", sub_df, ordered_groups))
            except Exception:
                prepared.append(("error", None, []))
        else:
            prepared.append(("missing", None, []))

    if not all_methods:
        all_methods.add("unknown")

    sorted_methods = sorted(all_methods)
    palette = matplotlib.colormaps.get_cmap(cmap_name).resampled(max(len(sorted_methods), 1))
    method_to_color = {m: palette(i) for i, m in enumerate(sorted_methods)}

    fig, axes, bottom_spec = _create_grid_layout(
        nrows,
        ncols,
        grid_figsize,
        bottom_space_inches + 0.15 if sorted_methods else 0,
        hspace,
        wspace,
        legend_hspace=0.1,
    )

    for idx, ax in enumerate(axes):
        if idx < len(panels):
            title, _ = panels[idx]
            status, sub_df, ordered_groups = prepared[idx]
            scale_exponent = 0
            display_totals = []
            log_reference = 1
            max_total = 0
            if group_col == "candidates":
                ordered_groups = [str(value) for value in range(2, 16)]
            elif group_col == "n_voters" and not ordered_groups:
                bins = voter_bins if voter_bins is not None else DEFAULT_VOTER_HIST_BINS
                ordered_groups = [label for _, _, label in bins]

            if status == "ok":
                if len(sub_df) > 0 and ordered_groups:
                    piv = sub_df.pivot_table(
                        index="_group",
                        columns="_gen_method",
                        values="_weight",
                        aggfunc="sum",
                        fill_value=0.0,
                    ).reindex(index=ordered_groups, fill_value=0.0)

                    row_totals = [
                        sum(row)
                        if normalization
                        else sum(int(value) for value in row)
                        for row in piv.to_numpy().tolist()
                    ]
                    max_total = max(row_totals, default=0)
                    scale_exponent = (
                        0 if normalization else _count_scale_exponent(max_total)
                    )
                    scale_factor = 10 ** scale_exponent
                    scaled_totals = [
                        _scale_count(total, scale_exponent)
                        for total in row_totals
                    ]
                    raw_totals = row_totals
                    if log_y:
                        if normalization:
                            positive_totals = [
                                total for total in raw_totals if total > 0
                            ]
                            log_reference = min(positive_totals, default=1)
                            display_totals = [
                                1 + math.log10(total / log_reference)
                                if total > 0 else 0
                                for total in raw_totals
                            ]
                        else:
                            # Preserve method proportions while spacing totals logarithmically.
                            display_totals = [
                                1 + scale_exponent + math.log10(total)
                                if total > 0 else 0
                                for total in scaled_totals
                            ]
                        max_display_total = max(display_totals, default=0)
                        ax.set_ylim(
                            0,
                            max_display_total / 0.65 if max_display_total else 1,
                        )
                    elif not normalization:
                        ax.set_ylim(
                            0,
                            max(_scale_count(max_total, scale_exponent) * 1.8, 1),
                        )

                    x_pos = list(range(len(ordered_groups)))
                    bottoms = [0.0] * len(ordered_groups)

                    for m in sorted_methods:
                        raw_heights = piv[m].tolist() if m in piv.columns else [0] * len(ordered_groups)
                        if log_y:
                            heights = [
                                display_total * height / raw_total if raw_total else 0
                                for height, raw_total, display_total in zip(
                                    raw_heights, raw_totals, display_totals
                                )
                            ]
                        else:
                            heights = [height / scale_factor for height in raw_heights]
                        ax.bar(
                            x_pos,
                            heights,
                            bottom=bottoms,
                            color=method_to_color[m],
                            width=0.75,
                            edgecolor="none",
                        )
                        bottoms = [b + h for b, h in zip(bottoms, heights)]

                    if use_counts and not normalization:
                        for x, total, raw_total in zip(
                            x_pos,
                            display_totals if log_y else scaled_totals,
                            raw_totals,
                        ):
                            _annotate_bar(
                                ax,
                                x,
                                total,
                                _format_count_scientific(raw_total),
                                fontsize=6,
                            )

                    ax.grid(True, axis="y", linestyle=":", color="gray", alpha=0.6)
                else:
                    ax.set_facecolor("#f9f9f9")
                    # ax.text(
                    #     0.5, 0.5, "Brak danych", color="gray",
                    #     ha="center", va="center", transform=ax.transAxes, fontsize=11,
                    # )
            elif status == "error":
                _render_status_box(ax, "Błąd pliku", bold=False)
            else:
                # _render_status_box(ax, "Brak danych", bold=True)
                pass

            if ordered_groups:
                ax.set_xticks(range(len(ordered_groups)))
                rotate_labels = group_col == "n_voters" or len(ordered_groups) > 8
                ax.set_xticklabels(
                    ordered_groups,
                    rotation=45 if rotate_labels else 0,
                    ha="center",
                    va="top" if group_col in ("candidates", "n_voters") else "baseline",
                    rotation_mode="anchor",
                    fontsize=8,
                )
                if group_col in ("candidates", "n_voters"):
                    label_pad = max(8, max(len(label) for label in ordered_groups) * 1.5)
                    ax.tick_params(axis="x", pad=label_pad)

            if log_y:
                _format_log_proportion_axis(
                    ax,
                    max(display_totals, default=0) if status == "ok" else 0,
                    min_value=log_reference,
                )
            elif normalization == "counts":
                ax.set_ylim(0, max_total * 1.25 if max_total > 0 else 1)
                _format_scaled_count_axis(ax, 0)
            elif normalization == "records":
                ax.set_ylim(0, 1)
                _format_scaled_count_axis(ax, 0)
            else:
                _format_scaled_count_axis(ax, scale_exponent)
            #ax.set_xlabel(xlabel, fontsize=11)
            # if idx % ncols == 0:
            #     ax.set_ylabel(ylabel, fontsize=11)
            ax.set_title(title.replace("\n", " "), fontsize=13, pad=8)
            ax.tick_params(axis="y", labelsize=8)
            if normalization and idx % ncols == 0:
                ax.set_ylabel(ylabel, fontsize=10)
        else:
            ax.set_visible(False)

    if sorted_methods:
        legend_sub = gridspec.GridSpecFromSubplotSpec(1, 1, subplot_spec=bottom_spec)
        legend_ax = fig.add_subplot(legend_sub[0, 0])
        legend_ax.axis("off")

        handles = [
            mpatches.Patch(color=method_to_color[m], label=m)
            for m in sorted_methods
        ]
        ncol_2rows = max(1, math.ceil(len(handles) / 2))
        legend_ax.legend(
            handles=handles,
            loc="center",
            ncol=ncol_2rows,
            title=legend_title,
            fontsize=12,
            title_fontsize=13,
            frameon=False,
            columnspacing=1.5,
            handlelength=1.6,
        )

    if use_counts:
        file_stem, extension = os.path.splitext(out_name)
        out_name = f"{file_stem}_counts{extension}"

    if log_y:
        file_stem, extension = os.path.splitext(out_name)
        out_name = f"{file_stem}_logy{extension}"

    out_path = _save(out_name)
    if show:
        plt.show()
    else:
        plt.close(fig)

    return out_path


def plot_stacked_hist_grid(
    panels,
    out_name,
    *,
    group_col,
    xlabel,
    ylabel="Liczba rekordów",
    file_col="file",
    voter_bins=None,
    legend_title="Generation Method",
    nrows=None,
    ncols=None,
    grid_figsize=None,
    bottom_space_inches=0.95,
    cmap_name="tab10",
    hspace=0.15,
    wspace=0.24,
    black_text=False,
    show=False,
    use_counts=False,
    log_y=False,
    normalization=None,
):
    """Save one stacked-bar figure for the selected count and normalization mode."""
    plot_options = {
        "group_col": group_col,
        "xlabel": xlabel,
        "ylabel": ylabel,
        "file_col": file_col,
        "voter_bins": voter_bins,
        "legend_title": legend_title,
        "nrows": nrows,
        "ncols": ncols,
        "grid_figsize": grid_figsize,
        "bottom_space_inches": bottom_space_inches,
        "cmap_name": cmap_name,
        "hspace": hspace,
        "wspace": wspace,
        "black_text": black_text,
        "show": show,
        "use_counts": use_counts,
        "log_y": log_y,
        "normalization": normalization,
    }
    return _plot_stacked_hist_grid(panels, out_name, **plot_options)