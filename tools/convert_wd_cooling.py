"""Thin Bédard et al. (2020)'s white-dwarf cooling sequences into stellar_tracks/bedard2020-da-thick.csv.

    python tools/convert_wd_cooling.py [--cache DIR]

Source: Bédard, Bergeron, Brassard & Fontaine (2020, ApJ 901:93, doi:10.3847/1538-4357/abafbe), the
thick-hydrogen-layer (q_H = 10⁻⁴, hydrogen atmosphere: DA) sequences for 0.2–1.3 M☉ published at
https://www.astro.umontreal.ca/~bergeron/CoolingModels/ (seq_MMM_thick.txt). Each model's first line
gives effective temperature (K), log g, radius (cm), cooling age (yr) and photon luminosity (erg/s).
Every sequence keeps its first model and about 40 models evenly spaced in log cooling age.
"""

from __future__ import annotations

import argparse
import csv
import math
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "galactic" / "stellar_tracks" / "bedard2020-da-thick.csv"
URL = "https://www.astro.umontreal.ca/~bergeron/CoolingModels/CoolingModels/seq_{:03d}_thick.txt"
MASSES = (20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120, 125, 130)
R_SUN_CM = 6.957e10
L_SUN_ERG_S = 3.828e33
STEP_DEX = 0.1


def models(text: str) -> list[tuple[float, float, float, float]]:
    """(cooling age yr, Teff K, radius cm, luminosity erg/s) of every model in one sequence file."""
    lines = [line for line in text.splitlines() if line.strip() and not line.startswith("=")][3:]
    out = []
    for first in lines[::3]:
        _, teff, _, radius, age, luminosity = (float(x) for x in first.split()[:6])
        out.append((age, teff, radius, luminosity))
    return out


def thin(rows: list[tuple[float, float, float, float]]) -> list[tuple[float, float, float, float]]:
    kept, last = [rows[0]], None
    for row in rows[1:]:
        log_age = math.log10(row[0])
        if last is None or log_age - last >= STEP_DEX or row is rows[-1]:
            kept.append(row)
            last = log_age
    return kept


def main() -> None:
    parser = argparse.ArgumentParser(description="Thin Bédard et al. 2020 cooling sequences.")
    parser.add_argument("--cache", type=Path, help="directory holding seq_MMM_thick.txt (downloaded if absent)")
    args = parser.parse_args()
    with OUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["mass_msun", "cooling_age_yr", "teff_k", "radius_rsun", "log_l_lsun"])
        for mass in MASSES:
            cached = args.cache / f"seq_{mass:03d}_thick.txt" if args.cache else None
            if cached and cached.exists():
                text = cached.read_text(encoding="utf-8")
            else:
                with urllib.request.urlopen(URL.format(mass), timeout=60) as response:
                    text = response.read().decode("utf-8")
                if cached:
                    cached.write_text(text, encoding="utf-8")
            for age, teff, radius, luminosity in thin(models(text)):
                writer.writerow([mass / 100, f"{age:.6g}", f"{teff:.1f}", f"{radius / R_SUN_CM:.6g}",
                                 f"{math.log10(luminosity / L_SUN_ERG_S):.5f}"])


if __name__ == "__main__":
    main()
