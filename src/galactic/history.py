"""Encounter histories: what passed through, what hit, what was caught, and what it did to the moons.

Picture each system painted black with three zones around every planet:

* green (shove): a near pass inside the Hill sphere bends the vagrant and can strip distant moons;
* amber (capture): only possible with an energy sink (gas drag while the circumplanetary disk
  lasts, binary exchange, collision, tidal shredding); wide early, nearly closed today;
* red (impact): the planet's radius enlarged by gravitational focusing, √(1 + v_esc²/v∞²), so slow
  native bodies see a far bigger target than fast interstellar ones.

Every wanderer comes from one reservoir (bombardment.py): leftover planetesimals early, then the local
belt, comets and interstellar bodies on a steady tail, all on one size law and one clock. Impacts,
captures and shreddings are passes inside the radius, the Hill sphere or the Roche limit, times an
efficiency. Interstellar bodies are common but small and fast (≈0.1 au⁻³ for 'Oumuamua-sized bodies,
Do, Tucker & Tonry 2018) and almost never caught. Only massive wanderers (stars, rogue planets) can
strip moons, and at field densities they almost never come close enough.

A captured vagrant keeps the composition of the reservoir it came from, not of its new parent:
metallic and icy moons can orbit planets that could never have formed them.

Giant impacts (embryos) and internal events stay procgen tables calibrated to formation simulations and
to Sol, where all six moon-bearing planets show a different history: Earth (giant impact), Mars (impact
or partial capture; Kegerreis et al. 2025), Jupiter (native resonant chain, Sasaki et al. 2010, plus
captured irregulars), Saturn (native moons lost with one survivor and icy rings, Canup 2010), Uranus
(giant impact and impact-disk moons, Ida et al. 2020), Neptune (captured Triton wrecked the native moons,
Agnor & Hamilton 2006; a ~1–2% draw under the shared reservoir).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from .bombardment import (
    MASSIVE_CAPTURE_MIN_KG, VARIETY_DENSITY, Target, flyby_mean, sample_binary_captures, sample_encounters,
    sample_primordial_exchanges,
)
from .model import Event, Rings, Spin
from .orbits import G, MOMENT_OF_INERTIA_FACTOR, SATELLITE_HILL_FRACTION, roche_limit_planet_radii
from .procgen import SeededRandom

JUPITER_MASS_KG = 1.898e27
MIN_MAJOR_MOON_KG = 6e19  # ~200 km radius at icy-moon density
SATELLITE_MASS_RATIO = (5e-5, 3e-4)  # native regular satellites / giant mass (Canup & Ward 2006)
IMPACT_DISK_MASS_RATIO = (3e-5, 1.5e-4)  # moons re-formed from an ice giant's impact vapor disk (Uranus 1.0e-4)

# Giant impacts are embryo collisions in the planet-forming era: a population apart from the size-law
# vagrants (bombardment.py), which can't reach them. Poisson means over a planet's history.
GIANT_IMPACT_RATE = {"SI": 1.0, "TE": 1.5, "SE": 1.5, "CT": 0.5, "IG": 1.0, "GG": 0.3, "AB": 0.0}
IMPACTOR_MASS_RATIO = {"rocky": (0.005, 0.3), "IG": (0.005, 0.2), "GG": (0.001, 0.03)}
MOON_FORMING_IMPACT_RATIO = 0.02  # smaller impactors don't loft a moon-forming disk
DESTABILIZATION_RATE = 0.1  # giants with ≥3 moons: a mid-sized moon torn apart (Chrysalis)
# Rocky partial captures remain a separate Roche-shredding channel (Kegerreis 2025).
PARTIAL_CAPTURE_EFFICIENCY = 7.6e-5  # per Roche-limit pass of a 1e16–1e19 kg body at the reference speed
PARTIAL_REFERENCE_VINF_KM_S = 10.8  # Mars's disk vagrants
PARTIAL_CAPTURE_MASS_KG = (1e16, 1e19)
MOON_STRIPPING_HILL_FRACTION = 0.3  # a massive wanderer this deep in the Hill sphere strips distant moons
DISRUPTIVE_CAPTURE_CHANCE = 0.7  # a capture outweighing the native moons spirals in and wrecks them
ROCKY_CAPTURE_MAX_KG = 2e21
SOURCE_NOTES = {"native": "a leftover planetesimal", "reservoir": "from the local belt",
                "comet": "a comet from the outer reservoir", "interstellar": "an interstellar wanderer"}

ROCKY_TYPES = frozenset({"SI", "TE", "SE", "CT", "AB"})


@dataclass(frozen=True, slots=True)
class MoonPlan:
    semi_major_axis_planet_radii: float
    origin: str
    mass_kg: float | None  # None: procgen's moon-size table draws it
    variety: str | None = None  # None: procgen picks by parent and distance
    inclination_deg: float | None = None  # > 90 is retrograde
    tidal_melt_myr: float | None = None  # when circularization tides stopped melting it (Triton)
    formation_myr: float = 0.0  # when this moon formed or was captured by the current parent
    eccentricity: float | None = None


@dataclass(frozen=True, slots=True)
class SatellitePlan:
    moons: tuple[MoonPlan, ...]
    rings: Rings | None
    events: tuple[Event, ...]


def poisson(rng: SeededRandom, mean: float) -> int:
    """Knuth's method; means here are small."""
    if mean <= 0:
        return 0
    limit, count, product = math.exp(-mean), 0, rng.uniform(0, 1)
    while product > limit:
        count += 1
        product *= rng.uniform(0, 1)
    return count


