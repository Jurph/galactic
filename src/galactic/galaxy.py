"""Where a system sits in its galaxy, and what its night sky looks like as a result.

Structure lives in one parameter record, `GalaxySpec`, so a procedural galaxy is a parameter draw
away; `MILKY_WAY` is the default, normalized so the solar neighbourhood is 1:
* stars: thin disk ρ ∝ exp(−R/h_R)·exp(−|z|/h_z), h_R ≈ 2.6 kpc, h_z ≈ 0.3 kpc (Bland-Hawthorn &
  Gerhard 2016), plus McMillan's (2017) flattened, tapered bulge at the fitted stellar mass share;
  the exponential disk runs without a cut to 31 kpc, the farthest disk stars
  detected (López-Corredoira et al. 2018); the Sun is at R₀ ≈ 8.28 kpc, z₀ ≈ 20 pc;
* gas: concentrated in a molecular ring around 4–6 kpc, a thin layer (~0.1 kpc) and the spiral arms;
* arms: four logarithmic spirals with a ~12° pitch; young stars ionize HII emission nebulae there,
  while dusty inter-arm gas shows as reflection and dark nebulae.

The local star density also scales the comet and interstellar streams of the vagrant reservoir and the
passes of massive wanderers (bombardment.py).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from functools import lru_cache

from .model import GalacticSetting
from .procgen import SeededRandom

LY_PER_KPC = 3261.56
PC_PER_LY = 1 / 3.26156


def _bulge_shape(radius_kpc: float, core_kpc: float, cutoff_kpc: float, slope: float) -> float:
    u = radius_kpc / cutoff_kpc
    return math.exp(-u * u) / (1 + radius_kpc / core_kpc) ** slope


@dataclass(frozen=True, slots=True)
class GalaxySpec:
    """A disk galaxy's structure. Distances in kpc unless the name says pc."""

    name: str
    seed: int
    disk_scale_length_kpc: float
    disk_scale_height_pc: float
    gas_scale_height_pc: float
    bulge_core_kpc: float
    bulge_cutoff_kpc: float
    bulge_slope: float
    bulge_axis_ratio: float  # polar / equatorial for the axisymmetric profile
    bulge_to_disk_mass: float
    arm_count: int
    arm_pitch_deg: float
    arm_width_kpc: float
    arm_reference_kpc: float
    arm_phase_deg: float
    gas_ring_kpc: float  # molecular ring radius
    disk_edge_kpc: float  # stars are generated out to here
    sun_radius_kpc: float  # the reference position every density is normalized to
    sun_height_pc: float
    local_stars_per_pc3: float  # main-sequence star density at the reference position
    metallicity_gradient_dex_per_kpc: float
    metallicity_scatter_dex: float
    disk_age_gyr: float  # star formation runs from then until now
    bulge_weight: float = field(init=False)  # central bulge density / central disk density

    def __post_init__(self) -> None:
        # Rescale z by q to integrate spherical shells with volume 4πq r² dr.
        # Midpoint quadrature runs only when building the spec; the Gaussian tail past 8 cutoffs is negligible.
        steps = 2048
        dr = 8 * self.bulge_cutoff_kpc / steps
        integral = 0.0
        for i in range(steps):
            r = (i + 0.5) * dr
            integral += r * r * _bulge_shape(r, self.bulge_core_kpc, self.bulge_cutoff_kpc, self.bulge_slope)
        disk_volume = self.disk_scale_length_kpc**2 * (self.disk_scale_height_pc / 1000)
        bulge_volume = self.bulge_axis_ratio * dr * integral
        object.__setattr__(self, "bulge_weight", self.bulge_to_disk_mass * disk_volume / bulge_volume)


MILKY_WAY = GalaxySpec(
    name="Milky Way", seed=20250607,
    disk_scale_length_kpc=2.6, disk_scale_height_pc=300.0, gas_scale_height_pc=100.0,
    # McMillan (2017) best fit [98]: bulge 9.23e9 M☉; discs 2πΣ₀R_d² with Σ₀ 896 and 183 M☉ pc⁻², R_d 2.50
    # and 3.02 kpc (thin, thick). Equal mean star mass in bulge and disk turns the mass ratio into counts.
    bulge_core_kpc=0.075, bulge_cutoff_kpc=2.1, bulge_slope=1.8, bulge_axis_ratio=0.5,
    bulge_to_disk_mass=9.23e9 / (2 * math.pi * (896e6 * 2.50**2 + 183e6 * 3.02**2)),
    arm_count=4, arm_pitch_deg=12.0, arm_width_kpc=0.4, arm_reference_kpc=4.0, arm_phase_deg=20.0,
    # No cut-off out to 20 kpc in Gaia DR2 (Chrobáková et al. 2020 [99]); disk stars detected beyond
    # 31 kpc (López-Corredoira et al. 2018 [100]). Generation stops at that farthest detection.
    gas_ring_kpc=5.0, disk_edge_kpc=31.0,
    sun_radius_kpc=27000 / LY_PER_KPC,  # the catalog's Sol (galactocentric x = 27,000 ly)
    sun_height_pc=65 * PC_PER_LY,
    # ~0.1 main-sequence stars per pc³ near the Sun, most of them M dwarfs (RECONS census; Henry et al. 2018).
    local_stars_per_pc3=0.1,
    # Cepheids trace −0.06 dex/kpc (Luck & Lambert 2011); stars of one place scatter by ~0.2 dex
    # (Nordström et al. 2004), with little age–metallicity relation.
    metallicity_gradient_dex_per_kpc=-0.06, metallicity_scatter_dex=0.2,
    disk_age_gyr=10.0,
)


