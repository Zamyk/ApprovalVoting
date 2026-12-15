"""Shared plotting helpers for scatter grid figures."""

import math
import os
import matplotlib
import matplotlib.cm as cm
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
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
        bottom_space_inches if sorted_methods else 0,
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
            fontsize=9.5,
            title_fontsize=10.5,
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
):
    """Plot a grid of stacked record-count bars colored by generation method."""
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
                df = pd.read_csv(file_path)
                if file_col in df.columns:
                    methods = pd.Series([extract_gen_method(fname) for fname in df[file_col]], index=df.index)
                else:
                    methods = pd.Series(["unknown"] * len(df), index=df.index)

                valid_mask, group_labels, ordered_groups = _prepare_bar_axis(df, group_col, voter_bins)
                sub_df = df.loc[valid_mask].copy()
                sub_df["_group"] = group_labels.loc[valid_mask]
                sub_df["_gen_method"] = methods.loc[valid_mask]
                sub_df["_weight"] = 1.0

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
        bottom_space_inches,
        hspace,
        wspace,
        legend_hspace=0.1,
    )

    for idx, ax in enumerate(axes):
        if idx < len(panels):
            title, _ = panels[idx]
            status, sub_df, ordered_groups = prepared[idx]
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

                    x_pos = list(range(len(ordered_groups)))
                    bottoms = [0.0] * len(ordered_groups)

                    for m in sorted_methods:
                        heights = piv[m].tolist() if m in piv.columns else [0.0] * len(ordered_groups)
                        ax.bar(
                            x_pos,
                            heights,
                            bottom=bottoms,
                            color=method_to_color[m],
                            width=0.75,
                            edgecolor="none",
                        )
                        bottoms = [b + h for b, h in zip(bottoms, heights)]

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

            ax.ticklabel_format(axis="y", style="sci", scilimits=(6, 6), useMathText=True)
            #ax.set_xlabel(xlabel, fontsize=11)
            # if idx % ncols == 0:
            #     ax.set_ylabel(ylabel, fontsize=11)
            ax.set_title(title.replace("\n", " "), fontsize=13, pad=8)
            ax.tick_params(axis="y", labelsize=8)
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
            fontsize=9.5,
            title_fontsize=10.5,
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