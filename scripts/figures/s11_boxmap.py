#!/usr/bin/env python3
"""Figure S11 -- the 10x10 box map with index numbers.

Paper reference: Figures_SI/boxmap_index_numbers.png.

Wave-3 round (2026-12-10, author-approved): the box map that lived as
panel (a) of Figure S2 (s2_boxmap_ratio_scatter.py, formerly the panel-m
map of Fig 2 before the 2026-12-03 restructuring) becomes its own
supplementary figure -- a definitions map at the end of the SI, referenced
by the S2/S3 scatter captions and the Fig 2 caption. Panel content is
ported verbatim from the S2 script: the global 10x10 boxes with red
0-based index numbers (figstyle.FS.index); the 0-based index keys the
"Box index" point coloring of the S2/S3 scatters.
"""

import argparse
import json

import _common
from _common import add_arguments, resolve, save

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import cartopy.crs as ccrs
import cartopy.feature as cfeature
from shapely.geometry import shape

from figstyle import FS


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    add_arguments(ap)
    args = ap.parse_args()
    cfg = resolve(args)

    with open(_common.GEOJSON) as f:
        data = json.load(f)

    fig = plt.figure(figsize=(14, 5.5))

    ax_big = fig.add_subplot(
        fig.add_gridspec(1, 1, left=0.06, right=0.98, top=0.95, bottom=0.05)[0],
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

    ax_big.set_title("10°×10° Boxes with Index Numbers",
                     fontsize=FS.title, fontweight="bold")

    save(fig, cfg, "boxmap_index_numbers")
    print("done (0 spectra reads)")


if __name__ == "__main__":
    main()
