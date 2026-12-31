"""Shared figure style for MathModelAgent paper conversions (all academic templates).

make_figure.py copies this file into <manuscript>/figures/scripts/ together with
figure_style.json, which names the style profile of the manuscript's template, so every
figure script in the manuscript reruns without the skill directory. Without
figure_style.json the IEEE profile applies, as in manuscripts made before profiles existed.

Widths are the template's \\columnwidth and \\textwidth in TeX points (72.27 per inch),
measured from the bundled templates. A figure saved at one of these widths and included
with width=\\columnwidth or width=\\textwidth prints at 100 %, so the font sizes below are
what readers see. For a template not listed here, measure its widths and set column_pt and
page_pt in figure_style.json (make_figure.py --column-pt/--page-pt does this).
"""

from __future__ import annotations

import json
import os
import re
import tempfile
import warnings
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "mathmodel-matplotlib"))

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from cycler import cycler
from matplotlib import font_manager
from matplotlib.colors import to_rgb
from matplotlib.text import Text

# Times New Roman matches the paper body; the next ones are metric-compatible clones.
TIMES_LIKE = ("Times New Roman", "Times", "Nimbus Roman", "TeX Gyre Termes", "Liberation Serif")
# Song/Ming serif faces for Chinese text (Windows, macOS, Linux); Latin glyphs stay Times-like.
CHINESE_SERIF = ("SimSun", "Songti SC", "STSong", "Source Han Serif SC", "Noto Serif CJK SC",
                 "Noto Serif SC", "AR PL UMing CN")

# column_pt / page_pt: \columnwidth and \textwidth of the template (single-column templates
# use the same value twice). font_pt: label text size in the printed figure.
PROFILES = {
    # IEEEtran conference and journal: 252 pt columns, 516 pt pages; labels 8 pt Times.
    "ieee": {"column_pt": 252.0, "page_pt": 516.0, "font_pt": 8.0, "chinese": False},
    # Springer llncs: single column, \textwidth 122 mm.
    "lncs": {"column_pt": 347.12, "page_pt": 347.12, "font_pt": 9.0, "chinese": False},
    # Elsevier: 90 mm single-column figures; wide figures at the preprint \textwidth (390 pt,
    # close to Elsevier's 140 mm 1.5-column size). Include both at natural size.
    "elsevier": {"column_pt": 255.12, "page_pt": 390.0, "font_pt": 8.0, "chinese": False},
    # Built-in generic article: A4 with 25 mm margins, single column.
    "article": {"column_pt": 455.24, "page_pt": 455.24, "font_pt": 9.0, "chinese": False},
    # Built-in Chinese journal: A4, two 82 mm columns; 7.5 pt (六号) Song for Chinese, Times for Latin.
    "zh": {"column_pt": 233.31, "page_pt": 483.69, "font_pt": 7.5, "chinese": True},
}
DEFAULT_PROFILE = "ieee"


def _load_settings() -> dict:
    path = Path(__file__).resolve().with_name("figure_style.json")
    settings = dict(PROFILES[DEFAULT_PROFILE], profile=DEFAULT_PROFILE)
    if path.is_file():
        data = json.loads(path.read_text(encoding="utf-8"))
        profile = data.get("profile", DEFAULT_PROFILE)
        if profile not in PROFILES:
            raise SystemExit(f"Unknown figure profile {profile!r} in {path}; use one of {', '.join(PROFILES)}")
        settings = dict(PROFILES[profile], profile=profile)
        for key in ("column_pt", "page_pt", "font_pt"):
            if key in data:
                settings[key] = float(data[key])
    return settings


SETTINGS = _load_settings()
PROFILE = SETTINGS["profile"]
CHINESE = bool(SETTINGS["chinese"])
COLUMN_PT = SETTINGS["column_pt"]  # \columnwidth: single-column figure environment
PAGE_PT = SETTINGS["page_pt"]  # \textwidth: figure* in two-column templates
COLUMN = COLUMN_PT / 72.27  # inches
PAGE = PAGE_PT / 72.27  # inches
FONT_PT = SETTINGS["font_pt"]

# Okabe-Ito colors without yellow, which is too light on white. Every series also gets
# its own marker, line style or hatch, so the figure still reads in a grayscale print.
COLORS = ("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#000000")
MARKERS = ("o", "s", "^", "D", "v", "P", "X")
LINESTYLES = ("-", "--", "-.", ":", (0, (5, 1.5)), (0, (3, 1, 1, 1, 1, 1)), (0, (1, 1)))
HATCHES = ("", "////", "\\\\\\\\", "xxxx", "....", "----", "++++")

def _installed_fonts(names) -> list[str]:
    available = {f.name for f in font_manager.fontManager.ttflist}
    return [name for name in names if name in available]


# Matplotlib only falls back glyph by glyph across an explicit family list (not across the
# generic "serif"), so a Chinese manuscript names the installed Latin and Song faces in order.
_CHINESE_FAMILY = [*_installed_fonts(TIMES_LIKE)[:1], *_installed_fonts(CHINESE_SERIF)[:1], "DejaVu Serif"]

