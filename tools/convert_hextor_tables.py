"""Convert HEXTOR radiation lookup tables (HDF5) into galactic's dependency-free table format.

Run once, with h5py available, from the repository root:

    uv run --no-project --with h5py --with numpy python tools/convert_hextor_tables.py <hextor>/model/radiation

Source: HEXTOR 4.3.0+ (Haqq-Misra & Hayworth 2022, doi:10.3847/PSJ/ac49eb; software
doi:10.5281/zenodo.20074008), MIT licence, commit 45da4556d7e85bdfbf19c2aa4b8bf819140d6924.

Output format (read by galactic.radiation): gzip of a 4-byte little-endian header length, a UTF-8 JSON
header, then little-endian arrays in header order. Axes are listed in storage order; the last axis varies
fastest. OLR is float32 in W/m² (HEXTOR stores mW/m²; v1 tables also negate it). Albedo is uint16 times
the header's `scale`; the `unset` value marks cells a table leaves empty, which the reader refuses.
"""

from __future__ import annotations

import gzip
import json
import struct
import sys
from pathlib import Path

import h5py
import numpy as np

OUT = Path(__file__).resolve().parents[1] / "src" / "galactic" / "radiation_tables"
COMMIT = "45da4556d7e85bdfbf19c2aa4b8bf819140d6924"


ALBEDO_SCALE = 4000  # albedo stored as round(albedo × 4000) in uint16: ≤ 1.25e-4 error, a third of the size
UNSET = 65535  # uint16 sentinel for cells a table leaves unset


def write(name: str, header: dict, arrays: dict[str, np.ndarray]) -> None:
    """OLR as float32; albedo as uint16 (``scale`` in the header, ``unset`` marks missing cells)."""
    specs, chunks = [], []
    for key, values in arrays.items():
        if key == "palb":
            stored = np.where(np.isnan(values), UNSET, np.round(np.nan_to_num(values) * ALBEDO_SCALE))
            chunks.append(np.ascontiguousarray(stored, dtype="<u2").tobytes())
            specs.append({"name": key, "shape": list(values.shape), "dtype": "u2", "scale": 1 / ALBEDO_SCALE,
                          "unset": UNSET})
        else:
            chunks.append(np.ascontiguousarray(values, dtype="<f4").tobytes())
            specs.append({"name": key, "shape": list(values.shape), "dtype": "f4"})
    header = {**header, "arrays": specs, "source": f"HEXTOR {COMMIT} model/radiation/{header['file']}"}
    blob = json.dumps(header, separators=(",", ":")).encode()
    OUT.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUT / name, "wb", compresslevel=9) as handle:
        handle.write(struct.pack("<I", len(blob)) + blob + b"".join(chunks))
    print(name, {k: v.shape for k, v in arrays.items()}, (OUT / name).stat().st_size, "bytes")


def convert_v2(path: Path, name: str, star_k: float) -> None:
    with h5py.File(path) as f:
        attrs = {k: (v.item() if hasattr(v, "item") else str(v)) for k, v in f.attrs.items()}
        axes = {k: f[k][:].tolist() for k in ("pressure", "fco2", "temperature", "zenith", "surfalb")}
        olr = f["olr"][:] / 1000.0  # (p, fco2, T)
        palb = f["palb"][:]  # (p, fco2, T, zenith, surfalb)
    write(name, {"file": path.name, "format": "v2", "star_temperature_k": star_k, "attributes": attrs,
                 "axes": axes, "background_n2_bar": None}, {"olr": olr, "palb": palb})


def convert_v1(path: Path, name: str, star_k: float) -> None:
    """Legacy 1 bar N2 table: flat rows, a duplicated CO2 level, and unset (-1) cells."""
    with h5py.File(path) as f:
        olr_rows, palb_rows = f["olr"][:], f["palb"][:]
    if olr_rows[:, 1].max() <= 0.9:
        raise SystemExit("fCO2 coordinate not yet repaired (HEXTOR fix_fco2_coordinate.py); refusing")
    fco2 = np.unique(np.round(olr_rows[:, 1], 12))
    temps = np.unique(olr_rows[:, 2])
    zen = np.unique(palb_rows[:, 3])
    sab = np.unique(palb_rows[:, 4])
    olr = np.full((len(fco2), len(temps)), np.nan)
    palb = np.full((len(fco2), len(temps), len(zen), len(sab)), np.nan)
    fi = {v: i for i, v in enumerate(fco2)}
    for p, c, t, value in olr_rows:
        if value < 0 and value != -1:  # v1 stores OLR negated; -1 marks an unset cell
            olr[fi[round(c, 12)], np.searchsorted(temps, t)] = -value / 1000.0
    for p, c, t, z, a, value in palb_rows:
        if value >= 0:
            palb[fi[round(c, 12)], np.searchsorted(temps, t), np.searchsorted(zen, z), np.searchsorted(sab, a)] = value
    write(name, {"file": path.name, "format": "v1", "star_temperature_k": star_k, "attributes": {},
                 "axes": {"fco2": fco2.tolist(), "temperature": temps.tolist(), "zenith": zen.tolist(),
                          "surfalb": sab.tolist()}, "background_n2_bar": 1.0},
          {"olr": olr, "palb": palb})


if __name__ == "__main__":
    source = Path(sys.argv[1])
    convert_v2(source / "radiation_N2_CO2_3000K_p_rh0.8.h5", "n2-co2-3000k-rh0.8.bin.gz", 3000.0)
    convert_v1(source / "radiation_N2_CO2_Sun.h5", "n2-co2-sun-1bar.bin.gz", 5772.0)
