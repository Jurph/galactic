"""Orbits, spin and illumination: where a body is, how it turns, and what light reaches it."""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from .model import Atmosphere, Body, Orbit, Spin, Star
from .procgen import SeededRandom

AU_KM = 1.496e8
SOLAR_LUMINOSITY_W = 3.828e26
EARTH_IRRADIANCE_W_M2 = SOLAR_LUMINOSITY_W / (4 * math.pi * (AU_KM * 1000) ** 2)
G = 6.67430e-11

SECONDS_PER_YEAR = 365.25 * 86400
MOMENT_OF_INERTIA_FACTOR = {"solid": 0.33, "giant": 0.25}
# Effective k2/Q at Earth's semidiurnal forcing rate, not measured population distributions.
SOLID_K2_OVER_Q = 1e-3
GIANT_K2_OVER_Q = 1e-5
OCEAN_K2_OVER_Q = 0.02  # Earth-order semidiurnal ocean loss at 71% liquid coverage.
REFERENCE_SPIN = math.tau / 86400
ROCKY_TRIAXIALITY = 1e-4  # (B−A)/C of the permanent equatorial figure.
MAX_RESONANT_OBLIQUITY_DEG = 30  # restrict the planar capture approximation to modest starting tilts
MAX_RESONANT_HARMONIC = 8  # k = 2ω/n; include 3:2, 2:1, 5:2, 3:1, 7:2, 4:1
SATELLITE_HILL_FRACTION = 0.4


def roche_limit_planet_radii(planet_density_kg_m3: float, satellite_density_kg_m3: float) -> float:
    return 2.44 * (planet_density_kg_m3 / satellite_density_kg_m3) ** (1 / 3)


def orbital_period_days(semi_major_axis_km: float, primary_mass_kg: float) -> float:
    a_m = semi_major_axis_km * 1000
    return 2 * math.pi * math.sqrt(a_m**3 / (G * primary_mass_kg)) / 86400


def _tilt_about_node(pole: tuple[float, float, float], tilt: float,
                     node: float) -> tuple[float, float, float]:
    """Rotate a pole from a reference plane into a plane tilted about its ascending node."""
    nx, ny = math.cos(node), math.sin(node)
    x, y, z = pole
    along, across = nx * x + ny * y, nx * y - ny * x
    c, s = math.cos(tilt), math.sin(tilt)
    transverse = across * c - z * s
    return nx * along - ny * transverse, ny * along + nx * transverse, across * s + z * c


def regular_moon_plane(moon: Orbit, planet: Body, stellar_mass_kg: float) -> tuple[float, float]:
    """Return system-frame inclination and node for a disk moon scattered around its Laplace plane."""
    # Ragozzine & Wolf (2009), §2.2: first-order hydrostatic rotational J2 = k2 q / 3.
    # Fluid Love number proxies, not measured interiors or dissipative k2/Q.
    k2 = 0.5 if planet.type_code == "GG" else 0.4 if planet.type_code == "IG" else 0.9
    spin_rate = math.tau / (3600 * planet.spin.rotation_period_hours)
    j2 = k2 * spin_rate**2 * (planet.radius_km * 1000)**3 / (3 * G * planet.mass_kg)
    orbit = planet.orbit
    a = moon.semi_major_axis_km
    # Tremaine, Touma & Namouni (2009), eqs. 22–24, circular test particle.
    # The quadrupole and stellar tide compete with strength ratio 2 (r_L / a)^5.
    bulge = (2 * j2 * (planet.radius_km / a)**2 * (orbit.semi_major_axis_km / a)**3
             * (1 - orbit.eccentricity**2)**1.5 * planet.mass_kg / stellar_mass_kg)
    obliquity = math.radians(planet.spin.axial_tilt_deg)
    tilt = 0.5 * math.atan2(bulge * math.sin(2 * obliquity), 1 + bulge * math.cos(2 * obliquity))
    # The torques determine an unoriented plane. Keep the branch prograde with the equator.
    if obliquity > math.pi / 2:
        tilt += math.pi
    local_i, local_node = math.radians(moon.inclination_deg), math.radians(moon.ascending_node_deg)
    sin_i = math.sin(local_i)
    pole = (sin_i * math.sin(local_node), -sin_i * math.cos(local_node), math.cos(local_i))
    pole = _tilt_about_node(pole, tilt, math.radians(planet.spin.pole_longitude_deg) + math.pi / 2)
    x, y, z = _tilt_about_node(pole, math.radians(orbit.inclination_deg), math.radians(orbit.ascending_node_deg))
    return math.degrees(math.atan2(math.hypot(x, y), z)), math.degrees(math.atan2(x, -y)) % 360


