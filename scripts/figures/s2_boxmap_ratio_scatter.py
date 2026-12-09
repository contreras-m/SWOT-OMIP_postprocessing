#!/usr/bin/env python3
"""Figure S2 -- the 10x10 box map (a) plus the winter/summer ratio-of-
cumulative-spectra scatters (b-k) of the models versus SWOT.

Paper reference: Figures_SI/boxmap_cumratio_scatter_modelSWOT2_150-350.png.

2026-12-03 restructuring (author decision, meeting with Takaya & contreras-m):
when Fig 2 switched its scatter block to the pooled cumulative spectra, the
box map (former Fig 2 panel m) and the ratio scatters (former Fig 2 panels
n-w) moved here, giving S2 the same skeleton as the previously committed S2
figure: one full-width box-map panel on top, then a 2x5 scatter block with a
shared horizontal "Boxes Index" colorbar between them.

Panel content is ported verbatim from the former fig2_cumsd_ratio_scatter.py
(notebook plot_cumpsd_ratio-scatter.ipynb cells 5, 7, 9, 10, 12, 13): the map
with red 0-based box index numbers, and the ratio scatters -- row (b-f)
50-150 km, row (g-k) 150-350 km, columns LLC4320, GLO36, GLO12, NOC12,
NOC025 (notebook imodel order 4,1,0,2,3), R2 per panel, points colored by
box index (nipy_spectral, vmin 0 vmax 282), log-log 1e-1..1e-1 axes, dashed
1:1 line, " " x-labels on the top row and "SWOT" on the bottom row.

Recorded deviations from that script (only these):
- panel letters renumber: map (m)->(a), scatters (n-w)->(b-k).
- compute is season_cum for both wavelength bands only (the sections and
  their season_spec/remap/latindex compute stay in Fig 2); the geojson dict
  for the map is read directly instead of via load_latindex.
- the band fig.text labels, the map title letter, and the "Boxes Index"
  colorbar are placed from the axes geometry (get_position) of the
  explicit-margin gridspecs; the former plt.tight_layout calls are dropped.

2026-12-09 layout harmonization (author-approved): the R2 annotations render
as superscript mathtext and the dashed 1:1 lines span exactly the axis
limits (via the shared _cumsd_helpers), the band labels and box-index digits
use the shared figstyle sizes, the colorbar reads "Box index" (formerly
"Boxes Index"), and the typography comes from src/figstyle.py via rcParams.
"""

import argparse
import json

import _common
from _common import add_arguments, resolve, save

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import cartopy.crs as ccrs
import cartopy.feature as cfeature
from shapely.geometry import shape

