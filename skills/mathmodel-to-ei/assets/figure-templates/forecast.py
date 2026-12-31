"""Forecast check: observed and predicted series, train/test split, prediction interval, residuals.

Use for time-series forecasting or for a model's fit over time. The lower panel shows the
residuals (observed minus predicted). Draw the interval only when the model provides one,
and state its level in the legend and caption.

Replace load_data() with the study's real results, set DEMO = False, and rerun.
"""

import sys

sys.dont_write_bytecode = True  # keep figures/scripts free of __pycache__

import numpy as np

from conference_style import COLORS, new_figure, save_figure

DEMO = True  # set to False once load_data() returns the study's real results
WIDTH = "column"  # "column" (\columnwidth) or "page" (figure*, \textwidth)


def load_data():
    """Return t, observed, predicted, (lower, upper) or None, first test index or None,
    x-axis label, y-axis label, interval label."""
    # Demo only: a seasonal series; the last 24 days are the test period.
    rng = np.random.default_rng(7)
    t = np.arange(120)
    signal = 50 + 0.15 * t + 8 * np.sin(2 * np.pi * t / 30)
    observed = signal + rng.normal(0, 2.0, t.size)
    predicted = signal + rng.normal(0, 0.8, t.size)
    split = 96
    half = 1.96 * np.sqrt(4 + 0.08 * np.maximum(t - split, 0))
    return t, observed, predicted, (predicted - half, predicted + half), split, "Time (day)", "Demand (units)", "95% PI"


def main():
    t, observed, predicted, interval, split, xlabel, ylabel, interval_label = load_data()
    fig, (ax, res) = new_figure(WIDTH, aspect=0.9, nrows=2, sharex=True, gridspec_kw={"height_ratios": [3, 1]})
    test = slice(split, None) if split is not None else slice(None)
    if split is not None:
        ax.axvspan(t[split] - 0.5, t[-1], color="0.92", linewidth=0, label="Test period")
        res.axvspan(t[split] - 0.5, t[-1], color="0.92", linewidth=0)
    if interval is not None:
        lower, upper = interval
        ax.fill_between(t[test], lower[test], upper[test], color=COLORS[0], alpha=0.25, linewidth=0, label=interval_label)
    ax.plot(t, observed, color="black", linewidth=0.8, marker="o", markersize=1.8, label="Observed")
    ax.plot(t, predicted, color=COLORS[1], linestyle="--", label="Predicted")
    residual = observed - predicted
    res.axhline(0, color="black", linewidth=0.6)
    res.vlines(t, 0, residual, color=COLORS[1], linewidth=0.6)
    res.plot(t, residual, linestyle="none", marker="o", markersize=1.6, color=COLORS[1])
    ax.set_ylabel(ylabel)
    handles, labels = ax.get_legend_handles_labels()
    order = [labels.index(key) for key in ("Observed", "Predicted", interval_label, "Test period") if key in labels]
    fig.legend([handles[i] for i in order], [labels[i] for i in order], loc="outside upper center",
               ncols=len(order), handlelength=1.6, columnspacing=0.9)
    res.set_ylabel("Residual")
    res.set_xlabel(xlabel)
    res.set_xlim(t[0], t[-1])
    save_figure(fig, __file__, demo=DEMO)


if __name__ == "__main__":
    main()
