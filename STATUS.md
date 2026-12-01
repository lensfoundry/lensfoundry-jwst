# Status and next steps (2026-11-05)

A snapshot of where the products stand and what is left to do. [`AGENTS.md`](AGENTS.md) holds the
detailed record and how-to: the measurements, decisions and traps. This file holds only the to-do
picture. Update it when a step is done.

## Where things stand

| sample | lenses | reduced + stamps | PSF | masks | positions | extra-galaxy centres | exported for modelling |
|---|---|---|---|---|---|---|---|
| `b1938` | B1938+666 | F115W, F277W | injected STPSF | both bands | A, B | – | yes (`mask_radius` not settled) |
| `templates` | SPT0418-47, SPT2147-50 | 6 + 4 bands | injected STPSF | all 10 bands | both lenses (SPT0418-47 two sets, SPT2147-50 one) | – | no |
| `cowls-mahler` | 17 (1 `prime`, 3 `multi_galaxy`, 10 `limited`, 3 `complex`) | 4 bands each, re-cut on measured lens centres | injected STPSF, rebuilt on those centres | all 68 bands | 16 lenses (COSJ095920+015851 deliberately none); COSJ100018+022138 in two sets | the 3 `multi_galaxy` lenses | no |

(Samples renamed 2026-11-06: `spt` → `templates`, `cowls_spectacular` → `cowls-mahler`; the
COWLS prime/multi_galaxy categories split into prime/multi_galaxy/limited/complex the same day.)

- **Every PSF is STPSF injected into the lens's own exposures** and resampled as the science was.
  Its charge diffusion is calibrated on 243 stars; the field-star ePSF is kept as a check
  (AGENTS.md *PSF*).
- **Only spectroscopic redshifts count as confirmed.** Photometric ones are labelled wherever
  they appear. COWLS: 14 spectroscopic and 3 photometric lens redshifts, 6 spectroscopic source
  redshifts (2026-11-07 literature completion; AGENTS.md *Lens samples*).
- **GUIs (merged byte-identical with the HST repo, 2026-11-28):** North down, East left (the
  HST convention everywhere since then), one image look. Positions snap within a 1-px disc and
  `z` undoes (AGENTS.md *The 2026-11-28 GUI merge* and *Masks, arc masks, positions, QC*).
- **Every lens has a primary band chosen by eye** (`best_band_visual`; B1938+666 F115W, both SPT
  lenses F444W, every COWLS lens). Every band of every lens has a contaminant mask, and every
  lens except COSJ095920+015851 (deliberately) has image positions — the 2026-11-30
  reinvestigation confirms that decision: its SE arc is real and COWLS II-modelled, but the
  counter-image is absorbed by core-subtraction systematics, so there is no markable pair.
- **QC grids exist for every sample** (`data/qc/<sample>/`, 2026-11-27): signal/noise/S/N per
  filter (`make_qc_grids.py`) plus a PSF kernel grid per filter (`make_psf_grids.py`).

## Open decisions on individual lenses

These are judgement calls, recorded with the evidence so far.

- **COSJ095953+023319 — RESOLVED 2026-11-30.** The SE blob from the original set is fully
  covered by the contaminant mask — a deliberately masked blue interloper, radially
  elongated, absent from COWLS II's model — so it stays out (its stale
  `n_positions_on_contaminant: 0` record notwithstanding). Sam's re-mark was verified on the
  stamps: mark 0 = the NW bright image knot (peak within 0.05″, S/N 89–139), mark 1 = the SW
  fold knot (0.08″, S/N 81–118), mark 2 = the lens core (the intended central-image marker).
  The knots share one red source colour (+0.8 / +0.9..1.5 / +0.4, AB
  F115W−F150W / F150W−F277W / F277W−F444W).
- **COSJ095953+023319, coverage edge.** In F444W a 2|4-exposure edge runs within ~0.1" of the
  lens core. The NW image lies on the 2-exposure side.
  - The noise map is right; it is real depth.
  - The PSF kernel matches the 4-exposure side. The NW image's resampled PSF differs by ~1.5%
    in F444W, more in SW.
  - A second kernel for that side is possible if it matters (AGENTS.md *Lens samples*, coverage
    edges).
- **COSJ100119+014849 — RESOLVED 2026-11-30.** The disc's "faint arc with no counter-image"
  is the disc lens's giant cusp arc, the dominant feature in COWLS II's lens-subtracted
  panels — and Sam's m4 click on it (+1.305E, +0.855N, S/N 15) is correct. All five marks
  sit on real features: m0 (+0.33, −1.53) S/N 29–30, m1 (+0.69, −0.99) S/N 45–64 near the
  second-lens knot (COWLS II's image at (+0.96, −1.26), 0.19″ away), m2/m3 on the disc's
  E-tip smudge (+1.275, −0.585) / (+1.485, −0.525) — 0.22″ apart on the same smudge, keep
  both only if the model wants two knots — and m4 the NE arc. COWLS II's positions match m1,
  the E-tip smudge and m4 within 0.03–0.19″. There is no confirmed small-ring image set
  around the secondary; the set reads as the disc's cusp system.
- **COSJ100013+023424.** Extra-galaxy centres sit on the S nucleus and the NE knot.
  - Light-scaled estimates put their Einstein radii at ~0.43" and ~0.22"; both perturb the
    images well above the position precision.
  - The faint blue source 1.5" WNW is masked.
- **B1938+666 `mask_radius`.** Not settled; the contaminant masks reach in to 1.5" deliberately.
  Choose it at export.

## Next steps

1. **Settle the open decisions above,** then export each lens:
   ```bash
   uv run python scripts/export_dataset.py --lens <LENS> --dest <modelling-project>/data [--mask-radius R]
   ```
   The export writes the data, noise map, PSF and `info.json` (redshifts with their kinds, lens
   category, primary band), plus the mask, positions and extra-galaxy centres where they exist.
2. **Optional PSF refinement:** a second injected kernel for images that sit across a coverage
   edge from their lens (COSJ095953+023319 image 0 first).
3. **Measurements owed** (AGENTS.md *Not done yet*):
   - the 1/f verification: a blank-sky ACF from a `--start rate` stamp against the default;
   - a scale-matched noise-factor rescale, once the source-pixel scale is fixed;
   - the wisps on B4/A3/A4/B3;
   - tweakreg offsets recorded for the SPT and B1938+666 bands, which need an Image3 re-run.
4. **Code never run on JWST data:** `lensfoundry.make_arc_masks` (expect small breakages) and
   `lensfoundry.detect_arcs` (a stub).
5. **The HST sibling repo ported these PSF fixes on 2026-11-03–05** (its
   `worktree-psf-point-sampling` campaign: point-sampled ePSF, the model-referenced star gate,
   the sky-residual pedestal, plus its own hybrid model-core/empirical-wing kernel). Its
   AGENTS.md *PSF* section is the current record.
