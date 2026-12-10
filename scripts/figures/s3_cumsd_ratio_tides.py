#!/usr/bin/env python3
"""Figure S3 -- GLO36 with/without tides vs SWOT: seasonal-ratio scatters and
zonal-mean ratio sections.

Paper reference: Figures_SI/scatter_global_cumration_modelSWOT2_V2_tidesv2_150-350.png.

Ported from notebook/plot_cumpsd_ratio-scatter.ipynb cells 15-17 (the
"COMPARISION WITH DE-TIDED" section: the tides trio
GLO36V1/GLO36V1NOTIDE/SWOT data loads and the tidesv2 figure; its savefig
line is commented out in the notebook) plus the shared cells they depend on:
cell 5 (plot_spectral_scatter, 9-arg ratio version), cell 7 (box positions),
cell 12 (latitude-bin index). The compute ports live in
scripts/figures/_cumsd_helpers.py (see its docstring for the recorded
deviations shared with fig2_cumsd_ratio_scatter.py).

Recorded deviations from the notebook (only these):
- online reads replaced by read(key, box, season) from _common (offline cache
  default, --online for anonymous DIVE); endpoint_url/modeload/folder drop out
  (see _cumsd_helpers docstring). No GEOMAR in the tides model list.
- same read-substitution note for cells 15/16 re-loading R,F/psdsW/psdsS/
  psdsWL/psdsSL over the 3-key model list (overwriting cell-9/10-style
  variables, as the notebook does) and remap's geojson -> _common.GEOJSON.
- the commented-out notebook savefig ..._V2_tidesv2_{min}-{max}.png
  (min/max = 150/350 from cell 16) is replaced by save(fig, cfg,
  "<paper-reference stem>") writing PNG (300 dpi) + PDF, tight bbox;
  plt.show() is not ported.
- cell 17's comment lines are not ported (scripts carry no comments).

2026-11-29 redesign (coauthor request): (1) the zonal-mean trio (e)-(g) is
transposed -- latitude is the y axis (south at the bottom, -60..60),
wavelength the x axis (50..420 km), with sparse labels (ylabel "Latitude"
on (e), xlabel "Wavelength" on (g); panel (f)'s now-redundant duplicate
ylabel drops out); (2) the panel letters are fixed to match the paper
caption: the four scatters are (a)-(d) (they were "(b)".."(e)"), the
zonal-mean trio is (e)/(f)/(g) (the letter (e) used to appear twice, and
"(e)"/"(g)" lacked their trailing space).

2026-12-09 layout harmonization (author-approved): the zonal-mean trio uses
the display model names ("(f) GLO36", "(g) GLO36-DETIDED"; formerly the raw
KEYS "GLO36V1"/"GLO36V1NOTIDE") and ONE shared labeled colorbar
(figstyle.CUM_RATIO_CBAR; formerly three unlabeled per-panel ones); the
scatter-grid spacing no longer collides the (c)/(d) titles with the (a)/(b)
x-tick labels; the band labels are placed from the axes geometry (as in
Fig 2/S2) at the shared figstyle size; the R2 annotations render as
superscript mathtext; the section x axis reads "Wavelength [km]"; the
typography comes from src/figstyle.py via rcParams. Everything else is
exactly as in the committed notebook, including its remaining quirks: the
empty 60-degree latitude bin yields nan zonal means; the latindex
280-vs-282 alignment offset described in the _cumsd_helpers docstring
applies to the Fb1 computation.

Review-fix round (2026-12-09, author-approved): the zonal-mean trio carries
the "Wavelength [km]" x label on all three panels (e)-(g), its wavelength x
axis is inverted (wavelength decreasing with x, the PSD-panel convention
adopted paper-wide) with the shared section tick set [100, 200, 300, 400] km
and the light dashed grid; the shared colorbar becomes a manual thin cax at
the right edge placed from the trio geometry -- the former colorbar stole
space from the trio row, which made the bottom row visibly narrower than
the scatter rows.

Wave-4 round (2026-12-10, author-approved): the box-index colorbar (the
same thin horizontal nipy_spectral bar + label as S2) is added RIGHT BELOW
the (a)-(d) scatter block; the outer hspace widens 0.28 -> 0.58 and the
figure grows 8.0 -> 8.4 in so the bar + ticks + label stack clears both
the "SWOT" x labels and the (e)-(g) titles (the first placement, hspace
0.38, clipped the x labels and overprinted the "(f) GLO36" title --
measured on the PDF text layer and re-verified after this fix).
"""

