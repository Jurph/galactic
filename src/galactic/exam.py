"""The Sol exam: generate each Solar System body from scratch and grade it against the textbook.

Procgen gets only what it would know in a new system: the star and the orbit (for moons, the
parent planet and the moon's orbit). Open book also tells it the body's type; closed book draws
the type from distance like any procedural planet. Each body is generated many times; every real
value is graded by where it falls in the generated spread.

    uv run python -m galactic.exam [--draws 200] [--out report.md]
"""

from __future__ import annotations

import argparse
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from statistics import median

from . import procgen as pg
from .bombardment import MIN_BASIN_FRACTION
from .catalog import catalog_planet_classes, find_body, load_catalog
from .generate import generate_moon, generate_planet, vagrant_target
from .history import plan_satellites, roll_events
from .model import Body, StarSystem
from .procgen import SeededRandom
from .stellar import Host
from .surface import ONE_BAR_OVER_EFFECTIVE

# Planet temperature yardsticks from NASA's Planetary Fact Sheet (giants at 1 bar).
TEXTBOOK_SURFACE_TEMPERATURE_K = {
    "Mercury": 440, "Venus": 737, "Earth": 288, "Mars": 210,
    "Jupiter": 165, "Saturn": 134, "Uranus": 76, "Neptune": 72,
}

# Global emitted effective temperatures, not solar equilibrium temperatures. Sources: GENERATION §10.2.
TEXTBOOK_EFFECTIVE_TEMPERATURE_K = {"Jupiter": 125.57, "Saturn": 96.67, "Uranus": 59.1, "Neptune": 59.3}

# Bolometric Bond albedos, not the catalog's unlabeled values. Sources: GENERATION §10.2.
TEXTBOOK_BOND_ALBEDO = {
    "Mercury": 0.068, "Venus": 0.77, "Earth": 0.294, "Mars": 0.250,
    "Jupiter": 0.503, "Saturn": 0.41, "Uranus": 0.300, "Neptune": 0.290,
    "Luna": 0.11, "Io": 0.52, "Europa": 0.55, "Ganymede": 0.32, "Callisto": 0.20,
    "Titan": 0.265, "Enceladus": 0.76,
}

# Global mean thermal emission minus absorbed sunlight. Sources: GENERATION §10.2.
TEXTBOOK_INTRINSIC_FLUX_W_M2 = {"Jupiter": 7.485, "Saturn": 2.84, "Uranus": 0.078, "Neptune": 0.433}
STEFAN_BOLTZMANN = 5.670374419e-8  # W m⁻² K⁻⁴

# Largest impact basin with relief, as a fraction of the body's diameter. Caloris 1550 km; Mead 270 km;
# Vredefort ~300 km; Utopia 3300 km (buried, but a basin; Hellas 2300); South Pole–Aitken 2500 km; Io none;
# Tyre 140 km; Gilgamesh 585 km (older ones are palimpsests); Valhalla's rings 3800 km; Menrva 425 km;
# Enceladus ~40 km. Below the model's floor (8%) they grade as "none recorded".
TEXTBOOK_LARGEST_BASIN = {
    "Mercury": 0.32, "Venus": 0.022, "Earth": 0.024, "Mars": 0.49, "Luna": 0.72, "Io": 0.0, "Europa": 0.045,
    "Ganymede": 0.11, "Callisto": 0.79, "Titan": 0.083, "Enceladus": 0.08,
}


@dataclass(frozen=True)
class MoonSystem:
    """A planet's satellite population, graded as physics rather than by moon names."""

    major_moons: int  # radius ≥ 200 km
    largest_share: float  # largest moon's share of all moon mass (0 without moons)
    moon_mass_ratio: float  # all moon mass / planet mass
    massive_rings: bool  # optical depth ≥ 0.1
    retrograde_major_moon: bool