def rayleigh(rng: SeededRandom, sigma: float, cap: float) -> float:
    return min(cap, sigma * math.sqrt(-2 * math.log(1 - rng.uniform(0, 0.999999))))


def _thermal_response(atmosphere: Atmosphere, flux: float) -> tuple[float, float]:
    """Leconte et al. (2015), Table 1. Interpolation is a proxy, not a circulation model."""
    pressure = atmosphere.surface_pressure_bar
    if pressure <= 0 or flux <= 0:
        return 0.0, 0.0
    if atmosphere.kind in ("N2", "N2_O2"):
        irradiation = min(1.0, max(0.0, (flux - 450) / (1366 - 450)))
        p = min(1.0, max(0.0, math.log10(pressure)))
        q0 = (890 + (1180 - 890) * irradiation) * (1 - p) + (2960 + (4050 - 2960) * irradiation) * p
        frequency = (1.18 + (2.30 - 1.18) * irradiation) * (1 - p) + (0.717 + (1.46 - 0.717) * irradiation) * p
        return q0 * min(1.0, pressure, flux / 450), frequency * 1e-6
    if atmosphere.kind in ("CO2_THIN", "CO2_THICK"):
        p = min(1.0, max(0.0, math.log(pressure / 10) / math.log(92 / 10)))
        return (2590 + (201 - 2590) * p) * min(1.0, pressure / 10, flux / 450), (0.970 - 0.593 * p) * 1e-6
    return 0.0, 0.0  # No published fit used here for other atmosphere classes.


def _thermal_spin(x: float, offset: float, ratio: float, elapsed: float) -> tuple[float, float, bool]:
    """Integrate dx/dt = offset - x + ratio*x/(1+x²) in units of the gravitational damping time."""
    def derivative(x: float) -> float:
        return offset - x + ratio * x / (1 + x*x)

    velocity = derivative(x)
    if velocity == 0:
        return x, x, ratio * (1 - x*x) <= (1 + x*x)**2
    # The zeros are those of a cubic. Its turning points bracket every equilibrium, so an
    # integration step cannot cross an unstable root into another spin basin.
    bound = abs(offset) + math.sqrt(ratio) + 1
    disc = offset*offset + 3 * (ratio - 1)
    turns = () if disc <= 0 else ((offset - math.sqrt(disc)) / 3, (offset + math.sqrt(disc)) / 3)
    if velocity > 0:
        near = next(point for point in (*turns, bound) if point > x and derivative(point) <= 0)
    else:
        near = next(point for point in (*reversed(turns), -bound) if point < x and derivative(point) >= 0)
    far = x
    for _ in range(52):
        mid = (near + far) / 2
        if derivative(mid) * velocity > 0:
            far = mid
        else:
            near = mid
    goal = (near + far) / 2
    # Midpoint integration in log distance to the equilibrium. This resolves the slowing
    # near torque cancellation without stepping through the equilibrium on old systems.
    tolerance = 1e-10 * max(1.0, abs(goal))
    while elapsed > 0:
        gap = goal - x
        if abs(gap) <= tolerance:
            return goal, goal, True
        rate = derivative(x) / gap
        step = min(0.25, elapsed * rate)
        halfway = x - gap * math.expm1(-step / 2)
        mid_rate = derivative(halfway) / (goal - halfway)
        duration = step / mid_rate
        if duration >= elapsed:
            x -= gap * math.expm1(-elapsed * mid_rate)
            break
        elapsed -= duration
        x -= gap * math.expm1(-step)
    return x, goal, True


