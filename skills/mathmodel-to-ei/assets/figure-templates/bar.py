"""Grouped bars: several methods compared across scenarios, datasets or cases.

All bars share one quantity and unit; do not put RMSE and MAPE on the same axis. Bars
start at zero. Colors are paired with hatches for grayscale printing. Draw error bars
only from repeated runs, and say in the caption what they show.

Replace load_data() with the study's real results, set DEMO = False, and rerun.
"""

import sys

sys.dont_write_bytecode = True  # keep figures/scripts free of __pycache__

import numpy as np

from conference_style import bar_style, new_figure, save_figure

DEMO = True  # set to False once load_data() returns the study's real results
WIDTH = "column"  # "column" (\columnwidth) or "page" (figure*, \textwidth)


def load_data():
    """Return group labels, {method: values}, {method: std} or None, x-axis label, y-axis label."""
    # Demo only: total cost of four methods in four scenarios.
    groups = ["S1", "S2", "S3", "S4"]
    values = {
        "Greedy": [182.4, 205.1, 236.8, 268.9],
        "GA": [171.2, 190.6, 219.3, 247.5],
        "PSO": [168.9, 188.2, 214.7, 243.0],
        "Proposed": [160.3, 176.4, 201.9, 226.1],
    }
    errors = None  # e.g. {"GA": [...], ...}: standard deviation over independent runs
    return groups, values, errors, "Scenario", r"Total cost ($\times 10^3$)"


def main():
    groups, values, errors, xlabel, ylabel = load_data()
    fig, ax = new_figure(WIDTH, aspect=0.7)
    x = np.arange(len(groups))
    width = 0.8 / len(values)
    for i, (label, ys) in enumerate(values.items()):
        offset = (i - (len(values) - 1) / 2) * width
        yerr = None if errors is None else errors.get(label)
        ax.bar(x + offset, ys, width, label=label, yerr=yerr, capsize=2,
               error_kw={"elinewidth": 0.6, "capthick": 0.6}, **bar_style(i))
    ax.set_xticks(x, groups)
    ax.tick_params(axis="x", length=0)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, axis="y")
    ax.set_axisbelow(True)
    fig.legend(loc="outside upper center", ncols=len(values), handlelength=1.6, columnspacing=1.0)
    save_figure(fig, __file__, demo=DEMO)


if __name__ == "__main__":
    main()
