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
* White dwarfs: Bédard, Bergeron, Brassard & Fontaine (2020, ApJ 901:93, doi:10.3847/1538-4357/abafbe),
  the thick-hydrogen (DA) cooling sequences for 0.2–1.3 M☉ (stellar_tracks/bedard2020-da-thick.csv, thinned
  by tools/convert_wd_cooling.py): temperature, radius and luminosity by cooling age, interpolated
  linearly in mass and in log cooling age; past a sequence's last model the star holds its last values.

Galactic's stars carry their own present luminosity and temperature (stars.py), so the tracks supply only
the *shape* of the history: values at an age are the star's present ones times the track's ratio of then
to now. A white dwarf's planets lived first around its progenitor (``RemnantHost``): the progenitor's
main-sequence light and XUV until its lifetime ends, then the cooling white dwarf's own light, from the
tables directly. The giant phases between are not replayed, and a white dwarf's own XUV is not counted.
"""

from __future__ import annotations

import bisect
import csv
import math
from dataclasses import dataclass
from functools import cache
from pathlib import Path

TRACKS = Path(__file__).with_name("stellar_tracks") / "bhac15.csv"
WHITE_DWARF_TRACKS = Path(__file__).with_name("stellar_tracks") / "bedard2020-da-thick.csv"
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


Cooling = tuple[float, float, float, float]  # (log₁₀ cooling age yr, log₁₀ L/L☉, T_eff K, radius R☉)


@cache
def _cooling() -> tuple[tuple[float, ...], tuple[tuple[Cooling, ...], ...]]:
    rows: dict[float, list[Cooling]] = {}
    with WHITE_DWARF_TRACKS.open(encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            rows.setdefault(float(row["mass_msun"]), []).append((
                math.log10(max(float(row["cooling_age_yr"]), 1.0)), float(row["log_l_lsun"]),
                float(row["teff_k"]), float(row["radius_rsun"])))
    masses = tuple(sorted(rows))
    return masses, tuple(tuple(sorted(rows[m])) for m in masses)


def _on_sequence(track: tuple[Cooling, ...], log_age: float) -> Cooling:
    if log_age <= track[0][0]:
        return track[0]
    if log_age >= track[-1][0]:
        return track[-1]
    j = bisect.bisect_right(track, log_age, key=lambda point: point[0]) - 1
    a, b = track[j], track[j + 1]
    f = (log_age - a[0]) / (b[0] - a[0])
    return (log_age, a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2]), a[3] + f * (b[3] - a[3]))


def white_dwarf_state(mass_msun: float, cooling_years: float) -> tuple[float, float, float]:
    """(log₁₀ L/L☉, T_eff K, radius R☉) of a hydrogen-atmosphere white dwarf ``cooling_years`` after it
    formed (Bédard et al. 2020). Masses outside 0.2–1.3 M☉ take the nearest sequence."""
    masses, tracks = _cooling()
    mass = min(masses[-1], max(masses[0], mass_msun))
    log_age = math.log10(max(cooling_years, 1.0))
    i = min(len(masses) - 2, max(0, bisect.bisect_right(masses, mass) - 1))
    w = (mass - masses[i]) / (masses[i + 1] - masses[i])
    a, b = _on_sequence(tracks[i], log_age), _on_sequence(tracks[i + 1], log_age)
    return a[1] + w * (b[1] - a[1]), a[2] + w * (b[2] - a[2]), a[3] + w * (b[3] - a[3])


@dataclass(frozen=True, slots=True)
class RemnantHost:
    """A white dwarf's past as a main-sequence star, for its planets' histories."""

    progenitor_mass_msun: float
    progenitor_luminosity_solar: float
    progenitor_temperature_k: float
    main_sequence_years: float  # the progenitor's lifetime; the white dwarf forms then
    remnant_mass_msun: float

    @property
    def orbit_expansion(self) -> float:
        """How much wider surviving orbits are now than on the main sequence: mass lost slowly next to the
        orbital period widens them as M_initial / M_final (Mustill & Villaver 2012, eq. 9)."""
        return self.progenitor_mass_msun / self.remnant_mass_msun

    def on_main_sequence(self, time_years: float) -> bool:
        """The progenitor's light holds up to and including the end of its lifetime."""
        return time_years <= self.main_sequence_years

    def light(self, time_years: float) -> tuple[float, float]:
        """(luminosity L☉, temperature K) at ``time_years`` after the system formed."""
        if self.on_main_sequence(time_years):
            then = track_state(self.progenitor_mass_msun, time_years)
            now = track_state(self.progenitor_mass_msun, self.main_sequence_years)
            ratio = 1.0 if then is None or now is None else 10 ** (then[0] - now[0])
            return self.progenitor_luminosity_solar * ratio, self.progenitor_temperature_k
        log_l, teff, _ = white_dwarf_state(self.remnant_mass_msun, time_years - self.main_sequence_years)
        return 10**log_l, teff

    def distance_scale(self, time_years: float) -> float:
        """An orbit's size then over its size now."""
        return 1 / self.orbit_expansion if self.on_main_sequence(time_years) else 1.0

    def xuv_fraction(self, time_years: float) -> float:
        return xuv_fraction(self.progenitor_mass_msun, time_years) if self.on_main_sequence(time_years) else 0.0
