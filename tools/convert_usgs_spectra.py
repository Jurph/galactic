"""Resample USGS Spectral Library v7 reflectance spectra onto one wavelength grid for reflectance.py.

    uv run --no-project python tools/convert_usgs_spectra.py path/to/ASCIIdata_splib07a.zip

Source: Kokaly, R. F., et al. (2017), USGS Spectral Library Version 7, U.S. Geological Survey Data Series 1035,
doi:10.5066/F7RR1WDJ (ScienceBase item 586e8c88e4b0f5ce109fccae, "ASCIIdata_splib07a.zip"). A U.S. Government
data release. Each record file is one reflectance column on its spectrometer's wavelength file; −1.23e34 marks
deleted channels. Output: src/galactic/spectra/usgs-splib07a.csv, wavelength_um then one column per material,
linearly interpolated from the record's valid channels onto 0.35–2.50 µm in 0.01 µm steps.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "src" / "galactic" / "spectra" / "usgs-splib07a.csv"
GRID = [round(0.35 + 0.01 * i, 2) for i in range(216)]  # 0.35–2.50 µm
DELETED = -1e30
WAVELENGTHS = {
    "BECK": "ASCIIdata_splib07a/splib07a_Wavelengths_BECK_Beckman_0.2-3.0_microns.txt",
    "ASD": "ASCIIdata_splib07a/splib07a_Wavelengths_ASD_0.35-2.5_microns_2151_ch.txt",
}
# Column name: library record (file stem). Hu, Ehlmann & Seager (2012) Table 2 names the minerals its surface
# types mix; these are USGS records of those minerals (reflectance.py documents which stand in for which).
RECORDS = {
    "basalt": "splib07a_Basalt_fresh_BR93-46B_BECKb_AREF",
    "basalt_weathered": "splib07a_Basalt_weathered_BR93-43_BECKb_AREF",
    "olivine": "splib07a_Olivine_GDS70.a_Fo89_165um_BECKb_AREF",
    "enstatite": "splib07a_Enstatite_NMNH128288_BECKc_AREF",
    "augite": "splib07a_Augite_NMNH120049_BECKb_AREF",
    "bytownite": "splib07a_Bytownite_HS105.3B_Plagio_BECKb_AREF",
    "albite": "splib07a_Albite_HS143.3B_Plagioclase_BECKc_AREF",
    "microcline": "splib07a_Microcline_HS103.3B_Feldspar_BECKc_AREF",
    "quartz": "splib07a_Quartz_GDS31_0-74um_fr_BECKa_AREF",
    "biotite": "splib07a_Biotite_HS28.3B_BECKa_AREF",
    "saponite": "splib07a_Saponite_SapCa-1_BECKb_AREF",
    "serpentine": "splib07a_Serpentine_HS318.4B_BECKc_AREF",
    "pyrite": "splib07a_Pyrite_HS35.3_BECKb_AREF",
    "hematite": "splib07a_Nanohematite_BR93-34B2_BECKb_AREF",  # Hu's nanophase hematite
    "water_ice": "splib07a_Melting_snow_mSnw01a_ASDFRa_AREF",  # the 77 K ice record starts at 0.86 µm
    "sulfur": "splib07a_Sulfur_GDS94_Reagent_BECKa_AREF",
    "gypsum": "splib07a_Gypsum_HS333.3B_(Selenite)_BECKa_AREF",
    "iron_sulfide": "splib07a_Iron_Sulfide_Cerac-I-1047_ASDHRa_AREF",
    "carbon_black": "splib07a_Carbon_Black_GDS68_sm.ap._BECKa_AREF",
    "iron": "splib07a_IronPowder_SA-209309_325mesh_ASDFRa_AREF",
}


def _column(lines: list[str]) -> list[float]:
    return [float(line) for line in lines[1:] if line.strip()]


def _resample(wavelengths: list[float], values: list[float]) -> list[float]:
    points = sorted((w, v) for w, v in zip(wavelengths, values) if v > DELETED and w > 0)
    out, j = [], 0
    for x in GRID:
        if x <= points[0][0]:
            out.append(points[0][1])
            continue
        if x >= points[-1][0]:
            out.append(points[-1][1])
            continue
        while points[j + 1][0] < x:
            j += 1
        (a, ra), (b, rb) = points[j], points[j + 1]
        out.append(ra + (rb - ra) * (x - a) / (b - a))
    return out


def main(archive: Path) -> None:
    with zipfile.ZipFile(archive) as z:
        names = {name.rsplit("/", 1)[-1][:-4]: name for name in z.namelist() if name.endswith(".txt")}
        grids = {key: _column(z.read(path).decode().splitlines()) for key, path in WAVELENGTHS.items()}
        columns = {}
        for material, record in RECORDS.items():
            spectrometer = "ASD" if "_ASD" in record else "BECK"
            values = _column(z.read(names[record]).decode().splitlines())
            columns[material] = _resample(grids[spectrometer], values)
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write("# USGS Spectral Library v7 (Kokaly et al. 2017, doi:10.5066/F7RR1WDJ), resampled by "
                     "tools/convert_usgs_spectra.py; records: "
                     + "; ".join(f"{m}={r}" for m, r in RECORDS.items()) + "\n")
        handle.write(",".join(["wavelength_um", *columns]) + "\n")
        for i, x in enumerate(GRID):
            handle.write(",".join([f"{x:.2f}", *(f"{columns[m][i]:.5f}" for m in columns)]) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
