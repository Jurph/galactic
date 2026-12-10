"""Validate every catalog exoplanet against the committed archive extract."""

from __future__ import annotations

import argparse
import math
from dataclasses import dataclass
from pathlib import Path

from .galaxy import MILKY_WAY, setting_at
from .generate import M_EARTH, R_EARTH_KM, _known_planet, _known_planet_type
from .stars import KnownPlanet, RealStar, real_stars
from .stellar import Host

DEFAULT_REPORT = Path(__file__).resolve().parents[2] / "reports" / "real-planets-exam.md"


@dataclass(frozen=True, slots=True)
class ExamResult:
    hosts: int
    planets: int
    measured_masses: int
    minimum_masses: int
    reclassified_minimum_masses: int
    measured_radii: int
    measured_distances: int
    measured_periods: int
    measured_eccentricities: int
    failures: tuple[str, ...]


def _same(actual: float, expected: float) -> bool:
    return math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-12)


def _check(star: RealStar, planet: KnownPlanet) -> tuple[list[str], bool]:
    setting = setting_at(star.radius_kpc, star.azimuth_deg, star.z_pc, MILKY_WAY)
    body = _known_planet(star, planet, Host.single(star.star()), setting, with_moons=False)
    failures = []
    prefix = f"{star.code} / {planet.name}"
    if body.source != "catalog":
        failures.append(f"{prefix}: source is {body.source!r}, not catalog")
    if planet.semi_major_axis_au is not None and not _same(
        body.heliocentric_distance_au, planet.semi_major_axis_au
    ):
        failures.append(f"{prefix}: semi-major axis changed")
    if planet.period_days is not None and not _same(body.orbit.period_days, planet.period_days):
        failures.append(f"{prefix}: period changed")
    if planet.eccentricity is not None and not _same(body.orbit.eccentricity, planet.eccentricity):
        failures.append(f"{prefix}: eccentricity changed")
    if planet.radius_earth is not None and not _same(body.radius_km, planet.radius_earth * R_EARTH_KM):
        failures.append(f"{prefix}: radius changed")
    if planet.mass_earth is None:
        if "mass_kg" not in body.estimated:
            failures.append(f"{prefix}: missing mass is not marked estimated")
    elif planet.mass_provenance == "Msini":
        ratio = body.mass_kg / (planet.mass_earth * M_EARTH)
        if not 1.0 <= ratio <= 5.0 or "mass_kg (M sin i / sin i)" not in body.estimated:
            failures.append(f"{prefix}: minimum-mass correction is invalid")
    elif not _same(body.mass_kg, planet.mass_earth * M_EARTH):
        failures.append(f"{prefix}: mass changed")
    if planet.radius_earth is None and "radius_km" not in body.estimated:
        failures.append(f"{prefix}: missing radius is not marked estimated")
    if planet.semi_major_axis_au is None and "orbital_distance_au" not in body.estimated:
        failures.append(f"{prefix}: missing distance is not marked estimated")
    original_type = _known_planet_type(planet, planet.mass_earth, body.type_code)
    return failures, planet.mass_provenance == "Msini" and body.type_code != original_type


def examine() -> ExamResult:
    hosts = planets = measured_masses = minimum_masses = reclassified = 0
    measured_radii = measured_distances = measured_periods = measured_eccentricities = 0
    failures = []
    for star in real_stars():
        if not star.known_planets:
            continue
        hosts += 1
        for planet in star.known_planets:
            planets += 1
            measured_masses += planet.mass_earth is not None
            minimum_masses += planet.mass_earth is not None and planet.mass_provenance == "Msini"
            measured_radii += planet.radius_earth is not None
            measured_distances += planet.semi_major_axis_au is not None
            measured_periods += planet.period_days is not None
            measured_eccentricities += planet.eccentricity is not None
            problems, changed = _check(star, planet)
            failures.extend(problems)
            reclassified += changed
    return ExamResult(
        hosts, planets, measured_masses, minimum_masses, reclassified, measured_radii,
        measured_distances, measured_periods, measured_eccentricities, tuple(failures),
    )


def report(result: ExamResult) -> str:
    share = result.reclassified_minimum_masses / result.minimum_masses if result.minimum_masses else 0.0
    status = "PASS" if not result.failures else "FAIL"
    lines = [
        "# Real-planet exam",
        "",
        "`python -m galactic.real_exam` validates the generated catalog body for every planet in",
        "`data/real-planets.csv`. The committed extract has no uncertainty columns, so measured values",
        "are required to propagate exactly; missing values must be generated and marked estimated.",
        "",
        f"**{status}: {result.planets:,} planets around {result.hosts:,} stars; {len(result.failures)} failures.**",
        "",
        "| Check | Count |",
        "|---|---:|",
        f"| Planets | {result.planets:,} |",
        f"| Measured masses propagated | {result.measured_masses:,} |",
        f"| Minimum masses corrected isotropically | {result.minimum_masses:,} |",
        f"| Minimum-mass planets changing generated type | {result.reclassified_minimum_masses:,} ({share:.2%}) |",
        f"| Measured radii propagated | {result.measured_radii:,} |",
        f"| Measured semi-major axes propagated | {result.measured_distances:,} |",
        f"| Measured periods propagated | {result.measured_periods:,} |",
        f"| Measured eccentricities propagated | {result.measured_eccentricities:,} |",
        "",
        "For `Msini` rows the deterministic isotropic inclination draw raises mass by 1–5× (the",
        "`sin i >= 0.2` cap); these bodies are marked estimated. All other supplied mass, radius and",
        "orbit values remain catalog values. The exam disables predicted moons because they do not",
        "affect catalog-value propagation.",
    ]
    if result.failures:
        lines.extend(("", "## Failures", "", *(f"- {failure}" for failure in result.failures)))
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="galactic.real_exam")
    parser.add_argument("--out", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args(argv)
    result = examine()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(report(result), encoding="utf-8")
    print(f"{result.planets} planets, {len(result.failures)} failures -> {args.out}")
    if result.failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
