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
from .model import Belt, Body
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
