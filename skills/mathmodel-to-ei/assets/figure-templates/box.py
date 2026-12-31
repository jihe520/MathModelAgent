"""Repeated runs: box plots with every run overlaid, e.g. final objective values of
stochastic algorithms over 30 independent runs.

Boxes show the median and quartiles, whiskers 1.5 IQR, and the white diamond the mean.
Report significance tests in the text or a table, not by eye from the figure.

Replace load_data() with the study's real results, set DEMO = False, and rerun.
"""

import sys

sys.dont_write_bytecode = True  # keep figures/scripts free of __pycache__

import numpy as np

from conference_style import COLORS, lighten, new_figure, save_figure

DEMO = True  # set to False once load_data() returns the study's real results
WIDTH = "column"  # "column" (\columnwidth) or "page" (figure*, \textwidth)


def load_data():
    """Return {method: values from independent runs}, x-axis label, y-axis label."""
    # Demo only: 30 independent runs of five algorithms.
    rng = np.random.default_rng(11)
    runs = {
        "GA": rng.normal(1180, 18, 30),
        "PSO": rng.normal(1162, 14, 30),
        "SA": rng.normal(1205, 25, 30),
        "DE": rng.normal(1150, 12, 30),
        "Proposed": rng.normal(1104, 8, 30),
    }
    return runs, "Algorithm", "Final objective value"


def main():
    runs, xlabel, ylabel = load_data()
    fig, ax = new_figure(WIDTH, aspect=0.72)
    positions = np.arange(1, len(runs) + 1)
    boxes = ax.boxplot(list(runs.values()), positions=positions, widths=0.55, patch_artist=True,
                       showfliers=False, showmeans=True,
                       medianprops={"color": "black", "linewidth": 1.0},
                       meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": "black",
                                  "markersize": 3.5},
                       whiskerprops={"linewidth": 0.6}, capprops={"linewidth": 0.6},
                       boxprops={"linewidth": 0.6, "edgecolor": "black"})
    rng = np.random.default_rng(0)  # jitter only; does not change the data
    for i, (patch, values) in enumerate(zip(boxes["boxes"], runs.values())):
        patch.set_facecolor(lighten(COLORS[i % len(COLORS)], 0.45))
        jitter = rng.uniform(-0.16, 0.16, len(values))
        ax.plot(positions[i] + jitter, values, linestyle="none", marker="o", markersize=1.8,
                color="0.25", alpha=0.6, zorder=3)
    ax.set_xticks(positions, list(runs))
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, axis="y")
    ax.set_axisbelow(True)
    save_figure(fig, __file__, demo=DEMO)


if __name__ == "__main__":
    main()