# Sol from published masses (all moons; NASA/JPL), radius ≥ 200 km for "major".
TEXTBOOK_MOON_SYSTEMS = {
    "Mercury": MoonSystem(0, 0.0, 0.0, False, False),
    "Venus": MoonSystem(0, 0.0, 0.0, False, False),
    "Earth": MoonSystem(1, 1.0, 1.23e-2, False, False),
    "Mars": MoonSystem(0, 0.88, 1.9e-8, False, False),  # Phobos and Deimos are ~11 and ~6 km
    "Jupiter": MoonSystem(4, 0.377, 2.07e-4, False, False),  # Ganymede of the Galileans
    "Saturn": MoonSystem(6, 0.957, 2.47e-4, True, False),  # Titan
    "Uranus": MoonSystem(5, 0.375, 1.04e-4, False, False),  # Titania
    "Neptune": MoonSystem(2, 0.995, 2.09e-4, False, True),  # Triton, Proteus
}
MAJOR_MOON_RADIUS_KM = 200.0
# The individual moon exam draws unconditioned histories; a rare Triton-class capture isn't typical.
EXAM_MOONS = ("Luna", "Io", "Europa", "Ganymede", "Callisto", "Titan", "Enceladus")

IN_RANGE = (0.05, 0.95)  # real value between the 5th and 95th percentile of draws
EDGE = (0.01, 0.99)
LIKELY, POSSIBLE = 0.25, 0.05  # categorical: share of draws matching the real answer


@dataclass(frozen=True)
class Grade:
    prop: str
    real: str
    generated: str  # p5–p95 range, or the share of draws matching
    score: float  # percentile of the real value, or match share for categories
    verdict: str  # "ok", "edge", "miss"


def percentile_of(value: float, draws: Sequence[float]) -> float:
    """Mid-rank percentile: ties count half, so a real 0 among many generated 0s lands mid-pack."""
    below = sum(d < value for d in draws)
    equal = sum(d == value for d in draws)
    return (below + 0.5 * equal) / len(draws)


def _quantile(draws: Sequence[float], q: float) -> float:
    ordered = sorted(draws)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def _fmt(value: float) -> str:
    return f"{value:.3g}" if value == 0 or 1e-2 <= abs(value) < 1e5 else f"{value:.2e}"


def grade_numeric(prop: str, real: float, draws: Sequence[float]) -> Grade:
    p = percentile_of(real, draws)
    verdict = "ok" if IN_RANGE[0] <= p <= IN_RANGE[1] else "edge" if EDGE[0] <= p <= EDGE[1] else "miss"
    return Grade(prop, _fmt(real), f"{_fmt(_quantile(draws, 0.05))} – {_fmt(_quantile(draws, 0.95))}", p, verdict)


def grade_category(prop: str, real: str, draws: Sequence[str]) -> Grade:
    share = sum(d == real for d in draws) / len(draws)
    counts: dict[str, int] = {}
    for d in draws:
        counts[d] = counts.get(d, 0) + 1
    top = ", ".join(f"{k} {v / len(draws):.0%}" for k, v in sorted(counts.items(), key=lambda kv: -kv[1])[:3])
    verdict = "ok" if share >= LIKELY else "edge" if share >= POSSIBLE else "miss"
    return Grade(prop, real, top, share, verdict)


def resembles(real: Body, draw: Body, closed_book: bool) -> bool:
    """Would the teacher accept this draw as the body? Type (closed book), mass within ×2, radius
    within ×1.25, same atmosphere type, and (planets only) temperature within 15%."""
    textbook_t = TEXTBOOK_SURFACE_TEMPERATURE_K.get(real.name)
    return ((not closed_book or draw.type_code == real.type_code)
            and 0.5 <= draw.mass_kg / real.mass_kg <= 2
            and 0.8 <= draw.radius_km / real.radius_km <= 1.25
            and draw.atmosphere.kind == real.atmosphere.kind
            and (textbook_t is None or abs(draw.climate.surface_temperature_k - textbook_t) <= 0.15 * textbook_t))


@dataclass(frozen=True)
class Result:
    body: str
    closed_book: bool
    likeness: float  # share of draws the teacher would accept
    grades: tuple[Grade, ...]


