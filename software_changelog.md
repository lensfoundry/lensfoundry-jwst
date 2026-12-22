# Software changelog — lensfoundry-jwst

The philosophical changes per release, newest first — the design decisions and what they
mean for the products, not every line that changed. The git history and the GitHub
releases carry the detail; the per-lens decisions live in `DECISIONS.md`, and the data
record's own history is `WHATSNEW.md`.

## v1.1.1 (2026-12-23)

**Repin to core v1.2.1 — PSF kernel centring fixes.** The core fixed two centring
defects (see the core changelog): sub-pixel ePSF sampling in
`make_psf.oversampled_to_kernel`, and the FK5→ICRS raw-pixel render in
`make_psf_inject.inject_frame`. Neither touches the JWST products: the STPSF kernel
route never used `oversampled_to_kernel`, and every NIRCam frame is ICRS — all 84 JWST
kernels verified centred ≤0.13 px. Repin only, no product changes.

## v1.1.0 (2026-12-22)

**SPT0418-47 re-vetted:** its contaminant masks were redrawn in all six bands and its
image positions re-marked as two sets (four images). The GUI stack is de-pyauto'd via
the core (the vendored `lensfoundry.gui`), and the product-level decisions were split
out of AGENTS.md into `DECISIONS.md`.

(v1.0.2 exists only as a CITATION.cff bump — a repin of core v1.1.0; it was never
tagged, satellite repins ride the data-version train.)

## v1.0.1 (2026-12-06)

Repin of core v1.0.1 — the lazy-import fixes (two crashes, two silently degraded PSF
routes).

## v1.0.0 (2026-12-01)

**The split architecture.** The first public release: the reduction of B1938+666, the
two SPT TEMPLATES lenses and the COWLS-Mahler sample from MAST NIRCam imaging to
ready-to-model stamps, with the shared GUI and PSF tooling in the `lensfoundry` core
and the products in the Zenodo data record.