import argparse

import _common
from _common import add_arguments, resolve, save

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import matplotlib.colors as mcolors

import position_function as pf
from figstyle import BOX_INDEX_CBAR, CMAP_RATIO, CUM_RATIO_CBAR, FS
from _region_helpers import reader_from
from _cumsd_helpers import load_latindex, plot_spectral_scatter, remap, season_cum, season_spec


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    add_arguments(ap)
    args = ap.parse_args()
    cfg = resolve(args)
    read = reader_from(cfg)

    boxesjson = _common.GEOJSON
    north_boxes, south_boxes = pf.position_boxes_northsouth(boxesjson)
    selected = pf.position_boxes(boxesjson)

    models = ["GLO36V1", "GLO36V1NOTIDE", "SWOT"]

    R, F = season_spec(read, models, selected, 50, 500, north_boxes, south_boxes, 'JFM', 'JAS')

    min_wavelength = 50
    max_wavelength = 150
    psdsW, psdsS, freqJAS = season_cum(read, models, selected, min_wavelength, max_wavelength,
                                       north_boxes, south_boxes, 'JFM', 'JAS')

    ZW, ZS = remap(psdsW, psdsS, models, _common.GEOJSON)

    min_wavelength = 150
    max_wavelength = 350
    models = ["GLO36V1", "GLO36V1NOTIDE", "SWOT"]

    psdsWL, psdsSL, freqJASL = season_cum(read, models, selected, min_wavelength, max_wavelength,
                                          north_boxes, south_boxes, 'JFM', 'JAS')

    ZWL, ZSL = remap(psdsWL, psdsSL, models, _common.GEOJSON)

    latindex, latpos, data = load_latindex(_common.GEOJSON)

    model = ["GLO36", "GLO36-DETIDED", "SWOT"]
    letters = ["(a)", "(b)", "(c)", "(d)", "(e)", "(f)", "(g)", "(h)", "(i)", "(j)", "(k)"]
    lon_edges = np.arange(-180, 181, 10)
    lat_edges = np.arange(-90, 91, 10)

    valmin = 0
    valmax = 2

    fig = plt.figure(figsize=(12, 8.4))

    outer = fig.add_gridspec(
        2, 1,
        height_ratios=[2, 1.5],
        # wave-4: 0.28 -> 0.58 and the figure grows 8.0 -> 8.4 in -- room
        # for the box-index colorbar stack (bar + ticks + label, ~44 pt
        # below the "SWOT" x labels) between the scatter block and the
        # (e)-(g) titles, while the panels keep ~97% of their size
        # (verified against the PDF text layer).
        hspace=0.58
    )

    gs_middle = outer[0].subgridspec(
        2, 2,
        hspace=0.45,
        wspace=0.3
    )

    ax = np.empty((2, 2), dtype=object)

    for i in range(2):
        for j in range(2):
            ax[i, j] = fig.add_subplot(gs_middle[i, j])

    p_row0 = ax[0, 0].get_position()
    fig.text(0.04, p_row0.y0 + 0.5 * p_row0.height, '50-150 km', ha='center', fontsize=FS.band, rotation=90, va='center')
    sc0 = plot_spectral_scatter(ax[0, 0], np.arange(0, 282), np.squeeze(psdsW[:, 0]), np.squeeze(psdsS[:, 0]),
                                np.squeeze(psdsW[:, 2]), np.squeeze(psdsS[:, 2]), " ", model[0], letters[0])
    sc1 = plot_spectral_scatter(ax[0, 1], np.arange(0, 282), np.squeeze(psdsW[:, 1]), np.squeeze(psdsS[:, 1]),
                                np.squeeze(psdsW[:, 2]), np.squeeze(psdsS[:, 2]), " ", model[1], letters[1])

    p_row1 = ax[1, 0].get_position()
    fig.text(0.04, p_row1.y0 + 0.5 * p_row1.height, '150-350 km', ha='center', fontsize=FS.band, rotation=90, va='center')
    sc0L = plot_spectral_scatter(ax[1, 0], np.arange(0, 282), np.squeeze(psdsWL[:, 0]), np.squeeze(psdsSL[:, 0]),
                                 np.squeeze(psdsWL[:, 2]), np.squeeze(psdsSL[:, 2]), "SWOT", model[0], letters[2])
    sc1L = plot_spectral_scatter(ax[1, 1], np.arange(0, 282), np.squeeze(psdsWL[:, 1]), np.squeeze(psdsSL[:, 1]),
                                 np.squeeze(psdsWL[:, 2]), np.squeeze(psdsSL[:, 2]), "SWOT", model[1], letters[3])

    gs_bottom = outer[1].subgridspec(
        1, 3,
        hspace=0.5,
        wspace=0.5
    )
    ax_new = np.empty((1, 3), dtype=object)

    for i in range(1):
        for j in range(3):
            ax_new[i, j] = fig.add_subplot(gs_bottom[i, j])

    F2 = F[models[0]]
    Wl = np.squeeze(F2[0])

    Fb1 = np.zeros((len(Wl), len(latindex), len(models)))

    kmod = 0
    for imodel in models:
        RM = R[imodel]
        for i in range(len(latindex)):
            k = 0
            pos = latindex[i][0]
            Fb0 = np.zeros((len(Wl)))
            for ilat in pos:
                Fb0 = Fb0 + np.interp(Wl, np.squeeze(F2[ilat]), np.squeeze(RM[ilat]))
                k = k + 1
            Fb1[:, i, kmod] = np.array(Fb0 / k)
        kmod = kmod + 1

    model = ["GLO36", "GLO36-DETIDED", "SWOT"]

    mymin = 1e1
    mymax = 1e-1
    norm = mcolors.LogNorm(vmin=mymin, vmax=mymax)
    imodel = 2
    pc = ax_new[0, 0].pcolormesh((1 / Wl), latpos, np.squeeze(Fb1[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 0].set_ylabel("Latitude")
    ax_new[0, 0].set_xlabel("Wavelength [km]")
    ax_new[0, 0].set_xlim([50, 420])
    ax_new[0, 0].invert_xaxis()
    ax_new[0, 0].set_xticks([100, 200, 300, 400])
    ax_new[0, 0].grid(True, ls="--", alpha=0.3)
    ax_new[0, 0].set_axisbelow(False)
    ax_new[0, 0].set_ylim([-60, 60])
    ax_new[0, 0].set_title("(e) " + model[imodel])

    imodel = 0
    pc = ax_new[0, 1].pcolormesh((1 / Wl), latpos, np.squeeze(Fb1[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 1].set_xlabel("Wavelength [km]")
    ax_new[0, 1].set_xlim([50, 420])
    ax_new[0, 1].invert_xaxis()
    ax_new[0, 1].set_xticks([100, 200, 300, 400])
    ax_new[0, 1].grid(True, ls="--", alpha=0.3)
    ax_new[0, 1].set_axisbelow(False)
    ax_new[0, 1].set_ylim([-60, 60])
    ax_new[0, 1].set_title("(f) " + model[imodel])

    imodel = 1
    pc = ax_new[0, 2].pcolormesh((1 / Wl), latpos, np.squeeze(Fb1[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 2].set_xlim([50, 420])
    ax_new[0, 2].invert_xaxis()
    ax_new[0, 2].set_xticks([100, 200, 300, 400])
    ax_new[0, 2].grid(True, ls="--", alpha=0.3)
    ax_new[0, 2].set_axisbelow(False)
    ax_new[0, 2].set_ylim([-60, 60])
    ax_new[0, 2].set_xlabel("Wavelength [km]")
    ax_new[0, 2].set_title("(g) " + model[imodel])

    p_trio = ax_new[0, 0].get_position()
    cbar_ax = fig.add_axes([0.92, p_trio.y0, 0.01, p_trio.height])
    cbar = fig.colorbar(pc, cax=cbar_ax, orientation='vertical', fraction=0.03, extend='both')
    cbar.set_label(CUM_RATIO_CBAR)

    # wave-4 (author-approved): box-index colorbar, the same thin horizontal
    # bar + label as S2, right below the (a)-(d) scatter block -- placed
    # from the scatter geometry: y = row-1 axes bottom minus the x-label
    # extent and a ~6 pt clearance (text-layer verified); x spans the full
    # scatter block (both columns).
    p_row1_r = ax[1, 1].get_position()
    cax_box = fig.add_axes([p_row1.x0, p_row1.y0 - 0.077, p_row1_r.x1 - p_row1.x0, 0.01])
    cbar_box = fig.colorbar(sc0, cax=cax_box, orientation='horizontal', fraction=0.02, extend='both')
    cbar_box.set_label(BOX_INDEX_CBAR)

    save(fig, cfg, "scatter_global_cumration_modelSWOT2_V2_tidesv2_150-350")
    print(f"done ({cfg.reads} spectra reads)")


if __name__ == "__main__":
    main()
