# DECISIONS.md

The product-level decisions and investigation records for this repo: dated reduction
campaigns, redshift adjudications, PSF audits and per-lens verdicts. `AGENTS.md` is the
operational reference (commands, layout, mechanisms, traps); look here when a question is
about a specific lens or about *why* a product looks the way it does. Section references of
the form *Section name* point at `AGENTS.md` unless they name a section of this file
(§ *…*).

## Reduction campaigns

**COWLS added 2026-10-29** (`cowls-mahler`, the 17 COWLS II lenses, GO 1727
COSMOS-Web): the first survey-program sample, located by position and cut by detector
footprint (*Download*), reduced on 90" mosaics with pruned intermediates for disk
(*Reduction*). Verified on COSJ100013+023424 F444W: 7 detector files from two tiles,
tweakreg 145–162 sources per frame (but that first reduction aligned nothing; fixed and re-run 2026-10-30, see *Reduction*), 1030.7 s at the lens (4 × 257.7 s), the lens and arc at the
mosaic centre. The full batch then ran 12:31–23:40: 68 bands ok, every
exposure time at the lens equal to the footprint survey (COSJ100018+022138 SW 773 s, COSJ100024+015334 LW 515 s, COSJ100028+021928 SW 258 s),
no rate/rateints/crf left; kept on disk 38 GB uncal + 88 GB cal + 10 GB mosaics. Two downloads
died in a network outage at the MAST query, which had no retry; `with_retries` now wraps every
query, and a second `run_reduce_all.sh` pass picked them up. **Disk on macOS:** Time Machine's
hourly local snapshots keep pruned or deleted files' blocks until they are purged, so `df`
falls faster than the kept size suggests; macOS purges them under pressure.

**The whole SPT sample reduced in one `run_reduce_all.sh templates` pass (2026-10-02 02:06): 10 ok,
0 failed.** Per band: SW (4 detectors × 2 dithers) 220–250 s, SW F200W of SPT2147 (24 frames)
690 s, LW 60 s — after the references were cached; the CRDS pull dominated the wall clock
(30 GB in all, a 6.3 GB dark per SW detector at ~30 min each). tweakreg relative shifts
were 1–44 mas on every band (fit RMSE 0.10–0.19", i.e. the finder's centroid scatter on
galaxies, not a WCS problem). Weight uniformity over every 12" stamp 0.08–0.13 (< 0.2).
0 bad pixels in any stamp.

**First verified product — SPT2147-50 F444W (2026-10-01 23:15):** 2 uncal → Detector1
23 s + 16 s → Image2 → Image3 21 s → `spt2147-50_f444w_i2d.fits`, 2500² px at 0.060"/px,
CD = diag(−1, 1) (North-up), CRVAL at the catalogue position, `BUNIT=MJy/sr`,
`PHOTMJSR=0.365`, `PIXAR_SR=8.46e-14`, `PIXFRAC=1.0`, `PXSCLRT=0.95`, `CRDS_CTX=jwst_1584.pmap`,
`CAL_VER=3.0.0`. tweakreg relative fit: 72 matches, shift 16 mas, so the a-priori WCS was
already good. skymatch: 0.230 MJy/sr sky, subtracted at resample. The 12" stamp (200² px) is
fully covered, 0 bad pixels, and shows the ring + lens galaxy exactly as in Lange+25. Blank-sky
robust std 0.011 vs median ERR 0.015 MJy/sr: per-pixel scatter BELOW the noise map, as
resampling predicts — judge the map by block sums (`lensfoundry.measure_corr_factor`), not per pixel.
Empirical PSF: 281 detections → 10 PSF-grade stars, FWHM 2.83 px = 0.170" (JDox 0.145"
nominal; a resampled, 2-dither ePSF is expected broader), 41 px kernel trimmed to 25 px,
bootstrap PSF error fraction 2.4e-2. The six-spike NIRCam pattern is visible in the log
panel of `data/psf/templates/SPT2147-50/F444W/psf.png`. `export_dataset.py` on this band
produced the PyAutoLens dataset layout with `pixel_scale 0.06` and the redshifts.