RC_PARAMS = {
    "font.family": _CHINESE_FAMILY if CHINESE else "serif",
    "font.serif": [*TIMES_LIKE, "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "axes.unicode_minus": not CHINESE,  # Song faces lack the Unicode minus sign
    "font.size": FONT_PT,
    "axes.labelsize": FONT_PT + 1,
    "axes.titlesize": FONT_PT + 1,
    "legend.fontsize": FONT_PT,
    "xtick.labelsize": FONT_PT,
    "ytick.labelsize": FONT_PT,
    "axes.linewidth": 0.6,
    "axes.prop_cycle": cycler(color=COLORS),
    "grid.linewidth": 0.4,
    "grid.color": "#d9d9d9",
    "lines.linewidth": 1.1,
    "lines.markersize": 3.5,
    "patch.linewidth": 0.5,
    "hatch.linewidth": 0.5,
    "xtick.direction": "in",
    "ytick.direction": "in",
    "xtick.major.size": 3,
    "ytick.major.size": 3,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": False,
    "legend.handlelength": 2.4,
    "legend.borderaxespad": 0.3,
    "figure.constrained_layout.use": True,
    "figure.constrained_layout.h_pad": 0.02,
    "figure.constrained_layout.w_pad": 0.02,
    "savefig.dpi": 600,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
}

_CJK = re.compile(
    "[⺀-⿟　-〿぀-ヿ㄀-ㄯ㆐-ㇿ"
    "㐀-䶿一-鿿豈-﫿︰-﹏＀-￯]"
)


def apply_style() -> None:
    """Apply the profile's rcParams. new_figure() calls this; call it before plt.figure()."""
    matplotlib.rcParams.update(RC_PARAMS)


def new_figure(width: str | float = "column", aspect: float = 0.75, height: float | None = None, **subplots):
    """Return (fig, axes) at the printed width: "column", "page", or a width in inches."""
    apply_style()
    if isinstance(width, str):
        if width not in ("column", "page"):
            raise ValueError('width must be "column", "page", or a number of inches')
        width = COLUMN if width == "column" else PAGE
    return plt.subplots(figsize=(width, height if height is not None else width * aspect), **subplots)


def lighten(color, amount: float) -> tuple[float, float, float]:
    """Mix a color with white; amount 0 keeps it, 1 gives white."""
    return tuple(c + (1 - c) * amount for c in to_rgb(color))


def line_style(i: int) -> dict:
    """Color, marker and line style of the i-th line series."""
    k = i % len(COLORS)
    return {"color": COLORS[k], "marker": MARKERS[k], "linestyle": LINESTYLES[k]}


def bar_style(i: int) -> dict:
    """Fill, hatch and edge of the i-th bar series; hatches keep series apart in grayscale."""
    k = i % len(COLORS)
    return {"facecolor": lighten(COLORS[k], 0.25), "hatch": HATCHES[k], "edgecolor": "black", "linewidth": 0.5}


def save_figure(fig, name, *, demo: bool = False, out_dir=None) -> list[Path]:
    """Check the figure, then write <figures>/<name>.pdf for LaTeX and a 600 dpi PNG preview.

    name may be the calling script's __file__; its stem becomes the file name. By default
    the files go to the figures/ directory that contains this copy of conference_style.py.
    """
    stem = Path(name).stem
    if out_dir is None:
        here = Path(__file__).resolve().parent
        if here.name != "scripts":
            raise ValueError("pass out_dir: this conference_style.py is not in figures/scripts/")
        out_dir = here.parent
    out_dir = Path(out_dir)
    with warnings.catch_warnings():  # missing-glyph warnings would bury the message below
        warnings.filterwarnings("ignore", message="Glyph .* missing from font")
        fig.canvas.draw()  # resolves tick labels so every visible text can be checked
    chinese = sorted({t.get_text() for t in fig.findobj(Text) if t.get_visible() and _CJK.search(t.get_text())})
    if chinese and not CHINESE:
        raise SystemExit("Figure text must be English for this English manuscript; found: " + " | ".join(chinese[:8]))
    width = fig.get_figwidth()
    if min(abs(width - COLUMN), abs(width - PAGE)) > 0.01:
        print(
            f"Note: width {width:.2f} in is neither column ({COLUMN:.2f} in) nor page ({PAGE:.2f} in) "
            f"of the {PROFILE} profile; LaTeX will rescale it and its text."
        )
    if demo:
        fig.text(0.5, 0.5, "DEMO DATA", ha="center", va="center", rotation=25, fontsize=28,
                 fontweight="bold", color="#d00000", alpha=0.2)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / f"{stem}.pdf", out_dir / f"{stem}.png"]
    for path in paths:
        fig.savefig(path)
    plt.close(fig)
    for path in paths:
        print(f"Saved {path}")
    if not _installed_fonts(TIMES_LIKE):
        font = font_manager.get_font(font_manager.findfont(font_manager.FontProperties(family="serif"))).family_name
        print(f"Warning: no Times-like font found, figure text uses {font}. Install Times New Roman to match the paper.")
    if CHINESE and not _installed_fonts(CHINESE_SERIF):
        print("Warning: no Song (宋体) font found; Chinese figure text may show as boxes. Install SimSun or Source Han Serif SC.")
    if demo:
        print("DEMO DATA: replace load_data() with the study's results and set DEMO = False before using this figure.")
    return paths
