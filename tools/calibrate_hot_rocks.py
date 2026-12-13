"""Score the volatile history against what telescopes have measured of rocky planets.

Run from the repository root:

    python tools/calibrate_hot_rocks.py [--runs 40]

For every planet in src/galactic/calibration/rocky-thermal-emission.csv (published JWST and Spitzer
secondary eclipses; each row cites its paper) it runs the generator's own volatile history many times,
drawing what the generator draws (cosmic-shoreline retention, carbon and nitrogen spread, initial water
cover), around the catalogued host, and predicts the dayside brightness temperature an eclipse would see:

    T_day⁴ = Σ_dayside w μ T⁴ / Σ_dayside w μ     (belt area w, projected toward the observer μ = cos θ)

Each prediction is scaled to the paper's own bare-rock maximum: T_pred = T_max,paper × T_day / T_max,model,
with T_max,model = (2/3 · S / σ)^¼ for the model's present flux S (zero albedo, no redistribution), so
stellar-radius and distance conventions cancel. The score is the log-likelihood of the measured
temperature under the mixture of runs, with the paper's 1σ error. It also prints the Solar System's
three rocky planets with an atmosphere test (surface pressure, model vs measured).

This is a harness, not a fit: it reports how well the current priors reproduce observations so that
changes to them can be judged by data. Planets' ages are not in the table; histories run for 5 Gyr, and their
bulk composition (which sets surface veneers) is Earth's.
"""

from __future__ import annotations

import argparse
import csv
import math
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from galactic import volatiles  # noqa: E402
from galactic.atmospheres import retention_probability  # noqa: E402
from galactic.energy_balance import SIGMA  # noqa: E402
from galactic.procgen import SeededRandom  # noqa: E402

TABLE = Path(__file__).resolve().parents[1] / "src" / "galactic" / "calibration" / "rocky-thermal-emission.csv"
AGE_YEARS = 5e9
EARTH_DENSITY = 5514.0
THICK_BAR = 1.0
# NASA planetary fact sheets: mass (kg), radius (km), distance (AU), eccentricity, measured surface pressure (bar),
# initial water cover (the generator's ocean-cover units; Mars: the present polar-cap inventory, 0.017 as in
# catalog.py), tilt.
SOLAR_ROCKY = {
    "Venus": (4.867e24, 6051.8, 0.723, 0.0068, 92.0, 0.71, 177.4),
    "Earth": (5.972e24, 6371.0, 1.0, 0.0167, 1.014, 0.71, 23.44),
    "Mars": (6.417e23, 3389.5, 1.524, 0.0934, 0.006, 0.017, 25.2),
}


def dayside_temperature(balance) -> float:
    geometry = balance.geometry
    num = den = 0.0
    for centre, weight, t in zip(geometry.centres_deg, geometry.weights, balance.temperatures_k):
        if centre < 90:
            mu = math.cos(math.radians(centre))
            num += weight * mu * t**4
            den += weight * mu
    return (num / den) ** 0.25


def history(planet: volatiles.Planet, seed: int, name: str) -> tuple[float, float, bool]:
    """(dayside T, surface pressure, kept an atmosphere) for one draw."""
    rng = SeededRandom(seed, name)
    insolation = planet.luminosity_solar / planet.distance_au**2
    escape = planet.escape_m_s / 1000
    retains = rng.uniform(0, 1) < retention_probability(insolation, escape, planet.luminosity_solar)
    record, balance, _ = volatiles.evolve(rng, planet, retains_atmosphere=retains)
    ledger = {s: record.species(s) for s in volatiles.SPECIES}
    pressure = sum(volatiles.partial_pressures_bar(ledger, planet).values())
    return dayside_temperature(balance), pressure, retains


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=40)
    args = parser.parse_args()
    total = 0.0
    print(f"{'planet':14} {'S/S⊕':>7} {'T_meas':>8} {'T_pred (16–84%)':>20} {'P(≥1 bar)':>9} {'log L':>7}  paper's verdict")
    with TABLE.open(encoding="utf-8") as handle:
        rows = [r for r in csv.DictReader(handle)]
    for row in rows:
        needed = ("host_luminosity_lsun", "host_mass_msun", "planet_radius_rearth", "planet_mass_mearth",
                  "insolation_earth", "measured_dayside_temperature_k", "max_dayside_temperature_k")
        if any(not row[k] for k in needed):
            print(f"{row['planet']:14} skipped: host or planet parameters not in the table")
            continue
        lum, insolation = float(row["host_luminosity_lsun"]), float(row["insolation_earth"])
        mass = float(row["planet_mass_mearth"]) * volatiles.M_EARTH
        radius = float(row["planet_radius_rearth"]) * 6371.0
        density = mass / (4 / 3 * math.pi * (radius * 1000) ** 3)
        t_meas, err = float(row["measured_dayside_temperature_k"]), float(row["dayside_temperature_err_k"])
        t_max_paper = float(row["max_dayside_temperature_k"])
        predictions, thick = [], 0
        for run in range(args.runs):
            water = SeededRandom(run, row["planet"] + "/water").uniform(0, 1)
            planet = volatiles.Planet(mass, radius, density, float(row["host_teff_k"]), lum,
                                      math.sqrt(lum / insolation), 0.0, 0.0, True, AGE_YEARS, water,
                                      float(row["host_mass_msun"]),
                                      replace(volatiles.EARTH_COMPOSITION, water_coverage=water))
            t_day, pressure, _ = history(planet, run, row["planet"])
            t_max_model = (2 / 3 * volatiles.flux_w_m2(planet, AGE_YEARS) / SIGMA) ** 0.25
            predictions.append(t_max_paper * t_day / t_max_model)
            thick += pressure >= THICK_BAR
        likelihood = sum(math.exp(-0.5 * ((t_meas - t) / err) ** 2) / (err * math.sqrt(2 * math.pi))
                         for t in predictions) / len(predictions)
        log_l = math.log(max(likelihood, 1e-300))
        total += log_l
        ordered = sorted(predictions)
        low, mid, high = (ordered[int(q * (len(ordered) - 1))] for q in (0.16, 0.5, 0.84))
        print(f"{row['planet']:14} {insolation:7.1f} {t_meas:5.0f}±{err:<3.0f} {mid:6.0f} ({low:4.0f}–{high:4.0f})"
              f" {thick / args.runs:9.2f} {log_l:7.1f}  {row['verdict']}")
    print(f"total log-likelihood: {total:.1f}\n")
    print(f"{'Solar System':14} {'P_meas (bar)':>12} {'P_model 16–50–84% (bar)':>26}")
    for name, (mass, radius, distance, ecc, measured, water, tilt) in SOLAR_ROCKY.items():
        density = mass / (4 / 3 * math.pi * (radius * 1000) ** 3)
        planet = volatiles.Planet(mass, radius, density, 5772.0, 1.0, distance, ecc, tilt, False, 4.57e9, water, 1.0,
                                  replace(volatiles.EARTH_COMPOSITION, water_coverage=water))
        pressures = sorted(history(planet, run, name)[1] for run in range(args.runs))
        low, mid, high = (pressures[int(q * (len(pressures) - 1))] for q in (0.16, 0.5, 0.84))
        print(f"{name:14} {measured:12.3g} {low:8.3g} {mid:8.3g} {high:8.3g}")


if __name__ == "__main__":
    main()
