# FIGURES.md — the paper figures, their scripts, and the workflow

Every paper figure of `2026_swot-omip-paper-seasonality` (4 main + 11 SI) is
produced by a **parameterized script** in `scripts/figures/` — the
producer-of-record. The notebooks stay as reader-facing exploration; the
scripts are the canonical, minimal, reproducible path (offline spectra cache
by default, `--online` for anonymous DIVE reads).

Conventions (locked 2026-11-24): scripts save **PNG (300 dpi) + PDF** with
`bbox_inches="tight"` — the in-code replacement of the manual finishing the
committed paper figures carried (`*_patched.pdf` / `*_labeled.pdf`). No
manual finishing anywhere; acceptance is visual (contact sheets) plus this
manifest.

Style (locked 2026-12-09, layout-harmonization round; palette updated in the
2026-12-10 wave-4 round): one shared style
module, **`src/figstyle.py`**, is the single source of truth for the
paper-wide typography (DejaVu Sans; panel titles 12 bold, axis labels 10,
ticks 9, inset ticks 7, legend 9, band labels 12, annotations 9 bold), the
canonical model color/linestyle map used by every line plot (Fig 1,
Fig 4 g/h, S10: the full Okabe-Ito colorblind-safe set, all curves SOLID —
GLO36 and GLO36-DETIDED share one green, solid vs dashed), the shared
colorbar label texts, and the map-inset geometry. It is applied on
`_common` import and read by the vendored `src/plot_psd1Xglobal1.py`, so a
change there propagates to every figure on the next regeneration. When the
widetrax swap (PR #3) retires the vendored plotter, carry these constants
upstream with it.

## Manifest

| Figure | Paper repo file (tex-referenced) | Producer script | Notebook source (cells) | Status |
|---|---|---|---|---|
| Fig 1 | `Figures/agulhas_modelsswot.png` | `fig1_agulhas.py` | `region_plot_spectr_noonl_AG-Copy1-IMPR` (10) | ready — 2026-12-10 wave-3: spectra (a)/(b) on the top row, map at the bottom (c); SWOT curve thicker; AG insets 0.08 again (author-approved); 2026-12-10 wave-4: legend order SWOT, GEOMAR, then globals in Fig 2's order; Okabe-Ito palette, all curves solid (author-approved); 2026-12-10 wave-5: rows closer (map y0 0.105; band 69->17 pt), SWOT at the forefront everywhere (zorder 10; author-approved) |
| Fig 2 | `Figures/scatter_global_cumspectrum_modelSWOT2_V4_50-350.png` | `fig2_cumsd_ratio_scatter.py` | `plot_cumpsd_ratio-scatter` (5,7,9,12,13) + `plot_cumpsd_scatterplt_SI` (5,9,10) | ready — 2026-12-03 redesign: scatter block switched to pooled cumulative spectra (former S2 content) with latitude/turbo coloring; map + ratio scatters moved to S2 (author-approved); 2026-12-10 wave-3: scatters on TOP (a-j, titled by model), sections below (k-v), full-height section colorbars (author-approved) |
| Fig 3 | `Figures/meanlatratio_modelsswot_winter_v2.pdf` | `fig3_meanlat_winter.py` | `plotscale_ratioSWOT_meanlat_V3` (4,6,8,10,12) | ready (needs `data/Rossby_radius.nc`) — 2026-12-02: band statistic mean→median (contaminated boxes would dominate the arithmetic mean; see `data/qc_flagged_boxes.md`, author-approved); 2026-12-10: flagged boxes EXCLUDED from the band statistics (season-aware flags from `data/qc_flagged_boxes.json`; consortium decision 2026-12-07, author-approved) |
| Fig 4 | `Figures/winterslope_season_zonalaverage_V2_50-150.png` | `fig4_winterslope_zonal.py` | `plot_slope_onl_v3+tides` (4,5,7,9,12) | ready — 2026-11-29 redesign: (g)/(h) transposed, latitude on y (author-approved; matches Vergara et al. 2019); 2026-12-10 wave-3: viridis_r (small slopes = yellow), taller (g)/(h), one shared bottom legend, thicker SWOT (author-approved); 2026-12-10 wave-4: legend moved up + reordered (SWOT first, DETIDED after GLO36), (g)/(h) x-labels = "Spectral slope (winter/summer)", Okabe-Ito palette (author-approved) |
| S1 | `Figures_SI/agulhas_spectrum_geomarperyear.png` | `s1_agulhas_geomar_peryear.py` | AG notebook (11) | ready — 2026-12-10 wave-3 BUG FIX: "Mean" was GLO12 (notebook cell 11 plots column 0 of the 7-model list), now the GEOMAR 3-yr mean drawn on top (author-approved; see NOTES) |
| S2 | `Figures_SI/boxmap_cumratio_scatter_modelSWOT2_150-350.png` | `s2_boxmap_ratio_scatter.py` | `plot_cumpsd_ratio-scatter` (5,7,9,10,12,13) | ready — 2026-12-03 redesign: box map (a) + ratio scatters (b)-(k) relocated from Fig 2 (author-approved); 2026-12-10 wave-3: map split out to S11, scatters relettered (a)-(j) (author-approved) |
| S3 | `Figures_SI/scatter_global_cumration_modelSWOT2_V2_tidesv2_150-350.png` | `s3_cumsd_ratio_tides.py` | `plot_cumpsd_ratio-scatter` (5,7,12,15,16,17) | ready — 2026-11-29 redesign: sections transposed (latitude on y) + panel letters fixed to match the caption (author-approved); 2026-12-10 wave-4: box-index colorbar added below (a)-(d) (author-approved); figure 12x8.4, outer hspace 0.58 |
| S4 | `Figures_SI/cumspectrumratio_model_50-150.pdf` | `s4_cumratio_map.py` | `plot_cumratio_map` (contreras-m upload 9886daf: cells 4,6,8,10) | ready — caption updated to (a-f) in the paper repo (2026-11-25) |
| S5 | `Figures_SI/meanlatratio_modelsswot_summer_v2.pdf` | `s5_meanlat_summer.py` | plotscale (4,6,8,10,13) | ready (Rossby) — 2026-12-02: band statistic mean→median; 2026-12-10: flagged boxes EXCLUDED (see Fig 3 row, `data/qc_flagged_boxes.json`) |
| S6 | `Figures_SI/ratioslope_season_model_50-150.pdf` | `s6_ratioslope.py` | slope notebook (4,5,7,9,11,13) | ready |
| S7 | `Figures_SI/std_slope_season_model_winter_50-150.pdf` | `s7_std_slope_winter.py` | slope notebook (4,5,7,9,15) | ready — 2026-12-10 wave-3: cividis (figstyle.CMAP_STD), distinct from the slope maps' viridis_r (author-approved) |
| S8 | `Figures_SI/slope_season_model_summer_50-150.pdf` | `s8_slope_summer.py` | slope notebook (4,5,7,9,16) | ready — 2026-12-10 wave-3: viridis_r (small slopes = yellow; author-approved) |
| S9 | `Figures_SI/std_slope_season_model_summer_50-150.pdf` | `s9_std_slope_summer.py` | slope notebook (4,5,7,9,17) | ready — 2026-12-10 wave-3: cividis (figstyle.CMAP_STD; author-approved) |
| S10 | `Figures_SI/NATL_modelsswot_detided.png` | `s10_natl_detided.py` | `region_plot_spectr_noonl_GS-Copy1-IMPR` (8, helpers 4-6) | ready — 2026-12-10 wave-4: GLO36 green solid vs GLO36-DETIDED green dashed (the palette swap; author-approved) |
| S11 | `Figures_SI/boxmap_index_numbers.png` | `s11_boxmap.py` | `plot_cumpsd_ratio-scatter` map panel (via S2; standalone since 2026-12-10) | ready — wave-3 split from S2 panel (a) (author-approved); the box-index definitions map |

Also produced by the slope notebook but not referenced by the paper (removed
from the paper repo in the 2026-11-24 tidy): `slope_season_model_winter_50-150`
(slope notebook cell 14). Easy to revive as a script if ever wanted.

## Workflow

```bash
# 1. one-time: materialize the offline cache (~50 MB, idempotent)
.venv/bin/python3 bin/prepare_figure_cache.py --regions agulhas,natl,global

# 2. produce a figure (offline cache; --online reads DIVE anonymously)
.venv/bin/python3 scripts/figures/fig1_agulhas.py

# 3. score + contact sheets against the paper repo + audit runs
.venv/bin/python3 bin/compare_figures.py figure_runs/<ts> --out <any-dir>
#    (script outputs from figures_out/ are picked up automatically)

# 4. after visual approval: copy into the paper repo + commit there
.venv/bin/python3 bin/sync_figure_to_paper.py Fig1
cd ../2026_swot-omip-paper-seasonality && git add -A && git commit  # message is printed by the sync helper
```

Scripts write both `<stem>.png` and `<stem>.pdf` under `figures_out/`
(gitignored). `sync_figure_to_paper.py` copies **only the tex-referenced
file** into the paper repo (the sibling format stays here) so the paper repo
does not accumulate unreferenced files again.

## Scoring notes

`bin/compare_figures.py` scores are crop-tolerant structural triage, NOT
acceptance: the committed paper figures carry undocumented manual finishing,
so even a faithful reproduction lands in the "drifts" band. The contact
sheets (1500 px, `pdftoppm -r 200`) are the acceptance artifact.

Script-output scores vs the committed references
(`figure_runs/scriptmatrix-20261125-fixes/`, post the 2026-11-25 fixes --
explicit GEOMAR 3-yr means + latindex unskip): Fig1 0.821, Fig2 0.968
("similar"), Fig3 0.852, Fig4 0.872, S1 0.847, S3 0.879, **S4 0.829**,
S5 0.844, S6 0.826, S7 0.806, S8 0.711, S9 0.838, S10 0.726 — every script
matches or exceeds what the committed notebooks' own renders score against
the same references, which is the fidelity check that matters pre-approval.
Notably the latindex fix *improved* Fig2 (0.965->0.968) and S3 (0.875->0.879):
the committed figures were evidently generated with the skip already fixed,
which matches contreras-m's recollection ("I thought I had fixed it") --
the fix just never made it back into the committed notebook cells.
(S2's old stopgap script and its committed reference are retired by the
2026-12-03 restructure -- the reference was the wrong-notebook artifact
carrying the pre-fix 280-box convention; see the NOTES.)

The 2026-11-29 axis redesigns (Fig2/S3 sections transposed so latitude is
the y axis, S3 panel letters fixed; Fig 4 (g)/(h) transposed the same way)
and the 2026-12-03 Fig2/S2 restructure (scatter blocks swapped between the
two figures, new latitude/turbo scatter coloring) intentionally diverge
from the committed references, so the pre-redesign scores above no longer
apply as the fidelity metric for these figures — each redesign passed
subagent inspection + author approval instead, and the untouched parts are
provably unchanged (Fig2/S3: identical R2 sets pre/post transposition,
verified from the PDF text of both generations; Fig 4: maps (a)-(f)
pixel-identical to the pre-redesign output; the 2026-12-03 relocation
reproduces every ratio-scatter R2 exactly and the sections block verbatim).

## NOTES — quirks resolved / kept (paper-impacting items for contreras-m)

- **Wave-5 round — DONE (2026-12-10, author-approved)**: fifth wave, fixing
  the author's 2 comments on the wave-4 Fig 1. (1) The rows move closer: the
  AG map rect y0 0.05 -> 0.105 (the wave-3 layout left ~69 pt of blank band
  between the spectra panels' x-labels and the "(c)" title, measured on
  the PDF text layer; final band 17.1 pt, figure ~52 pt shorter). (2) SWOT
  at the forefront: zorder 10 lifted in the (c) map insets
  (`_region_helpers._swot_on_top`) AND in the (a)/(b) spectra panels
  (`_thicken_swot` now also sets zorder) — the psds draw order, and with it
  the wave-4 legend order (SWOT first), is untouched; the GS/S10 variant is
  unaffected (its model list already draws SWOT last). No paper-text
  changes (the caption is silent on spacing/stacking). Verification:
  pytest 29; gap probe 17.1 pt; word-overlap sweep 0; OCR checklist PASS
  x6 (black-on-top at crossings in 7 insets + (a)/(b), legend order,
  bottom-edge labels unclipped); contact sheets
  `figure_runs/wave5-20261210/` (Fig1 "different" — both changes visible;
  untouched figures near-identical).

- **Wave-4 round — DONE (2026-12-10, author-approved)**: fourth wave,
  fixing the author's 6 comments on the wave-3 figures. (1) Fig 1 legend
  order: SWOT, GEOMAR, then the global models in Fig 2's order — done by
  reordering the script's `models` list (self-consistent through
  load_spectrum + model_style). (2) Fig 4 legend moved up (bbox 0.0 ->
  0.07; the wave-3 spot left ~70 pt of dead figure below it; final gap to
  the (g)/(h) x-labels 17.5 pt, text-layer verified) and (3) reordered
  SWOT, LLC4320, GLO36, GLO36-DETIDED, GLO12, NOC12, NOC025 via a
  handles-only permutation (plotted curves keep the load_slope_maps column
  order). (4) Fig 4 (g)/(h) x-labels switch to the colorbar wording
  "Spectral slope (winter/summer)". (5) S3 gains the S2-style horizontal
  "Box index" colorbar below the (a)-(d) scatter block — the first
  placement (hspace 0.38) clipped the "SWOT" x-labels and overprinted the
  "(f) GLO36" title (pdfplumber-measured), fixed by growing the figure to
  12x8.4 and hspace 0.58 (final clearances 6.1 pt / 12.9 pt, verified).
  (6) Model palette: full Okabe-Ito, colorblind-safe, ALL curves solid
  (GLO12 blue #0072B2, GLO36 green #009E73, GLO36-DETIDED same green
  DASHED, NOC12 yellow #F0E442, NOC025 sky #56B4E9, LLC4320 reddish
  purple #CC79A7, GEOMAR orange #E69F00, SWOT black) — the tides/DA/free
  linestyle coding is retired; the red curves are gone (Fig 1/4/S10
  re-rendered; Fig 3/S5 have no model curves). OCR checklist PASS x4
  (legend orders, solid/dashed pair readability, no red/lime pixels,
  colorbar geometry); word-overlap sweep 0 on all four PDFs; contact
  sheets `figure_runs/wave4-20261210/` (S10 scores "near-identical" —
  threshold artifact: the changed curves are a tiny pixel fraction of the
  map; the palette swap was pixel-verified by the OCR agent).

- **Wave-3 round — DONE (2026-12-10, author-approved)**: third wave, fixing
  the author's 14 review comments on the review-fix figures. (1) Fig1: the
  spectra panels move to the top row — (a) Annual mean, (b) Winter/Summer
  ratio — and the map becomes the bottom panel (c); the SWOT curve is drawn
  thicker than the models in (a)/(b) (figstyle.SWOT_LW = 3.0 vs base 2.0);
  the Agulhas map insets go back to 0.08 (figstyle.INSET_SIZE_AG; the
  author found 0.065 "a bit small" — S10/GS keeps 0.065, its row pitch is
  the binding constraint). (2) Fig2: the SCATTERS are the top block (a)-(j)
  — with model names in the titles now — and the SECTIONS the bottom block
  (k)-(v); the two section colorbars span the full row height; the Latitude
  colorbar sits in the block gap, its position tuned against the vector
  layer (pdfplumber: bar top 4.4 pt below the bottom row's "SWOT" x-label
  ink, label 13 pt clear of the (k)/(m)/(n) titles; the first attempt
  overlapped the labels, the second the titles — three renders to converge).
  (3) Fig4: CMAP_SLOPE = viridis_r (small slopes = yellow), (g)/(h) taller
  (gridspec height_ratios [1,1,1,1.3]), the two per-panel legends replaced
  by ONE figure-level legend below the pair, SWOT lw 2.5 vs 1.5, hspace
  0.3 -> 0.42 (the taller bottom row had brought the map titles within
  0.2 pt of the row-above's gridline labels; probe-verified 0 pairs after).
  (4) The STD twins S7/S9 get their own perceptually-uniform colormap
  (figstyle.CMAP_STD = cividis, via a new plot_fig cmap param) so they
  cannot be confused with the slope maps — the author's comment listed S7
  with the slope maps, but S7 is Std-of-slope; grouping by quantity was
  the approved reading. (5) **S1 BUG FIX (the round's headline)**: the
  "Mean" curve inherited from notebook cell 11 was GLO12, not the GEOMAR
  3-year mean — cell 11 reuses cell 10's 7-key model list but plots column
  0; GEOMAR is column 5. This is exactly the author's "the mean is always
  below each year at fine scales" observation (GLO12 sits below GEOMAR at
  fine scales); the "season pollution" hypothesis was numerically excluded
  first (each panel's mean reads only that panel's season; the GEOMAR mean
  weaves between the years at every grid point — verified in-figure after
  the fix, with the Mean drawn on top: the interannual spread is
  sub-linewidth, so the notebook's draw order hid the mean completely).
  The committed notebook carries the same bug — contreras-m notified via
  PR #13. (6) S2: the box map (former panel a) becomes the standalone
  Figure S11 (`s11_boxmap.py`); S2 keeps the 10 ratio scatters, relettered
  (a)-(j), colorbar below the block. Verification: pytest 29 green; vector/
  text-layer probes (fig2 colorbar geometry, fig4 0 collision pairs); S1
  numeric assert (mean = GEOMAR-only value 5.098e-4 at 50 km, weaves
  between years); OCR subagent checklist PASS on all 9 regenerated figures
  (colormaps confirmed by pixel-profile matching: cividis for S7/S9,
  viridis_r for S8); contact sheets `figure_runs/wave3-20261210/`.
  Paper: figures + captions + refs synced (fig:agulhas a->c/b->a/c->b,
  fig:cumspect d-f->n-p/j-l->t-v/g-i->q-s/m--v->a--j, S2i->S2h, S2a->S11,
  new S11 block in si_template_2019.tex).
- **Review-fix round — DONE (2026-12-09, author-approved)**: second wave of
  the harmonization, fixing the author's review comments on the regenerated
  figures. (1) ONE wavelength-axis convention paper-wide: the heatmaps
  (Fig2 a-l, Fig3/S5, S3 e-g) are inverted so wavelength DEcreases with x
  everywhere (the PSD-panel convention), with the shared section tick set
  [100, 200, 300, 400] km and the light dashed grid also used by the
  scatters. (2) Fig1 restructured from four panels to three: (a) map,
  (b) ANNUAL-MEAN spectrum (equal-weight mean of the four seasonal means;
  two extra load_spectrum calls) and (c) winter/summer ratio (former panel
  d) with plain-float y ticks (1/3, 1/2, 1, 2, 3; no 10^n offsets, minor
  labels suppressed) and ylim [1/3, 3]; (b)/(c) are identical axes boxes
  (author request: same aspect ratio). (3) Map insets (Fig1a/S10) show BOTH
  tick bands again (xtick_show=True) at INSET_SIZE 0.065 (S10 text layer:
  band gap 4.2 pt at 0.065, vs 1.3 pt at 0.07 and -8 pt at 0.08). (4)
  Fig3/S5 colorbar is the S4/S6-style thin full-height cax ([0.92, 0.1,
  0.01, 0.8]) instead of the space-stealing per-axes bar. (5) Fig4 a-f and
  S7/S8/S9 render as pcolormesh + viridis (figstyle.CMAP_SLOPE; formerly
  contourf + hsv rainbow), value ranges and integer ticks unchanged;
  colormaps centralized in figstyle (CMAP_RATIO = seismic for the ratio
  maps). (6) S1 year colors are colorblind-safe Okabe-Ito
  (figstyle.S1_YEAR_COLORS: black/blue/orange/green; formerly the
  brown-gold family). (7) S3: "Wavelength [km]" xlabel on all three trio
  panels and a manual thin right-edge cax placed from the trio geometry
  (the former colorbar stole space from the trio row, making the bottom
  row narrower than the scatter rows). Verification: pytest 29 green;
  text-layer probes (S10 band gap 4.2 pt; remaining bbox intersections
  are pdftotext line-box padding, cross-checked against the committed
  wave-1 PDFs); OCR subagent checklist PASS on all 11 regenerated figures;
  contact sheets `figure_runs/review-fix-20261209/`. Paper: figures +
  captions synced; Fig1 caption rewritten (annual mean + ratio panels),
  main-text Fig-1 discussion re-pointed (slopes -> (b), seasonality ->
  (c)), S1/S10 captions updated.
- **Layout harmonization — DONE (2026-12-09, author-approved)**: all 14
  figures regenerated through `src/figstyle.py` (see Conventions). Beyond
  the typography and the model-color unification (GLO36 dashed /
  GLO36-DETIDED lime solid across Fig1/Fig4 g-h/S10; captions updated), the
  round fixed the text defects the OCR audit found: PSD unit label "m2" +
  stray "$" -> "m$^2$" (Fig1/S1); "R2" -> "R²" (Fig2/S2/S3); the
  wrong-season colorbar labels on S8/S9 ("winter" -> "summer", the fix
  contreras-m had offered); Fig4's colorbar mislabel ("Ratio ..." on slope
  maps -> "Spectral slope (winter)"); S4/S6 colorbar wording + integer box
  counts (no trailing ".0"); S1's duplicated/colliding tick labels; S3's
  (c)/(d)-title vs (a)/(b)-tick collision and the trio titles now using
  display names ("GLO36"/"GLO36-DETIDED", not the raw keys); band labels
  vertically centered in Fig2/S2/S3. Structural changes: Fig3/S5 are true
  twins now (shared `_meanlat_helpers.plot_meanlat`, ONE shared labeled
  colorbar "Model / SWOT ratio", a Rossby-radius legend in (a)); S4 renders
  through the shared `_slope_helpers.plot_fig2v` (same code as S6, its
  duplicated local map helper deleted); Fig4 (g) carries the same legend
  as (h) (9 pt, compact handles); the tiny map insets (Fig1a/S10) share
  one size and tick design (superseded by the review-fix round above:
  both bands shown at 0.065).
  Verification: subagent OCR audit (font sizes measured from the PDF text
  layers; checklist PASS on all 14) + text-layer collision probes (0
  overlapping label pairs) + contact sheets
  (`figure_runs/harmonization-20261209/`). S6's identical (a)=(c) box
  counts (116/166) were verified to be a genuine data coincidence, not a
  copy-paste bug.
- **Fig 2 / S3 axis redesign — DONE (2026-11-29, author-approved)**: the
  zonal sections in both figures are transposed so that latitude is the
  y axis (south at the bottom, -60..60) and wavelength the x axis
  (50-420 km, explicit ticks 100-400); the scatter panels are untouched.
  S3's panel letters are fixed to match its caption — scatters (a)-(d),
  zonal-mean trio (e)/(f)/(g); the duplicate "(e)" is gone and the
  letter-spacing quirk with it. This closes the S3 lettering items on
  contreras-m's fix list.
- **Fig 4 (g)/(h) axis redesign — DONE (2026-11-29, author-approved)**: the
  two zonal-average slope panels are transposed to the same convention —
  latitude on the y axis (south at the bottom, -70..60, explicit ticks
  every 20 degrees; matplotlib auto-thinning otherwise drops to
  -50/0/50), slope value on the x axis (1..8), and the 2/4/6 reference
  lines become vertical (values kept at 2/4/6 per author choice). This
  matches the Vergara et al. 2019 zonal-average convention (their Figs.
  5d/7e: latitude vertical, slope horizontal, reference values as
  vertical lines — they mark SQG 11/3 and QG 5). Maps (a)-(f), curves,
  legend and titles are unchanged; the caption already describes (g,h)
  and needs no tex change.

- **S2 layout — RESOLVED (contreras-m, 2026-11-25) → SUPERSEDED by the
  2026-12-03 restructure**: the committed SI file (map + colorbar + a single
  2x5 scatter block) was produced from the wrong notebook; its layout was an
  accident, not a design. The merged-Fig2+S2 proposal (append the S2
  scatterplots to the bottom of Fig 2) was superseded by the 2026-11-30/12-03
  meeting decisions — see the restructure note below; the stopgap
  caption-literal script (`s2_cumspectrum_winter_summer.py`) is retired.
- **Fig 2 / S2 restructure — DONE (2026-12-03, author-approved; meeting with
  Takaya & contreras-m)**: Fig 2 KEEPS the zonal sections (a)-(l) and
  switches its scatter block from the winter/summer ratio scatters to the
  CUMULATIVE-SPECTRA scatters of the former S2 — the committed S2 b-k
  structure: two rows (50-150 / 150-350 km) x five models, winter and summer
  points POOLED per panel, one pooled R2 per panel, letters (m)-(v). Point
  color = box-center latitude on turbo (author choice: a latitude colormap
  that does not whiten near the equator), one shared horizontal "Latitude"
  colorbar. The box map (former Fig 2 m) and the ratio scatters (former
  panels n-w) form the new S2 (`s2_boxmap_ratio_scatter.py`, map (a) +
  scatters (b)-(k), same skeleton as the old committed S2). R2 forensics:
  the pooled R2 reproduce the committed S2 b-k values exactly for
  150-350 km; for 50-150 km LLC4320/GLO36/GLO12 read 0.007/0.658/0.686 vs
  the committed 0.030/0.656/0.685 — the committed values reproduce exactly
  when geojson features 14/15 are dropped, i.e. the committed figure carried
  the pre-fix 280-box (latindex skip) convention; the new figure uses the
  current fixed 282-box convention, and the relocated ratio scatters
  reproduce the former Fig 2 n-w R2 values exactly.
- **Scatter axis-label/data crossing — pre-existing notebook quirk (kept
  for fidelity)**: the notebook scatter helpers put the MODEL values on the
  x axis while labeling it "SWOT", and the SWOT values on the y axis labeled
  with the model name. It affects the ratio scatters (former Fig 2 n-w, now
  S2 b-k), S3's scatters, and the committed S2; R2 values are unaffected
  (symmetric in x/y). The new Fig 2 pooled panels replicate the committed
  orientation. Fixing it everywhere (one-line data swap in
  plot_spectral_scatter + a Fig2/S2/S3 regen) is a separate decision for
  contreras-m.
- **S4 caption — RESOLVED (2026-11-25)**: the committed caption said
  "(a-e)" but the producer (`plot_cumratio_map.ipynb`, contreras-m upload
  9886daf, ported to `s4_cumratio_map.py`) makes 6 panels, (a) SWOT ->
  (f) NOC025 — the paper repo caption now reads (a-f) (sync round 1,
  paper commit cc917c1).
- **GEOMAR year-less reads — RESOLVED (contreras-m, 2026-11-25)**: the
  intended design is the **3-year average**; the scripts now read per-year
  files and average explicitly (season 2 numerically unchanged -- the
  cache stand-ins were 3-yr means; season 1 in the map insets moves from
  the last-year-only quirk to the 3-yr mean, matching the paper text).
  The year-less stand-ins remain in the cache only so the still-unpatched
  notebooks keep running; they become removable once contreras-m's notebook
  fix lands (`figure_cache/GLOBALv2/GEOMAR/_yearless_provenance.md`).
- **latindex 14/15 skip — FIXED in the scripts (contreras-m confirmed the
  bug, 2026-11-25)**: the guard is removed from the ported helpers (and the
  no-op guard from load_spectrum); notebook patches follow on her schedule.
  The fix *improved* Fig2/S3 scores vs the committed figures (see above).
- **S8/S9 colorbars say "winter"** on summer figures (notebook verbatim) —
  contreras-m offered to correct; awaiting her fix (scripts or notebooks).
- **`ratio_model` season bug (Fig3/S5)**: the SWOT reference branch ignores
  its `season` argument, so the "summer" ratio divides model-summer by
  SWOT-winter per hemisphere. Kept faithfully (the committed figures carry
  it); contreras-m may fix (scripts or notebooks — re-port is small).
- **`plot_psd(savefig=True)` in the region notebooks is
  layout-carrying** — the mid-loop `globa_JFM.png` re-save settles the
  cartopy map state; removing it displaces every inset after the first
  (found while porting S10; both ported variants keep the render pass, the
  litter goes to a process scratch dir).
