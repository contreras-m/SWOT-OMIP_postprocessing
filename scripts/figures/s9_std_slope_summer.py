#!/usr/bin/env python3
"""Figure S9 -- Summer std of the spectral-slope maps.

Paper reference: Figures_SI/std_slope_season_model_summer_50-150.pdf.

Ported 1:1 from notebook/plot_slope_onl_v3+tides.ipynb cell 17 (the notebook's
savefig is ACTIVE here: FigV2/std_slope_season_model_summer_50-150.png). Data
chain = cell 9 (slope statistics on the 50-150 km band for the 7-key model
list, remapped to global maps), shared with the other slope scripts and
factored into scripts/figures/_slope_helpers.py (load_slope_maps; plot_fig =
cell 4). The notebook quirk of the colorbar label saying "winter" on this
SUMMER figure (contreras-m had offered to fix it) is CORRECTED in the
2026-12-09 layout-harmonization round: the label now reads
"Std. of spectral slope (summer)" (formerly "Slope spectra winter", which
also omitted the std), with integer ticks, and the typography comes from
src/figstyle.py via rcParams.

Recorded deviations from the notebook (only these):
- data reads: the notebook's cs.season_slope -> read_season online S3 reads
  (DIVE MinIO, project-meom-ige/OMIP/Global/) are substituted by
  read(key, box, season, year=None) from _common -- offline cache
  figure_cache/GLOBALv2/ by default, anonymous DIVE with --online
  (see _slope_helpers docstring).
- cell 7's position_boxes calls take _common.GEOJSON (absolute) instead of the
  bare "mostly_ocean_boxes_filtered.geojson"; cs.remap likewise
  (via _slope_helpers).
- the in-cell importlib.reload of cell 2 and in-cell matplotlib/cartopy
  imports are covered by the script's top-level imports; commented-out
  notebook lines are not ported.
- plt.show() is replaced by save() writing <stem>.png + <stem>.pdf (300 dpi,
  tight bbox) under figures_out/ -- the notebook's active savefig wrote a
  300 dpi PNG only (FigV2/std_slope_season_model_summer_50-150.png).

Wave-3 round (2026-12-10, author-approved): the std maps render in their
own perceptually-uniform colormap figstyle.CMAP_STD (cividis), distinct
from the slope maps' viridis_r, so the two figure families cannot be
confused at a glance (S7 likewise).
"""

import argparse

import _common
from _common import add_arguments, resolve, save

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import cartopy.crs as ccrs

import position_function as pf
from figstyle import CMAP_STD, SLOPE_STD_SUMMER_CBAR
from _region_helpers import reader_from
from _slope_helpers import load_slope_maps, plot_fig


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    add_arguments(ap)
    args = ap.parse_args()
    cfg = resolve(args)
    read = reader_from(cfg)

    north_boxes, south_boxes = pf.position_boxes_northsouth(_common.GEOJSON)
    selected = pf.position_boxes(_common.GEOJSON)
    m_slopeW2, m_slopeS2, s_slopeW2, s_slopeS2 = load_slope_maps(read, selected,
                                                                north_boxes, south_boxes)

    model = ["GLO12", "GLO36", "GLO36-DETIDED", "NOC12", "NOC025", "LLC4320", "SWOT"]

    lon_edges = np.arange(-180, 181, 10)
    lat_edges = np.arange(-90, 91, 10)
    lon_edges2, lat_edges2 = np.meshgrid(lon_edges[:-1], lat_edges[:-1])

    valmin = 0
    valmax = 7
    fig, ax = plt.subplots(3, 2, figsize=(10, 8), subplot_kw={'projection': ccrs.PlateCarree()})
    fig.subplots_adjust(wspace=0.2, hspace=0.2)
    imodel = 6
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, s_slopeS2, valmin, valmax, model, 0, 0, '(a) ', cmap=CMAP_STD)
    imodel = 5
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, s_slopeS2, valmin, valmax, model, 0, 1, '(b) ', cmap=CMAP_STD)
    imodel = 1
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, s_slopeS2, valmin, valmax, model, 1, 0, '(c) ', cmap=CMAP_STD)
    imodel = 0
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, s_slopeS2, valmin, valmax, model, 1, 1, '(d) ', cmap=CMAP_STD)
    imodel = 3
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, s_slopeS2, valmin, valmax, model, 2, 0, '(e) ', cmap=CMAP_STD)
    imodel = 4
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, s_slopeS2, valmin, valmax, model, 2, 1, '(f) ', cmap=CMAP_STD)

    cbar_ax = fig.add_axes([0.92, 0.1, 0.01, .8])
    cbar = fig.colorbar(mesh, cax=cbar_ax, orientation='vertical', fraction=0.03, extend='both')
    cbar.set_label(SLOPE_STD_SUMMER_CBAR)
    cbar.set_ticks(np.arange(valmin, valmax, 1))

    save(fig, cfg, "std_slope_season_model_summer_50-150")
    print(f"done ({cfg.reads} spectra reads)")


if __name__ == "__main__":
    main()