def _grade_common(real: Body, draws: list[Body], closed_book: bool) -> list[Grade]:
    grades = []
    if closed_book:
        grades.append(grade_category("type", real.type_code, [d.type_code for d in draws]))
    grades += [
        grade_numeric("mass_kg", real.mass_kg, [d.mass_kg for d in draws]),
        grade_numeric("radius_km", real.radius_km, [d.radius_km for d in draws]),
        grade_numeric("density_kg_m3", real.density_kg_m3, [d.density_kg_m3 for d in draws]),
        grade_category("atmosphere", real.atmosphere.kind, [d.atmosphere.kind for d in draws]),
        grade_numeric("pressure_bar", real.atmosphere.surface_pressure_bar, [d.atmosphere.surface_pressure_bar for d in draws]),
    ]
    if (textbook_a := TEXTBOOK_BOND_ALBEDO.get(real.name)) is not None:
        grades.append(grade_numeric("bond_albedo", textbook_a, [d.albedo for d in draws]))
    if (textbook_t := TEXTBOOK_SURFACE_TEMPERATURE_K.get(real.name)) is not None:
        grades.append(grade_numeric("surface_temp_k", textbook_t, [d.climate.surface_temperature_k for d in draws]))
    if real.surface is not None:
        textbook = TEXTBOOK_LARGEST_BASIN[real.name]
        grades.append(grade_numeric("largest_basin_frac", textbook if textbook >= MIN_BASIN_FRACTION else 0.0,
                                    [largest_basin_fraction(d) for d in draws]))
    return grades


def largest_basin_fraction(body: Body) -> float:
    if body.surface is None:
        return 0.0
    live = [b.diameter_km for b in body.surface.basins if not b.relaxed]
    return max(live, default=0.0) / (2 * body.radius_km)


def _exam(real: Body, draw: Callable[[SeededRandom], Body], draws: int, closed_book: bool, extra) -> Result:
    bodies = [draw(SeededRandom(i, f"exam/{real.name}/{'closed' if closed_book else 'open'}")) for i in range(draws)]
    grades = _grade_common(real, bodies, closed_book) + extra(real, bodies)
    likeness = sum(resembles(real, b, closed_book) for b in bodies) / draws
    return Result(real.name, closed_book, likeness, tuple(grades))


def moon_system(planet: Body) -> MoonSystem:
    masses = [m.mass_kg for m in planet.moons]
    return MoonSystem(
        major_moons=sum(m.radius_km >= MAJOR_MOON_RADIUS_KM for m in planet.moons),
        largest_share=max(masses) / sum(masses) if masses else 0.0,
        moon_mass_ratio=sum(masses) / planet.mass_kg,
        massive_rings=planet.rings is not None and planet.rings.optical_depth >= 0.1,
        retrograde_major_moon=any(m.orbit.inclination_deg > 90 and m.radius_km >= MAJOR_MOON_RADIUS_KM
                                  for m in planet.moons),
    )


def _median_moon_spacing(planet: Body) -> tuple[float, float] | None:
    moons = sorted(
        (m for m in planet.moons if m.radius_km >= MAJOR_MOON_RADIUS_KM and m.origin != "captured"),
        key=lambda m: m.orbit.semi_major_axis_km,
    )
    if len(moons) < 2:
        return None
    periods, separations = [], []
    for inner, outer in zip(moons, moons[1:]):
        a1, a2 = inner.orbit.semi_major_axis_km, outer.orbit.semi_major_axis_km
        hill_radius = (a1 + a2) / 2 * math.cbrt((inner.mass_kg + outer.mass_kg) / (3 * planet.mass_kg))
        periods.append(outer.orbit.period_days / inner.orbit.period_days)
        separations.append((a2 - a1) / hill_radius)
    return median(periods), median(separations)


