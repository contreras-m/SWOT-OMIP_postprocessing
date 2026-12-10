#!/usr/bin/env python3
"""Faithful ports of the region notebooks' local cells (AG + GS variants).

Sources:
- notebook/region_plot_spectr_noonl_AG-Copy1-IMPR.ipynb cells 4-6
- notebook/region_plot_spectr_noonl_GS-Copy1-IMPR.ipynb cells 4-6

Recorded deviations from the notebook code (only these):
- the notebook's `read_json_local(folder, filename)` reads are replaced by
  the injected `read(key, box, season, year=None)` (from _common.read_spectrum
  via a small closure); offline cache by default, anonymous DIVE with
  --online. GEOMAR keeps its per-year and year-less read pattern.
- plot_psd(..., savefig=...): the notebooks pass savefig=True with
  filename="globa_JFM.png" (the AG/GS cell code), which re-saves that PNG to
  the cwd after every inset plot. This is NOT layout-neutral: each mid-loop
  savefig renders the figure, which settles the cartopy map axes'
  aspect/extent state, and every inset plot placed after the first lands
  displaced without it (found while porting s10_natl_detided.py on
  2026-11-24: the verbatim notebook cell 8 vs the savefig=False variant
  scores corr 1.000 against that port, but only corr ~0.24 against the
  committed notebook render). Both variants therefore keep savefig=True and
  redirect the litter filename into a per-process scratch dir
  (_savefig_scratch, cleaned at exit) -- layout-identical, tree-clean.
- GS variant only (found while porting s10_natl_detided.py, 2026-11-24):
  the legend call inside plot_boxspectrum_gs now passes bba_leg=(-3, 1)
  exactly as the GS notebook cell 5 does; it had initially been ported
  with the AG variant's (4.5, 2), which relocates the inset legend. The
  notebook defs' dead `max_horizontal_gridsize = [0,0,0]` assignment is
  not carried.

- author-approved changes (contreras-m, 2026-11-25), intentional deviations
  from the committed notebooks:
  * GEOMAR is an explicit 3-year average in the map insets: per-year reads
    for both seasons, ratio of the 3-yr means. The notebook read an
    undocumented year-less file for season 2 (the cache stand-ins were
    3-yr means, so season 2 is numerically unchanged) while season 1 used
    only the last (2023) spectrum in the ratio; the paper text already
    states GEOMAR is the 3-year average.
  * the `if (i != 14) and (i != 15)` box skip in load_spectrum is removed
    (contreras-m confirmed it was a leftover bug guard; no-op for the
    Agulhas region boxes either way).

Everything else -- iteration order, the 50-600 km log-log clipping, the
hemisphere-dependent ratio (north: JFM/JAS, south: JAS/JFM), the
load_spectrum per-year GEOMAR accumulation and the region-mean
interpolation -- is kept EXACTLY as in the committed notebooks.

Style harmonization (2026-12-09, author-approved): fonts/sizes come from
src/figstyle.py (map title 12 bold; gridline labels 9), both variants share
one inset size (figstyle.INSET_SIZE) and one inset wavelength-tick set
(figstyle.INSET_WAVELENGTH_TICKS, formerly [50, 250, 100, 500]), and the
inset plot_psd calls pass inset=True (tick labels 7). The main panels
(Fig 1 b-c, S1) keep both bands.

Review-fix round (2026-12-09, author-approved): the insets show BOTH tick
bands again (xtick_show=True; the first harmonization pass had dropped the
bottom wavenumber band, which the author found "bizarre") -- the shared
inset size drops 0.08 -> 0.065 so the bottom digits clear the next row's
wavelength band (S10 text layer: band gap 1.3 pt at 0.07, ~5.6 pt at
0.065; 0.08 overprinted by 8 pt). Figure data, iteration order and
legend anchors are unchanged.

Wave-3 round (2026-12-10, author-approved): the inset size is per variant
again -- AG (Fig 1c) back to 0.08 (the author found the 0.065 insets "a bit
small"; the Agulhas map's ~124 pt inset row pitch leaves ~22 pt of band
clearance at 0.08), GS (S10) keeps 0.065 (its ~96 pt pitch was the binding
constraint of the review-fix measurement). The AG map moves to the BOTTOM
of Fig 1 (panel c, rect [0.15, 0.05, 0.7, 0.45]) under the two spectra
panels; the GS variant is unchanged.

Wave-5 round (2026-12-10, author-approved): the AG map rect rises
y0 0.05 -> 0.105 -- the wave-3 layout left ~69 pt of blank band between
the spectra panels' x labels and the "(c)" title, the rows move ~52 pt
closer (final band ~17 pt, text-layer verified). SWOT is drawn at the
FOREFRONT of the map insets (zorder 10 after each inset plot_psd) -- the
psds list order, and with it the legend order (wave-4: SWOT first), is
untouched; only the visual stacking changes. The GS variant is
unchanged (its model list already draws SWOT last).
"""

