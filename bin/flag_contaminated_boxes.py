#!/usr/bin/env python3
"""Flag boxes whose along-track spectra are contaminated by non-mesoscale
signals, for the SWOT-OMIP seasonality paper (Figs. 3 and S5 context; SI
Text S3 is generated from this table).

Motivation (diagnosed 2026-12-02): the arithmetic mean of per-box
model/SWOT ratio spectra within a zonal band is dominated by single
pathological boxes.  Two mechanisms are identified:

M1 -- model-side tidal contamination: the tidal runs (LLC4320 and, more
     weakly, GLO36V1) carry barotropic tidal elevations at full amplitude
     once interpolated on the SWOT swaths, which dominates their spectra in
     boxes that intersect macrotidal marginal seas (Gulf of Alaska: Bristol
     Bay / Alaska Peninsula / lower Cook Inlet, where LLC4320 swath SSH
     reaches 8 m; and the macrotidal Antarctic shelf / ice-front band).

M2 -- observation-side winter ice masking: in ice-covered embayments (e.g.
     the southern Weddell Sea) KaRIn observations are masked by winter sea
     ice; the gap-filled SWOT spectra then underestimate the observed
     variance, inflating the ratio for ALL models.

Metric (canonical, one definition everywhere):
    R(model, box, season) = mean(P_model over 150 km < lambda < 350 km)
                            / mean(P_SWOT over the same window),
    each spectrum averaged on its own wavenumber grid; season in {JFM, JAS}
    for both model and SWOT.

Flag rules (defaults, overridable):
    M1: R(model, box, JFM) > RATIO_THRESHOLD  AND  R(model, box, JAS) > RATIO_THRESHOLD
    M2 (box-level, all models): P_SWOT(winter) / P_SWOT(summer) < COLLAPSE_THRESHOLD
        band-averaged over the same window, hemisphere-aware winter
        (north: JFM is winter; south: JAS is winter).

Output: markdown table (default data/qc_flagged_boxes.md) + stdout summary.
Offline by design: reads the local figure cache (figure_cache/GLOBALv2,
materialized by bin/prepare_figure_cache.py).  GEOMAR is not assessed (not
part of the meanlat figure chain).
"""

from __future__ import annotations

import argparse
import datetime
import json
from pathlib import Path

import numpy as np

REPO_ROOT = Path(__file__).resolve().parents[1]
GEOJSON = REPO_ROOT / "data" / "mostly_ocean_boxes_filtered.geojson"
DEFAULT_CACHE = REPO_ROOT / "figure_cache" / "GLOBALv2"
DEFAULT_OUT = REPO_ROOT / "data" / "qc_flagged_boxes.md"

MODELS = ["GLO12V4", "GLO36V1", "GLO36V1NOTIDE", "NOC12", "NOC025", "LLC4320"]
SEASONS = ["JFM", "JAS"]


def read_spectrum(cache: Path, key: str, box: int, season: str) -> dict:
    p = cache / key / f"Global_box_{box}_{season}_{key}.json"
    if not p.exists():
        raise FileNotFoundError(p)
    with open(p) as f:
        return json.load(f)