def stellar_profile(spec: GalaxySpec, radius_kpc: float, height_pc: float) -> float:
    disk = math.exp(-radius_kpc / spec.disk_scale_length_kpc - abs(height_pc) / spec.disk_scale_height_pc)
    bulge_radius = math.hypot(radius_kpc, height_pc / (1000 * spec.bulge_axis_ratio))
    return disk + spec.bulge_weight * _bulge_shape(
        bulge_radius, spec.bulge_core_kpc, spec.bulge_cutoff_kpc, spec.bulge_slope)


def arm_proximity(radius_kpc: float, azimuth_deg: float, spec: GalaxySpec = MILKY_WAY) -> float:
    """Closeness to the nearest logarithmic spiral arm (Gaussian in perpendicular distance)."""
    pitch = math.radians(spec.arm_pitch_deg)
    arm_angle = math.log(max(radius_kpc, 0.5) / spec.arm_reference_kpc) / math.tan(pitch) + math.radians(spec.arm_phase_deg)
    spacing = 2 * math.pi / spec.arm_count
    offset = (math.radians(azimuth_deg) - arm_angle) % spacing
    angular = min(offset, spacing - offset)
    distance = radius_kpc * angular * math.sin(pitch)
    return math.exp(-((distance / spec.arm_width_kpc) ** 2))


def _gas(spec: GalaxySpec, radius_kpc: float, height_pc: float, arms: float) -> float:
    ring = math.exp(-(((radius_kpc - spec.gas_ring_kpc) / 2.0) ** 2)) + 0.6 * math.exp(-radius_kpc / 7.0)
    return ring * math.exp(-abs(height_pc) / spec.gas_scale_height_pc) * (0.3 + 0.7 * arms)


@lru_cache(maxsize=8)
def _reference(spec: GalaxySpec) -> tuple[float, float]:
    """Star and gas profiles at the reference (Sun's) position, which every density is relative to."""
    arms = arm_proximity(spec.sun_radius_kpc, 0.0, spec)
    return stellar_profile(spec, spec.sun_radius_kpc, spec.sun_height_pc), _gas(spec, spec.sun_radius_kpc, spec.sun_height_pc, arms)


def stellar_density(radius_kpc: float, height_pc: float, spec: GalaxySpec = MILKY_WAY) -> float:
    """Star density relative to the solar neighbourhood."""
    return stellar_profile(spec, radius_kpc, height_pc) / _reference(spec)[0]


def setting_at(radius_kpc: float, azimuth_deg: float, height_pc: float, spec: GalaxySpec = MILKY_WAY) -> GalacticSetting:
    stars_ref, gas_ref = _reference(spec)
    stars = stellar_profile(spec, radius_kpc, height_pc) / stars_ref
    arms = arm_proximity(radius_kpc, azimuth_deg, spec)
    gas = _gas(spec, radius_kpc, height_pc, arms) / gas_ref
    star_formation = gas**1.4 * (0.3 + 0.7 * arms)  # Kennicutt–Schmidt: young stars ionize the gas
    return GalacticSetting(
        radius_kpc=radius_kpc, azimuth_deg=azimuth_deg % 360, height_pc=height_pc,
        stellar_density=stars, gas_density=gas, arm_proximity=arms,
        # Naked-eye stars are mostly nearby: their count grows with local density, sub-linearly.
        starfield_density=min(8.0, stars**0.5),
        nebula_strength=min(2.0, 0.35 * gas * (0.5 + arms)),
        emission_fraction=min(1.0, 0.25 * star_formation),
    )


def setting_from_catalog(x_ly: float, y_ly: float, z_ly: float, spec: GalaxySpec = MILKY_WAY) -> GalacticSetting:
    return setting_at(math.hypot(x_ly, y_ly) / LY_PER_KPC, math.degrees(math.atan2(y_ly, x_ly)), z_ly * PC_PER_LY, spec)


def draw_setting(rng: SeededRandom, spec: GalaxySpec = MILKY_WAY) -> GalacticSetting:
    """A random disk star: R from the exponential surface density (R·e^(−R/h_R)), z from the
    vertical profile, azimuth uniform."""
    h = spec.disk_scale_length_kpc
    radius = min(spec.disk_edge_kpc, max(0.5, rng.expovariate(1 / h) + rng.expovariate(1 / h)))
    height = rng.expovariate(1 / spec.disk_scale_height_pc) * (1 if rng.uniform(0, 1) < 0.5 else -1)
    return setting_at(radius, rng.uniform(0, 360), height, spec)