def exam_planet(real: Body, host: Host, age_years: float, draws: int, closed_book: bool) -> Result:
    prior = None if closed_book else catalog_planet_classes()[real.name]
    def draw(rng: SeededRandom) -> Body:
        return generate_planet(rng, host, real.heliocentric_distance_au, real.name, body_id=real.id, age_years=age_years,
                               planet_type=prior)
    def extra(real: Body, bodies: list[Body]) -> list[Grade]:
        textbook = TEXTBOOK_MOON_SYSTEMS[real.name]
        systems = [moon_system(b) for b in bodies]
        grades = [
            grade_numeric("rotation_h", real.spin.rotation_period_hours, [b.spin.rotation_period_hours for b in bodies]),
            grade_numeric("axial_tilt_deg", real.spin.axial_tilt_deg, [b.spin.axial_tilt_deg for b in bodies]),
            grade_numeric("major_moons", textbook.major_moons, [s.major_moons for s in systems]),
            grade_numeric("largest_moon_share", textbook.largest_share, [s.largest_share for s in systems]),
            grade_numeric("moon_mass_ratio", textbook.moon_mass_ratio, [s.moon_mass_ratio for s in systems]),
            grade_category("massive_rings", str(textbook.massive_rings), [str(s.massive_rings) for s in systems]),
            grade_category("retrograde_major_moon", str(textbook.retrograde_major_moon),
                           [str(s.retrograde_major_moon) for s in systems]),
        ]
        if real.name in ("Jupiter", "Uranus"):
            observed = _median_moon_spacing(real)
            assert observed is not None  # Both catalog reference chains must have adjacent pairs.
            spacing = [pair for b in bodies if (pair := _median_moon_spacing(b)) is not None]
            if spacing:
                for i, label in enumerate(("median_moon_period_ratio", "median_moon_gap_hill")):
                    grades.append(grade_numeric(label, observed[i], [pair[i] for pair in spacing]))
        if not closed_book and (flux := TEXTBOOK_INTRINSIC_FLUX_W_M2.get(real.name)) is not None:
            generated = []
            for body in bodies:
                assert body.giant is not None  # The open-book prior supplies the giant type.
                generated.append(STEFAN_BOLTZMANN * body.giant.internal_temperature_k**4)
            grades.append(grade_numeric("intrinsic_heat_flux_w_m2", flux, generated))
        return grades

    return _exam(real, draw, draws, closed_book, extra)


def exam_moon(real: Body, parent: Body, host: Host, age_years: float, draws: int, closed_book: bool) -> Result:
    """Given the parent and the orbit: roll the parent's history, take the planned moon nearest the
    real orbit, and build it. Origin is graded where the literature agrees on one."""
    hill = pg.calculate_hill_sphere_radius_km(parent.mass_kg, host.mass_kg, parent.heliocentric_distance_au,
                                              parent.orbit.eccentricity)
    target = real.orbit.semi_major_axis_km / parent.radius_km
    parent_target = vagrant_target(host, host.light(parent.heliocentric_distance_au), mass_kg=parent.mass_kg,
                                   radius_km=parent.radius_km, density_kg_m3=parent.density_kg_m3,
                                   age_years=age_years, stellar_density=1.0, icy=parent.composition.ice >= 0.3)

    parent_class = catalog_planet_classes().get(parent.name, parent.type_code)

    def draw(rng: SeededRandom) -> Body:
        events = roll_events(rng, planet_type=parent_class, target=parent_target, hill_radius_km=hill)
        plan = plan_satellites(rng, planet_type=parent_class, mass_kg=parent.mass_kg, radius_km=parent.radius_km,
                               density_kg_m3=parent.density_kg_m3, hill_radius_km=hill, age_years=age_years,
                               equilibrium_temperature_k=parent.equilibrium_temperature_k, events=events)
        spec = min(plan.moons, key=lambda m: abs(math.log(m.semi_major_axis_planet_radii / target)), default=None)
        known = None if closed_book else {"type_code": real.type_code}
        return generate_moon(rng, parent, host, real.orbit.semi_major_axis_km, real.name, body_id=real.id, age_years=age_years,
                             mass_kg=spec.mass_kg if spec else None, variety=spec.variety if spec else None,
                             origin=spec.origin if spec else "unknown",
                             inclination_deg=spec.inclination_deg if spec else None, known=known,
                             tidal_melt_myr=spec.tidal_melt_myr if spec else None,
                             formation_myr=spec.formation_myr if spec else 0.0)

    def extra(real: Body, bodies: list[Body]) -> list[Grade]:
        if real.origin in (None, "unknown"):
            return []
        return [grade_category("origin", real.origin, [b.origin or "unknown" for b in bodies])]

    return _exam(real, draw, draws, closed_book, extra)


