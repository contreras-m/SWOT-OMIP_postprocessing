#!/usr/bin/env python3
"""Shared figure style: fonts, sizes, model colors, label texts.

Single source of truth for the look of every paper figure (the
scripts/figures/ producers and the vendored src/plot_psd1Xglobal1.py).
Change a value here and it propagates to the whole paper + SI on the next
regeneration (layout-harmonization round, 2026-12-09, author-approved).

Locked hierarchy (2026-12-09): DejaVu Sans (matplotlib's default sans-serif
family, per AGU's sans-serif figure guidance); panel titles and panel letters
12 bold; axis labels 10; tick labels 9 (7 inside the tiny map insets); legend
9; rotated band labels 12; in-panel annotations 9 bold; box-index digits 6.

Canonical model colors/linestyles for every LINE plot (Fig 1, Fig 4 g/h,
S10 insets) -- wave-4 palette (2026-12-10, author-approved): the full
Okabe-Ito colorblind-safe set carries model identity (all curves SOLID,
so Fig 1 needs no linestyle coding); the only linestyle left is the
GLO36 pair -- GLO36 solid, GLO36-DETIDED dashed, same green -- on
Fig 4 g/h and the S10 insets. SWOT stays black and is drawn thicker in
Fig 1 (SWOT_LW).

widetrax note: when the widetrax>=1.2 import swap retires the vendored
plot_psd1Xglobal1.py, carry these constants upstream with it.
"""

from __future__ import annotations

from types import SimpleNamespace

import matplotlib as mpl
import numpy as np


FS = SimpleNamespace(
    title=12,    # panel titles / panel letters (bold)
    label=10,    # axis labels
    tick=9,     # tick labels (main panels, maps, colorbars)
    tick_i=7,   # tick labels inside the tiny map insets
    legend=9,   # legend text
    band=12,    # rotated band/row labels ("50-150 km")
    annot=9,    # in-panel annotations (R2, box counts) (bold)
    index=6,    # box-index digits on the S2 map
)

RC_PARAMS = {
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans", "Helvetica", "Arial", "sans-serif"],
    "mathtext.fontset": "dejavusans",
    "font.size": 10,
    "axes.titlesize": FS.title,
    "axes.titleweight": "bold",
    "axes.labelsize": FS.label,
    "xtick.labelsize": FS.tick,
    "ytick.labelsize": FS.tick,
    "legend.fontsize": FS.legend,
}


def apply_style():
    """Apply the paper-wide rcParams (called on _common import)."""
    mpl.rcParams.update(RC_PARAMS)


MODELS = {
    "GLO12V4": {"label": "GLO12", "color": "#0072B2", "linestyle": "solid"},
    "GLO36V1": {"label": "GLO36", "color": "#009E73", "linestyle": "solid"},
    "GLO36V1NOTIDE": {"label": "GLO36-DETIDED", "color": "#009E73", "linestyle": "dashed"},
    "NOC12": {"label": "NOC12", "color": "#F0E442", "linestyle": "solid"},
    "NOC025": {"label": "NOC025", "color": "#56B4E9", "linestyle": "solid"},
    "LLC4320": {"label": "LLC4320", "color": "#CC79A7", "linestyle": "solid"},
    "GEOMAR": {"label": "GEOMAR", "color": "#E69F00", "linestyle": "solid"},
    "SWOT": {"label": "SWOT", "color": "#000000", "linestyle": "solid"},
}


def model_style(keys):
    """(colors, linestyles, labels) lists for the given model keys."""
    colors = [MODELS[k]["color"] for k in keys]
    linestyles = [MODELS[k]["linestyle"] for k in keys]
    labels = [MODELS[k]["label"] for k in keys]
    return colors, linestyles, labels


PSD_YLABEL = "PSD [m$^2$/(cy/km)]"

# Wave-3 round (2026-12-10, author-approved): the inset size is per variant
# again -- the author found the Agulhas insets "a bit small" (S10 is fine).
# AG (Fig 1c, row pitch ~124 pt) goes back to 0.08; GS (S10, pitch ~96 pt)
# keeps the review-fix size, which was measured against the S10 text layer:
# at 0.08 the two bands overprint by 8 pt; at 0.07 the band gap is 1.3 pt
# (< the 2 pt target); at 0.065 it is ~5.6 pt.
INSET_SIZE_AG = 0.08
INSET_SIZE_GS = 0.065
INSET_WAVELENGTH_TICKS = np.array([50, 150, 500])

# SWOT line emphasis (wave-3, author-approved): the observational reference
# is drawn thicker than the models in the Fig 1 spectra panels (base lw 2).
# Fig 4 g/h use their own 2.5-vs-1.5 pair (see fig4_winterslope_zonal.py).
SWOT_LW = 3.0

S1_YEAR_COLORS = ["#000000", "#0072B2", "#E69F00", "#009E73"]  # Mean, 2021, 2022, 2023 (Okabe-Ito)

# Wave-3 round (2026-12-10, author-approved): the slope maps read shallow =
# yellow (viridis_r: small slopes get the perceptually brightest end), and
# the two STD maps get their own perceptually-uniform colormap (cividis) so
# they cannot be confused with the slope maps at a glance.
CMAP_SLOPE = "viridis_r"  # slope maps: Fig 4 a-f, S8
CMAP_STD = "cividis"     # std-of-slope maps: S7, S9
CMAP_RATIO = "seismic"   # diverging maps (Fig 2/S3 sections, Fig 3/S5, S4/S6 ratio maps)

CUM_RATIO_CBAR = "Winter/summer ratio"
CUM_RATIO_STD_CBAR = "Std. of winter/summer ratio"
CUM_RATIO_MAP_CBAR = "Winter/summer ratio of cumulative spectra"
SLOPE_RATIO_CBAR = "Winter/summer ratio of spectral slope"
SLOPE_WINTER_CBAR = "Spectral slope (winter)"
SLOPE_SUMMER_CBAR = "Spectral slope (summer)"
SLOPE_STD_WINTER_CBAR = "Std. of spectral slope (winter)"
SLOPE_STD_SUMMER_CBAR = "Std. of spectral slope (summer)"
MEANLAT_CBAR = "Model / SWOT ratio"
BOX_INDEX_CBAR = "Box index"
