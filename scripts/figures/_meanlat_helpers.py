#!/usr/bin/env python3
"""Faithful port of the meanlat notebook's model/SWOT ratio chain
(notebook/plotscale_ratioSWOT_meanlat_V3.ipynb cell 6), used by
fig3_meanlat_winter.py and s5_meanlat_summer.py.

Source chain inside src/cum_sp_onl_season_v3.py: cell 6 calls ratio_model,
whose per-box reads go through read_season(month, box, ...) in models order
for both seasons. That structure is kept; only the reads move to the
figure-script plumbing (deviations recorded here and in the two scripts).

Committed quirks of the chain that are kept EXACTLY (they shape the paper
figures; flagged for the record, not fixed):
- the SWOT reference branch ignores the season argument: psdsS is spec_s1
  in north boxes and spec_s2 in south boxes for BOTH winter and summer,
  so the "summer" ratio is model-summer / SWOT-winter;
- F[imod] stores the month1 (JFM) filtered frequency grid for every box,
  including southern boxes whose ratio value comes from month2 spectra
  (the stored spectra share one wavenumber grid, so the notebook's later
  np.interp against these JFM grids is consistent);
- imodelref is hard-coded models.index("SWOT") regardless of modelref.

plot_meanlat (added 2026-12-09, layout-harmonization round) is the shared
figure body of fig3_meanlat_winter.py and s5_meanlat_summer.py: the two
notebook figure cells (12 winter / 13 summer) were near-identical scripts,
so a change to one now propagates to the twin. It keeps the notebook
computation verbatim (incl. the MEDIAN band statistic, 2026-12-02) and
carries the author-approved harmonization: ONE shared labeled colorbar
(figstyle.MEANLAT_CBAR) instead of six unlabeled per-panel ones, a small
"Rossby radius" legend on panel (a), and "Wavelength [km]" axis units.

Review-fix round (2026-12-09, author-approved): the wavelength x axis is
inverted (wavelength decreasing with x, the plot_psd/PSD-panel convention
adopted paper-wide), carries the shared section tick set [100, 200, 300,
400] km and the same light dashed grid as the Fig 2 sections; the shared
colorbar becomes the S4/S6-style manual thin full-height cax at the right
edge (fig.add_axes([0.92, 0.1, 0.01, 0.8]) + extend='both') instead of the
space-stealing per-axes colorbar.
"""

from __future__ import annotations

import json

import numpy as np

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

import xarray as xr

import position_function as pf
from figstyle import CMAP_RATIO, MEANLAT_CBAR
from _common import GEOJSON, rossby_file, save


def ratio_model(read, models, selected, wlmin, wlmax, north_boxes, south_boxes,
                month1, month2, season, modelref):
    R = {imod: [] for imod in models if imod != modelref}
    F = {imod: [] for imod in models if imod != modelref}
    for i, poly in enumerate(selected):

        box = i

        spectrum_s1, freq_s1 = [], []
        spectrum_s2, freq_s2 = [], []

        for imod in models:
            data = read(imod, box, month1)
            spectrum_s1.append(data["Spectra"])
            freq_s1.append(data["Frequency"])
        for imod in models:
            data = read(imod, box, month2)
            spectrum_s2.append(data["Spectra"])
            freq_s2.append(data["Frequency"])

        imodelref = models.index("SWOT")
        freq = np.array(freq_s1[imodelref])
        wavelength = 1.0 / freq

        poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))[0]

        spec_s1 = np.array(spectrum_s1[imodelref])[poswl]
        spec_s2 = np.array(spectrum_s2[imodelref])[poswl]
        freq_filtered = freq[poswl]

        if season == "winter":
            if box in north_boxes:
                psdsS = spec_s1
            elif box in south_boxes:
                psdsS = spec_s2
            else:
                continue
        elif season == "summer":
            if box in north_boxes:
                psdsS = spec_s1
            elif box in south_boxes:
                psdsS = spec_s2
            else:
                continue

        for imodel, imod in enumerate(models):
            if imod == modelref:
                continue
            freq = np.array(freq_s1[imodel])
            wavelength = 1.0 / freq

            poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))[0]

            spec_s1 = np.array(spectrum_s1[imodel])[poswl]
            spec_s2 = np.array(spectrum_s2[imodel])[poswl]
            freq_filtered = freq[poswl]

            if season == "winter":
                if box in north_boxes:
                    psds = spec_s1
                elif box in south_boxes:
                    psds = spec_s2
                else:
                    continue
            elif season == "summer":
                if box in north_boxes:
                    psds = spec_s2
                elif box in south_boxes:
                    psds = spec_s1
                else:
                    continue

            Z = psds / psdsS

            R[imod].append(Z)
            F[imod].append(freq_filtered)

    return R, F