def band_mean(cache: Path, key: str, box: int, season: str,
              wl_min: float, wl_max: float) -> float:
    """Mean PSD over the wavelength window, on this spectrum's own grid."""
    d = read_spectrum(cache, key, box, season)
    freq = np.array(d["Frequency"])
    psd = np.array(d["Spectra"])
    wl = 1.0 / np.where(freq == 0, np.nan, freq)
    sel = (wl > wl_min) & (wl < wl_max)
    return float(np.mean(psd[sel]))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cache", type=Path, default=DEFAULT_CACHE)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--ratio-threshold", type=float, default=5.0)
    ap.add_argument("--collapse-threshold", type=float, default=1.0 / 3.0)
    ap.add_argument("--wl-min", type=float, default=150.0)
    ap.add_argument("--wl-max", type=float, default=350.0)
    args = ap.parse_args()

    with open(GEOJSON) as f:
        feats = json.load(f)["features"]

    north = {}
    for i, feat in enumerate(feats):
        lats = [c[1] for c in feat["geometry"]["coordinates"][0]]
        north[i] = sum(lats) / len(lats) >= 0

    rows = []
    for box in range(len(feats)):
        coords = feats[box]["geometry"]["coordinates"][0]
        lons = [c[0] for c in coords]
        lats = [c[1] for c in coords]
        lon_s, lon_e = min(lons), max(lons)
        lat_s, lat_e = min(lats), max(lats)

        swot_band = {ssn: band_mean(args.cache, "SWOT", box, ssn,
                                    args.wl_min, args.wl_max)
                     for ssn in SEASONS}

        ratios = {}
        for key in MODELS:
            ratios[key] = {ssn: band_mean(args.cache, key, box, ssn,
                                           args.wl_min, args.wl_max)
                           / swot_band[ssn]
                           for ssn in SEASONS}

        winter, summer = ("JFM", "JAS") if north[box] else ("JAS", "JFM")
        collapse = swot_band[winter] / swot_band[summer]
        m2 = collapse < args.collapse_threshold

        flagged = {key: r for key, r in ratios.items()
                   if r["JFM"] > args.ratio_threshold
                   and r["JAS"] > args.ratio_threshold}
        if flagged or m2:
            rows.append(dict(box=box, lon_s=lon_s, lon_e=lon_e,
                            lat_s=lat_s, lat_e=lat_e,
                            flagged=flagged, collapse=collapse, m2=m2,
                            ratios=ratios))

    def fmt_lon(lo: float) -> str:
        return f"{lo:.0f}"

    lines = []
    lines.append("# QC: flagged boxes with contaminated along-track spectra")
    lines.append("")
    lines.append("Generated by `bin/flag_contaminated_boxes.py` -- single source of truth")
    lines.append("for the flagged-box lists quoted in the paper SI (Text S3). Regenerate with:")
    lines.append("`.venv/bin/python3 bin/flag_contaminated_boxes.py` (offline, from the figure cache).")
    lines.append("")
    lines.append(f"Generated: {datetime.date.today().isoformat()} · cache: `{args.cache}`")
    lines.append("")
    lines.append(f"Metric: R = mean(P_model, {args.wl_min:.0f}<λ<{args.wl_max:.0f} km) / "
                 f"mean(P_SWOT, same window); each spectrum on its own grid; JFM and JAS separately.")
    lines.append(f"M1 rule (model flagged): R > {args.ratio_threshold:g} in BOTH seasons.")
    lines.append(f"M2 rule (box flagged for all models): P_SWOT(winter)/P_SWOT(summer) < {args.collapse_threshold:.2f} "
                 f"over the same window (hemisphere-aware winter).")
    lines.append("")
    lines.append("| box | lon (E) | lat | M1-flagged models (R JFM / R JAS) | SWOT winter/summer | mechanism |")
    lines.append("|---|---|---|---|---|---|")
    for r in rows:
        fl = "; ".join(f"{k} {v['JFM']:.1f}/{v['JAS']:.1f}"
                       for k, v in r["flagged"].items()) or "—"
        mech = []
        if r["flagged"]:
            mech.append("M1 model-side (macrotidal-shelf tides)")
        if r["m2"]:
            mech.append("M2 obs-side (winter ice masking)")
        lines.append(f"| {r['box']} | {fmt_lon(r['lon_s'])}–{fmt_lon(r['lon_e'])} | "
                     f"{r['lat_s']:.0f}–{r['lat_e']:.0f} | {fl} | {r['collapse']:.2f} | {' + '.join(mech) or '—'} |")
    m2_boxes = [r for r in rows if r["m2"]]
    if m2_boxes:
        lines.append("")
        lines.append("M2 detail -- winter (ice-season) model/SWOT ratios for all models, per M2 box:")
        for r in m2_boxes:
            winter = "JFM" if north[r["box"]] else "JAS"
            det = ", ".join(f"{key} {r['ratios'][key][winter]:.1f}" for key in MODELS)
            lines.append(f"- box {r['box']} ({r['lat_s']:.0f}–{r['lat_e']:.0f}, winter={winter}): {det}")
    lines.append("")
    lines.append("Mechanism notes (diagnosed 2026-12-02; details in the PR that added this file):")
    lines.append("- M1: the tidal runs carry barotropic tidal elevations at full amplitude on the")
    lines.append("  swaths; LLC4320 swath SSH reaches 8 m over the Bristol Bay / Alaska Peninsula /")
    lines.append("  Cook Inlet shelves (box 275) and meter-scale values along the Antarctic shelf")
    lines.append("  and ice fronts (boxes of the 60–70S band). Contamination is season-independent")
    lines.append("  and absent from GLO36V1NOTIDE.")
    lines.append("- M2: SWOT KaRIn observations masked by winter sea ice; gap-filled SWOT spectra")
    lines.append("  underestimate observed variance (southern Weddell Sea boxes).")

    args.out.write_text("\n".join(lines) + "\n")
    print(f"flagged boxes: {len(rows)} -> {args.out}")
    for r in rows:
        keys = ",".join(r["flagged"].keys()) or "-"
        print(f"  box {r['box']:3d} lon[{r['lon_s']:.0f},{r['lon_e']:.0f}] lat[{r['lat_s']:.0f},{r['lat_e']:.0f}]"
              f" m1=[{keys}] collapse={r['collapse']:.2f}")


if __name__ == "__main__":
    main()