def log_uniform(rng: SeededRandom, low: float, high: float) -> float:
    return math.exp(rng.uniform(math.log(low), math.log(high)))


def _family(planet_type: str) -> str:
    return "rocky" if planet_type in ROCKY_TYPES else planet_type


def _diameter_m(mass_kg: float, density: float) -> float:
    return (6 * mass_kg / (math.pi * density)) ** (1 / 3)


def roll_events(rng: SeededRandom, *, planet_type: str, target: Target, hill_radius_km: float) -> tuple[Event, ...]:
    """Draw the planet's encounters and internal events, oldest first."""
    age_myr = target.age_years / 1e6
    mass_kg = target.mass_kg
    family = _family(planet_type)
    events: list[Event] = []

    for _ in range(poisson(rng, GIANT_IMPACT_RATE.get(planet_type, 0.0))):
        ratio = log_uniform(rng, *IMPACTOR_MASS_RATIO["rocky" if family == "rocky" else planet_type])
        time_myr = log_uniform(rng, 5, 150)
        if time_myr <= age_myr:
            events.append(Event("giant_impact", time_myr, "native", ratio * mass_kg, "R",
                                f"impactor {ratio:.3f} planet masses"))

    cap = ROCKY_CAPTURE_MAX_KG if family == "rocky" else MASSIVE_CAPTURE_MIN_KG
    for encounter, orbit in sample_binary_captures(
        rng, target, hill_radius_km=hill_radius_km, min_mass_kg=MIN_MAJOR_MOON_KG, max_mass_kg=cap,
    ):
        events.append(Event("capture", encounter.time_myr, encounter.source, encounter.mass_kg,
                            encounter.variety, SOURCE_NOTES[encounter.source], capture_orbit=orbit))
    if planet_type == "IG":
        for encounter, orbit in sample_primordial_exchanges(rng, target, hill_radius_km=hill_radius_km):
            events.append(Event("capture", encounter.time_myr, encounter.source, encounter.mass_kg, encounter.variety,
                                "cold primordial binary exchange", capture_orbit=orbit, primordial_exchange=True))

    if family == "rocky":  # shredded inside the Roche limit, some debris kept
        low, high = PARTIAL_CAPTURE_MASS_KG
        roche_km = roche_limit_planet_radii(target.density_kg_m3, VARIETY_DENSITY["R"]) * target.radius_km
        for e in sample_encounters(rng, target, pass_radius_km=roche_km,
                                   smallest_m=_diameter_m(low, max(VARIETY_DENSITY.values())),
                                   largest_m=_diameter_m(high, min(VARIETY_DENSITY.values())),
                                   efficiency=lambda v_inf: PARTIAL_CAPTURE_EFFICIENCY
                                   * (PARTIAL_REFERENCE_VINF_KM_S / v_inf) ** 2):
            if low <= e.mass_kg <= high:
                events.append(Event("partial_capture", e.time_myr, e.source, e.mass_kg, e.variety,
                                    "shredded inside the Roche limit; debris captured"))

    if planet_type == "GG" and rng.uniform(0, 1) < 1 - min(0.9, max(0.25, mass_kg / JUPITER_MASS_KG)):
        # No inner disk cavity to halt migration: moons spiral in, the last one survives (Sasaki et al. 2010).
        time_myr = rng.uniform(1, 10)
        if time_myr <= age_myr:
            events.append(Event("moon_loss", time_myr, "internal", 0.0, "I",
                                "native moons migrated into the planet; the last survived"))

    if planet_type in ("GG", "IG"):
        for _ in range(poisson(rng, DESTABILIZATION_RATE * age_myr / 4600)):
            events.append(Event("destabilization", rng.uniform(max(0.0, age_myr - 1000), age_myr), "internal",
                                0.0, "I", "a mid-sized moon destabilized and torn apart"))

    # Only massive wanderers (stars, rogue planets) can strip moons; at field densities this is rare.
    for _ in range(poisson(rng, flyby_mean(target, MOON_STRIPPING_HILL_FRACTION * hill_radius_km))):
        events.append(Event("near_encounter", rng.uniform(0, age_myr), "interstellar", 0.0, "",
                            "a passing star or rogue planet"))

    return tuple(sorted(events, key=lambda e: e.time_myr))


