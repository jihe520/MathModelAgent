"""Matrix heatmap with a colorbar: correlation matrix, objective over a two-parameter grid,
or an origin-destination / transition matrix.

Use a diverging colormap centered on zero for signed values (correlations, changes) and
a sequential one otherwise. Cell values are printed for matrices up to 10 x 10.

Replace load_data() with the study's real results, set DEMO = False, and rerun.
"""

import re
import sys

sys.dont_write_bytecode = True  # keep figures/scripts free of __pycache__

import numpy as np
from matplotlib.colors import Normalize

from conference_style import new_figure, save_figure

DEMO = True  # set to False once load_data() returns the study's real results
WIDTH = "column"  # "column" (\columnwidth) or "page" (figure*, \textwidth)
VALUE_FORMAT = "{:.2f}"


def load_data():
    """Return matrix (rows x columns), row labels, column labels, colorbar label,
    colormap name, and (vmin, vmax) or None for the data range."""
    # Demo only: Pearson correlations between six indicators.
    rng = np.random.default_rng(3)
    base = rng.normal(size=(200, 3))
    columns = np.column_stack([base[:, 0], base[:, 0] * 0.8 + base[:, 1] * 0.6, base[:, 1],
                               -base[:, 1] * 0.7 + base[:, 2] * 0.7, base[:, 2], base[:, 0] * 0.4 - base[:, 2] * 0.5])
    matrix = np.corrcoef(columns, rowvar=False)
    labels = [f"$x_{{{i}}}$" for i in range(1, 7)]
    return matrix, labels, labels, "Pearson correlation", "RdBu_r", (-1, 1)


def main():
    matrix, rows, cols, label, cmap, limits = load_data()
    matrix = np.asarray(matrix, dtype=float)
    fig, ax = new_figure(WIDTH, aspect=0.8)
    norm = Normalize(*(limits or (np.nanmin(matrix), np.nanmax(matrix))))
    mesh = ax.pcolormesh(matrix, cmap=cmap, norm=norm, edgecolors="white", linewidth=0.6)
    ax.set_aspect("equal")
    ax.invert_yaxis()
    long_labels = max(len(re.sub(r"[$\\{}_^]", "", str(c))) for c in cols) > 4
    ax.set_xticks(np.arange(len(cols)) + 0.5, cols, rotation=40 if long_labels else 0,
                  ha="right" if long_labels else "center", rotation_mode="anchor")
    ax.set_yticks(np.arange(len(rows)) + 0.5, rows)
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    if max(matrix.shape) <= 10:
        for (r, c), value in np.ndenumerate(matrix):
            red, green, blue, _ = mesh.cmap(norm(value))
            dark = 0.299 * red + 0.587 * green + 0.114 * blue < 0.5
            text = VALUE_FORMAT.format(value).replace("-", "−")  # same minus sign as the axes
            ax.text(c + 0.5, r + 0.5, text, ha="center", va="center",
                    color="white" if dark else "black")
    bar = fig.colorbar(mesh, ax=ax, shrink=0.9, pad=0.03)
    bar.set_label(label)
    bar.outline.set_linewidth(0.6)
    save_figure(fig, __file__, demo=DEMO)


if __name__ == "__main__":
    main()
