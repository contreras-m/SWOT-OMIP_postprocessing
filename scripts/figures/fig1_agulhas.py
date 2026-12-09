#!/usr/bin/env python3
"""Fig 1 -- Agulhas region spectra and seasonal ratio.

Paper reference: Figures/agulhas_modelsswot.png (PNG + PDF on sync).

Ported 1:1 from notebook/region_plot_spectr_noonl_AG-Copy1-IMPR.ipynb
cell 10. Season semantics preserved as committed: for the southern-hemisphere
Agulhas boxes, JFM = austral summer and JAS = austral winter -- the notebook
variable names (FbW = JFM, FbS = JAS) follow northern conventions, and the
(c) ratio is JAS/JFM (austral winter/summer). GEOMAR reads the local cache
per-year files; the year-less JAS reads are the disclosed stand-ins
(figure_cache/GLOBALv2/GEOMAR/_yearless_provenance.md).

2026-12-09 layout harmonization (author-approved): model colors/linestyles/
labels come from src/figstyle.py (the canonical paper-wide map; for this
figure's model set they are identical to the committed palette), and the
typography (title 12 bold, labels 10, ticks 9) comes from figstyle via
_common + the vendored plot_psd.

Review-fix round (2026-12-09, author-approved): the three spectra panels
(b)/(c)/(d) become TWO panels with identical axes boxes (same width/height,
same aspect ratio): (b) the ANNUAL-MEAN spectrum -- equal-weight mean of
the four seasonal means (JFM, AMJ, JAS, OND; two extra load_spectrum calls;
the seasonal means are box-means, so the annual mean is the mean of the
four box-mean spectra) -- and (c) the winter/summer ratio (former panel d)
with a plain-float y axis: ylim [1/3, 3] (log, symmetric about 1), ticks
[1/3, 1/2, 1, 2, 3] labelled "1/3","1/2","1","2","3" (no 10^n offsets),
grey dotted y=1 line.
"""

import argparse

import _common
from _common import add_arguments, resolve, save

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
import numpy as np

import position_function as pf
import plot_psd1Xglobal1 as pp2X
from figstyle import model_style
from _region_helpers import load_spectrum, plot_boxspectrum, reader_from


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    add_arguments(ap)
    args = ap.parse_args()
    cfg = resolve(args)
    read = reader_from(cfg)

    # --------------------- notebook cell 10 variables ---------------------
    models = ["GLO12V4", "GLO36V1", "NOC12", "NOC025", "LLC4320", "GEOMAR", "SWOT"]
    colors, lst, modellabel = model_style(models)
    regcoordA = [0, 50, -50, -20]  # lon_min, lon_max, lat_min, lat_max

    selected, region_boxes = pf.position_boxes(_common.GEOJSON, regcoord=regcoordA)
    north_boxes, south_boxes = pf.position_boxes_northsouth(_common.GEOJSON)

    fig = plt.figure(figsize=(12, 13))
    plot_boxspectrum(fig, region_boxes, models, modellabel, regcoordA, selected,
                     '(a) Agulhas Region', north_boxes, south_boxes, colors, lst,
                     read, box_legend=5)

    Wl = np.array([50, 100, 200, 300, 500])
    FbS_A, FbW_A, FbS_Ay, FbW_Ay = load_spectrum(read, region_boxes, models,
                                                  'JFM', 'JAS', Wl)
    FbOND_A, FbAMJ_A, _, _ = load_spectrum(read, region_boxes, models,
                                           'AMJ', 'OND', Wl)
    FbAnn_A = (FbW_A + FbS_A + FbAMJ_A + FbOND_A) / 4

    ax1 = fig.add_axes([0.15, 0.11, 0.3, 0.28])
    pp2X.plot_psd(ax1, 1 / Wl, FbAnn_A.T, unit="m2", psd_labels=modellabel, title="(b) Annual mean",
                  savefig=False, plot_transparent=False, legend=False, colors=colors, lsts=lst,
                  wavelength_ticks=Wl, xlabel_upper=True, xlabel_lower=True)
    ax1.set_ylim([1e-5, 1e1])

    Ra_A = FbS_A / FbW_A
    ax2 = fig.add_axes([0.55, 0.11, 0.3, 0.28])
    pp2X.plot_psd(ax2, 1 / Wl, Ra_A.T, unit="m2", psd_labels=modellabel,
                  title="(c) Winter/Summer", wavelength_ticks=np.array(Wl), savefig=False,
                  plot_transparent=False, slope=False, legend=None, colors=colors,
                  ylabelname="Ratio", lsts=lst, xlabel_upper=True, xlabel_lower=True)
    ax2.set_ylim([1 / 3, 3])
    ax2.set_yticks([1 / 3, 0.5, 1, 2, 3])
    ax2.set_yticklabels(["1/3", "1/2", "1", "2", "3"])
    ax2.yaxis.set_minor_formatter(NullFormatter())
    ax2.axhline(y=1, linestyle='dotted', linewidth=2, color="slategrey")

    save(fig, cfg, "agulhas_modelsswot")
    print(f"done ({cfg.reads} spectra reads)")


if __name__ == "__main__":
    main()
