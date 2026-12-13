"""Annual-mean latitudinal energy balance (North 1975; Williams & Kasting 1997; HEXTOR).

Each belt balances absorbed starlight, outgoing longwave radiation and diffusive heat transport:

    S q(x) [1 − α(T, z, a_s)] − [OLR(T) − cloud_ir] + d/dx[D (1 − x²) dT/dx] = 0

with x = sin(latitude) for rotators (annual-mean insolation q and insolation-weighted zenith angle z over
the seasons) and x = cos(angle from the substellar point) for star-locked bodies. Radiation comes from a
``Radiation`` adapter: the HEXTOR tables (radiation.py) where they apply, else the grey model the
climate module has always used. Surface albedo follows HEXTOR's rules (ice ramp from 273.15 to 263.15 K,
snow on frozen land, clouds over water worlds), with surface materials from reflectance.py.

The solver relaxes from a starting profile, so a planet with both a frozen and a thawed equilibrium
lands in the one its history leads to: snowballs stay frozen until something changes.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Protocol

from . import reflectance

SIGMA = 5.670374419e-8
WATER_FREEZE_K = 273.15
ICE_FULL_K = 263.15  # HEXTOR icetemp: sea ice complete below this
ICE_RAMP_K = 10.0
# Transport: D = d0 · p · (m0/m)² · (cp/cp0) (Williams & Kasting 1997; HEXTOR diffadj without the rotation
# term, which HEXTOR's own notes flag as 37–225× for slow rotators). d0 is Earth's (WK97) for rotators and
# HEXTOR's calibration against the THAI Hab1 GCM benchmark for star-locked planets.
D0_ROTATOR = 0.58  # W m⁻² K⁻¹
D0_LOCKED = 3.10
EARTH_MEAN_MOLECULAR_MASS = 28.89
EARTH_HEAT_CAPACITY = 0.2401  # cal g⁻¹ K⁻¹
GAS_HEAT_CAPACITY = {"N2": 0.2484, "CO2": 0.2105, "O2": 0.2194, "H2O": 0.444}  # cal g⁻¹ K⁻¹ (HEXTOR; O2 from
# 29.4 J/mol/K, water vapour from 1.86 J/g/K, both near 300 K)
GAS_MOLECULAR_MASS = {"N2": 28.0, "CO2": 44.0, "O2": 32.0, "H2O": 18.0}
# Clouds: albedo α_c = −0.078 + 0.65·z (z in radians; Williams & Kasting 1997, HEXTOR). Cover and the
# longwave cloud effect are fitted to present Earth, 288 K and Bond albedo 0.306 (NASA Earth fact sheet),
# with Earth's land as surface.cover_materials builds it from Earth's composition and 4.4 Gyr of liquid
# water (volatiles.EARTH_COMPOSITION); tests/test_volatiles.py holds the fit. Only bodies with surface water
# get water clouds. Cap the longwave correction at 10% of mean incident power: the Earth calibration
# must not act as a fixed heat source on nearly unilluminated worlds.
CLOUD_ALBEDO_INTERCEPT, CLOUD_ALBEDO_SLOPE = -0.078, 0.65
CLOUD_COVER = 0.3388
CLOUD_IR_W_M2 = 21.04
ROTATOR_BELTS = 9  # 10° belts from the equator to a pole (the annual mean is symmetric)
LOCKED_BELTS = 18  # 10° belts from the substellar to the antistellar point
NIGHT_FLOOR_K = 25.0
_SEASONS = 24


class Radiation(Protocol):
    @property
    def basis(self) -> str: ...

    def olr_w_m2(self, temperature_k: float) -> float: ...

    def albedo(self, temperature_k: float, zenith_deg: float, surface_albedo: float) -> float: ...


@dataclass(frozen=True, slots=True)
class GreyRadiation:
    """Eddington grey greenhouse: OLR = σT⁴/(1 + 0.75τ), τ = dry gases + water vapor (climate.py's
    calibration: Venus, Titan, Earth). No Rayleigh scattering; a cloud deck, when present, sets the albedo."""

    dry_optical_depth: float
    wet: float  # 0–1: how much open water feeds vapor
    cloud_deck_albedo: float | None = None
    basis: str = "grey"

    def olr_w_m2(self, temperature_k: float) -> float:
        tau = self.dry_optical_depth
        if self.wet > 0:
            from .climate import WATER_LATENT_OVER_R_K, WATER_VAPOR_FEEDBACK, WATER_VAPOR_TAU_AT_288K, WATER_VAPOR_TAU_MAX
            tau += min(WATER_VAPOR_TAU_MAX, WATER_VAPOR_TAU_AT_288K * self.wet * math.exp(
                WATER_VAPOR_FEEDBACK * WATER_LATENT_OVER_R_K * (1 / 288.0 - 1 / max(temperature_k, 50.0))))
        return SIGMA * temperature_k**4 / (1 + 0.75 * tau)

    def albedo(self, temperature_k: float, zenith_deg: float, surface_albedo: float) -> float:
        return self.cloud_deck_albedo if self.cloud_deck_albedo is not None else surface_albedo


@dataclass(frozen=True, slots=True)
class Ground:
    """What the energy balance needs to know about the surface."""

    ocean_fraction: float  # area covered by water (liquid or frozen)
    land: tuple[tuple[str, float], ...]  # bare land as (reflectance.SURFACES material, area share)
    water: bool = True  # any surface water: snow on frozen land, water clouds
    admix: tuple[tuple[str, float], ...] = ()  # minerals mixed through the land's rock (surface.admixture)


@dataclass(frozen=True, slots=True)
class Geometry:
    """Belt centres, area weights, insolation and insolation-weighted zenith per belt, and the x grid."""

    locked: bool
    centres_deg: tuple[float, ...]
    weights: tuple[float, ...]
    insolation: tuple[float, ...]  # annual mean, units of the stellar flux S
    zenith_deg: tuple[float, ...]
    x_centres: tuple[float, ...]
    x_edges: tuple[float, ...]


def _daily(latitude_rad: float, sin_dec: float) -> tuple[float, float]:
    """Daily-mean insolation (units of S) and the fraction of the day lit."""
    cos_dec = math.sqrt(max(0.0, 1 - sin_dec * sin_dec))
    x = -math.tan(latitude_rad) * (sin_dec / max(cos_dec, 1e-15))
    if x >= 1:
        return 0.0, 0.0
    h0 = math.pi if x <= -1 else math.acos(x)
    q = (h0 * math.sin(latitude_rad) * sin_dec + math.cos(latitude_rad) * cos_dec * math.sin(h0)) / math.pi
    return max(0.0, q), h0 / math.pi


def geometry(*, locked: bool, axial_tilt_deg: float) -> Geometry:
    if locked:
        edges = [180.0 * i / LOCKED_BELTS for i in range(LOCKED_BELTS + 1)]
        centres, weights, insolation, zenith = [], [], [], []
        for a, b in zip(edges, edges[1:]):
            ra, rb = math.radians(a), math.radians(b)
            area = math.cos(ra) - math.cos(rb)
            # ∫cosθ sinθ dθ and ∫cos²θ sinθ dθ over the lit part of the belt
            la, lb = ra, min(rb, math.pi / 2)
            lit = (math.sin(lb) ** 2 - math.sin(la) ** 2) / 2 if lb > la else 0.0
            lit2 = (math.cos(la) ** 3 - math.cos(lb) ** 3) / 3 if lb > la else 0.0
            centres.append((a + b) / 2)
            weights.append(area / 2)
            insolation.append(lit / area)
            zenith.append(math.degrees(math.acos(min(1.0, lit2 / lit))) if lit > 0 else 90.0)
        x_edges = tuple(math.cos(math.radians(e)) for e in edges)
    else:
        edges = [90.0 * i / ROTATOR_BELTS for i in range(ROTATOR_BELTS + 1)]
        obliquity = min(axial_tilt_deg, 180 - axial_tilt_deg)
        sin_obl = math.sin(math.radians(obliquity))
        decs = [sin_obl * math.sin(2 * math.pi * k / _SEASONS) for k in range(_SEASONS)]
        centres, weights, insolation, zenith = [], [], [], []
        for a, b in zip(edges, edges[1:]):
            centre = (a + b) / 2
            lat = math.radians(centre)
            total = weighted_mu = 0.0
            for sin_dec in decs:
                q, lit = _daily(lat, sin_dec)
                total += q
                if lit > 0:
                    weighted_mu += q * q / lit
            centres.append(centre)
            weights.append(math.sin(math.radians(b)) - math.sin(math.radians(a)))
            insolation.append(total / _SEASONS)
            mu = weighted_mu / total if total > 0 else 0.0
            zenith.append(math.degrees(math.acos(max(0.0, min(1.0, mu)))))
        x_edges = tuple(math.sin(math.radians(e)) for e in edges)
    x_centres = tuple((p + q) / 2 for p, q in zip(x_edges, x_edges[1:]))
    return Geometry(locked, tuple(centres), tuple(weights), tuple(insolation), tuple(zenith), x_centres, x_edges)


def diffusion_w_m2_k(*, locked: bool, pressure_bar: float, partial_bar: dict[str, float]) -> float:
    total = sum(partial_bar.values())
    if total <= 0 or pressure_bar <= 0:
        return 0.0
    molecular = sum(GAS_MOLECULAR_MASS[g] * p for g, p in partial_bar.items()) / total
    heat_capacity = sum(GAS_HEAT_CAPACITY[g] * p for g, p in partial_bar.items()) / total
    d0 = D0_LOCKED if locked else D0_ROTATOR
    return d0 * pressure_bar * (EARTH_MEAN_MOLECULAR_MASS / molecular) ** 2 * (heat_capacity / EARTH_HEAT_CAPACITY)


def ice_fraction(temperature_k: float) -> float:
    """HEXTOR's sea-ice ramp, normalised to reach 1 at 263.15 K (its icecont switch)."""
    if temperature_k >= WATER_FREEZE_K:
        return 0.0
    if temperature_k <= ICE_FULL_K:
        return 1.0
    return (1 - math.exp((temperature_k - WATER_FREEZE_K) / ICE_RAMP_K)) / (1 - math.exp(-1.0))


