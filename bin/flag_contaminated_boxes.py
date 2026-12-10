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

Flag rules (defaults, overridable; season-aware since 2026-12-10, per the
consortium decision of 2026-12-07 -- no recompute, flag-only, and flags may
differ between winter and summer):
    M1 (per season): R(model, box, season) > RATIO_THRESHOLD flags the
        (model, box, season) triple -- JFM and JAS evaluated separately.
        (Until 2026-12-10 the rule required BOTH seasons above threshold.)
    M2 (box-level, all models, winter flag): P_SWOT(winter) / P_SWOT(summer)
        < COLLAPSE_THRESHOLD band-averaged over the same window,
        hemisphere-aware winter (north: JFM; south: JAS).

Downstream use (author-approved 2026-12-10): the zonal band statistics of
paper Fig. 3 / S5 (scripts/figures/_meanlat_helpers.py) EXCLUDE flagged
boxes -- a box drops from a model's band if M1-flagged for that model in
either season, or if it is an M2 box (M2 is a winter flag, but the committed
SWOT-reference quirk makes SWOT-winter the denominator in BOTH figures, so
M2 boxes are excluded from both).  Spectra are NOT recomputed.

Output: markdown table (default data/qc_flagged_boxes.md) + machine-readable
data/qc_flagged_boxes.json (the single source of truth read by the figure
code) + stdout summary.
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
DEFAULT_JSON = REPO_ROOT / "data" / "qc_flagged_boxes.json"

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
    ap.add_argument("--json-out", type=Path, default=DEFAULT_JSON)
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

        # M1, per season (season-aware since 2026-12-10)
        m1 = {key: {"JFM": ratios[key]["JFM"] > args.ratio_threshold,
                   "JAS": ratios[key]["JAS"] > args.ratio_threshold}
              for key in MODELS}
        if any(any(f.values()) for f in m1.values()) or m2:
            rows.append(dict(box=box, lon_s=lon_s, lon_e=lon_e,
                            lat_s=lat_s, lat_e=lat_e,
                            m1=m1, collapse=collapse, m2=m2,
                            ratios=ratios))

    def fmt_lon(lo: float) -> str:
        return f"{lo:.0f}"

    lines = []
    lines.append("# QC: flagged boxes with contaminated along-track spectra")
    lines.append("")
    lines.append("Generated by `bin/flag_contaminated_boxes.py` -- single source of truth")
    lines.append("for the flagged-box lists quoted in the paper SI (Text S3). Regenerate with:")
    lines.append("`.venv/bin/python3 bin/flag_contaminated_boxes.py` (offline, from the figure cache).")
    lines.append("Machine-readable mirror (read by the Fig 3 / S5 band statistics): `qc_flagged_boxes.json`.")
    lines.append("")
    lines.append(f"Generated: {datetime.date.today().isoformat()} · cache: `{args.cache}`")
    lines.append("")
    lines.append(f"Metric: R = mean(P_model, {args.wl_min:.0f}<λ<{args.wl_max:.0f} km) / "
                 f"mean(P_SWOT, same window); each spectrum on its own grid; JFM and JAS separately.")
    lines.append(f"M1 rule (model flagged, per season): R > {args.ratio_threshold:g} in JFM or JAS --")
    lines.append("    the (model, box, season) triple is flagged separately per season (season-aware).")
    lines.append(f"M2 rule (box flagged for all models, winter): P_SWOT(winter)/P_SWOT(summer) < {args.collapse_threshold:.2f} "
                 f"over the same window (hemisphere-aware winter).")
    lines.append("")
    lines.append("Downstream use (consortium decision 2026-12-07; author-approved 2026-12-10):")
    lines.append("flagged boxes are EXCLUDED from the zonal band statistics of paper Fig. 3 / S5 --")
    lines.append("a box drops from a model's band if M1-flagged for that model in either season,")
    lines.append("or if it is an M2 box (M2 is a winter flag, but the committed SWOT-reference quirk")
    lines.append("makes SWOT-winter the denominator in BOTH figures, so M2 boxes are excluded from both).")
    lines.append("Spectra are not recomputed; the counts quoted in the SI come from the json.")
    lines.append("")
    lines.append("| box | lon (E) | lat | M1-flagged models (R JFM / R JAS) | SWOT winter/summer | mechanism |")
    lines.append("|---|---|---|---|---|---|")
    for r in rows:
        fl = []
        for k, f in r["m1"].items():
            if f["JFM"] and f["JAS"]:
                fl.append(f"{k} {r['ratios'][k]['JFM']:.1f}/{r['ratios'][k]['JAS']:.1f}")
            elif f["JFM"]:
                fl.append(f"{k} {r['ratios'][k]['JFM']:.1f} (JFM)")
            elif f["JAS"]:
                fl.append(f"{k} {r['ratios'][k]['JAS']:.1f} (JAS)")
        fl = "; ".join(fl) or "—"
        mech = []
        if any(any(f.values()) for f in r["m1"].values()):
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
    lines.append("- Season-awareness caveat: the austral-winter (JAS) M1 flags of the")
    lines.append("  non-tidal runs at/near the M2 boxes (e.g. GLO12V4, GLO36V1* in boxes")
    lines.append("  14-16, 21) partly reflect the same SWOT winter collapse through the")
    lines.append("  shared denominator rather than model-side tides; the exclusion outcome")
    lines.append("  is unchanged (those boxes are M2-flagged for all models anyway, except")
    lines.append("  box 16, winter-flagged only for GLO12V4).")

    args.out.write_text("\n".join(lines) + "\n")

    payload = {
        "generated": datetime.date.today().isoformat(),
        "cache": str(args.cache),
        "rules": {
            "wl_min_km": args.wl_min,
            "wl_max_km": args.wl_max,
            "ratio_threshold": args.ratio_threshold,
            "collapse_threshold": args.collapse_threshold,
            "m1": "R(model, box, season) > ratio_threshold, per season (season-aware)",
            "m2": ("P_SWOT(winter)/P_SWOT(summer) < collapse_threshold, "
                   "hemisphere-aware winter; box-level, all models"),
        },
        "downstream": ("Fig 3 / S5 band statistics exclude a box for a model if "
                       "M1-flagged in either season, or if it is an M2 box"),
        "flagged_boxes": {
            str(r["box"]): {
                "lon": [round(r["lon_s"], 1), round(r["lon_e"], 1)],
                "lat": [round(r["lat_s"], 1), round(r["lat_e"], 1)],
                "north": bool(north[r["box"]]),
                "collapse": round(r["collapse"], 4),
                "m2": bool(r["m2"]),
                "m1": {k: {"R_JFM": round(r["ratios"][k]["JFM"], 2),
                           "R_JAS": round(r["ratios"][k]["JAS"], 2),
                           "JFM": bool(f["JFM"]),
                           "JAS": bool(f["JAS"])}
                       for k, f in r["m1"].items() if f["JFM"] or f["JAS"]},
            }
            for r in rows
        },
    }
    args.json_out.write_text(json.dumps(payload, indent=1) + "\n")

    print(f"flagged boxes: {len(rows)} -> {args.out} + {args.json_out}")
    for r in rows:
        keys = ";".join(f"{k}:{'+'.join(s for s in ('JFM', 'JAS') if f[s])}"
                        for k, f in r["m1"].items() if f["JFM"] or f["JAS"]) or "-"
        print(f"  box {r['box']:3d} lon[{r['lon_s']:.0f},{r['lon_e']:.0f}] lat[{r['lat_s']:.0f},{r['lat_e']:.0f}]"
              f" m1=[{keys}] collapse={r['collapse']:.2f}")


if __name__ == "__main__":
    main()