**Day-one outages and the fixes they forced:** jwst-crds.stsci.edu returned 502/504 then
timed out for ~2 h (MAST stayed up), killing the first run mid-Detector1 and leaving a
truncated 4.4 GB dark in the cache → `reduce_nircam.sync_references` (pre-sync with
`crds sync --check-files --repair-files`, 30 × 300 s retries). MAST dropped a connection
mid-file on the 8th B1938 uncal (IncompleteRead), which astroquery's batch call raised out
of and then would have treated the truncated file as cached → `download_nircam.download`
fetches one file at a time, checks size against MAST's catalogue, deletes and retries.
Both are the HST repo's "silently wrong product" class: a truncated reference or exposure
produces no error downstream.

## SW striping

*Diagnosed on SPT0418-47 F150W (2026-10-02, afternoon).* Stamp metric: high-pass (25 px
median), mask sources and the lens (r < 110 px), rotate through every angle, rms of the row
medians. The banding peaks sharply at a rotation of 66°, matching the detector x axis on the
sky (65°): the stripes run along detector ROWS, the fast-read direction, so it is 1/f and
not a sky or mosaic artefact. Row-median rms along the stripes vs perpendicular (MJy/sr;
per-pixel high-passed rms 0.031 in every case):

| reduction | along | perp | excess banding (quadrature) |
|---|---|---|---|
| MAST rate (`--start rate`, no flicker step) | 0.0054 | 0.0030 | 0.0045 |
| standard (`clean_flicker_noise`, one fit per row) | 0.0041 | 0.0029 | 0.0029 |
| `--flicker-by-channel` (variant `bychan`) | 0.0043 | 0.0031 | 0.0030 |
| `--destripe` (variant `destriped`, TEMPLATES rate-level recipe) | 0.0039 | 0.0028 | 0.0027 |

So the ramp-level step removes about a third of the banding amplitude, the per-amplifier
fit adds nothing, and the TEMPLATES destripe (`scripts/destripe_nircam.py`: object mask from
the standard mosaic propagated through each frame's gwcs OR a per-frame high-pass mask,
amplifier offsets, then one median per row per 512-column amplifier; Rigby+25 §6.3,
`rigby2025templates`) adds nothing at the lens either, though it does clean blank sky
(blank 12" stamps 39" from the lens: along/perp ratio 1.49 → 1.05, 1.71 → 1.33).

**Why nothing row-based can fix the lens stamp.** The autocorrelation of a high-passed B4
rate frame along the row is 0.13 at 1 px, 0.05 at 32 px, 0.02 at 128 px and zero by 256 px:
the residual after the ramp step is high-frequency 1/f, coherent over ~100 px (3"), not a
512-px stripe. A row template estimated outside the lens mask therefore does not predict
the noise under it — tested directly: with a 400-px box hidden from the template, the
per-amplifier template makes the box WORSE (0.0044 → 0.0073 DN/s few-row rms: it adds its
own ~0.002 DN/s of row-coherent noise) and a full-row template changes nothing (0.0042).
jwst's `fit_method='fft'` (NSClean) would address these frequencies but is NIRSpec-only in
jwst 3.0. A running median along the row (window ≲ 129 px) does remove it on blank sky but
would subtract the lens galaxy's unmasked wings near the mask edge (halo SB at the 2σ mask
edge ≈ 0.02 DN/s, several times the 1/f) — do not do this without a model-based mask.

## Redshifts

**Redshifts completed from the literature, 2026-11-07** (NED cone searches at the measured
deflector positions and at the marked image positions, then the papers; filed in the papers
wiki under `kashino2019fmos6`, `adame2024desiedr`, `anguita2009cosmos5921`,
`casey2017dsfgmosfire`):
- **COSJ100119+014849 (P): lens z = 1.669 spec** (FMOS-COSMOS, Kashino+19: 1.668831 on the
  lens galaxy). COWLS II Table 1 has no redshift for this lens.
- **COSJ095955+021900 (G) = the SARCS 080 group: lens z = 0.9336 spec** (DESI EDR 0.933647
  on the deflector galaxy; zCOSMOS 0.9338, IMACS 0.93432 and the group catalogues agree),
  replacing COWLS II's 0.577 photo-z, which was wrong. **Source z = 1.369 spec** (DESI EDR
  1.36907 on the galaxy at the southern marked image, 3" S of the deflector; the eastern
  image has only a 1.22 photo-z).
