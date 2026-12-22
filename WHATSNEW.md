# What's new — the lensfoundry-jwst data record

Newest first. This history is mirrored in the description of every version of the
[Zenodo record](https://doi.org/10.5281/zenodo.24670473) (that version's own entry on
top), so the whole story is in one place whichever version you land on.

## Version 1.2 (2026-12-22)

Every lens gains a colour-index map: the colour index of its bluest against its reddest
band (F115W−F444W for the four-band lenses, F115W−F277W for B1938+666), PSF-matched and
referenced to the deflector, on the stamp grid (`stamp12_colour_index.fits`, plus a
quick-look `.png`, in the lens folder). The maps ship in the sample archive and in every
per-filter archive of the lens, so any one archive of a lens carries its colour map.
SPT0418-47's contaminant masks were redrawn in all six bands, and its image positions
were re-marked as two sets of four images. Everything else is byte-identical to v1.1.

## Version 1.1 (2026-12-07)

SPT2147-50's contaminant masks were redrawn in all four bands, and its image positions
were restructured into two sets: the second image sits on weak extended counter-image
emission rather than the bright clump, and forward ray-tracing against the literature
mass model resolves the system as a double plus a quad. Everything else is
byte-identical to v1.

## Version 1 (2026-11-30)

The initial release: 20 lenses (80 bands) — the COWLS-Mahler sample, the two SPT
TEMPLATES lenses and B1938+666 — reduced from JWST archive NIRCam imaging to
ready-to-model stamps with per-pixel noise maps, PSFs and hand-drawn contaminant masks,
and hand-marked image positions wherever they are secure.
