"""What generation asks of a system's stars: the host a body orbits, and the light it receives.

A body orbits a host: a component (S-type) or a pair (P-type) of a star system's tree of pairs
(BINARY-STARS.md). Generation reads the host's mass, luminosity, disk and stable window, and asks it for
the light at a distance; it never reads a star's fields for physics. Population tables calibrated on
single stars (survey occurrence, period bounds, atmosphere classes) read the host's dominant star. A
single-star host reproduces the single-star formulas exactly.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Union

from . import procgen as pg
from .model import Star, StellarPair
from .orbits import (
    AU_KM,
    SOLAR_LUMINOSITY_W,
    irradiance_w_m2,
    orbital_period_days,
    star_angular_diameter_deg,
)

M_SUN = 1.989e30
DISK_EDGE_AU = 50.0  # Sol's planetesimal disk ends near the Kuiper cliff; disk radii ∝ M★^0.7 (Andrews 2020)
STELLAR_SURFACE_MARGIN = 1.2  # no orbit (or periapsis) within this many stellar radii


@dataclass(frozen=True, slots=True)
class LightSource:
    """One star's light at a body."""

    star: str
    temperature_k: float
    irradiance_w_m2: float
    angular_diameter_deg: float


@dataclass(frozen=True, slots=True)
class Light:
    """What a body at one distance from its host receives."""

    distance_au: float
    luminosity_solar: float
    blackbody_k: float
    sources: tuple[LightSource, ...]

    @property
    def irradiance_w_m2(self) -> float:
        return sum(source.irradiance_w_m2 for source in self.sources)

    @property
    def insolation_equivalent_au(self) -> float:
        return self.distance_au / math.sqrt(self.luminosity_solar)

    @property
    def star_angular_diameter_deg(self) -> float:
        return self.sources[0].angular_diameter_deg

    def equilibrium_temperature_k(self, albedo: float) -> float:
        return self.blackbody_k * (1.0 - albedo) ** (1 / 4)


Node = Union[Star, "Pair"]


@dataclass(frozen=True, slots=True)
class PairOrbit:
    semi_major_axis_au: float
    eccentricity: float
    inclination_deg: float = 0.0
    phase_deg: float = 0.0

    def period_days(self, total_mass_kg: float) -> float:
        return orbital_period_days(self.semi_major_axis_au * AU_KM, total_mass_kg)


def _node_mass(node: Node) -> float:
    return node.mass_kg if isinstance(node, Star) else _node_mass(node.primary) + _node_mass(node.secondary)


def _node_stars(node: Node) -> tuple[Star, ...]:
    if isinstance(node, Star):
        return (node,)
    return _node_stars(node.primary) + _node_stars(node.secondary)


def _node_label(node: Node) -> str:
    if isinstance(node, Star):
        return node.component
    def wrap(part: Node) -> str:
        label = _node_label(part)
        return f"({label})" if isinstance(part, Pair) else label
    return wrap(node.primary) + wrap(node.secondary)


@dataclass(frozen=True, slots=True)
class Pair:
    primary: Node
    secondary: Node
    orbit: PairOrbit

    def __post_init__(self) -> None:
        primary, secondary = self.primary, self.secondary
        if _node_mass(secondary) > _node_mass(primary):
            primary, secondary = secondary, primary
        object.__setattr__(self, "primary", primary)
        object.__setattr__(self, "secondary", secondary)

    @property
    def label(self) -> str:
        return _node_label(self)

    @property
    def mass_kg(self) -> float:
        return _node_mass(self)

    @property
    def period_days(self) -> float:
        return self.orbit.period_days(self.mass_kg)


@dataclass(frozen=True, slots=True)
class Companion:
    star: Star
    distance_au: float
    eccentricity: float


@dataclass(frozen=True, slots=True)
class Host:
    """What a body orbits."""

    label: str
    stars: tuple[Star, ...]
    mass_kg: float
    luminosity_solar: float
    disk_edge_au: float
    inner_au: float
    outer_au: float = math.inf
    companions: tuple[Companion, ...] = ()
    occurrence: float = 1.0

    @classmethod
    def single(cls, star: Star) -> Host:
        return cls(label=star.component, stars=(star,), mass_kg=star.mass_kg, luminosity_solar=star.luminosity_solar,
                   disk_edge_au=DISK_EDGE_AU * (star.mass_kg / M_SUN) ** 0.7,
                   inner_au=STELLAR_SURFACE_MARGIN * star.radius_km / AU_KM)

    @property
    def star(self) -> Star:
        return self.stars[0]

    def light(self, distance_au: float) -> Light:
        if len(self.stars) == 1 and not self.companions:
            star = self.star
            sources = (LightSource(star.name, star.temperature_k, irradiance_w_m2(star, distance_au),
                                   star_angular_diameter_deg(star, distance_au)),)
            blackbody = pg.calculate_equilibrium_temperature(star.temperature_k, star.radius_km, distance_au, 0.0)
            return Light(distance_au, self.luminosity_solar, blackbody, sources)
        entries = [(star, irradiance_w_m2(star, distance_au), star_angular_diameter_deg(star, distance_au))
                   for star in self.stars]
        entries += [(comp.star, comp.star.luminosity_solar * SOLAR_LUMINOSITY_W /
                     (4 * math.pi * (comp.distance_au * AU_KM * 1000) ** 2) /
                     math.sqrt(1 - comp.eccentricity ** 2),
                     star_angular_diameter_deg(comp.star, comp.distance_au)) for comp in self.companions]
        entries.sort(key=lambda entry: entry[1], reverse=True)
        sources = tuple(LightSource(star.name, star.temperature_k, flux, angular)
                        for star, flux, angular in entries)
        flux = sum(entry[1] for entry in entries)
        luminosity = flux * 4 * math.pi * (distance_au * AU_KM * 1000) ** 2 / SOLAR_LUMINOSITY_W
        blackbody = (flux / (4 * 5.670374419e-8)) ** 0.25
        return Light(distance_au, luminosity, blackbody, sources)