@dataclass(frozen=True, slots=True)
class Surface:
    """Broadband surface albedos under one host star."""

    land: float
    snow: float
    sea_ice: float
    clouds: float  # cloud cover fraction (0 without surface water)

    @classmethod
    def under(cls, ground: Ground, star_temperature_k: float, *, cloud_cover: float = CLOUD_COVER) -> Surface:
        total = sum(share for _, share in ground.land)
        land = sum(share * reflectance.broadband(name, star_temperature_k, ground.admix)
                   for name, share in ground.land) / total
        return cls(land=land,
                   snow=reflectance.broadband("snow", star_temperature_k),
                   sea_ice=reflectance.broadband("sea_ice", star_temperature_k),
                   clouds=cloud_cover if ground.water else 0.0)


def surface_albedo(temperature_k: float, zenith_deg: float, ground: Ground, surface: Surface) -> float:
    """HEXTOR's belt albedo (driver.f): clouds mix in above freezing; below, the brighter of ice and cloud.
    HEXTOR switches snow onto land and the cloud rule at exactly 273.15 K; a steady-state solver needs a
    continuous albedo, so both follow the 273.15 → 263.15 K ramp HEXTOR uses for sea ice."""
    ice = ice_fraction(temperature_k)
    snow = surface.snow if ground.water else surface.land
    land = (1 - ice) * surface.land + ice * snow
    ocean = (1 - ice) * reflectance.ocean(zenith_deg) + ice * surface.sea_ice
    ground_albedo = (1 - ground.ocean_fraction) * land + ground.ocean_fraction * ocean
    cloud = surface.clouds * (CLOUD_ALBEDO_INTERCEPT + CLOUD_ALBEDO_SLOPE * math.radians(zenith_deg))
    warm = (1 - surface.clouds) * ground_albedo + cloud
    return (1 - ice) * warm + ice * max(ground_albedo, cloud)