def run(draws: int = 200) -> list[Result]:
    sol: StarSystem = next(s for s in load_catalog() if s.name == "Sol System")
    host = Host.single(sol.primary)
    results = []
    for closed_book in (False, True):
        for planet in sol.planets:
            if planet.type_code == "DW" or planet.belt:  # procgen doesn't make these as worlds: nothing to grade
                continue
            results.append(exam_planet(planet, host, sol.age_years, draws, closed_book))
        for name in EXAM_MOONS:
            moon = find_body((sol,), name)
            parent = find_body((sol,), moon.parent)
            results.append(exam_moon(moon, parent, host, sol.age_years, draws, closed_book))
    return results


def report(results: list[Result], draws: int) -> str:
    lines = [f"# Sol exam ({draws} draws per body)", "",
             "Likeness = share of from-scratch draws a teacher would accept as the body (type on closed book, "
             "mass ×2, radius ×1.25, same atmosphere type, and planet temperature ±15%). "
             "Moon temperatures are not graded: the available yardsticks do not measure a common temperature statistic.",
             "Albedo grades use bolometric Bond albedo, not catalog brightness.", "",
             "Intrinsic heat flux (W/m²) is graded only for open-book giants, where the giant type is supplied. "
             "The reference is emitted heat minus absorbed sunlight; it does not enter the likeness score.", "",
             "Triton is not examined individually: draws do not condition on a rare, massive capture. "
             "Neptune's satellite system is still graded.", "",
             "Jupiter and Uranus spacing grades compare the median adjacent period ratio and median gap "
             "in mutual Hill radii among moons at least 200 km in radius, excluding captures. Draws "
             "with no eligible pair are omitted from spacing only; moon counts are graded separately. "
             "Spacing does not diagnose resonance or stability and does not enter likeness.", "",
             "Rotation grades expose limits of the torque model: resonance capture uses fixed orbits and a "
             "nominal permanent figure, while ocean and atmospheric responses are approximate.", "",
             "| Body | Open book | Closed book | Misses (open book) |", "|---|---|---|---|"]
    by_name: dict[str, dict[bool, Result]] = {}
    for r in results:
        by_name.setdefault(r.body, {})[r.closed_book] = r
    for name, pair in by_name.items():
        misses = ", ".join(g.prop for g in pair[False].grades if g.verdict == "miss") or "—"
        lines.append(f"| {name} | {pair[False].likeness:.0%} | {pair[True].likeness:.0%} | {misses} |")
    lines += [
        "", "## Giant temperatures at fixed effective temperature", "",
        "Feed the measured global emission temperature into the 1-bar conversion. "
        "This isolates the atmospheric multiplier from the cooling law; it is not a likeness grade.", "",
        "| Planet | Emitted effective (K) | Observed 1 bar (K) | Observed ratio | Model 1 bar (K) | Model − observed (K) |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, effective in TEXTBOOK_EFFECTIVE_TEMPERATURE_K.items():
        measured = TEXTBOOK_SURFACE_TEMPERATURE_K[name]
        predicted = ONE_BAR_OVER_EFFECTIVE * effective
        lines.append(f"| {name} | {effective:g} | {measured} | {measured / effective:.3f} | "
                     f"{predicted:.1f} | {predicted - measured:+.1f} |")
    for r in results:
        lines += ["", f"## {r.body} — {'closed' if r.closed_book else 'open'} book (likeness {r.likeness:.0%})", "",
                  "| Property | Real | Generated (p5–p95 or top shares) | Score | Verdict |", "|---|---|---|---|---|"]
        lines += [f"| {g.prop} | {g.real} | {g.generated} | {g.score:.2f} | {g.verdict} |" for g in r.grades]
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--draws", type=int, default=200)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    text = report(run(args.draws), args.draws)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
