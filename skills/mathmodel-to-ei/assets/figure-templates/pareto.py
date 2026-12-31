"""Pareto front of two minimized objectives: evaluated solutions, the non-dominated front,
and the compromise solution the paper adopts.

Negate an objective that is maximized before passing it in, and label its axis with the
original quantity. If the paper does not name a chosen solution, the point closest to the
normalized ideal point is marked.

Replace load_data() with the study's real results, set DEMO = False, and rerun.
"""

import sys

sys.dont_write_bytecode = True  # keep figures/scripts free of __pycache__

import numpy as np

from conference_style import COLORS, new_figure, save_figure

DEMO = True  # set to False once load_data() returns the study's real results
WIDTH = "column"  # "column" (\columnwidth) or "page" (figure*, \textwidth)


def load_data():
    """Return f1, f2 (both minimized), x-axis label, y-axis label, index of the chosen solution or None."""
    # Demo only: 300 evaluated plans trading cost against emissions.
    rng = np.random.default_rng(5)
    share = rng.uniform(0, 1, 300)
    f1 = 80 + 120 * share + rng.gamma(2, 6, 300)
    f2 = 40 + 160 * (1 - share) ** 2 + rng.gamma(2, 6, 300)
    return f1, f2, r"Total cost ($\times 10^3$)", "Carbon emissions (t)", None


def pareto_front(f1, f2):
    """Indices of non-dominated points for minimization, sorted by f1."""
    order = np.lexsort((f2, f1))
    front, best = [], np.inf
    for i in order:
        if f2[i] < best:
            front.append(i)
            best = f2[i]
    return np.array(front)


def main():
    f1, f2, xlabel, ylabel, chosen = load_data()
    f1, f2 = np.asarray(f1, dtype=float), np.asarray(f2, dtype=float)
    front = pareto_front(f1, f2)
    if chosen is None:
        span = lambda v: (v - v[front].min()) / (np.ptp(v[front]) or 1)
        chosen = front[np.argmin(np.hypot(span(f1)[front], span(f2)[front]))]
    fig, ax = new_figure(WIDTH, aspect=0.75)
    ax.plot(f1, f2, linestyle="none", marker="o", markersize=2, color="0.7", label="Evaluated solutions")
    ax.plot(f1[front], f2[front], color=COLORS[0], marker="o", markersize=3, label="Pareto front")
    ax.plot(f1[chosen], f2[chosen], linestyle="none", marker="*", markersize=9, color=COLORS[1],
            markeredgecolor="black", markeredgewidth=0.4, label="Compromise solution")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True)
    ax.legend(loc="best")
    save_figure(fig, __file__, demo=DEMO)


if __name__ == "__main__":
    main()