@dataclass(frozen=True, slots=True)
class Balance:
    geometry: Geometry
    temperatures_k: tuple[float, ...]
    planetary_albedo: float  # insolation-weighted
    absorbed_w_m2: float  # global mean
    basis: str
    converged: bool

    @property
    def mean_k(self) -> float:
        return sum(w * t for w, t in zip(self.geometry.weights, self.temperatures_k)) / sum(self.geometry.weights)

    def area_where(self, predicate) -> float:
        total = sum(self.geometry.weights)
        return sum(w for w, t in zip(self.geometry.weights, self.temperatures_k) if predicate(t)) / total


def solve(
    radiation_model: Radiation, *, flux_w_m2: float, star_temperature_k: float, ground: Ground,
    geometry_: Geometry, diffusion: float, start_k: tuple[float, ...] | float = 288.0,
    cloud_ir_w_m2: float = CLOUD_IR_W_M2, cloud_cover: float = CLOUD_COVER, iterations: int = 300,
) -> Balance:
    """Steady annual-mean belt temperatures, relaxed from ``start_k``."""
    g = geometry_
    n = len(g.centres_deg)
    temps = list(start_k) if isinstance(start_k, tuple) else [float(start_k)] * n
    surface = Surface.under(ground, star_temperature_k, cloud_cover=cloud_cover)
    cloud_ir = min(cloud_ir_w_m2, 0.025 * flux_w_m2) if surface.clouds > 0 else 0.0
    edges, centres = g.x_edges, g.x_centres
    widths = [abs(b - a) for a, b in zip(edges, edges[1:])]
    # Conductance between belts k and k+1 per unit x-width of each: D (1 − x²) / Δx at the shared edge.
    conduct = [diffusion * (1 - edges[k + 1] ** 2) / abs(centres[k + 1] - centres[k]) for k in range(n - 1)]

    def local(k: int, t: float) -> float:
        alb = radiation_model.albedo(t, g.zenith_deg[k], surface_albedo(t, g.zenith_deg[k], ground, surface))
        return flux_w_m2 * g.insolation[k] * (1 - alb) - (radiation_model.olr_w_m2(t) - cloud_ir)

    converged = False
    max_step_k = 15.0
    for _ in range(iterations):
        residual, slope = [], []
        for k in range(n):
            here = local(k, temps[k])
            slope.append((local(k, temps[k] + 0.25) - here) / 0.25)
            residual.append(here)
        for k in range(n - 1):
            flow = conduct[k] * (temps[k + 1] - temps[k])
            residual[k] += flow / widths[k]
            residual[k + 1] -= flow / widths[k + 1]
        if max(abs(r) for r in residual) < 0.05:
            converged = True
            break
        # Newton step on the tridiagonal Jacobian; a small capacity term keeps it well posed where the
        # albedo makes a belt's own slope positive, and each change is clipped.
        diag = [max(1e-3, 0.05 - slope[k]) for k in range(n)]
        lower = [0.0] * n
        upper = [0.0] * n
        for k in range(n - 1):
            diag[k] += conduct[k] / widths[k]
            diag[k + 1] += conduct[k] / widths[k + 1]
            upper[k] = -conduct[k] / widths[k]
            lower[k + 1] = -conduct[k] / widths[k + 1]
        delta = _tridiagonal(lower, diag, upper, residual)
        biggest = max(abs(d) for d in delta)
        scale = min(1.0, max_step_k / biggest) if biggest > 0 else 1.0
        temps = [max(NIGHT_FLOOR_K, t + scale * d) for t, d in zip(temps, delta)]
    absorbed = planetary = 0.0
    total_w = sum(g.weights)
    incoming = sum(w * q for w, q in zip(g.weights, g.insolation)) / total_w
    for k in range(n):
        t = temps[k]
        alb = radiation_model.albedo(t, g.zenith_deg[k], surface_albedo(t, g.zenith_deg[k], ground, surface))
        absorbed += g.weights[k] * g.insolation[k] * (1 - alb)
        planetary += g.weights[k] * g.insolation[k] * alb
    return Balance(g, tuple(temps), planetary / total_w / incoming if incoming else 0.0,
                   flux_w_m2 * absorbed / total_w, radiation_model.basis, converged)


def _tridiagonal(lower: list[float], diag: list[float], upper: list[float], rhs: list[float]) -> list[float]:
    n = len(diag)
    c, d = [0.0] * n, [0.0] * n
    c[0] = upper[0] / diag[0]
    d[0] = rhs[0] / diag[0]
    for i in range(1, n):
        m = diag[i] - lower[i] * c[i - 1]
        c[i] = upper[i] / m if i < n - 1 else 0.0
        d[i] = (rhs[i] - lower[i] * d[i - 1]) / m
    out = [0.0] * n
    out[-1] = d[-1]
    for i in range(n - 2, -1, -1):
        out[i] = d[i] - c[i] * out[i + 1]
    return out
