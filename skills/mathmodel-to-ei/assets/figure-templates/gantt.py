"""Gantt chart of a schedule: one row per machine, vehicle or berth, one bar per operation,
filled and labeled by job.

Bars on the same row must not overlap; check the schedule before plotting it. Use
WIDTH = "page" when there are many resources or a long horizon.

Replace load_data() with the study's real results, set DEMO = False, and rerun.
"""

import sys

sys.dont_write_bytecode = True  # keep figures/scripts free of __pycache__

import numpy as np

from conference_style import bar_style, new_figure, save_figure

DEMO = True  # set to False once load_data() returns the study's real results
WIDTH = "column"  # "column" (\columnwidth) or "page" (figure*, \textwidth)


def load_data():
    """Return resource names (top to bottom), operations as (resource, job, start, end), x-axis label."""
    # Demo only: a five-job, three-machine permutation flow shop.
    times = np.array([[5, 4, 6], [3, 7, 2], [6, 3, 5], [4, 5, 4], [2, 6, 3]])
    machines = ["M1", "M2", "M3"]
    finish = np.zeros_like(times)
    operations = []
    for j, row in enumerate(times):
        for m, duration in enumerate(row):
            start = max(finish[j - 1, m] if j else 0, finish[j, m - 1] if m else 0)
            finish[j, m] = start + duration
            operations.append((machines[m], f"J{j + 1}", start, finish[j, m]))
    return machines, operations, "Time (min)"


def main():
    resources, operations, xlabel = load_data()
    jobs = list(dict.fromkeys(job for _, job, _, _ in operations))
    makespan = max(end for *_, end in operations)
    fig, ax = new_figure(WIDTH, aspect=0.5)
    row = {name: i for i, name in enumerate(resources)}
    for resource, job, start, end in operations:
        ax.barh(row[resource], end - start, left=start, height=0.62, **bar_style(jobs.index(job)))
        if end - start >= 0.045 * makespan:
            ax.text((start + end) / 2, row[resource], job, ha="center", va="center",
                    bbox={"boxstyle": "round,pad=0.12", "facecolor": "white", "edgecolor": "none", "alpha": 0.85})
    ax.axvline(makespan, color="black", linestyle="--", linewidth=0.8)
    ax.text(makespan, 0.985, f"Makespan = {makespan:g} ", transform=ax.get_xaxis_transform(), ha="right", va="top")
    ax.set_yticks(range(len(resources)), resources)
    ax.set_ylim(len(resources) - 0.5, -0.75)
    ax.set_xlim(0, makespan * 1.02)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel(xlabel)
    ax.grid(True, axis="x")
    ax.set_axisbelow(True)
    save_figure(fig, __file__, demo=DEMO)


if __name__ == "__main__":
    main()