- **COSJ095921+020638 (D) = COSMOS 5921+0638 = SL2S J095921+020638**, a known quadruply
  lensed low-luminosity AGN plus complete Einstein ring (Anguita+09). **Lens z = 0.551 spec**
  (Anguita+09 VLT/FORS1 0.551 ± 0.001; zCOSMOS 0.5518; DEIMOS-10k), replacing COWLS II's
  0.469 labelled "DESI" — 0.469 is the Darvish+17 photo-z (0.4694); NED has no DESI redshift
  for this object. **Source z = 3.35 spec** (Sonnenfeld+13 SL2S IV, XSHOOTER on the arc, and
  Gavazzi+14); Anguita+09's own source redshift was 3.14 ± 0.05 from a single candidate
  Lyα line, and Andika+25 repeats 3.14 — the two spec-z claims conflict and 3.35 is the
  SL2S-consistent value, so say which is used.
- **Candidates, NOT adopted** (positional cross-matches on the marked images, photometric
  redshifts, or both; N's candidate of the morning session was later investigated and ADOPTED
  — see the next block):
  - COSJ100013+023424 (I): the eastern arc coincides with the ALMA source
    AS2COS.0093.2 / A3COSMOS 1264264 — a dusty star-forming galaxy — with conflicting
    photometric redshifts 3.4 (Miettinen+17) and 7.201 (Liu+19).
  - COSJ100119+014849 (P): the western marked image matches COSMOS 0876696 at photo-z 1.46,
    which is in FRONT of the 1.669 lens, so that catalogue entry cannot be the source's
    redshift (a blend).
  - COSJ095953+023319 (F): Herschel source HSG J095954+023321 (photo-z ~1.83, Casey+12)
    0.7" from image 0.
- **Open conflict, kept as recorded: COSJ100121+022740 (Q)** lens z = 0.371 (COWLS II,
  DESI) against 0.37406 spectroscopic from DEIMOS-10k (Hasinger+18) — 900 km/s apart.