import position_function as pf
from figstyle import BOX_INDEX_CBAR, FS
from _region_helpers import reader_from
from _cumsd_helpers import plot_spectral_scatter, season_cum


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    add_arguments(ap)
    args = ap.parse_args()
    cfg = resolve(args)
    read = reader_from(cfg)

    boxesjson = _common.GEOJSON
    north_boxes, south_boxes = pf.position_boxes_northsouth(boxesjson)
    selected = pf.position_boxes(boxesjson)

    with open(boxesjson) as f:
        data = json.load(f)

    models = ["GLO12V4", "GLO36V1", "NOC12", "NOC025", "LLC4320", "SWOT"]

    psdsW, psdsS, freqJAS = season_cum(read, models, selected, 50, 150,
                                       north_boxes, south_boxes, 'JFM', 'JAS')

    psdsWL, psdsSL, freqJASL = season_cum(read, models, selected, 150, 350,
                                          north_boxes, south_boxes, 'JFM', 'JAS')

    model = ["GLO12", "GLO36", "NOC12", "NOC025", "LLC4320", "SWOT"]
    letters = ["(b)", "(c)", "(d)", "(e)", "(f)", "(g)", "(h)", "(i)", "(j)", "(k)"]

    fig = plt.figure(figsize=(14, 11))

    ax_big = fig.add_subplot(
        fig.add_gridspec(1, 1, left=0.06, right=0.98, top=0.97, bottom=0.60)[0],
        projection=ccrs.PlateCarree()
    )

    ax_big.set_global()
    ax_big.add_feature(cfeature.LAND, facecolor="lightgray")
    ax_big.add_feature(cfeature.COASTLINE)

    for i, feature in enumerate(data["features"]):

        poly = shape(feature["geometry"])

        ax_big.add_geometries(
            [poly],
            ccrs.PlateCarree(),
            edgecolor="black",
            facecolor="none",
            linewidth=0.8
        )

        lon_min, lat_min, lon_max, lat_max = poly.bounds
        lon_c = 0.5 * (lon_min + lon_max)
        lat_c = 0.5 * (lat_min + lat_max)

        ax_big.text(
            lon_c, lat_c,
            str(i),
            transform=ccrs.PlateCarree(),
            ha="center",
            va="center",
            fontsize=FS.index,
            color="red"
        )

    ax_big.set_title("(a) 10°×10° Boxes with Index Numbers")

    gs_scatters = fig.add_gridspec(
        2, 5,
        hspace=0.4,
        wspace=0.4,
        left=0.08,
        right=0.99,
        top=0.44,
        bottom=0.03
    )

    ax = np.empty((2, 5), dtype=object)

    for i in range(2):
        for j in range(5):
            ax[i, j] = fig.add_subplot(gs_scatters[i, j])

    p_row0 = ax[0, 0].get_position()
    p_row1 = ax[1, 0].get_position()

    fig.text(0.010, p_row0.y0 + 0.5 * p_row0.height, '50-150 km', ha='center', fontsize=FS.band, rotation=90, va='center')
    fig.text(0.010, p_row1.y0 + 0.5 * p_row1.height, '150-350 km', ha='center', fontsize=FS.band, rotation=90, va='center')

    imodel = 4
    sc0 = plot_spectral_scatter(ax[0, 0], np.arange(0, 282), np.squeeze(psdsW[:, imodel]), np.squeeze(psdsS[:, imodel]),
                                np.squeeze(psdsW[:, 5]), np.squeeze(psdsS[:, 5]), " ", model[imodel], letters[0])
    imodel = 1
    sc1 = plot_spectral_scatter(ax[0, 1], np.arange(0, 282), np.squeeze(psdsW[:, imodel]), np.squeeze(psdsS[:, imodel]),
                                np.squeeze(psdsW[:, 5]), np.squeeze(psdsS[:, 5]), " ", model[imodel], letters[1])
    imodel = 0
    sc2 = plot_spectral_scatter(ax[0, 2], np.arange(0, 282), np.squeeze(psdsW[:, imodel]), np.squeeze(psdsS[:, imodel]),
                                np.squeeze(psdsW[:, 5]), np.squeeze(psdsS[:, 5]), " ", model[imodel], letters[2])
    imodel = 2
    sc3 = plot_spectral_scatter(ax[0, 3], np.arange(0, 282), np.squeeze(psdsW[:, imodel]), np.squeeze(psdsS[:, imodel]),
                                np.squeeze(psdsW[:, 5]), np.squeeze(psdsS[:, 5]), " ", model[imodel], letters[3])
    imodel = 3
    sc4 = plot_spectral_scatter(ax[0, 4], np.arange(0, 282), np.squeeze(psdsW[:, imodel]), np.squeeze(psdsS[:, imodel]),
                                np.squeeze(psdsW[:, 5]), np.squeeze(psdsS[:, 5]), " ", model[imodel], letters[4])

    imodel = 4
    sc0L = plot_spectral_scatter(ax[1, 0], np.arange(0, 282), np.squeeze(psdsWL[:, imodel]), np.squeeze(psdsSL[:, imodel]),
                                 np.squeeze(psdsWL[:, 5]), np.squeeze(psdsSL[:, 5]), "SWOT", model[imodel], letters[5])
    imodel = 1
    sc1L = plot_spectral_scatter(ax[1, 1], np.arange(0, 282), np.squeeze(psdsWL[:, imodel]), np.squeeze(psdsSL[:, imodel]),
                                 np.squeeze(psdsWL[:, 5]), np.squeeze(psdsSL[:, 5]), "SWOT", model[imodel], letters[6])
    imodel = 0
    sc2L = plot_spectral_scatter(ax[1, 2], np.arange(0, 282), np.squeeze(psdsWL[:, imodel]), np.squeeze(psdsSL[:, imodel]),
                                 np.squeeze(psdsWL[:, 5]), np.squeeze(psdsSL[:, 5]), "SWOT", model[imodel], letters[7])
    imodel = 2
    sc3L = plot_spectral_scatter(ax[1, 3], np.arange(0, 282), np.squeeze(psdsWL[:, imodel]), np.squeeze(psdsSL[:, imodel]),
                                 np.squeeze(psdsWL[:, 5]), np.squeeze(psdsSL[:, 5]), "SWOT", model[imodel], letters[8])
    imodel = 3
    sc4L = plot_spectral_scatter(ax[1, 4], np.arange(0, 282), np.squeeze(psdsWL[:, imodel]), np.squeeze(psdsSL[:, imodel]),
                                 np.squeeze(psdsWL[:, 5]), np.squeeze(psdsSL[:, 5]), "SWOT", model[imodel], letters[9])

    cbar_ax = fig.add_axes([0.12, 0.535, .8, 0.01])
    cbar = fig.colorbar(sc3, cax=cbar_ax, orientation='horizontal', fraction=0.02, extend='both')
    cbar.set_label(BOX_INDEX_CBAR)

    save(fig, cfg, "boxmap_cumratio_scatter_modelSWOT2_150-350")
    print(f"done ({cfg.reads} spectra reads)")


if __name__ == "__main__":
    main()