from __future__ import annotations

import atexit
import shutil
import tempfile
from pathlib import Path

import numpy as np

from figstyle import FS, INSET_SIZE_AG, INSET_SIZE_GS, INSET_WAVELENGTH_TICKS
import plot_psd1Xglobal1 as pp2X


def reader_from(cfg):
    """The read(key, box, season, year=None) used by the ported functions."""
    from _common import read_spectrum

    return lambda key, box, season, year=None: read_spectrum(cfg, key, box, season, year)


_SCRATCH = None


def _savefig_scratch() -> str:
    """Filename for the notebooks' mid-loop plot_psd savefig calls.

    The notebooks re-save "globa_JFM.png" to the cwd after every inset plot;
    that render pass settles the cartopy map state (see the module docstring),
    so savefig=True is kept -- but the litter goes to a per-process scratch
    dir, removed at interpreter exit."""
    global _SCRATCH
    if _SCRATCH is None:
        _SCRATCH = tempfile.mkdtemp(prefix="swotomip_psd_scratch_")
        atexit.register(shutil.rmtree, _SCRATCH, ignore_errors=True)
    return str(Path(_SCRATCH) / "globa_JFM.png")


# ---------------------------------------------------------------- AG variant


def _swot_on_top(ax):
    """Wave-5 (author-approved): SWOT drawn at the forefront of the map
    insets (zorder 10) instead of at the back (it is first in the psds
    list). The list order -- and with it the legend order (wave-4: SWOT
    first) -- is untouched; only the visual stacking changes."""
    for ln in ax.get_lines():
        if ln.get_label() == "SWOT":
            ln.set_zorder(10)


