"""Planetesimal belts: what a system keeps between and beyond its planets, and what that feeds.

* Outer belt (Kuiper-type): every star has one. The Herschel DEBRIS F–K excesses fit a model in which
  all stars are born with a planetesimal belt, and the Kuiper belt sits near that population's median
  [127]; M dwarfs show no drop at matched depth [134] and A stars a similar rate [135], so one rule
  serves every star. The dust fractional luminosity is log-normal around the Kuiper belt's [130] with
  the 1.14 dex width of disc masses that model uses [127, 136]. The belt sits at 73 au (L/L☉)^0.19 with
  17% Gaussian scatter [128] and is r/2 wide, the model's width [127]. Its planetesimal mass scales from
  the Kuiper belt's [129] as f·r² (same size distribution and grain sizes).
* Inner belt (asteroid-type): only where a gas giant orbits beyond the snow line and no planet fills
  the zone between its 4:1 and 2:1 resonances, where a giant stops planets from forming [131]; Sol's
  main belt spans Jupiter's 4:1–2:1 (2.06–3.28 au). No exoplanet measurement constrains inner-belt
  masses, so every inner belt carries the main belt's [129].
* Impact debris: each giant impact leaves a ring at the planet's orbit that stays detectable for
  ~25 Myr [132], sharing the ~0.4 M⊕ a giant-impact stage ejects [133] in proportion to impactor mass.

The vagrant reservoir (bombardment.py) reads `BeltSupply`: the local-belt and comet streams scale with
the belt that feeds them, relative to Sol's, so Sol keeps the lunar calibration.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .bombardment import SNOW_LINE_EQUIVALENT_AU
from .history import poisson
from .model import Belt, Body
from .orbits import rayleigh
from .procgen import SeededRandom

M_EARTH_KG = 5.972e24
MAIN_BELT_MASS_KG = 4.008e-4 * M_EARTH_KG  # [129]
KUIPER_BELT_MASS_KG = 1.97e-2 * M_EARTH_KG  # [129]
KUIPER_BELT_AU = (30.0, 50.0)  # as plotted by [128]; its centre is r/2 wide like the model belts
KUIPER_BELT_LUMINOSITY = 1e-7  # [130]
BELT_RADIUS_AT_1_LSUN_AU = 73.0  # [128]
BELT_RADIUS_EXPONENT = 0.19
BELT_RADIUS_SCATTER = 0.17
BELT_WIDTH = 0.5  # dr/r [127]
LUMINOSITY_SPREAD_DEX = 1.14  # [127, 136]
RESONANCE_EDGES = (4 ** (-2 / 3), 2 ** (-2 / 3))  # 4:1 and 2:1 semi-major axes relative to the giant
IMPACT_DEBRIS_VISIBLE_MYR = 25.0  # [132]
GIANT_IMPACT_EJECTA_KG = 0.4 * M_EARTH_KG  # [133]
DWARF_MASS_FRACTION = 0.5  # reserve at least half the belt mass for unresolved members
DWARF_HILL_SPACING = 2 * math.sqrt(3)  # radial clearance proxy, not an integration

SOL_BELTS = (
    Belt("inner", 5.2026 * RESONANCE_EDGES[0], 5.2026 * RESONANCE_EDGES[1], MAIN_BELT_MASS_KG),
    Belt("outer", *KUIPER_BELT_AU, KUIPER_BELT_MASS_KG, KUIPER_BELT_LUMINOSITY),
)


@dataclass(frozen=True, slots=True)
class BeltSupply:
    """Belt masses relative to Sol's: what the local-belt and comet streams scale with."""

    inner: float = 1.0  # the asteroid-type belt that bombards bodies inside the snow line
    outer: float = 1.0  # the Kuiper-type belt: local belt beyond the snow line, and comets everywhere

    @classmethod
    def of(cls, belts: tuple[Belt, ...]) -> BeltSupply:
        inner = sum(b.mass_kg for b in belts if b.origin == "inner") / MAIN_BELT_MASS_KG
        outer = sum(b.mass_kg for b in belts if b.origin == "outer") / KUIPER_BELT_MASS_KG
        return cls(inner, outer)


def outer_belt(rng: SeededRandom, luminosity_solar: float) -> Belt:
    radius = (BELT_RADIUS_AT_1_LSUN_AU * luminosity_solar ** BELT_RADIUS_EXPONENT
              * max(0.05, 1 + BELT_RADIUS_SCATTER * rng.gauss(0, 1)))  # floor: a 5.6σ tail
    luminosity = KUIPER_BELT_LUMINOSITY * 10 ** (LUMINOSITY_SPREAD_DEX * rng.gauss(0, 1))
    kuiper_radius = sum(KUIPER_BELT_AU) / 2
    mass = KUIPER_BELT_MASS_KG * luminosity / KUIPER_BELT_LUMINOSITY * (radius / kuiper_radius) ** 2
    return Belt("outer", radius * (1 - BELT_WIDTH / 2), radius * (1 + BELT_WIDTH / 2), mass, luminosity)


