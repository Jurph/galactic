"""What generation asks of a system's stars: the host a body orbits, and the light it receives.

A body orbits a host: one star today, a component or a pair once systems have several stars
(BINARY-STARS.md). Generation reads the host's mass, luminosity, disk and stable window, and asks it for
the light at a distance; it never reads a star's fields for physics. Population tables calibrated on
single stars (survey occurrence, period bounds, atmosphere classes) read the host's dominant star. A
single-star host reproduces the single-star formulas exactly.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from . import procgen as pg
from .model import Star
from .orbits import AU_KM, irradiance_w_m2, star_angular_diameter_deg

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
    luminosity_solar: float  # of the single star that would give the same flux at this distance
    blackbody_k: float  # equilibrium temperature at zero albedo
    sources: tuple[LightSource, ...]  # brightest first

    @property
    def irradiance_w_m2(self) -> float:
        return sum(source.irradiance_w_m2 for source in self.sources)

    @property
    def insolation_equivalent_au(self) -> float:
        """The distance from Sol that receives the same flux."""
        return self.distance_au / math.sqrt(self.luminosity_solar)

    @property
    def star_angular_diameter_deg(self) -> float:
        return self.sources[0].angular_diameter_deg

    def equilibrium_temperature_k(self, albedo: float) -> float:
        return self.blackbody_k * (1.0 - albedo) ** (1 / 4)


@dataclass(frozen=True, slots=True)
class Host:
    """What a body orbits."""

    label: str  # "A"
    stars: tuple[Star, ...]  # the stars inside the body's orbit, dominant first
    mass_kg: float  # Kepler mass
    luminosity_solar: float
    disk_edge_au: float  # where the protoplanetary disk ended
    inner_au: float  # no orbit or periapsis closer
    outer_au: float = math.inf  # no stable orbit farther

    @classmethod
    def single(cls, star: Star) -> Host:
        return cls(label=star.component, stars=(star,), mass_kg=star.mass_kg, luminosity_solar=star.luminosity_solar,
                   disk_edge_au=DISK_EDGE_AU * (star.mass_kg / M_SUN) ** 0.7,
                   inner_au=STELLAR_SURFACE_MARGIN * star.radius_km / AU_KM)

    @property
    def star(self) -> Star:
        """The dominant star, for population tables keyed by stellar type."""
        return self.stars[0]

    def light(self, distance_au: float) -> Light:
        sources = tuple(LightSource(star.name, star.temperature_k, irradiance_w_m2(star, distance_au),
                                    star_angular_diameter_deg(star, distance_au)) for star in self.stars)
        dominant = self.star
        blackbody = pg.calculate_equilibrium_temperature(dominant.temperature_k, dominant.radius_km, distance_au, 0.0)
        return Light(distance_au, self.luminosity_solar, blackbody, sources)