def plot_boxspectrum(fig, region_boxes, models, modellabel, cds, selected,
                     region_name, north_boxes, south_boxes, colors, lsts,
                     read, box_legend=0):
    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    import matplotlib.pyplot as plt

    # Wave-3 (2026-12-10, author-approved): the map sits at the BOTTOM of
    # Fig 1 (panel c; the two spectra panels a/b moved above it). fig1 is
    # the only caller of the AG variant.
    # Wave-5 (2026-12-10, author-approved): y0 0.05 -> 0.105 -- closes the
    # over-large gap to the spectra panels above (~69 pt of blank band
    # measured on the wave-4 PDF; final band ~17 pt).
    ax = fig.add_axes([0.15, 0.105, 0.7, 0.45], projection=ccrs.PlateCarree())
    ax.set_extent([cds[0] - 2, cds[1] + 2, cds[2] - 2, cds[3] + 2], crs=ccrs.PlateCarree())
    gl = ax.gridlines(
        crs=ccrs.PlateCarree(),
        draw_labels=True,
        linewidth=2,
        color='gray',
        alpha=0.5,
        linestyle='--'
    )
    gl.top_labels = False
    gl.right_labels = False
    gl.xlabel_style = {'size': FS.tick}
    gl.ylabel_style = {'size': FS.tick}
    gl.xlines = False
    gl.ylines = False
    ax.set_title(region_name, fontsize=FS.title, fontweight="bold", color="black")
    ax.add_feature(cfeature.LAND, zorder=10, facecolor="lightgray")
    ax.add_feature(cfeature.COASTLINE)

    ibox = 0
    for ir in region_boxes:
        box = region_boxes[ibox]
        poly = selected[ir]

        lon_min, lat_min, lon_max, lat_max = poly.bounds
        lon_c = 0.5 * (lon_min + lon_max) - 2
        lat_c = 0.5 * (lat_min + lat_max) - 2

        x_fig, y_fig = ax.transData.transform(
            ccrs.PlateCarree().transform_point(lon_c, lat_c, ccrs.PlateCarree())
        )
        x_fig, y_fig = fig.transFigure.inverted().transform((x_fig, y_fig))
        w, h = INSET_SIZE_AG, INSET_SIZE_AG

        wlmin = 50
        wlmax = 600
        inset_ax = fig.add_axes([x_fig, y_fig, w, h])
        season1 = "JFM"
        Ra = []
        freqJFM = []
        season2 = "JAS"
        freqJAS = []
        for imod in models:
            if imod != "GEOMAR":
                data = read(imod, box, season1)
                freqJFM0 = np.array(data["Frequency"])
                spectrumJFM0 = np.array(data["Spectra"])
                wavelength = 1 / np.array(freqJFM0)
                poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))
                freqJFM.append(freqJFM0[poswl[0]])

                data = read(imod, box, season2)
                freqJAS0 = np.array(data["Frequency"])
                spectrumJAS0 = np.array(data["Spectra"])
                wavelength = 1 / np.array(freqJAS0)
                poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))
                freqJAS.append(freqJAS0[poswl[0]])

                if box in north_boxes:
                    Ra.append(spectrumJFM0[poswl[0]] / spectrumJAS0[poswl[0]])
                elif box in south_boxes:
                    Ra.append(spectrumJAS0[poswl[0]] / spectrumJFM0[poswl[0]])
            elif imod == "GEOMAR":
                # GEOMAR: explicit 3-year average (contreras-m decision,
                # 2026-11-25) -- previously season 2 read an undocumented
                # year-less file (cache stand-ins were 3-yr means) while
                # season 1 used only the last (2023) spectrum in the ratio.
                # See module docstring.
                freqJFM0 = None
                specs_JFM, specs_JAS = [], []
                for yr in range(2021, 2024):
                    data = read(imod, box, season1, year=yr)
                    freqJFM0 = np.array(data["Frequency"])
                    spectrumJFM0 = np.array(data["Spectra"])
                    wavelength = 1 / np.array(freqJFM0)
                    poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))
                    data = read(imod, box, season2, year=yr)
                    freqJAS0 = np.array(data["Frequency"])
                    poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))
                    spectrumJAS0 = np.array(data["Spectra"])
                    specs_JFM.append(spectrumJFM0)
                    specs_JAS.append(spectrumJAS0)
                kyr = len(specs_JFM)
                freqJFM.append(freqJFM0[poswl[0]])
                freqJAS.append(freqJAS0[poswl[0]])
                spectrumJFMs = np.mean(specs_JFM, axis=0)
                spectrumJASs = np.mean(specs_JAS, axis=0)
                if box in north_boxes:
                    Ra.append(spectrumJFMs[poswl[0]] / spectrumJASs[poswl[0]])
                elif box in south_boxes:
                    Ra.append(spectrumJASs[poswl[0]] / spectrumJFMs[poswl[0]])

        if ibox == box_legend:
            pp2X.plot_psd(inset_ax, np.squeeze(np.array(freqJAS)).T, psds=Ra, unit="m2",
                          psd_labels=modellabel,
                          legend=True, bba_leg=(4.5, 2), colors=colors, lsts=lsts,
                          xtick_show=True, ytick_show=True, xlabel_upper=False,
                          xlabel_lower=False,
                          wavelength_ticks=INSET_WAVELENGTH_TICKS,
                          ylabel=False, savefig=True, filename=_savefig_scratch(),
                          plot_transparent=False, slope=False,
                          scaleX='log', scaleY='log', inset=True)
        else:
            pp2X.plot_psd(inset_ax, np.squeeze(np.array(freqJAS)).T, psds=Ra, unit="m2",
                          psd_labels=modellabel,
                          legend=False, colors=colors, lsts=lsts,
                          xtick_show=True, ytick_show=True, xlabel_upper=False,
                          xlabel_lower=False,
                          wavelength_ticks=INSET_WAVELENGTH_TICKS,
                          ylabel=False, savefig=True, filename=_savefig_scratch(),
                          plot_transparent=False, slope=False,
                          scaleX='log', scaleY='log', inset=True)
        ibox = ibox + 1
        plt.axhline(y=1, color='gray', linestyle='--')
        inset_ax.set_ylim([1e-1, 1e1])
        _swot_on_top(inset_ax)
    ax.set_extent([cds[0] - 2, cds[1] + 2, cds[2] - 2, cds[3] + 2], crs=ccrs.PlateCarree())
    return