**The N and I candidates investigated, 2026-11-07** (same day, later session; scratch scripts
`diagnostics/redshift_n_i_{phot,crops,zooms}.py`):
- **N (COSJ100028+021928): the z = 1.516 MOSFIRE redshift is on the SCUBA-2 position, and our
  stamps show a red object there.** The candidate is Casey+17's 450.25, a L_IR ≈ 4e12 Lsun
  DSFG with Hα + [NII] + [SII] (a robust multi-line z; Casey+17 has no lensing note). Its
  position is Casey+13's SCUBA-2 prior position (compilation's corrected coordinates
  150.1187, 2.3241: 0.96" from the marked western image, 0.30" from the SMM name position).
  On the stamps, the SMM position holds NO distinct object (morphology test, same session):
  after subtracting a sigma-clipped local plane, there is no positive compact excess within
  0.3" in any band, the r=0.2" aperture there is NEGATIVE (−30σ/−17σ in F277W/F444W), and a
  radial spoke from the lens through that direction falls smoothly (0.82 MJy/sr at 0.7–1.0"
  [the img0/arc structure], 0.22, 0.06, 0.026, 0.015 out to 2.4") with no bump at the SMM
  radius (1.62"). An earlier aperture-versus-annulus "+30 nJy (6σ) red object" claim was an
  artefact: on a steep smooth gradient the annulus sits downhill, so any wing point reads a
  positive excess. The only compact object in the area is the marked img0 knot 0.67" away,
  detected in ALL bands (bright; F115W 400 nJy, red F115W−F444W = +1.3 mag; at z = 1.516
  Hβ + [OIII] fall in F115W, Hα at F150W's red edge). The eastern marked image is bluer
  (crude aperture photometry near the lens; not decisive). No archival ALMA continuum covers N
  (A3COSMOS empty within 8"), so the submm → counterpart link rests on Casey+13's radio/mid-IR
  prior (whose own z_phot for 450.25 was 0.61 ≈ the lens) plus the 0.7"-wide MOSFIRE slit,
  which covers both the SMM position and the marked knot. ADOPTED 2026-11-07 as the source
  redshift, with these caveats in `redshift_source_kind`: it is a redshift OF THE SMG measured
  near the western image, not a spectrum of the arc — the association is positional and the
  marked knot's own redshift is unmeasured.
  The COSMOS spec-z compilation independently carries it (450.25, MOSFIRE, flag 4).
- **I (COSJ100013+023424): the eastern arc IS the ALMA SMG, and JWST favours z ≈ 3.4 over
  7.2, but both stay photometric.** A3COSMOS gives 4.84 ± 0.40 mJy at 872 µm (0.22" beam) ON
  the arc (0.8" S of the marked peak, which the ~1" N-S arc covers), plus 1.2 mm detections.
  The arc is dark in F115W and F150W (< 2σ) and bright in F277W/F444W (33σ/53σ at the marked
  peak); COWLS II Fig. 3 uses this lens as its "HST-dark source" example. At z = 3.4 the
  Balmer/4000 Å break falls at 1.76 µm, exactly between F150W and F277W, and Hα at 2.89 µm
  lands in F277W; at z = 7.2 the Lyman break (0.997 µm) leaves rest-UV in F115W/F150W unless
  the dust is extreme. Not among AS2COSPEC's 18 CO redshifts (Chen+22), and the COSMOS spec-z
  compilation has nothing at the arc. A second A3COSMOS 872 µm detection (0.83 ± 0.23 mJy)
  sits 0.38" W of the lens centre, 0.25" from the marked WSW counter-image — one beam, so
  ambiguous between the counter-image and the lens itself.
- **The COSMOS Spectroscopic Redshift Compilation DR1.1** (Khostovan+26, ApJS 282, 6;
  github.com/cosmosastro/speczcompilation; 262k unique objects) was swept at all 17 deflectors
  and every marked image. It confirms every recorded COWLS redshift (incl. G's source 1.3691 at
  the southern image, J's 3.4248 at both image sets, K's source 5.1043 NOEMA) and adds:
  - **I's lens: z = 0.8912 zCOSMOS-bright (Lilly+07), flag 2 (low confidence, ~80%)**, 0.07"
    from the measured centre, agreeing with the photo-z 0.89. ADOPTED 2026-11-07 as spec with
    the flag 2 noted in `redshift_lens_kind`.
  - **Q's lens: z = 0.3741 hCOSMOS (MMT/Hectospec, Damjanov+18), flag 4** — agrees with
    DEIMOS-10k's 0.37406. ADOPTED 2026-11-07, replacing COWLS II's 0.371 "DESI, Dey+19", which
    cannot be traced: COWLS II cites Dey+19 (AJ 157, 168) for its DESI redshifts, but that
    paper is the DESI Legacy Imaging Surveys overview and carries no spectroscopy, and no DESI
    release (EDR/DR1/DR2, via NED and this compilation) has a spectrum of this galaxy. Two
    independent public spectra (MMT, Keck) both give 0.374.
  - **A's lens: NEW conflict** — FORS2 (Comparat+15) z = 1.1572, flag 4, 0.18" from the lens,
    against the recorded 1.053 (Dey+19). The compilation's photo-z (1.062) leans to 1.053.
    Unresolved; the recorded value kept.
  - No new source redshift for any other lens (B, E, F, H, M, O arcs have no compilation match
    at the marked images).

## Stamp incidents

- **A catalogue position can sit on the wrong object: COSJ095955+021900 (2026-11-02).** Its
  COWLS II Table 1 position lies on a lens-coloured knot. The lens is a galaxy 0.99" NE of it
  (+0.27" E, +1.03" N of ra/dec), 9x brighter in F277W, and COWLS II Fig. 2 (panel G) centres on
  that galaxy. The 0.5" search took the knot, and the band overview's isophote fit then failed in
  every band. Two changes:
  - `measure_lens_centres.py` now refuses to write a lens with a peak ≥ 3x brighter than the
    chosen core within 2.5" in an LW band. Only COSJ095955+021900 trips it. `--near DE,DN`
    (arcsec from ra/dec) centres the search on the real lens.
  - The stamps were re-cut on the new centre. The F277W mask moved by the exact whole-pixel shift
    of (−5, +15) LW px. The lens then went to `multi_galaxy` and that mask was deleted, to be
    redrawn (a copy is in `diagnostics/recentre_backup_20261102/`, gitignored).

## Lens categories

- `multi_galaxy` lenses (2026-11-02):
  - COSJ100119+014849: the round galaxy 1.7" SE is a second lens, 0.56" from the ring.
  - COSJ095955+021900: a group-scale lens (θ_E 2.11"). An elongated galaxy 3.9" SE, about 1.3"
    from the arc, has 0.30x the lens's F444W light, with colours within 0.25 mag of the lens's.
    There are also a compact galaxy 1.15" E (inside the ring, 0.10x) and another 2.6" N (0.11x).
    Light ratios are in r < 0.25" apertures.
  - COSJ100013+023424: two compact sources inside the ring (θ_E 1.45") carry the lens's colours to
    ~0.2 mag. One is bright, 0.65" S, a second nucleus or merging companion; the other is a knot
    0.85" NE. The lensed arc (E) and its candidate counter-image (0.58" WSW) are bright only in
    F277W and F444W.

## PSF investigations

**The wing blobs are REAL — the 2026-11-28 recheck, settled (never remove them).** 68/84
shipped kernels carry small blobs detached from the core at 1.5–2.1e-3 of peak (worst:
COSJ095914+021219 F150W). They look like contaminants, so they were measured against the
star-built check kernel: **124/136 blobs (91%) are confirmed present at the same offsets and
amplitudes in `psf_kernel_empirical.fits`** (36/39 lenses have ≥half their blobs
star-confirmed), and `psf_kernel_injected.fits` reproduces them too — they are the NIRCam
hexagonal-pupil diffraction ring nodes, real PSF structure, and zeroing them would remove
real flux. This is the exact opposite of HST, where the same-looking blobs are absent from
the injected model, carry bootstrap error comparable to their amplitude, sit at scattered
non-axial positions with no cross-lens clustering, and were zeroed once and for all (see the
HST repo's AGENTS.md, *The 2026-11-28 PSF wing recheck*; figures in its
`diagnostics/psf_recheck/`). Asymmetry settled too: on F444W the empirical CHECK kernel has
its own star-stack noise blobs where the shipped injected kernel has none — noise in the
check product, not in the shipped kernel. **The connectivity backstop
(`remove_detached_components`) is HST-only; do NOT port it here.** In the merged framework it
is a per-instrument config (HST on, JWST off). Do not reopen this without new data.

**Re-verified from scratch, 2026-11-29 (the final PSF audit; `diagnostics/psf_final_audit/`,
gitignored — `audit.py` regenerates).** All 80 shipped kernels pass the fresh physical and
bookkeeping sweep: unit sum, peak at array centre, EE monotone to −0.005, FWHM inside the
documented per-filter ranges, calibrated charge diffusion in every record, ≥12 phase stars
in every injection, err maps present/positive/shape-matched (`model_vs_stars+phase`,
fractions 0.008–0.037), trimmed = renormalised central crop, records match files. The blob
verdict was re-measured with fresh code and now stands on three independent lines of
evidence: (a) on the 52 kernels that have an empirical check sidecar, **132/136 blobs (97%)
are star-confirmed** at the same offsets and amplitudes; (b) the 28 kernels without a
sidecar (92 blobs, locally unconfirmable) carry the same population — median radius 13.6 px
vs 13.4 px, median amplitude 1.2e-3 vs 1.2e-3; (c) **the blob radius scales linearly with
wavelength**: median r/λ = 0.285–0.294″/µm across F115W→F356W — the signature of diffraction
structure, not a pixel-fixed detector artefact. Literature cross-checks: STPSF's own docs
call the charge-diffusion sigma a placeholder "to be updated based on comparisons with data"
(SW 0.0062″, LW 0.018″ defaults; our calibrated 0.0084/0.0205 are exactly the invited
tuning); OVERDIST in stpsf 2.2.0 verifiably carries IPC (compared with `add_ipc=False`:
~1% of peak locally, FWHM-neutral); HybPSF (Nie+2024, AJ 167, 58) independently validates a
model+data hybrid PSF route for NIRCam. No defects found on the JWST side.

