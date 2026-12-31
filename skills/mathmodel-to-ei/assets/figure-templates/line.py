"""Line comparison: convergence curves, or a metric against a parameter or time.

Typical uses: best objective value per iteration for several algorithms, the objective as
one parameter varies (sensitivity analysis), or a state variable over time. Each series
gets its own color, marker and line style, so the plot also reads in grayscale.

Replace load_data() with the study's real results, set DEMO = False, and rerun.
"""

import sys

sys.dont_write_bytecode = True  # keep figures/scripts free of __pycache__

import numpy as np

from conference_style import line_style, new_figure, save_figure

DEMO = True  # set to False once load_data() returns the study's real results
WIDTH = "column"  # "column" (\columnwidth) or "page" (figure*, \textwidth)


def load_data():
    """Return x, {legend label: y values}, x-axis label, y-axis label.

    Labels are English words with units in parentheses, e.g. "Time (h)", not "Time/h".
    Read the real values from the original solver output, e.g. with numpy.genfromtxt.
    """
    # Demo only: four algorithms minimizing the same objective.
    rng = np.random.default_rng(42)
    x = np.arange(1, 201)
    series = {}
    for label, floor, rate in [("GA", 1180, 45), ("PSO", 1150, 35), ("SA", 1210, 70), ("Proposed", 1095, 25)]:
        series[label] = np.minimum.accumulate(floor + 900 * np.exp(-x / rate) + rng.normal(0, 4, x.size))
    return x, series, "Iteration", "Best objective value"


def main():
    x, series, xlabel, ylabel = load_data()
    fig, ax = new_figure(WIDTH, aspect=0.72)
    step = max(1, len(x) // 8)
    for i, (label, y) in enumerate(series.items()):
        # Stagger the markers so series with similar values do not hide each other.
        ax.plot(x, y, label=label, markevery=(i * step // len(series), step), **line_style(i))
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_xlim(x[0], x[-1])
    ax.grid(True)
    ax.legend(loc="best")
    save_figure(fig, __file__, demo=DEMO)


if __name__ == "__main__":
    main()