def inner_belt(planets: list[tuple[float, str]], luminosity_solar: float) -> Belt | None:
    """`planets`: (semi-major axis in au, type code) of every planet the system will have."""
    snow_line_au = SNOW_LINE_EQUIVALENT_AU * math.sqrt(luminosity_solar)
    giants = sorted(a for a, code in planets if code == "GG" and a >= snow_line_au)
    if not giants:
        return None
    low, high = (giants[0] * edge for edge in RESONANCE_EDGES)
    if any(low <= a <= high for a, _ in planets):
        return None
    return Belt("inner", low, high, MAIN_BELT_MASS_KG)


@dataclass(frozen=True, slots=True)
class DwarfPlan:
    distance_au: float
    eccentricity: float
    radius_km: float
    mass_kg: float
    variety: str


def plan_dwarfs(
    rng: SeededRandom, belt: Belt, star_mass_kg: float, occupied: list[tuple[float, float, float]],
) -> list[DwarfPlan]:
    """Resolve the biggest members of a belt; `occupied` entries are (AU, eccentricity, kg)."""
    if belt.origin == "impact_debris":
        return []
    rocky = belt.origin == "inner"
    # Ceres-class for the main belt. For the excited Kuiper population, Petit et al. (2023)
    # §II.3 gives a bright-end slope of 0.14 → cumulative radius slope −0.7 at fixed albedo.
    # Use it only in the dwarf-size regime, not for unresolved asteroids or a galaxy-wide fit.
    low, high, slope = (400, 550, -2.0) if rocky else (500, 1250, -0.7)
    density_low, density_high = (1900, 2500) if rocky else (1300, 2400)
    min_mass = (4 * math.pi / 3) * (low * 1000)**3 * density_low
    budget = DWARF_MASS_FRACTION * belt.mass_kg
    if budget < min_mass:
        return []
    reference, solar_mean = (MAIN_BELT_MASS_KG, 1.0) if rocky else (KUIPER_BELT_MASS_KG, 4.0)
    # Dust brightness is a noisy proxy for the large-body reservoir. The log scaling limits
    # extrapolation from Sol's order-of-magnitude counts without putting a ceiling on multiplicity.
    attempts = poisson(rng, solar_mean * math.log2(1 + belt.mass_kg / reference))
    if not attempts:
        return []
    residents = occupied.copy()
    dwarfs = []
    for _ in range(attempts):
        r = rng.uniform(high**slope, low**slope)**(1 / slope)
        mass = (4 * math.pi / 3) * (r * 1000)**3 * rng.uniform(density_low, density_high)
        if mass > budget:
            continue
        e = rayleigh(rng, 0.05 if rocky else 0.09, 0.25)
        distance = _dwarf_orbit(rng, belt, e, mass, star_mass_kg, residents)
        if distance is None:
            continue
        dwarfs.append(DwarfPlan(distance, e, r, mass, "R" if rocky else "I"))
        residents.append((distance, e, mass))
        budget -= mass
        if budget < min_mass:
            break
    return dwarfs


def _dwarf_orbit(
    rng: SeededRandom, belt: Belt, e: float, mass: float, star_mass: float,
    occupied: list[tuple[float, float, float]],
) -> float | None:
    # The whole orbit stays in the belt. A neighbour excludes its periapsis-to-apoapsis range
    # plus mutual Hill clearance, solved here for the candidate's semi-major axis.
    low, high = belt.inner_au / (1 - e), belt.outer_au / (1 + e)
    if low >= high:
        return None
    spans = [(low, high)]
    for a, neighbor_e, neighbor_mass in occupied:
        k = DWARF_HILL_SPACING / 2 * ((mass + neighbor_mass) / (3 * star_mass))**(1 / 3)
        before = a * (1 - neighbor_e - k) / (1 + e + k)
        after = a * (1 + neighbor_e + k) / (1 - e - k) if 1 - e > k else math.inf
        if before >= high or after <= low:
            continue
        spans = [(lo, hi) for start, end in spans
                 for lo, hi in ((start, min(end, before)), (max(start, after), end)) if lo < hi]
        if not spans:
            return None
    widths = [math.log(end / start) for start, end in spans]
    pick = rng.uniform(0, sum(widths))
    for (start, _), width in zip(spans, widths):
        if pick < width:
            return start * math.exp(pick)
        pick -= width
    return spans[-1][1]


def impact_debris(planets: list[Body], age_myr: float) -> list[tuple[Body, Belt]]:
    """One ring per planet with debris from a recent giant impact or merger."""
    total = sum(e.mass_kg for p in planets for e in p.history if e.kind == "giant_impact")
    recent: dict[str, tuple[Body, float, float]] = {}
    for planet in planets:
        for event in planet.history:
            since = age_myr - event.time_myr
            if not 0 <= since <= IMPACT_DEBRIS_VISIBLE_MYR:
                continue
            ejecta = (GIANT_IMPACT_EJECTA_KG * event.mass_kg / total if event.kind == "giant_impact"
                      else event.ejecta_mass_kg)
            if ejecta:
                _, mass, youngest = recent.get(planet.name, (planet, 0.0, since))
                recent[planet.name] = (planet, mass + ejecta, min(youngest, since))
    return [(planet, Belt("impact_debris", planet.heliocentric_distance_au * (1 - BELT_WIDTH / 2),
                          planet.heliocentric_distance_au * (1 + BELT_WIDTH / 2), mass, age_myr=since))
            for planet, mass, since in recent.values()]
