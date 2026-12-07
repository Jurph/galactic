"""Orbits, spin and illumination: where a body is, how it turns, and what light reaches it."""

from __future__ import annotations

import math

from . import procgen as pg
from .model import Atmosphere, Spin, Star, TidalLock
from .procgen import SeededRandom

AU_KM = 1.496e8
SOLAR_LUMINOSITY_W = 3.828e26
EARTH_IRRADIANCE_W_M2 = SOLAR_LUMINOSITY_W / (4 * math.pi * (AU_KM * 1000) ** 2)
G = 6.67430e-11

# Regular moons inside this many parent radii are tidally locked to the parent (Luna ≈ 60 R⊕,
# Iapetus ≈ 59 R♄ are locked); beyond it, irregular captured moons keep their own spin.
MOON_LOCK_LIMIT_PARENT_RADII = 60.0


def orbital_period_days(semi_major_axis_km: float, primary_mass_kg: float) -> float:
    a_m = semi_major_axis_km * 1000
    return 2 * math.pi * math.sqrt(a_m**3 / (G * primary_mass_kg)) / 86400


def rayleigh(rng: SeededRandom, sigma: float, cap: float) -> float:
    return min(cap, sigma * math.sqrt(-2 * math.log(1 - rng.uniform(0, 0.999999))))


def planet_tidal_lock(distance_au: float, mass_kg: float, radius_km: float, star: Star, age_years: float) -> TidalLock:
    return "star" if pg.is_tidally_locked(distance_au, mass_kg, radius_km, star.mass_kg, age_years) else "none"


def moon_tidal_lock(semi_major_axis_km: float, parent_radius_km: float) -> TidalLock:
    return "parent" if semi_major_axis_km < MOON_LOCK_LIMIT_PARENT_RADII * parent_radius_km else "none"


# Star tides despin solid planets on a timescale ∝ a⁶ / M★². Inside this distance (scaled for star
# mass) a 4.6 Gyr solid planet is slowed to a resonant or near-synchronous crawl without locking:
# Mercury (3:2 resonance, 59 d) and Venus (243 d) are despun; Earth (1.0 AU) is not.
DESPIN_LIMIT_AU_SOLAR = 0.8


def tidally_despun(distance_au: float, star: Star, type_code: str) -> bool:
    if type_code in ("GG", "IG"):
        return False
    return distance_au < DESPIN_LIMIT_AU_SOLAR * (star.mass_kg / 1.989e30) ** (1 / 3)


def generate_spin(
    rng: SeededRandom, *, kind: str, type_code: str, lock: TidalLock, orbital_period_days_: float,
    despun: bool = False,
) -> Spin:
    """Rotation and obliquity. Locked bodies rotate once per orbit around what they're locked to;
    tides also erode their obliquity. Despun planets crawl at a fraction-to-few of their orbital
    period, with obliquity damped to ~0 or flipped (Venus). Free rotators draw from
    Solar-System-shaped tables."""
    pole_longitude = rng.uniform(0, 360)
    if lock != "none":
        return Spin(orbital_period_days_ * 24, abs(rng.gauss(0, 1.5)), pole_longitude, lock)
    if despun:
        period = orbital_period_days_ * 24 * math.exp(rng.uniform(math.log(0.3), math.log(3.0)))
        tilt = abs(rng.gauss(0, 1))  # tides damp obliquity toward the Cassini state (Mercury 0.03°)
        return Spin(period, 180 - tilt if rng.uniform(0, 1) < 0.3 else tilt, pole_longitude, lock)
    if type_code in ("GG", "IG"):
        period = rng.uniform(9, 18) if type_code == "GG" else rng.uniform(13, 20)
    elif kind == "moon":  # irregular captured moons
        period = rng.lognormvariate(math.log(10), 0.7)
    else:
        period = min(6000.0, max(4.0, rng.lognormvariate(math.log(24), 0.9)))
    # Primordial obliquity from accretion and spin-orbit resonances (Saturn and Neptune ≈ 27–28°);
    # large and retrograde tilts come from giant impacts in the planet's history.
    tilt = min(60.0, abs(rng.gauss(0, 15)))
    return Spin(period, tilt, pole_longitude, lock)


def irradiance_w_m2(star: Star, distance_au: float) -> float:
    return star.luminosity_solar * SOLAR_LUMINOSITY_W / (4 * math.pi * (distance_au * AU_KM * 1000) ** 2)


def star_angular_diameter_deg(star: Star, distance_au: float) -> float:
    return math.degrees(2 * math.asin(star.radius_km / (distance_au * AU_KM)))


def terminator_width_deg(star_diameter_deg: float, atmosphere: Atmosphere, radius_km: float) -> float:
    """Dark-side reach of the stellar limb plus the dip to a spherical scattering layer."""
    twilight = 0.0
    if atmosphere.present and atmosphere.scale_height_km > 0:
        height_km = atmosphere.scale_height_km * min(math.log1p(10 * atmosphere.surface_pressure_bar), 6.0)
        # Equivalent to acos(R / (R + h)), without rounding away very thin layers.
        twilight = math.degrees(2 * math.asin(math.sqrt(height_km / (2 * (radius_km + height_km)))))
    return star_diameter_deg / 2 + twilight


def subsolar_latitude_deg(axial_tilt_deg: float, pole_longitude_deg: float, heliocentric_longitude_deg: float) -> float:
    """Season at epoch: the star sits at heliocentric longitude + 180° as seen from the body."""
    star_longitude = heliocentric_longitude_deg + 180
    return math.degrees(math.asin(
        math.sin(math.radians(axial_tilt_deg)) * math.cos(math.radians(star_longitude - pole_longitude_deg))
    ))


def planetshine_ratio(parent_albedo: float, parent_radius_km: float, semi_major_axis_km: float) -> float:
    """Light from a full parent relative to direct starlight (Lambert sphere, 2/3 phase integral)."""
    return parent_albedo * (parent_radius_km / semi_major_axis_km) ** 2 * 2 / 3
