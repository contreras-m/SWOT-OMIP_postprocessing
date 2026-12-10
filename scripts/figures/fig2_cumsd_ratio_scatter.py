#!/usr/bin/env python3
"""Fig 2 -- global winter/summer spectral-ratio zonal sections (a-l) plus the
pooled winter/summer cumulative-spectra model-vs-SWOT scatters (m-v).

Paper reference: Figures/scatter_global_cumspectrum_modelSWOT2_V4_50-350.png.

2026-12-03 restructuring (author decision, meeting with Takaya & contreras-m):
Fig 2 KEEPS the zonal sections (a-l) and switches its scatter block from the
winter/summer ratio scatters to the CUMULATIVE-SPECTRA scatters of the former
Figure S2 -- the structure of the committed S2 b-k block: two rows (50-150 and
150-350 km) x five models (LLC4320, GLO36, GLO12, NOC12, NOC025), winter and
summer points POOLED per panel, one pooled R2 per panel. The box map (former
panel m) and the ratio scatters (former panels n-w) moved to the supplementary
Figure S2 (s2_boxmap_ratio_scatter.py). Point coloring is the box-center
latitude on the turbo colormap (author choice: a latitude colormap that does
not whiten near the equator), with one shared horizontal "Latitude" colorbar.

Sections (a-l): ported verbatim from the former version of this script
(notebook plot_cumpsd_ratio-scatter.ipynb cells 5, 7, 9, 12, 13; the
2026-11-29 transposed axis design -- latitude on the y axis, south at the
bottom, wavelength 50..420 km -- is retained unchanged). Scatter panels: the
cumulative-spectra panels of the retired stopgap s2_cumspectrum_winter_summer.py
(notebook plot_cumpsd_scatterplt_SI.ipynb cells 5, 9, 10) with the pooling of
the committed S2 figure (winter+summer points concatenated per panel, single
pooled R2) and the new latitude coloring.

Recorded deviations from those scripts (only these):
- the box-map panel and its cartopy stack, the ratio-scatter block and the
  season_spec-independent remap (ZW/ZS/ZWL/ZSL, computed-but-unused) are
  dropped here (map + ratio scatters live in s2_boxmap_ratio_scatter.py).
- the scatter panels pool winter and summer (concatenated point clouds, single
  pooled R2) matching the committed S2 b-k block, instead of the stopgap's
  season-separated groups; they keep the committed panels' axis semantics
  (x = model values with the shared "SWOT" x label, y = SWOT values labeled
  with the model name -- the notebook helpers' crossed label/data quirk,
  kept for fidelity with the committed figures; see the FIGURES.md note).
- point color = box-center latitude (geojson first-coordinate lat + 5 deg) on
  turbo, one shared horizontal "Latitude" colorbar; the band fig.text labels
  and all colorbars are placed from the axes geometry (get_position) of the
  explicit-margin gridspecs; the former plt.tight_layout calls are dropped
  (they belong to the old default-margin layout).
- scatter panel letters run (m)-(v); axis ranges 1e-7..1e-1 with the R2
  annotation at (1e-6, 1e-2) as in the cumulative-spectra helper.

2026-12-09 layout harmonization (author-approved): the R2 annotations render
as superscript mathtext and the dashed 1:1 lines span exactly the axis
limits; the two section colorbars are labeled distinctly ("Winter/summer
ratio" / "Std. of winter/summer ratio", killing the former trailing-space
duplicate label), the band labels use the shared figstyle size, the section
x axes read "Wavelength [km]", and the typography comes from src/figstyle.py
via rcParams.

Review-fix round (2026-12-09, author-approved): the section wavelength x
axes are inverted (wavelength decreasing with x, the PSD-panel convention
adopted paper-wide) and carry the same light dashed grid as the scatter
panels.

Wave-3 round (2026-12-10, author-approved): the two blocks swap -- the
SCATTERS are the top block (a)-(j) and the SECTIONS the bottom block
(k)-(v), so the model-vs-SWOT comparison is read before the zonal
statistics; the scatter panel titles now name the model ("(a) LLC4320",
as the section titles always did), and the two section colorbars span the
full row height (the same full-row-height fix as the S3 trio).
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
from figstyle import CMAP_RATIO, CUM_RATIO_CBAR, CUM_RATIO_STD_CBAR, FS
from _region_helpers import reader_from
from _cumsd_helpers import load_latindex, season_cum, season_spec


def plot_scatter_cumspectrum_pooled_lat(ax, xW, xS, yW, yS, latc, latmin, latmax,
                                        labelA, labelB, abc):
    from scipy.stats import linregress

    x_all = np.concatenate([np.squeeze(np.asarray(xW)), np.squeeze(np.asarray(xS))])
    y_all = np.concatenate([np.squeeze(np.asarray(yW)), np.squeeze(np.asarray(yS))])
    c_all = np.concatenate([np.asarray(latc), np.asarray(latc)])

    mask = (x_all > 0) & (y_all > 0)
    x_all = x_all[mask]
    y_all = y_all[mask]
    c_all = c_all[mask]

    slope, intercept, r_value, p_value, std_err = linregress(x_all, y_all)
    sc = ax.scatter(
        x_all,
        y_all,
        c=c_all,
        vmin=latmin,
        vmax=latmax,
        cmap="turbo",
        s=10,
        alpha=0.7
    )

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_title(abc)

    ax.plot([1e-7, 1e-1], [1e-7, 1e-1], "k--")

    ax.set_xlim(1e-7, 1e-1)
    ax.set_ylim(1e-7, 1e-1)
    ax.text(x=1e-6, y=1e-2, s=f"$R^2$ = {r_value:.3f}", weight="bold", fontsize=FS.annot)
    ax.grid(True, which="both", ls="--", alpha=0.3)
    ax.set_xlabel(labelA)
    ax.set_ylabel(labelB)

    return sc


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    add_arguments(ap)
    args = ap.parse_args()
    cfg = resolve(args)
    read = reader_from(cfg)

    boxesjson = _common.GEOJSON
    north_boxes, south_boxes = pf.position_boxes_northsouth(boxesjson)
    selected = pf.position_boxes(boxesjson)

    models = ["GLO12V4", "GLO36V1", "NOC12", "NOC025", "LLC4320", "SWOT"]

    R, F = season_spec(read, models, selected, 50, 500, north_boxes, south_boxes, 'JFM', 'JAS')

    psdsW, psdsS, freqJAS = season_cum(read, models, selected, 50, 150,
                                       north_boxes, south_boxes, 'JFM', 'JAS')

    psdsWL, psdsSL, freqJASL = season_cum(read, models, selected, 150, 350,
                                          north_boxes, south_boxes, 'JFM', 'JAS')

    latindex, latpos, data = load_latindex(_common.GEOJSON)

    latc = np.array([f["geometry"]["coordinates"][0][0][1]
                     for f in data["features"]]) + 5.0
    latmin = latc.min()
    latmax = latc.max()

    model = ["GLO12", "GLO36", "NOC12", "NOC025", "LLC4320", "SWOT"]
    letters = ["(a)", "(b)", "(c)", "(d)", "(e)", "(f)", "(g)", "(h)", "(i)", "(j)"]

    fig = plt.figure(figsize=(14, 13.5))

    # wave-3: scatters on TOP (a-j), sections BELOW (k-v); the Latitude
    # colorbar sits in the 0.45..0.55 gap between the blocks.
    gs_scatters = fig.add_gridspec(
        2, 5,
        hspace=0.4,
        wspace=0.4,
        left=0.08,
        right=0.99,
        top=0.97,
        bottom=0.55
    )

    ax = np.empty((2, 5), dtype=object)

    for i in range(2):
        for j in range(5):
            ax[i, j] = fig.add_subplot(gs_scatters[i, j])

    imodel = 4
    sc0 = plot_scatter_cumspectrum_pooled_lat(ax[0, 0], psdsW[:, imodel], psdsS[:, imodel], psdsW[:, 5], psdsS[:, 5],
                                              latc, latmin, latmax, " ", model[imodel], letters[0] + " " + model[imodel])
    imodel = 1
    sc1 = plot_scatter_cumspectrum_pooled_lat(ax[0, 1], psdsW[:, imodel], psdsS[:, imodel], psdsW[:, 5], psdsS[:, 5],
                                              latc, latmin, latmax, " ", model[imodel], letters[1] + " " + model[imodel])
    imodel = 0
    sc2 = plot_scatter_cumspectrum_pooled_lat(ax[0, 2], psdsW[:, imodel], psdsS[:, imodel], psdsW[:, 5], psdsS[:, 5],
                                              latc, latmin, latmax, " ", model[imodel], letters[2] + " " + model[imodel])
    imodel = 2
    sc3 = plot_scatter_cumspectrum_pooled_lat(ax[0, 3], psdsW[:, imodel], psdsS[:, imodel], psdsW[:, 5], psdsS[:, 5],
                                              latc, latmin, latmax, " ", model[imodel], letters[3] + " " + model[imodel])
    imodel = 3
    sc4 = plot_scatter_cumspectrum_pooled_lat(ax[0, 4], psdsW[:, imodel], psdsS[:, imodel], psdsW[:, 5], psdsS[:, 5],
                                              latc, latmin, latmax, " ", model[imodel], letters[4] + " " + model[imodel])

    imodel = 4
    sc0L = plot_scatter_cumspectrum_pooled_lat(ax[1, 0], psdsWL[:, imodel], psdsSL[:, imodel], psdsWL[:, 5], psdsSL[:, 5],
                                               latc, latmin, latmax, "SWOT", model[imodel], letters[5] + " " + model[imodel])
    imodel = 1
    sc1L = plot_scatter_cumspectrum_pooled_lat(ax[1, 1], psdsWL[:, imodel], psdsSL[:, imodel], psdsWL[:, 5], psdsSL[:, 5],
                                               latc, latmin, latmax, "SWOT", model[imodel], letters[6] + " " + model[imodel])
    imodel = 0
    sc2L = plot_scatter_cumspectrum_pooled_lat(ax[1, 2], psdsWL[:, imodel], psdsSL[:, imodel], psdsWL[:, 5], psdsSL[:, 5],
                                               latc, latmin, latmax, "SWOT", model[imodel], letters[7] + " " + model[imodel])
    imodel = 2
    sc3L = plot_scatter_cumspectrum_pooled_lat(ax[1, 3], psdsWL[:, imodel], psdsSL[:, imodel], psdsWL[:, 5], psdsSL[:, 5],
                                               latc, latmin, latmax, "SWOT", model[imodel], letters[8] + " " + model[imodel])
    imodel = 3
    sc4L = plot_scatter_cumspectrum_pooled_lat(ax[1, 4], psdsWL[:, imodel], psdsSL[:, imodel], psdsWL[:, 5], psdsSL[:, 5],
                                               latc, latmin, latmax, "SWOT", model[imodel], letters[9] + " " + model[imodel])

    p_row0 = ax[0, 0].get_position()
    p_row1 = ax[1, 0].get_position()

    fig.text(0.010, p_row0.y0 + 0.5 * p_row0.height, '50-150 km', ha='center', fontsize=FS.band, rotation=90, va='center')
    fig.text(0.010, p_row1.y0 + 0.5 * p_row1.height, '150-350 km', ha='center', fontsize=FS.band, rotation=90, va='center')

    # wave-3: y tuned against the vector layer (pdfplumber, 2026-12-10):
    # the bar top stays ~4 pt below the bottom scatter row's "SWOT" x-label
    # ink, and the "Latitude" label keeps ~15 pt clear of the (k)/(m)/(n)
    # section titles.
    cbar_ax = fig.add_axes([0.12, 0.50, .8, 0.01])
    cbar = fig.colorbar(sc0, cax=cbar_ax, orientation='horizontal', fraction=0.02, extend='both')
    cbar.set_label("Latitude")

    gs_sections = fig.add_gridspec(
        2, 6,
        hspace=0.5,
        wspace=0.5,
        left=0.07,
        right=0.90,
        top=0.44,
        bottom=0.03
    )

    ax_new = np.empty((2, 6), dtype=object)

    for i in range(2):
        for j in range(6):
            ax_new[i, j] = fig.add_subplot(gs_sections[i, j])

    F2 = F[models[0]]
    Wl = np.squeeze(F2[0])

    Fmean = np.zeros((len(Wl), len(latindex), len(models)))
    Fstd = np.zeros((len(Wl), len(latindex), len(models)))

    kmod = 0
    for imodel in models:
        RM = R[imodel]
        for i in range(len(latindex)):
            k = 0
            pos = latindex[i][0]

            F_interp = []

            for ilat in pos:
                F_interp.append(
                    np.interp(Wl, np.squeeze(F2[ilat]), np.squeeze(RM[ilat]))
                )
                k += 1
            F_interp = np.array(F_interp)
            Fmean[:, i, kmod] = np.mean(F_interp, axis=0)
            Fstd[:, i, kmod] = np.std(F_interp, axis=0)

        kmod = kmod + 1

    mymin = 1e1
    mymax = 1e-1
    norm = mcolors.LogNorm(vmin=mymin, vmax=mymax)
    imodel = 5
    pc = ax_new[0, 0].pcolormesh((1 / Wl), latpos, np.squeeze(Fmean[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 0].set_ylabel("Latitude")
    ax_new[0, 0].set_xlim([50, 420])
    ax_new[0, 0].set_ylim([-60, 60])
    ax_new[0, 0].set_title("(k) " + model[imodel])

    imodel = 4
    pc = ax_new[0, 1].pcolormesh((1 / Wl), latpos, np.squeeze(Fmean[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 1].set_xlim([50, 420])
    ax_new[0, 1].set_ylim([-60, 60])
    ax_new[0, 1].set_title("(l) " + model[imodel])

    imodel = 1
    pc = ax_new[0, 2].pcolormesh((1 / Wl), latpos, np.squeeze(Fmean[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 2].set_ylim([-60, 60])
    ax_new[0, 2].set_xlim([50, 420])
    ax_new[0, 2].set_title("(m) " + model[imodel])

    imodel = 0
    pc = ax_new[0, 3].pcolormesh((1 / Wl), latpos, np.squeeze(Fmean[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 3].set_xlim([50, 420])
    ax_new[0, 3].set_ylim([-60, 60])
    ax_new[0, 3].set_title("(n) " + model[imodel])

    imodel = 2
    pc = ax_new[0, 4].pcolormesh((1 / Wl), latpos, np.squeeze(Fmean[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 4].set_xlim([50, 420])
    ax_new[0, 4].set_ylim([-60, 60])
    ax_new[0, 4].set_title("(o) " + model[imodel])

    imodel = 3
    pc = ax_new[0, 5].pcolormesh((1 / Wl), latpos, np.squeeze(Fmean[:, :, imodel]).T, norm=norm, shading='nearest', cmap=CMAP_RATIO)
    ax_new[0, 5].set_xlim([50, 420])
    ax_new[0, 5].set_ylim([-60, 60])
    ax_new[0, 5].set_title("(p) " + model[imodel])

    p_top = ax_new[0, 0].get_position()
    cbar_ax = fig.add_axes([0.92, p_top.y0, .01, p_top.height])
    cbar = fig.colorbar(pc, cax=cbar_ax, orientation='vertical', fraction=0.02, extend='both')
    cbar.set_label(CUM_RATIO_CBAR)

    mymin = 0
    mymax = 2
    imodel = 5
    pc = ax_new[1, 0].pcolormesh((1 / Wl), latpos, np.squeeze(Fstd[:, :, imodel]).T, vmin=mymin, vmax=mymax, shading='nearest', cmap=CMAP_RATIO)
    ax_new[1, 0].set_ylabel("Latitude")
    ax_new[1, 0].set_xlabel("Wavelength [km]")
    ax_new[1, 0].set_xlim([50, 420])
    ax_new[1, 0].set_ylim([-60, 60])
    ax_new[1, 0].set_title("(q) " + model[imodel])

    imodel = 4
    pc = ax_new[1, 1].pcolormesh((1 / Wl), latpos, np.squeeze(Fstd[:, :, imodel]).T, vmin=mymin, vmax=mymax, shading='nearest', cmap=CMAP_RATIO)
    ax_new[1, 1].set_xlabel("Wavelength [km]")
    ax_new[1, 1].set_xlim([50, 420])
    ax_new[1, 1].set_ylim([-60, 60])
    ax_new[1, 1].set_title("(r) " + model[imodel])

    imodel = 1
    pc = ax_new[1, 2].pcolormesh((1 / Wl), latpos, np.squeeze(Fstd[:, :, imodel]).T, vmin=mymin, vmax=mymax, shading='nearest', cmap=CMAP_RATIO)
    ax_new[1, 2].set_xlabel("Wavelength [km]")
    ax_new[1, 2].set_ylim([-60, 60])
    ax_new[1, 2].set_xlim([50, 420])
    ax_new[1, 2].set_title("(s) " + model[imodel])

    imodel = 0
    pc = ax_new[1, 3].pcolormesh((1 / Wl), latpos, np.squeeze(Fstd[:, :, imodel]).T, vmin=mymin, vmax=mymax, shading='nearest', cmap=CMAP_RATIO)
    ax_new[1, 3].set_xlabel("Wavelength [km]")
    ax_new[1, 3].set_xlim([50, 420])
    ax_new[1, 3].set_ylim([-60, 60])
    ax_new[1, 3].set_title("(t) " + model[imodel])

    imodel = 2
    pc = ax_new[1, 4].pcolormesh((1 / Wl), latpos, np.squeeze(Fstd[:, :, imodel]).T, vmin=mymin, vmax=mymax, shading='nearest', cmap=CMAP_RATIO)
    ax_new[1, 4].set_xlim([50, 420])
    ax_new[1, 4].set_ylim([-60, 60])
    ax_new[1, 4].set_xlabel("Wavelength [km]")
    ax_new[1, 4].set_title("(u) " + model[imodel])

    imodel = 3
    pc = ax_new[1, 5].pcolormesh((1 / Wl), latpos, np.squeeze(Fstd[:, :, imodel]).T, vmin=mymin, vmax=mymax, shading='nearest', cmap=CMAP_RATIO)
    ax_new[1, 5].set_xlabel("Wavelength [km]")
    ax_new[1, 5].set_xlim([50, 420])
    ax_new[1, 5].set_ylim([-60, 60])
    ax_new[1, 5].set_title("(v) " + model[imodel])

    p_bottom = ax_new[1, 0].get_position()
    cbar_ax = fig.add_axes([0.92, p_bottom.y0, .01, p_bottom.height])
    cbar = fig.colorbar(pc, cax=cbar_ax, orientation='vertical', fraction=0.02, extend='both')
    cbar.set_label(CUM_RATIO_STD_CBAR)

    for row in range(2):
        for col in range(6):
            ax_new[row, col].set_xticks([100, 200, 300, 400])
            ax_new[row, col].invert_xaxis()
            ax_new[row, col].grid(True, ls="--", alpha=0.3)
            ax_new[row, col].set_axisbelow(False)

    save(fig, cfg, "scatter_global_cumspectrum_modelSWOT2_V4_50-350")
    print(f"done ({cfg.reads} spectra reads)")


if __name__ == "__main__":
    main()
