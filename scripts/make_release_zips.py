#!/usr/bin/env python
"""
Build the release archives: one zip per sample and one per (sample, filter), from the manifest.

The repo layout is data/stamps/<sample>/<category>/<lens>/<band>/ (b1938 and templates have
no category level), so "all of a sample" is one directory, but "all COWLS F444W, whatever
its category" is spread across up to four. The per-filter zips gather exactly that, so a
user downloads one file per (sample, filter) they want. Every zip keeps the repo-relative
paths, so unzipping several archives (or one into a clone) fills one consistent tree, and
each carries the matching rows of info/manifest.csv as manifest.csv.

Files come from the ON-DISK tree, matched by name (INCLUDE_PATTERNS): the science stamps,
noise maps, masks, positions, extra-galaxy centres, PSFs and dataset QC PNGs. The
regenerable renders (stamp<S>.png, stamp<S>_positions.png) stay out, as does everything
else. Regenerate info/manifest.csv first (make_manifest.py); this script refuses a band the
manifest lists that has no product files, and warns when a core product (sci, noise, mask,
positions, psf.fits) is missing.

Output: release/<sample>_all.zip and release/<sample>_<filter>.zip (gitignored). The Zenodo
upload itself is manual.

Usage:
    uv run python scripts/make_release_zips.py                       # every sample and filter
    uv run python scripts/make_release_zips.py --sample cowls-mahler --filter F444W
    uv run python scripts/make_release_zips.py --dry-run
"""
import argparse
import csv
import fnmatch
import io
import os
import sys
import zipfile

ws_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ws_path, 'info', 'manifest.csv')
OUT_DIR = os.path.join(ws_path, 'release')

# The shipped products, matched against a band directory's file names. psf*.fits covers
# psf.fits / psf_err.fits; the regenerable renders (stamp<S>.png, stamp<S>_positions.png)
# and the other lens-level files (primary_band.json, *_bands.png) stay out; the colour-index
# map is shipped (LENS_PATTERNS below).
INCLUDE_PATTERNS = ('psf*.fits', 'stamp*_sci.fits', 'stamp*_noise.fits', 'stamp*_mask.fits',
                    'stamp*_positions.json', 'stamp*_extra_galaxies_centres.json',
                    'stamp*_dataset.png')
# Lens-level products (beside the band dirs, not in one): the colour-index map
# (lensfoundry.make_colour_index, multi-band lenses only). Each goes into the sample zip AND
# into every per-filter zip of its lens, so any one archive of a lens carries its colour map.
LENS_PATTERNS = ('stamp*_colour_index.fits', 'stamp*_colour_index.png')
CORE_PRODUCTS = ('stamp*_sci.fits', 'stamp*_noise.fits', 'stamp*_mask.fits',
                 'stamp*_positions.json', 'psf.fits')


def product_files(rows):
    by_dir = {}
    for r in {r['path'] for r in rows}:
        dir_path = os.path.join(ws_path, r)
        if not os.path.isdir(dir_path):
            continue
        names = [n for n in sorted(os.listdir(dir_path))
                 if any(fnmatch.fnmatch(n, pat) for pat in INCLUDE_PATTERNS)]
        by_dir[r] = [os.path.join(r, n) for n in names]
    return by_dir


def lens_files(rows):
    """The lens-level products (LENS_PATTERNS) of the lenses the rows' band dirs belong to,
    repo-relative, each once."""
    out = []
    for lens_rel in sorted({os.path.dirname(r['path'].rstrip('/')) for r in rows}):
        lens_dir = os.path.join(ws_path, lens_rel)
        if not os.path.isdir(lens_dir):
            continue
        out += [os.path.join(lens_rel, n) for n in sorted(os.listdir(lens_dir))
                if any(fnmatch.fnmatch(n, pat) for pat in LENS_PATTERNS)]
    return out


def write_zip(path, rows, files_by_dir, header, dry_run):
    files = []
    for r in rows:
        band_files = files_by_dir.get(r['path'], [])
        if not band_files:
            raise SystemExit(f"{r['path']}: in the manifest but no product files on disk "
                             f"(regenerate info/manifest.csv?)")
        for pat in CORE_PRODUCTS:
            if not any(fnmatch.fnmatch(os.path.basename(f), pat) for f in band_files):
                print(f'  WARNING {r["path"]}: no {pat.replace("*", "<S>")} on disk')
        files += band_files
    files += lens_files(rows)
    size = sum(os.path.getsize(os.path.join(ws_path, f)) for f in files)
    print(f'  {os.path.relpath(path, ws_path):34s} {len(rows):3d} bands  {len(files):5d} files  '
          f'{size / 1e6:7.1f} MB')
    if dry_run:
        return
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=header, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr('manifest.csv', buf.getvalue())
        for f in files:
            z.write(os.path.join(ws_path, f), arcname=f)


def main():
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('--sample', help='one sample (default: all)')
    p.add_argument('--filter', help='one filter, e.g. F444W (default: all, plus the whole-sample zip)')
    p.add_argument('--dry-run', action='store_true', help='list the archives and sizes only')
    a = p.parse_args()

    with open(MANIFEST) as f:
        reader = csv.DictReader(f)
        header, rows = reader.fieldnames, list(reader)
    files_by_dir = product_files(rows)
    os.makedirs(OUT_DIR, exist_ok=True)
    for sample in sorted({r['sample'] for r in rows}):
        if a.sample and sample != a.sample:
            continue
        srows = [r for r in rows if r['sample'] == sample]
        if not a.filter:
            write_zip(os.path.join(OUT_DIR, f'{sample}_all.zip'), srows, files_by_dir, header,
                      a.dry_run)
        filts = sorted({r['filter'] for r in srows})
        for filt in filts:
            if a.filter and filt != a.filter:
                continue
            if len(filts) == 1 and not a.filter:
                continue          # one-filter sample: the sample zip already is it
            write_zip(os.path.join(OUT_DIR, f'{sample}_{filt}.zip'),
                      [r for r in srows if r['filter'] == filt], files_by_dir, header, a.dry_run)


if __name__ == '__main__':
    main()