def plot_meanlat(read, cfg, season, stem):
    """The shared Fig 3 / S5 body (notebook cells 4, 6, 8, 10 + figure cell
    12/13): boxes, per-box model/SWOT ratios, Rossby radius, latitude bins,
    zonal-median panels, shared labeled colorbar, save under <stem>."""
    north_boxes, south_boxes = pf.position_boxes_northsouth(GEOJSON)
    selected = pf.position_boxes(GEOJSON)

    models = ["GLO12V4", "GLO36V1", "GLO36V1NOTIDE", "NOC12", "NOC025", "LLC4320", "SWOT"]
    wmin = 50
    wmax = 500
    R, F = ratio_model(read, models, selected, wmin, wmax, north_boxes,
                       south_boxes, "JFM", "JAS", season, "SWOT")

    rf = rossby_file()
    print(f"Rossby radius file: {rf}")
    dng = xr.open_dataset(rf)
    c1 = dng['c1'][:].data
    latR = dng['lat'][:].data
    dng.close()

    omega = 7.292e-5
    f = 2 * omega * np.sin(np.deg2rad(latR))

    RoR = np.nanmean(c1 / f, axis=0) / 1000

    poslatR = np.where((latR >= -3) & (latR <= 3))
    RoR[poslatR] = np.nan

    with open(GEOJSON) as fj:
        data = json.load(fj)

    latboxes = []
    latpos = np.arange(-70, 61, 10)

    for i, feature in enumerate(data["features"]):
        coords = feature["geometry"]["coordinates"][0]
        first_lat = coords[0][1]
        latboxes.append(first_lat)

    latindex = []
    for i in latpos:
        latindex.append(np.where(latboxes == i))

    print(latindex[0])

    modelslabel = ["GLO12", "GLO36", "GLO36-DETIDED", "NOC12", "NOC025", "LLC4320"]
    models = ["GLO12V4", "GLO36V1", "GLO36V1NOTIDE", "NOC12", "NOC025", "LLC4320"]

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
            Fmean[:, i, kmod] = np.median(F_interp, axis=0)
            Fstd[:, i, kmod] = np.std(F_interp, axis=0)

        kmod = kmod + 1

    mymin = 1e2
    mymax = 1e-2
    norm = mcolors.LogNorm(vmin=mymin, vmax=mymax)

    fig, ax = plt.subplots(3, 2, figsize=(12, 12))

    for p, imodel in enumerate([5, 2, 1, 0, 3, 4]):
        r, c = divmod(p, 2)
        pc = ax[r, c].pcolormesh(1 / Wl, latpos, np.squeeze(Fmean[:, :, imodel]).T,
                                 norm=norm, shading='nearest', cmap=CMAP_RATIO)
        ax[r, c].plot(np.abs(RoR), latR, color='y')
        ax[r, c].set_ylabel("Latitude")
        ax[r, c].set_ylim([-60, 60])
        ax[r, c].set_xlim([50, np.nanmax(1 / Wl)])
        ax[r, c].invert_xaxis()
        ax[r, c].set_xticks([100, 200, 300, 400])
        ax[r, c].grid(True, ls="--", alpha=0.3)
        ax[r, c].set_axisbelow(False)
        ax[r, c].set_title(f"({chr(ord('a') + p)}) " + modelslabel[imodel])
        if r == 2:
            ax[r, c].set_xlabel("Wavelength [km]")

    ax[0, 0].legend(handles=[Line2D([0], [0], color='y', lw=2, label="Rossby radius")],
                    loc="upper right", framealpha=0.8)

    cbar_ax = fig.add_axes([0.92, 0.1, 0.01, 0.8])
    cbar = fig.colorbar(pc, cax=cbar_ax, orientation='vertical', fraction=0.03, extend='both')
    cbar.set_label(MEANLAT_CBAR)

    save(fig, cfg, stem)
    print(f"done ({cfg.reads} spectra reads)")