def load_spectrum(read, region_boxes, models, season1, season2, Wl):
    box = 0
    psdsW = np.zeros((len(region_boxes), len(models)))
    psdsS = np.zeros((len(region_boxes), len(models)))

    FbS = np.zeros((len(Wl), len(models)))  # Mean spectrum over the region in summer
    FbW = np.zeros((len(Wl), len(models)))  # Mean spectrum over the region in winter
    aFbS = np.zeros((3, len(Wl)))
    aFbW = np.zeros((3, len(Wl)))

    km = 0
    for imod in models:
        ki = 0
        for i in (region_boxes):
            season = season1
            spectrumJFM = []
            freqJFM = []
            # Plot spectrum JFM
            if imod != "GEOMAR":
                data = read(imod, i, season)
                spectrumJFM.append(data["Spectra"])
                freqJFM.append(data["Frequency"])
                FbW[:, km] = FbW[:, km] + np.interp(1 / Wl, np.array(data["Frequency"]),
                                                    np.array(data["Spectra"]))
            elif imod == "GEOMAR":
                kyr = 0
                for yr in range(2021, 2024):
                    spectrumJFM = []
                    freqJFM = []
                    data = read(imod, i, season, year=yr)
                    spectrumJFM.append(data["Spectra"])
                    freqJFM.append(data["Frequency"])
                    aFbW[kyr, :] = aFbW[kyr, :] + np.interp(1 / Wl, np.array(data["Frequency"]),
                                                            np.array(data["Spectra"]))
                    kyr = kyr + 1
                FbW[:, km] = np.nanmean(aFbW, axis=0)
                FbWy = np.nanstd(aFbW, axis=0)

            season = season2
            spectrumJAS = []
            freqJAS = []
            # Plot spectrum JAS
            if imod != "GEOMAR":
                data = read(imod, i, season)
                spectrumJAS.append(data["Spectra"])
                freqJAS.append(data["Frequency"])
                FbS[:, km] = FbS[:, km] + np.interp(1 / Wl, np.array(data["Frequency"]),
                                                    np.array(data["Spectra"]))
            elif imod == "GEOMAR":
                kyr = 0
                for yr in range(2021, 2024):
                    spectrumJAS = []
                    freqJAS = []
                    data = read(imod, i, season, year=yr)
                    spectrumJAS.append(data["Spectra"])
                    freqJAS.append(data["Frequency"])
                    aFbS[kyr, :] = aFbS[kyr, :] + np.interp(1 / Wl, np.array(data["Frequency"]),
                                                            np.array(data["Spectra"]))
                    kyr = kyr + 1
                FbS[:, km] = np.nanmean(aFbS, axis=0)
            ki = ki + 1
        km = km + 1

    FbS = FbS / len(region_boxes)
    FbW = FbW / len(region_boxes)
    aFbW = aFbW / len(region_boxes)
    aFbS = aFbS / len(region_boxes)
    return FbS, FbW, aFbS, aFbW


# ---------------------------------------------------------------- GS variant


