# Experiments

- experiment_1 - 9 plots for different rules

- experiment_2 - experimet_1 with additional rules

- experiment_3 - devision of point-results into bins by number of voters/candidates

- experiment_3 datasets-2 includes four normalized plots (candidates/voters, with/without counts), each with linear and logarithmic variants; each figure has a separate `plot_experiment_3_*.py` module

- experiment_4 datasets-2 includes normalized linear and logarithmic comparisons; each figure has a separate `plot_experiment_4_*.py` module

## Experiment 5

Experiment 5 uses only the `experiment_1_datasets-2_*.csv` result files. It aggregates normalized violation counts by voting rule and generation method. For each CSV record it computes

`normalized_count = count / (4 * candidates * C(n_voters, round(n_voters * a)))`

where `C(n, k)` is the binomial coefficient. `round(n_voters * a)` is rounded to the nearest integer (half values upward). The `count` field is used as the record's weight, and `math.fsum` is used when aggregating normalized values.

The histograms group these sums by candidate counts 2-15, voter ranges 2-50 and 51-100 through 551-600, and 20 equal-width bins each for `a` and `y_r` in [0, 1]. Each parameter has its own module that generates linear plots, logarithmic plots with a shared y scale, and logarithmic plots with an independent y scale for each rule. Colors follow Experiment 3's sorted generation-method order and `tab10` palette. Bars are stacked by generation method; for logarithmic plots, the total is positioned logarithmically while each method's share remains proportional to its linear contribution. Logarithmic plots label each positive total above its bar.

All histogram and heatmap grids identify each subplot by its voting-rule title, using the Experiment 4 title font size; x/y axis labels remain omitted. The heatmap module creates one 20x20 `a`-by-`y_r` heatmap per generation method, plus a combined heatmap summing all methods. Each logarithmic color scale spans the maximum value down to one-billionth of that maximum, with lower cell values clipped to the minimum color; the colorbar shows intermediate logarithmic values. The composition heatmap colors each cell by relative method contributions: the four method colors occupy the square's corners, blend smoothly between them, and equal contributions meet at white. Red and pink methods are placed in opposing corners. Empty cells are white.

A separate long bar chart compares each rule's sum of normalized counts across all records and generation methods on a logarithmic y axis. Rules with a zero total are labeled `0` because zero cannot be drawn on a logarithmic axis.

Run the individual plot modules with `python -m papers.proportional_rankings.experiments_enhanced.<module_name>`. The modules are `plot_experiment_5_datasets_2_candidates_normalized_counts`, `plot_experiment_5_datasets_2_voters_normalized_counts`, `plot_experiment_5_datasets_2_y_r_normalized_counts`, `plot_experiment_5_datasets_2_a_normalized_counts`, `plot_experiment_5_datasets_2_heatmaps_normalized_counts`, and `plot_experiment_5_datasets_2_rules_normalized_counts_logy`.