def _s_critical(mu: float, e: float) -> float:
    # Holman & Wiegert (1999) Eq. 1; clamp to its fitted range when extrapolating.
    mu, e = min(0.9, max(0.1, mu)), min(0.8, max(0.0, e))
    return 0.464 - 0.380 * mu - 0.631 * e + 0.586 * mu * e + 0.150 * e * e - 0.198 * mu * e * e


def _p_critical(mu: float, e: float) -> float:
    # Holman & Wiegert (1999) Eq. 3; clamp to its fitted range when extrapolating.
    mu, e = min(0.9, max(0.1, mu)), min(0.7, max(0.0, e))
    return 1.60 + 5.10 * e - 2.22 * e * e + 4.12 * mu - 4.27 * e * mu - 5.09 * mu * mu + 4.61 * e * e * mu * mu


def _occurrence(a: float) -> float:
    if a <= 1:
        return 0.0
    if a >= 200:
        return 1.0
    return 0.15 * math.log10(a) / math.log10(10) if a <= 10 else 0.15 + 0.85 * math.log10(a / 10) / math.log10(20)


@dataclass(frozen=True, slots=True)
class StellarEnvironment:
    root: Node

    @classmethod
    def single(cls, star: Star) -> StellarEnvironment:
        return cls(star)

    @property
    def stars(self) -> tuple[Star, ...]:
        """Every component, most massive (the primary, A) first."""
        return tuple(sorted(_node_stars(self.root), key=lambda star: -star.mass_kg))

    @property
    def pairs(self) -> tuple[StellarPair, ...]:
        """The hierarchy as the payload carries it: every pair, outermost first."""
        def visit(node: Node) -> tuple[StellarPair, ...]:
            if isinstance(node, Star):
                return ()
            orbit = node.orbit
            pair = StellarPair(node.label, _node_label(node.primary), _node_label(node.secondary),
                               orbit.semi_major_axis_au, orbit.eccentricity, orbit.inclination_deg, orbit.phase_deg,
                               node.period_days)
            return (pair, *visit(node.primary), *visit(node.secondary))
        return visit(self.root)

    @property
    def hosts(self) -> tuple[Host, ...]:
        result: list[Host] = []

        def visit(node: Node, parent: Pair | None, ancestors: tuple[tuple[Node, Node, Pair], ...],
                  inherited_outer: float = math.inf) -> None:
            outside: list[Companion] = []
            for host_node, sibling, pair in ancestors:
                outside.extend(Companion(star, pair.orbit.semi_major_axis_au, pair.orbit.eccentricity)
                               for star in _node_stars(sibling))
            if isinstance(node, Star):
                inner = STELLAR_SURFACE_MARGIN * node.radius_km / AU_KM
                mass, luminosity, stars = node.mass_kg, node.luminosity_solar, (node,)
                if parent is None:
                    outer, occurrence = inherited_outer, 1.0
                else:
                    sibling = parent.secondary if parent.primary is node else parent.primary
                    outer = min(inherited_outer,
                                0.5 * _s_critical(_node_mass(sibling) / (_node_mass(node) + _node_mass(sibling)),
                                                  parent.orbit.eccentricity) * parent.orbit.semi_major_axis_au)
                    occurrence = _occurrence(parent.orbit.semi_major_axis_au)
            else:
                m1, m2 = _node_mass(node.primary), _node_mass(node.secondary)
                mu = min(m1, m2) / (m1 + m2)
                inner = _p_critical(mu, node.orbit.eccentricity) * node.orbit.semi_major_axis_au
                stars, mass = tuple(sorted(_node_stars(node), key=lambda star: -star.mass_kg)), m1 + m2
                luminosity = sum(star.luminosity_solar for star in stars)
                outer, occurrence = inherited_outer, 1.0
                if parent is not None:
                    sibling = parent.secondary if parent.primary is node else parent.primary
                    outer = min(inherited_outer,
                                0.5 * _s_critical(_node_mass(sibling) / (_node_mass(node) + _node_mass(sibling)),
                                                  parent.orbit.eccentricity) * parent.orbit.semi_major_axis_au)
            disk = min(DISK_EDGE_AU * (mass / M_SUN) ** 0.7, outer)
            host = Host(_node_label(node), stars, mass, luminosity, disk, inner, outer, tuple(outside), occurrence)
            if inner < outer:
                result.append(host)
            if isinstance(node, Pair):
                visit(node.primary, node, ancestors + ((node.primary, node.secondary, node),), outer)
                visit(node.secondary, node, ancestors + ((node.secondary, node.primary, node),), outer)

        visit(self.root, None, ())
        return tuple(result)
