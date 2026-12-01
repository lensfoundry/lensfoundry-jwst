#!/usr/bin/env python
"""
Write info/manifest.csv: one row per lens and band, the index users filter to find data.

The directory layout answers one question (data/stamps/<sample>/<category>/<lens>/<band>/
-- b1938 and templates have no category level); the manifest answers the rest -- "every
COWLS F444W band whatever its category", "every lens with a source redshift", "every band
with an empirical PSF" -- and is what make_release_zips.py builds its per-filter archives
from. Regenerate it after any change to the roster, the stamps, the positions or the PSFs;
it is tracked, so a stale one shows in the diff.

Columns: sample, category, category_reason, lens, band, filter (the band; JWST has no split
visits), instrument, exptime_s, stamp_size_arcsec, path (the band directory, repo-relative),
n_positions, n_position_sets, psf_method, zlens, zsrc, theta_e_arcsec.

Usage:
    uv run python scripts/make_manifest.py
"""
import csv
import glob
import os
import sys

ws_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ws_path, 'scripts'))
from lensfoundry import info_json  # noqa: E402
import lens_samples  # noqa: E402
from lensfoundry import positions_io  # noqa: E402
import stamp_paths  # noqa: E402

OUT = os.path.join(ws_path, 'info', 'manifest.csv')
COLUMNS = ['sample', 'category', 'category_reason', 'lens', 'band', 'filter',
           'instrument', 'exptime_s', 'stamp_size_arcsec', 'path', 'n_positions',
           'n_position_sets', 'psf_method', 'zlens', 'zsrc', 'theta_e_arcsec']


def main():
    prov = os.path.join(ws_path, 'info', 'provenance')
    instrument = info_json.load(os.path.join(prov, 'lens_instrument.json'))
    exptime = info_json.load(os.path.join(prov, 'lens_exptime.json'))
    psf = info_json.load(os.path.join(prov, 'lens_psf.json'))
    rows = []
    for sample in lens_samples.samples():
        for lens in lens_samples.lenses(sample):
            entry = lens_samples.entry(lens, sample)
            ldir = stamp_paths.lens_dir(ws_path, 'stamps', sample, lens)
            size = stamp_paths.modelling_size(lens, sample)
            for band_dir in sorted(glob.glob(os.path.join(ldir, '*'))):
                if not os.path.isdir(band_dir):
                    continue
                band = os.path.basename(band_dir)
                prefix = stamp_paths.find_prefix(band_dir, 'auto', size)
                if prefix is None:
                    continue
                pos = os.path.join(band_dir, f'{prefix}_positions.json')
                sets = positions_io.read_sets(pos) if os.path.exists(pos) else []
                rows.append({
                    'sample': sample,
                    'category': entry.get('category', ''),
                    'category_reason': entry.get('category_note', ''),
                    'lens': lens, 'band': band, 'filter': band,
                    'instrument': (instrument.get(sample, {}).get(lens) or {}).get(band) or '',
                    'exptime_s': (exptime.get(sample, {}).get(lens) or {}).get(band) or '',
                    'stamp_size_arcsec': f'{size:g}',
                    'path': os.path.relpath(band_dir, ws_path),
                    'n_positions': len(positions_io.flatten(sets)) if os.path.exists(pos) else '',
                    'n_position_sets': len([s for s in sets if s]) if os.path.exists(pos) else '',
                    'psf_method': ((psf.get(sample, {}).get(lens) or {}).get(band) or {}).get('method', ''),
                    'zlens': entry.get('redshift_lens') or '',
                    'zsrc': entry.get('redshift_source') or '',
                    'theta_e_arcsec': entry.get('theta_e') or '',
                })
    with open(OUT, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print(f'{len(rows)} bands of {len({r["lens"] for r in rows})} lenses -> '
          f'{os.path.relpath(OUT, ws_path)}')


if __name__ == '__main__':
    main()