def apply_impacts_to_spin(rng: SeededRandom, spin: Spin, events: tuple[Event, ...], mass_kg: float,
                          radius_km: float, *, giant: bool) -> Spin:
    """Each giant impact adds its angular momentum (impactor mass × escape speed × impact parameter,
    uniform over the disk) to the spin's: a Mars-sized hit flips an Earth, Jupiter barely notices an
    Earth-mass one. The vector sum changes both the period and pole."""
    radius_m = radius_km * 1000
    escape = math.sqrt(2 * G * mass_kg / radius_m)
    inertia = MOMENT_OF_INERTIA_FACTOR["giant" if giant else "solid"] * mass_kg * radius_m**2
    spin_l = inertia * math.tau / (spin.rotation_period_hours * 3600)
    breakup = math.sqrt(G * mass_kg / radius_m**3)
    tilt, longitude = math.radians(spin.axial_tilt_deg), math.radians(spin.pole_longitude_deg)
    angular = [spin_l * math.sin(tilt) * math.cos(longitude), spin_l * math.sin(tilt) * math.sin(longitude),
               spin_l * math.cos(tilt)]
    hit = False
    for event in events:
        if event.kind != "giant_impact":
            continue
        hit = True
        impact_l = event.mass_kg * escape * radius_m * math.sqrt(rng.uniform(0, 1))
        z = rng.uniform(-1, 1)
        azimuth = rng.uniform(0, 2 * math.pi)
        direction = [math.sqrt(1 - z * z) * math.cos(azimuth), math.sqrt(1 - z * z) * math.sin(azimuth), z]
        angular = [a + impact_l * d for a, d in zip(angular, direction)]
    if not hit:
        return spin
    x, y, z = angular
    transverse = math.hypot(x, y)
    omega = min(breakup, max(math.hypot(transverse, z) / inertia, math.ulp(breakup)))
    return Spin(math.tau / (omega * 3600), math.degrees(math.atan2(transverse, z)),
                math.degrees(math.atan2(y, x)) % 360, "none")


def _cross(a: list[float], b: list[float]) -> list[float]:
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _normalize(v: list[float]) -> list[float]:
    length = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / length for x in v]


