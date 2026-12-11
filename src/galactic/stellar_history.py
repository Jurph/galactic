"""How a low-mass star's light changes with age: bolometric luminosity and temperature from evolutionary
tracks, and the X-ray/extreme-ultraviolet (XUV) share that drives atmospheric escape.

* Tracks: Baraffe, Homeier, Allard & Chabrier (2015, A&A 577 A42, doi:10.1051/0004-6361/201425481), the
  solar-metallicity BHAC15 tracks (BHAC15_tracks+structure, perso.ens-lyon.fr/isabelle.baraffe/BHAC15dir,
  retrieved 2026-12-11), 0.07–1.4 M☉, thinned to 60 ages per mass in stellar_tracks/bhac15.csv. Between
  tabulated masses the logarithm of luminosity and the temperature interpolate linearly in mass; past a
  track's last age the star holds its last values. Stars outside 0.07–1.4 M☉ hold their present light.
* XUV: Luger & Barnes (2015, Astrobiology 15:119, doi:10.1089/ast.2014.1231, eq. 1 and §3): L_XUV/L_bol
  is 10⁻³ until a saturation time, then falls as (t/t_sat)^−1.23 (Ribas et al. 2005); t_sat is 0.1 Gyr
  above 0.6 M☉ and 1 Gyr for M dwarfs, their adopted values.

Galactic's stars carry their own present luminosity and temperature (stars.py), so the tracks supply only
the *shape* of the history: values at an age are the star's present ones times the track's ratio of then
to now.
"""

from __future__ import annotations

import bisect
import csv
import math
from functools import cache
from pathlib import Path

TRACKS = Path(__file__).with_name("stellar_tracks") / "bhac15.csv"
TRACK_MASS_RANGE = (0.07, 1.4)
XUV_SATURATED_FRACTION = 1e-3
XUV_DECAY_INDEX = 1.23
M_DWARF_MAX_MASS_MSUN = 0.6
SATURATION_GYR = {"M": 1.0, "other": 0.1}


@cache
def _tracks() -> tuple[tuple[float, ...], tuple[tuple[tuple[float, ...], tuple[float, ...], tuple[float, ...]], ...]]:
    rows: dict[float, list[tuple[float, float, float]]] = {}
    with TRACKS.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rows.setdefault(float(row["mass_msun"]), []).append(
                (float(row["log_age_yr"]), float(row["log_l_lsun"]), float(row["teff_k"])))
    masses = tuple(sorted(rows))
    tracks = []
    for mass in masses:
        points = sorted(rows[mass])
        tracks.append((tuple(p[0] for p in points), tuple(p[1] for p in points), tuple(p[2] for p in points)))
    return masses, tuple(tracks)


def _on_track(track: tuple[tuple[float, ...], tuple[float, ...], tuple[float, ...]], log_age: float,
              ) -> tuple[float, float]:
    ages, log_l, teff = track
    if log_age <= ages[0]:
        return log_l[0], teff[0]
    if log_age >= ages[-1]:
        return log_l[-1], teff[-1]
    i = bisect.bisect_right(ages, log_age) - 1
    w = (log_age - ages[i]) / (ages[i + 1] - ages[i])
    return log_l[i] + w * (log_l[i + 1] - log_l[i]), teff[i] + w * (teff[i + 1] - teff[i])


def track_state(mass_msun: float, age_years: float) -> tuple[float, float] | None:
    """(log₁₀ L/L☉, T_eff) on the BHAC15 tracks, or None outside their mass range."""
    low, high = TRACK_MASS_RANGE
    if not low <= mass_msun <= high:
        return None
    masses, tracks = _tracks()
    log_age = math.log10(max(age_years, 1.0))
    i = min(len(masses) - 2, max(0, bisect.bisect_right(masses, mass_msun) - 1))
    w = (mass_msun - masses[i]) / (masses[i + 1] - masses[i])
    (l0, t0), (l1, t1) = _on_track(tracks[i], log_age), _on_track(tracks[i + 1], log_age)
    return l0 + w * (l1 - l0), t0 + w * (t1 - t0)


def evolution(mass_msun: float, age_years: float, present_age_years: float) -> tuple[float, float]:
    """(luminosity, temperature) at ``age_years`` relative to the present: multiply the star's present values."""
    then, now = track_state(mass_msun, age_years), track_state(mass_msun, present_age_years)
    if then is None or now is None:
        return 1.0, 1.0
    return 10 ** (then[0] - now[0]), then[1] / now[1]


def xuv_fraction(mass_msun: float, age_years: float) -> float:
    """L_XUV / L_bol (Luger & Barnes 2015 eq. 1)."""
    saturation = SATURATION_GYR["M" if mass_msun <= M_DWARF_MAX_MASS_MSUN else "other"] * 1e9
    if age_years <= saturation:
        return XUV_SATURATED_FRACTION
    return XUV_SATURATED_FRACTION * (age_years / saturation) ** -XUV_DECAY_INDEX
