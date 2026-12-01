#!/usr/bin/env python
"""
Tile every lens's PSF kernel into per-filter QC grids.

Sibling to make_qc_grids.py: same 5-wide grid, same per-filter groups
(lensfoundry.mosaic_groups). Reads the trimmed, modelling-ready kernels already written by
lensfoundry.make_psf (psf.fits in the band's stamp dir) - nothing is rebuilt. Written to
data/qc/<sample>/<FILTER>_psf.png beside the stamp grids.

Kernels are unit-sum normalised by construction (trim_kernel_to_amplitude), so raw
peak amplitude reflects kernel *size* (a broader/larger-footprint PSF has a lower
peak for the same total flux) as much as PSF sharpness. Each panel is instead
peak-normalised before display, so panels are comparable regardless of trim size.
The display uses a log stretch over 1e-4..1 (pooled_log_norm), matching the 'log'
wing panel in each lens's psf.png - the PSF wings are what QC here is about. Each
panel label is tagged 'mod' (the shipped STPSF injection) or 'emp' (the field-star
ePSF, --method empirical), from the kernel's PSFMETH keyword, and a categorised
sample's panels carry the category tag (C/L/MG/P) as in make_qc_grids.py.

Usage:
    uv run python scripts/make_psf_grids.py --sample cowls-mahler
"""

import argparse
import os

import numpy as np
from astropy.io import fits
from astropy.visualization import ImageNormalize, LogStretch

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lensfoundry import info_json
import lens_samples
from lensfoundry import mosaic_groups
import stamp_paths
from make_qc_grids import plot_mosaic, camera_tag

ws_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def pooled_log_norm(arrays):
    """Log stretch over 1e-4..1, matching the 'log' wing panel in each lens's
    psf.png (make_psf.plot_psf: LogStretch, vmin=peak*1e-4, vmax=peak). Every panel
    here is already peak-normalised to 1, so a fixed 1e-4..1 log norm reproduces
    that per-kernel view across the whole grid. `arrays` is unused - the range is
    fixed by the peak-normalisation, not pooled from pixels."""
    return ImageNormalize(vmin=1e-4, vmax=1.0, stretch=LogStretch())


def method_tag(method):
    """'emp' for the empirical ePSF (the field-star check kernel); 'mod' for the
    model tier (the shipped STPSF injection)."""
    return 'emp' if str(method).startswith('empirical') else 'mod'


def build_group(stamps_dir, precedence):
    """(label-dict, kernel-array) pairs for one filter, tiled in the same
    category-then-lens order as make_qc_grids.build_group."""
    entries, arrays = [], []
    root, sample = os.path.split(os.path.normpath(stamps_dir))
    instrument = info_json.load(info_json.path(ws_path, 'lens_instrument.json'))
    lens_dirs = sorted({os.path.dirname(d) for d in stamp_paths.band_dirs(root, sample)},
                       key=lambda d: (os.path.dirname(d), os.path.basename(d)))
    for lens_dir in lens_dirs:
        lens = os.path.basename(lens_dir)
        cat = lens_samples.category(lens, sample)
        cat_tag = ''.join(w[0] for w in cat.split('_')).upper() if cat else None
        for filt in precedence:
            band_dir = os.path.join(lens_dir, filt)
            if stamp_paths.gitignored([band_dir], ws_path):
                continue
            path = os.path.join(band_dir, stamp_paths.psf_name())
            if not os.path.isfile(path):
                continue
            with fits.open(path) as hdul:
                data = hdul[0].data.astype(np.float64)
                method = hdul[0].header.get('PSFMETH', '?')
            peak = float(np.nanmax(data))
            if peak > 0:
                data = data / peak
            entries.append({'lens': lens, 'label': f'{lens} {method_tag(method)}',
                            'tag': cat_tag, 'cam': camera_tag(instrument, sample, lens, filt)})
            arrays.append(data)
            break
    return entries, arrays


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--sample', type=lens_samples.sample_arg, default=lens_samples.DEFAULT_SAMPLE,
                   help='sample subdirectory under data/stamps/ to grid. Defined in '
                        f'info/samples/lens_samples.json (default {lens_samples.DEFAULT_SAMPLE})')
    a = p.parse_args()

    stamps_dir = os.path.join(stamp_paths.stamps_root(ws_path), a.sample)
    out_dir = os.path.join(stamp_paths.qc_root(ws_path), a.sample)
    os.makedirs(out_dir, exist_ok=True)

    for group_name, precedence in mosaic_groups.groups_for_sample(a.sample, stamps_dir).items():
        entries, arrays = build_group(stamps_dir, precedence)
        if not entries:
            print(f"{group_name}: no PSF kernels found for sample {a.sample}, skipping")
            continue
        print(f"{group_name}: {len(entries)} PSF kernels")
        plot_mosaic(entries, arrays, 'label',
                    os.path.join(out_dir, f'{group_name}_psf.png'),
                    'PSF (peak-normalised, log)', norm_fn=pooled_log_norm)


if __name__ == '__main__':
    main()