RING_DENSITY = {"ice": 920.0, "rock": 2500.0, "dust": 1500.0}
SURFACE_DENSITY_PER_UNIT_TAU = 400.0  # kg/m²; Saturn's main rings ≈ 1.5e19 kg over ≈ 4e16 m² at τ ≈ 1
POLLUTION_TIMESCALE_MYR = 1000.0  # meteoroid dust darkens ice rings (the Cassini young-ring argument)
ICE_RING_MAX_K = 150.0  # warmer than this, ring ice sublimates and the rock left behind is the ring


def make_rings(origin: str, composition: str, mass_kg: float, age_myr: float, *,
               planet_radius_km: float, planet_density_kg_m3: float) -> Rings:
    outer = roche_limit_planet_radii(planet_density_kg_m3, RING_DENSITY[composition])
    inner = min(outer * 0.6, 1.1 + 0.2 * (outer - 1.1))
    area = math.pi * ((outer * planet_radius_km * 1000) ** 2 - (inner * planet_radius_km * 1000) ** 2)
    pristine = {"ice": 0.6, "rock": 0.15, "dust": 0.1}[composition]
    albedo = 0.05 + (pristine - 0.05) * math.exp(-age_myr / POLLUTION_TIMESCALE_MYR)
    return Rings(origin=origin, composition=composition, inner_radius_planet_radii=inner,
                 outer_radius_planet_radii=outer, optical_depth=mass_kg / area / SURFACE_DENSITY_PER_UNIT_TAU,
                 mass_kg=mass_kg, albedo=albedo, age_myr=age_myr)


# Inner Lindblad resonances (p:q) where a moon clears ring material, strongest first. Saturn's Cassini
# Division sits at Mimas's 2:1 (a·2^(-2/3) = 1.94 R♄; observed 1.95–2.03).
RESONANCES = ((2, 1, 1.0), (3, 2, 0.6), (3, 1, 0.5), (4, 3, 0.4))
MIMAS_MASS_RATIO = 6.6e-8  # Mimas / Saturn; its 2:1 gap is ~0.08 R♄ wide
MAX_RING_GAPS = 4


def with_resonance_gaps(rings: Rings | None, moons: list[tuple[float, float]], planet_mass_kg: float) -> Rings | None:
    """Add gaps where the planet's moons resonate inside the rings. `moons` are (semi-major axis in
    planet radii, mass in kg). Width scales with the cube root of the moon's mass."""
    if rings is None:
        return None
    gaps = []
    for semi_major_axis, mass in moons:
        width = min(0.12, 0.08 * (mass / planet_mass_kg / MIMAS_MASS_RATIO) ** (1 / 3))
        for p, q, depth in RESONANCES:
            radius = semi_major_axis * (q / p) ** (2 / 3)
            if rings.inner_radius_planet_radii < radius < rings.outer_radius_planet_radii and width > 0.003:
                gaps.append((radius, width, depth))
    gaps.sort(key=lambda g: -g[1] * g[2])  # widest and deepest first
    return replace(rings, gaps=tuple(gaps[:MAX_RING_GAPS]))


def _native_moons(rng: SeededRandom, planet_type: str, mass_kg: float, loss: Event | None) -> list[MoonPlan]:
    if planet_type not in ("GG", "IG"):
        return []  # solid planets' moons come from impacts and captures
    budget = mass_kg * log_uniform(rng, *SATELLITE_MASS_RATIO)
    if loss is not None:  # Saturn: one survivor holds nearly everything; a long tail of mid-sized moons
        survivor_orbit = rng.uniform(15, 25)
        survivor_mass = budget * rng.uniform(0.85, 0.98)
        moons = [MoonPlan(survivor_orbit, "native", survivor_mass)]
        remaining = budget - survivor_mass
        for _ in range(poisson(rng, 4.0)):
            distance = rng.uniform(3, 12)
            mass = min(remaining, budget * log_uniform(rng, 3e-4, 0.03))
            if mass < MIN_MAJOR_MOON_KG:
                if remaining < MIN_MAJOR_MOON_KG:
                    break
                continue
            moons.append(MoonPlan(distance, "ring_spawned", mass, formation_myr=loss.time_myr))
            remaining -= mass
    else:  # Jupiter: a resonant chain of comparable moons; ice giants: a few modest ones
        # Preserve the previous mean candidate supply, not its arbitrary maximum.
        count = poisson(rng, 4.0 if planet_type == "GG" else 3.5)
        weights = [rng.uniform(0.4 if planet_type == "GG" else 0.2, 1.0) for _ in range(count)]
        distance = rng.uniform(5, 7)
        moons = []
        for weight in weights:
            moons.append(MoonPlan(distance, "native", budget * weight / sum(weights)))
            distance *= rng.uniform(1.4, 1.8)
    return [m for m in moons if m.mass_kg >= MIN_MAJOR_MOON_KG]


