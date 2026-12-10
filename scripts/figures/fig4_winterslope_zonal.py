#!/usr/bin/env python3
"""Fig 4 -- Winter spectral-slope maps + zonal-average slope panels.

Paper reference: Figures/winterslope_season_zonalaverage_V2_50-150.png.

Ported 1:1 from notebook/plot_slope_onl_v3+tides.ipynb cell 12. Data chain =
cell 9 (slope statistics on the 50-150 km band for the 7-key model list,
remapped to global maps), shared with the other slope scripts and factored
into scripts/figures/_slope_helpers.py (load_slope_maps; plot_fig = cell 4).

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
  notebook lines (incl. the commented savefig) are not ported.
- plt.show() is replaced by save() writing <stem>.png + <stem>.pdf (300 dpi,
  tight bbox) under figures_out/ -- the notebook's commented savefig wrote a
  300 dpi PNG only (FigV2/winterslope_season_zonalaverage_V2_50-150.png).
- 2026-11-29 axis redesign (coauthor request, matching the Vergara et al. 2019
  zonal-average panels): panels (g)/(h) are transposed -- latitude is the
  y axis (south at the bottom, -70..60) and the slope value the x axis
  (1..8); the 2/4/6 reference lines become vertical; everything else
  (curves, colors, linestyles, legend, titles, maps) is unchanged.

2026-12-09 layout harmonization (author-approved): model colors/linestyles
come from src/figstyle.py -- GLO36 green dashed, GLO36-DETIDED lime solid
(formerly both green, dotted/solid), LLC4320 pink dashed (formerly dotted)
-- the notebook-leftover 8th linestyle entry is gone; both (g) and (h)
carry the legend (formerly (h) only, at 5 pt), with compact handles
(handlelength 2) so the longest entry clears the neighboring panel's
rotated ylabel; the map colorbar label is
"Spectral slope (winter)" (the old "Ratio Slope spectra Winter/Summer"
was a leftover from the S6 ratio figure -- the maps are winter slopes)
with integer ticks; typography comes from figstyle via rcParams.

Wave-3 round (2026-12-10, author-approved): (g)/(h) become slightly taller
(gridspec height_ratios [1, 1, 1, 1.3]), the two per-panel legends are
replaced by ONE figure-level legend below the pair (nothing hidden behind
the other panel's legend), and the SWOT curve is drawn thicker than the
models (2.5 vs the 1.5 default) as the observational reference. The maps
render in figstyle.CMAP_SLOPE (viridis_r since this round: small slopes =
yellow).

Wave-4 round (2026-12-10, author-approved): the figure-level legend moves
up (bbox 0.0 -> 0.07 -- the wave-3 spot left ~70 pt of dead figure below
it) and reads SWOT, then the global models in Fig 2's order with
GLO36-DETIDED right after GLO36 (handles-only permutation); the (g)/(h)
x-labels switch to the colorbar wording "Spectral slope (winter/summer)"
(was the inconsistent "Slope spectra"); curves take the wave-4 figstyle
palette (Okabe-Ito, all solid except the dashed-green GLO36-DETIDED).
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
from figstyle import FS, SLOPE_SUMMER_CBAR, SLOPE_WINTER_CBAR, model_style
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

    model_keys = ["GLO12V4", "GLO36V1", "GLO36V1NOTIDE", "NOC12", "NOC025", "LLC4320", "SWOT"]
    colors, lsty, model = model_style(model_keys)

    lon_edges = np.arange(-180, 181, 10)
    lat_edges = np.arange(-90, 91, 10)

    valmin = 1
    valmax = 9

    lon_edges = np.arange(-180, 181, 10)
    lat_edges = np.arange(-90, 91, 10)
    lon_edges2, lat_edges2 = np.meshgrid(lon_edges[:-1], lat_edges[:-1])

    fig = plt.figure(figsize=(10, 10))
    # wave-3: hspace 0.3 -> 0.42 -- the taller (g)/(h) row shrank the map
    # rows, which brought the row titles within ~0.2 pt of the gridline
    # labels of the row above (text-layer probe, 2026-12-10).
    fig.subplots_adjust(wspace=0.1, hspace=0.42, bottom=0.16)

    # wave-3: the zonal-average pair (g)/(h) is slightly taller than the
    # three map rows, and the single shared legend sits below both.
    gs = fig.add_gridspec(4, 2, height_ratios=[1, 1, 1, 1.3])

    ax = np.empty((4, 2), dtype=object)

    for r in range(4):
        for c in range(2):
            if r < 3:
                ax[r, c] = fig.add_subplot(
                    gs[r, c],
                    projection=ccrs.PlateCarree()
                )
            else:
                ax[r, c] = fig.add_subplot(gs[r, c])

    imodel = 6
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, m_slopeW2, valmin, valmax, model, 0, 0, '(a) ')
    imodel = 5
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, m_slopeW2, valmin, valmax, model, 0, 1, '(b) ')
    imodel = 1
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, m_slopeW2, valmin, valmax, model, 1, 0, '(c) ')
    imodel = 0
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, m_slopeW2, valmin, valmax, model, 1, 1, '(d) ')
    imodel = 3
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, m_slopeW2, valmin, valmax, model, 2, 0, '(e) ')
    imodel = 4
    ax, mesh = plot_fig(ax, imodel, lon_edges2, lat_edges2, m_slopeW2, valmin, valmax, model, 2, 1, '(f) ')

    cbar_ax = fig.add_axes([0.92, 0.1, 0.01, .8])
    cbar = fig.colorbar(mesh, cax=cbar_ax, orientation='vertical', fraction=0.02, extend='both')
    cbar.set_label(SLOPE_WINTER_CBAR)
    cbar.set_ticks(np.arange(valmin, valmax, 1))

    # wave-3: SWOT drawn thicker than the models (observational reference);
    # no per-panel legends -- one figure-level legend below the pair.
    for i in range(len(colors)):
        lw = 2.5 if model[i] == "SWOT" else 1.5
        ax[3, 0].plot(np.nanmean(m_slopeW2[i, :, :], axis=1).T, lat_edges[:-1], label=model[i],
                      color=colors[i], linestyle=lsty[i], linewidth=lw)
    ax[3, 0].set_ylabel("Latitude")
    ax[3, 0].set_xlabel(SLOPE_WINTER_CBAR)
    ax[3, 0].set_title('(g) Zonal average slope spectra winter')
    ax[3, 0].set_xlim([1, 8])
    ax[3, 0].set_ylim([-70, 60])
    ax[3, 0].set_yticks([-60, -40, -20, 0, 20, 40, 60])
    ax[3, 0].axvline(x=2, linestyle=':', linewidth=1)
    ax[3, 0].axvline(x=4, linestyle=':', linewidth=1)
    ax[3, 0].axvline(x=6, linestyle=':', linewidth=1)

    for i in range(len(colors)):
        lw = 2.5 if model[i] == "SWOT" else 1.5
        ax[3, 1].plot(np.nanmean(m_slopeS2[i, :, :], axis=1).T, lat_edges[:-1], label=model[i],
                      color=colors[i], linestyle=lsty[i], linewidth=lw)
    ax[3, 1].set_title('(h) Zonal average slope spectra summer')
    ax[3, 1].set_ylabel("Latitude")
    ax[3, 1].set_xlabel(SLOPE_SUMMER_CBAR)
    ax[3, 1].set_xlim([1, 8])
    ax[3, 1].set_ylim([-70, 60])
    ax[3, 1].set_yticks([-60, -40, -20, 0, 20, 40, 60])
    ax[3, 1].axvline(x=2, linestyle=':', linewidth=1)
    ax[3, 1].axvline(x=4, linestyle=':', linewidth=1)
    ax[3, 1].axvline(x=6, linestyle=':', linewidth=1)

    # wave-4: legend moved up (bbox 0.0 -> 0.07; the wave-3 placement left
    # ~70 pt of empty figure below it) and reordered to SWOT, then the
    # global models in Fig 2's order, with GLO36-DETIDED right after
    # GLO36 -- a HANDLES-ONLY permutation: the plotted curves keep the
    # load_slope_maps column order (model_keys).
    handles, labels = ax[3, 0].get_legend_handles_labels()
    legend_order = ["SWOT", "LLC4320", "GLO36", "GLO36-DETIDED", "GLO12", "NOC12", "NOC025"]
    idx = [labels.index(m) for m in legend_order]
    fig.legend([handles[i] for i in idx], [labels[i] for i in idx],
               loc="lower center", ncol=len(labels),
               fontsize=FS.legend, framealpha=0.9, columnspacing=1.2,
               bbox_to_anchor=(0.5, 0.07))

    save(fig, cfg, "winterslope_season_zonalaverage_V2_50-150")
    print(f"done ({cfg.reads} spectra reads)")


if __name__ == "__main__":
    main()