def plot_boxspectrum_gs(fig, region_boxes, models, modellabel, cds, selected,
                        region_name, north_boxes, south_boxes, colors, lsts,
                        read, box_legend=0):
    """The GS notebook's map variant: map axes [0.1, 0.1, 0.7, 0.7], inset 0.065
    (figstyle.INSET_SIZE_GS; the AG variant keeps the larger wave-3 size)."""
    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    import matplotlib.pyplot as plt

    ax = fig.add_axes([0.1, 0.1, 0.7, 0.7], projection=ccrs.PlateCarree())
    ax.set_extent([cds[0] - 2, cds[1] + 2, cds[2] - 2, cds[3] + 2], crs=ccrs.PlateCarree())
    gl = ax.gridlines(
        crs=ccrs.PlateCarree(),
        draw_labels=True,
        linewidth=2,
        color='gray',
        alpha=0.5,
        linestyle='--'
    )
    gl.top_labels = False
    gl.right_labels = False
    gl.xlabel_style = {'size': FS.tick}
    gl.ylabel_style = {'size': FS.tick}
    gl.xlines = False
    gl.ylines = False
    ax.set_title(region_name, fontsize=FS.title, fontweight="bold", color="black")
    ax.add_feature(cfeature.LAND, zorder=10, facecolor="lightgray")
    ax.add_feature(cfeature.COASTLINE)

    ibox = 0
    for ir in region_boxes:
        box = region_boxes[ibox]
        poly = selected[ir]

        lon_min, lat_min, lon_max, lat_max = poly.bounds
        lon_c = 0.5 * (lon_min + lon_max) - 2
        lat_c = 0.5 * (lat_min + lat_max) - 2

        x_fig, y_fig = ax.transData.transform(
            ccrs.PlateCarree().transform_point(lon_c, lat_c, ccrs.PlateCarree())
        )
        x_fig, y_fig = fig.transFigure.inverted().transform((x_fig, y_fig))
        w, h = INSET_SIZE_GS, INSET_SIZE_GS

        wlmin = 50
        wlmax = 600
        inset_ax = fig.add_axes([x_fig, y_fig, w, h])
        season1 = "JFM"
        Ra = []
        freqJFM = []
        season2 = "JAS"
        freqJAS = []
        for imod in models:
            if imod != "GEOMAR":
                data = read(imod, box, season1)
                freqJFM0 = np.array(data["Frequency"])
                spectrumJFM0 = np.array(data["Spectra"])
                wavelength = 1 / np.array(freqJFM0)
                poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))
                freqJFM.append(freqJFM0[poswl[0]])

                data = read(imod, box, season2)
                freqJAS0 = np.array(data["Frequency"])
                spectrumJAS0 = np.array(data["Spectra"])
                wavelength = 1 / np.array(freqJAS0)
                poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))
                freqJAS.append(freqJAS0[poswl[0]])

                if box in north_boxes:
                    Ra.append(spectrumJFM0[poswl[0]] / spectrumJAS0[poswl[0]])
                elif box in south_boxes:
                    Ra.append(spectrumJAS0[poswl[0]] / spectrumJFM0[poswl[0]])
            elif imod == "GEOMAR":
                # GEOMAR: explicit 3-year average (contreras-m decision,
                # 2026-11-25) -- previously season 2 read an undocumented
                # year-less file (cache stand-ins were 3-yr means) while
                # season 1 used only the last (2023) spectrum in the ratio.
                # See module docstring.
                freqJFM0 = None
                specs_JFM, specs_JAS = [], []
                for yr in range(2021, 2024):
                    data = read(imod, box, season1, year=yr)
                    freqJFM0 = np.array(data["Frequency"])
                    spectrumJFM0 = np.array(data["Spectra"])
                    wavelength = 1 / np.array(freqJFM0)
                    poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))
                    data = read(imod, box, season2, year=yr)
                    freqJAS0 = np.array(data["Frequency"])
                    poswl = np.where((wavelength > wlmin) & (wavelength < wlmax))
                    spectrumJAS0 = np.array(data["Spectra"])
                    specs_JFM.append(spectrumJFM0)
                    specs_JAS.append(spectrumJAS0)
                kyr = len(specs_JFM)
                freqJFM.append(freqJFM0[poswl[0]])
                freqJAS.append(freqJAS0[poswl[0]])
                spectrumJFMs = np.mean(specs_JFM, axis=0)
                spectrumJASs = np.mean(specs_JAS, axis=0)
                if box in north_boxes:
                    Ra.append(spectrumJFMs[poswl[0]] / spectrumJASs[poswl[0]])
                elif box in south_boxes:
                    Ra.append(spectrumJASs[poswl[0]] / spectrumJFMs[poswl[0]])

        if ibox == box_legend:
            pp2X.plot_psd(inset_ax, np.squeeze(np.array(freqJAS)).T, psds=Ra, unit="m2",
                          psd_labels=modellabel,
                          legend=True, bba_leg=(-3, 1), colors=colors, lsts=lsts,
                          xtick_show=True, ytick_show=True, xlabel_upper=False,
                          xlabel_lower=False,
                          wavelength_ticks=INSET_WAVELENGTH_TICKS,
                          ylabel=False, savefig=True, filename=_savefig_scratch(),
                          plot_transparent=False, slope=False,
                          scaleX='log', scaleY='log', inset=True)
        else:
            pp2X.plot_psd(inset_ax, np.squeeze(np.array(freqJAS)).T, psds=Ra, unit="m2",
                          psd_labels=modellabel,
                          legend=False, colors=colors, lsts=lsts,
                          xtick_show=True, ytick_show=True, xlabel_upper=False,
                          xlabel_lower=False,
                          wavelength_ticks=INSET_WAVELENGTH_TICKS,
                          ylabel=False, savefig=True, filename=_savefig_scratch(),
                          plot_transparent=False, slope=False,
                          scaleX='log', scaleY='log', inset=True)
        ibox = ibox + 1
        plt.axhline(y=1, color='gray', linestyle='--')
        inset_ax.set_ylim([1e-1, 1e1])
    ax.set_extent([cds[0] - 2, cds[1] + 2, cds[2] - 2, cds[3] + 2], crs=ccrs.PlateCarree())
    return