def plan_satellites(
    rng: SeededRandom, *, planet_type: str, mass_kg: float, radius_km: float, density_kg_m3: float,
    hill_radius_km: float, age_years: float, equilibrium_temperature_k: float, events: tuple[Event, ...],
) -> SatellitePlan:
    """Native moons first, then every event in time order rewrites the system."""
    age_myr = age_years / 1e6
    family = _family(planet_type)
    hill_planet_radii = hill_radius_km / radius_km
    loss = next((e for e in events if e.kind == "moon_loss"), None)
    moons = _native_moons(rng, planet_type, mass_kg, loss)
    rings: list[Rings] = []
    final_events: list[Event] = []

    def ring(origin: str, composition: str, mass: float, event_time: float) -> None:
        if composition == "ice" and equilibrium_temperature_k > ICE_RING_MAX_K:
            composition, mass = "rock", mass * 0.1  # only the silicate fraction survives
        rings.append(make_rings(origin, composition, mass, age_myr - event_time,
                                planet_radius_km=radius_km, planet_density_kg_m3=density_kg_m3))

    def rebuild_disk(budget: float, time_myr: float) -> None:
        moons[:] = [m for m in moons if m.origin == "captured"]
        weights = [rng.uniform(0.2, 1.0) for _ in range(poisson(rng, 4.0))]
        weight_sum = sum(weights)
        distance = rng.uniform(5, 8)
        for weight in weights:
            mass = budget * weight / weight_sum
            if mass >= MIN_MAJOR_MOON_KG:
                moons.append(MoonPlan(distance, "impact_debris", mass, formation_myr=time_myr))
            distance *= rng.uniform(1.4, 1.9)

    if loss is not None:
        ring("stripped_mantle", "ice", log_uniform(rng, 3e18, 1e20), loss.time_myr)

    for event in events:
        if event.kind == "planetary_merger":
            if event.disk_mass_kg >= MIN_MAJOR_MOON_KG:
                rebuild_disk(event.disk_mass_kg, event.time_myr)
            else:
                moons = [m for m in moons if m.origin == "captured"]
            final_events.append(event)
        elif event.kind == "giant_impact":
            ratio = event.mass_kg / mass_kg
            if family == "rocky" and ratio >= MOON_FORMING_IMPACT_RATIO and rng.uniform(0, 1) < 0.6:
                moons = [m for m in moons if m.origin != "impact_debris"]  # a later impact resets the last disk
                moons.append(MoonPlan(rng.uniform(10, 60), "impact_debris", event.mass_kg * rng.uniform(0.02, 0.15),
                                      "R", formation_myr=event.time_myr))
            elif planet_type == "IG" and ratio >= MOON_FORMING_IMPACT_RATIO:
                rebuild_disk(mass_kg * log_uniform(rng, *IMPACT_DISK_MASS_RATIO), event.time_myr)
                if rng.uniform(0, 1) < 0.5:
                    ring("impact_debris", "dust", log_uniform(rng, 1e13, 1e16), event.time_myr)
            final_events.append(event)
        elif event.kind == "capture":
            native_mass = sum(m.mass_kg or 0.0 for m in moons if m.origin in ("native", "impact_debris", "ring_spawned"))
            if event.primordial_exchange and native_mass and event.mass_kg >= 0.5 * native_mass \
                    and rng.uniform(0, 1) < DISRUPTIVE_CAPTURE_CHANCE:
                # Triton: the capture circularizes inward on a retrograde orbit and wrecks the native moons;
                # their debris re-accretes into small inner moons and dusty rings.
                # Circularizing takes 10^8–10^9 yr of tides that melt the moon (Ross & Schubert 1990; Correia
                # 2009): its surface clock starts when that ends.
                melted = event.time_myr + log_uniform(rng, 100, 1000)
                moons = [m for m in moons if m.origin == "captured"]
                moons.append(MoonPlan(rng.uniform(10, 20), "captured", event.mass_kg, event.variety,
                                      rng.uniform(140, 170), tidal_melt_myr=min(melted, age_myr),
                                      formation_myr=event.time_myr))
                remaining = native_mass
                for _ in range(poisson(rng, 2.5)):
                    distance = rng.uniform(2.2, 5)
                    mass = min(remaining, log_uniform(rng, 1e17, 5e19))
                    if mass < 1e17:
                        break
                    moons.append(MoonPlan(distance, "reaccreted", mass, formation_myr=event.time_myr))
                    remaining -= mass
                ring("capture_debris", "dust", log_uniform(rng, 1e14, 1e17), event.time_myr)
                final_events.append(replace(event, kind="disruptive_capture",
                                            note=event.note + "; native moons destroyed, debris re-accreted"))
            else:
                retrograde = rng.uniform(0, 1) < 0.4
                orbit = event.capture_orbit
                distance = (orbit.semi_major_axis_km / radius_km if orbit
                            else hill_planet_radii * rng.uniform(0.1, SATELLITE_HILL_FRACTION))
                moons.append(MoonPlan(distance, "captured", event.mass_kg, event.variety,
                                      rng.uniform(100, 170) if retrograde else rng.uniform(5, 60),
                                      formation_myr=event.time_myr, eccentricity=orbit.eccentricity if orbit else None))
                final_events.append(event)
        elif event.kind == "partial_capture":
            # A new debris disk sweeps the same low orbits: older moonlets are ground up or absorbed.
            moons = [m for m in moons if m.origin != "disruption_debris"]
            pieces = rng.randint(1, 2)
            for _ in range(pieces):
                moons.append(MoonPlan(rng.uniform(2, 7), "disruption_debris", event.mass_kg / pieces,
                                      event.variety, abs(rng.gauss(0, 1.5)), formation_myr=event.time_myr))
            final_events.append(event)
        elif event.kind in ("near_encounter", "planetary_scatter", "planetary_ejection"):
            distant = [m for m in moons if m.semi_major_axis_planet_radii > 0.2 * hill_planet_radii]
            if distant and rng.uniform(0, 1) < 0.3:
                victim = distant[rng.randint(0, len(distant) - 1)]
                moons.remove(victim)
                event = replace(event, note=event.note + "; a close pass stripped a distant moon")
            final_events.append(event)
        elif event.kind == "destabilization":
            candidates = sorted((m for m in moons if m.origin != "captured"), key=lambda m: m.mass_kg or 0.0)[:-1]
            if len(candidates) >= 2:
                victim = candidates[rng.randint(0, len(candidates) - 1)]
                moons.remove(victim)
                ring("disrupted_moon", "ice", min(victim.mass_kg or 1e19, 1e20) * rng.uniform(0.01, 0.2), event.time_myr)
                final_events.append(replace(event, mass_kg=victim.mass_kg or 0.0))
        else:
            final_events.append(event)

    moons = [m for m in moons if m.semi_major_axis_planet_radii < SATELLITE_HILL_FRACTION * hill_planet_radii]
    moons.sort(key=lambda m: m.semi_major_axis_planet_radii)
    visible = max(rings, key=lambda r: r.optical_depth * r.albedo, default=None)
    return SatellitePlan(moons=tuple(moons), rings=visible, events=tuple(final_events))