def _triaxial_harmonic(eccentricity: float, harmonic: int) -> float:
    """Hansen X^(-3,2)_k: average (a/r)^3 cos(2f-kM) over mean anomaly M."""
    # Integrate in eccentric anomaly E on half the orbit (the integrand is even).
    samples = 96
    beta = math.sqrt(1 - eccentricity**2)
    total = 0.0
    for i in range(samples):
        E = math.pi * (i + 0.5) / samples
        sin_e, cos_e = math.sin(E), math.cos(E)
        mean = E - eccentricity * sin_e
        true = math.atan2(beta * sin_e, cos_e - eccentricity)
        total += math.cos(2 * true - harmonic * mean) / (1 - eccentricity * cos_e)**2
    return total / samples


@dataclass(frozen=True, slots=True)
class TidalSpinBudget:
    """Fixed-orbit spin evolution with approximate capture into permanent-figure resonances."""

    period_hours: float
    damping_per_year: float
    target: Literal["star", "parent"]
    equilibrium_ratio: float
    sync_width: float  # half-width in units of orbital mean motion
    thermal_frequency: float = 0.0
    thermal_ratio: float = 0.0  # thermal-to-gravitational slope at synchronism
    eccentricity: float = 0.0
    triaxiality: float = 0.0

    @classmethod
    def for_orbit(
        cls, orbit: Orbit, mass_kg: float, radius_km: float, perturber_mass_kg: float,
        *, target: Literal["star", "parent"], giant: bool = False, ocean_fraction: float = 0.0,
        atmosphere: Atmosphere | None = None, stellar_flux: float = 0.0,
    ) -> TidalSpinBudget:
        radius = radius_km * 1000
        distance = orbit.semi_major_axis_km * 1000
        lag = GIANT_K2_OVER_Q if giant else SOLID_K2_OVER_Q + OCEAN_K2_OVER_Q * ocean_fraction / 0.71
        inertia = MOMENT_OF_INERTIA_FACTOR["giant" if giant else "solid"] * mass_kg * radius**2
        e2 = orbit.eccentricity**2
        beta2 = 1 - e2
        # Leconte et al. (2010), zero-obliquity constant-time-lag eccentricity functions.
        spin_factor = 1 + e2 * (3 + 0.375 * e2)
        orbit_factor = 1 + e2 * (7.5 + e2 * (5.625 + 0.3125 * e2))
        equilibrium_ratio = orbit_factor / (spin_factor * beta2**1.5)
        slope = 1.5 * G * perturber_mass_kg**2 * radius**5 / distance**6 * lag / REFERENCE_SPIN
        slope *= spin_factor / beta2**4.5
        width = 1e-6 if giant else math.sqrt(3 * ROCKY_TRIAXIALITY)
        q0, frequency, thermal_ratio = 0.0, 0.0, 0.0
        if not giant and target == "star" and atmosphere is not None:
            q0, frequency = _thermal_response(atmosphere, stellar_flux)
        if q0:
            density = mass_kg / (4 / 3 * math.pi * radius**3)
            coupling = 3 * perturber_mass_kg * radius**3 / (5 * density * distance**3)
            thermal_ratio = 1.5 * coupling * q0 / (frequency * slope)
        return cls(orbit.period_days * 24, slope / inertia * SECONDS_PER_YEAR, target,
                   equilibrium_ratio, width, frequency, thermal_ratio, orbit.eccentricity,
                   0.0 if giant else ROCKY_TRIAXIALITY)

    def _capture(self, n: float, before: float, after: float, rng: SeededRandom) -> float | None:
        for k in range(MAX_RESONANT_HARMONIC, 2, -1):
            ratio = k / 2
            rate = n * ratio
            if not after <= rate < before:
                continue
            harmonic = abs(_triaxial_harmonic(self.eccentricity, k))
            if harmonic < 1e-12:  # quadrature floor, not a physical eccentricity cutoff
                continue
            width = n * math.sqrt(3 * self.triaxiality * harmonic)
            bias = n * self.equilibrium_ratio - rate
            damping = 1.0
            if self.thermal_ratio:
                x = (rate - n) / self.thermal_frequency
                shape = 1 + x*x
                bias += self.thermal_ratio * self.thermal_frequency * x / shape
                damping -= self.thermal_ratio * (1 - x*x) / shape**2
            drift = abs(bias) * self.damping_per_year / SECONDS_PER_YEAR
            if bias >= 0 or damping <= 0 or drift * math.pi >= width**2:
                continue  # no braking, no restoring slope, or passage faster than libration
            # Goldreich–Peale energy balance, linearized across the pendulum separatrix:
            # 4*damping*width of energy loss versus 2*pi*abs(bias) of bias work.
            chance = min(1.0, 2 / (1 + math.pi * abs(bias) / (2 * damping * width)))
            if rng.uniform(0, 1) < chance:
                return ratio
        return None

    def evolve(self, spin: Spin, elapsed_years: float, *, resonance_rng: SeededRandom | None = None) -> Spin:
        if elapsed_years <= 0 or spin.tidal_lock == self.target or spin.spin_orbit_ratio is not None:
            return spin
        omega = math.tau / (spin.rotation_period_hours * 3600)
        n = math.tau / (self.period_hours * 3600)
        tilt = math.radians(spin.axial_tilt_deg)
        elapsed = self.damping_per_year * elapsed_years
        damping = math.exp(-elapsed)
        transverse = omega * math.sin(tilt) * damping
        axial = omega * math.cos(tilt)
        before = axial
        goal = n * self.equilibrium_ratio
        stable = True
        if self.thermal_ratio:
            frequency = self.thermal_frequency
            axial, goal, stable = _thermal_spin((axial - n) / frequency, (goal - n) / frequency,
                                               self.thermal_ratio, elapsed)
            axial, goal = n + axial * frequency, n + goal * frequency
        else:
            axial = goal + (axial - goal) * damping
        if (resonance_rng is not None and self.triaxiality and self.eccentricity
                and before > 1.5 * n and axial < before and spin.axial_tilt_deg <= MAX_RESONANT_OBLIQUITY_DEG):
            ratio = self._capture(n, before, axial, resonance_rng)
            if ratio is not None:
                return Spin(self.period_hours / ratio, 0.0, spin.pole_longitude_deg, "none", ratio)
        width = n * self.sync_width
        if stable and abs(goal - n) <= width and math.hypot(transverse, axial - n) <= width:
            return Spin(self.period_hours, 0.0, spin.pole_longitude_deg, self.target)
        speed = math.hypot(transverse, axial)
        return Spin(math.tau / (max(speed, math.ulp(n)) * 3600),
                    math.degrees(math.atan2(transverse, axial)), spin.pole_longitude_deg, "none")


def generate_spin(rng: SeededRandom, *, kind: str, type_code: str) -> Spin:
    """Draw the initial rotation, before impacts and tides."""
    pole_longitude = rng.uniform(0, 360)
    if type_code in ("GG", "IG"):
        period = rng.uniform(9, 18) if type_code == "GG" else rng.uniform(13, 20)
    elif kind == "moon":
        period = rng.lognormvariate(math.log(10), 0.7)
    else:
        period = min(6000.0, max(4.0, rng.lognormvariate(math.log(24), 0.9)))
    # Primordial obliquity from accretion and spin-orbit resonances (Saturn and Neptune ≈ 27–28°);
    # large and retrograde tilts come from giant impacts in the planet's history.
    tilt = min(60.0, abs(rng.gauss(0, 15)))
    return Spin(period, tilt, pole_longitude, "none")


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
