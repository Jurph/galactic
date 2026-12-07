"""Where a system sits in its galaxy, and what its night sky looks like as a result.

Structure lives in one parameter record, `GalaxySpec`, so a procedural galaxy is a parameter draw
away; `MILKY_WAY` is the default, normalized so the solar neighbourhood is 1:
* stars: thin disk ρ ∝ exp(−R/h_R)·exp(−|z|/h_z), h_R ≈ 2.6 kpc, h_z ≈ 0.3 kpc (Bland-Hawthorn &
  Gerhard 2016), plus a bulge inside ~1 kpc whose weight is fitted so the bulge holds McMillan's (2017)
  share of the stellar mass; the exponential runs without a cut to 31 kpc, the farthest disk stars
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
LEGACY_CATALOG_SUN_RADIUS_KPC = 27000 / LY_PER_KPC
LEGACY_CATALOG_SUN_HEIGHT_PC = 65 * PC_PER_LY


@dataclass(frozen=True, slots=True)
class GalaxySpec:
    """A disk galaxy's structure. Distances in kpc unless the name says pc."""

    name: str
    seed: int
    disk_scale_length_kpc: float
    disk_scale_height_pc: float
    gas_scale_height_pc: float
    bulge_scale_kpc: float
    bulge_to_disk_mass: float  # bulge stellar mass over disk stellar mass; sets bulge_weight
    arm_count: int
    arm_pitch_deg: float
    arm_width_kpc: float
    arm_reference_kpc: float
    arm_phase_deg: float
    gas_ring_kpc: float  # molecular ring radius
    disk_edge_kpc: float  # stars are generated out to here
    sun_radius_kpc: float  # measured Galactic-centre distance; every density is normalized here
    sun_height_pc: float
    local_stars_per_pc3: float  # CNS5 star and brown-dwarf density at the reference position
    metallicity_gradient_dex_per_kpc: float
    metallicity_scatter_dex: float
    disk_age_gyr: float  # star formation runs from then until now
    bulge_weight: float = field(init=False)  # bulge density relative to the disk's at the reference radius

    def __post_init__(self) -> None:
        # Integrated over all space, bulge/disk = weight·e^(−R☉/h_R)·h_b²·z_b / (h_R²·h_z), so the weight
        # follows from the mass ratio and the two profiles' scales (`stellar_profile`).
        h_r, h_b = self.disk_scale_length_kpc, self.bulge_scale_kpc
        weight = (self.bulge_to_disk_mass * h_r**2 * self.disk_scale_height_pc * math.exp(self.sun_radius_kpc / h_r)
                  / (h_b**2 * BULGE_SCALE_HEIGHT_PC))
        object.__setattr__(self, "bulge_weight", weight)


BULGE_SCALE_HEIGHT_PC = 600.0


MILKY_WAY = GalaxySpec(
    name="Milky Way", seed=20250607,
    disk_scale_length_kpc=2.6, disk_scale_height_pc=300.0, gas_scale_height_pc=100.0,
    # McMillan (2017) best fit [98]: bulge 9.23e9 M☉; discs 2πΣ₀R_d² with Σ₀ 896 and 183 M☉ pc⁻², R_d 2.50
    # and 3.02 kpc (thin, thick). Equal mean star mass in bulge and disk turns the mass ratio into counts.
    bulge_scale_kpc=0.6, bulge_to_disk_mass=9.23e9 / (2 * math.pi * (896e6 * 2.50**2 + 183e6 * 3.02**2)),
    arm_count=4, arm_pitch_deg=12.0, arm_width_kpc=0.4, arm_reference_kpc=4.0, arm_phase_deg=20.0,
    # No cut-off out to 20 kpc in Gaia DR2 (Chrobáková et al. 2020 [99]); disk stars detected beyond
    # 31 kpc (López-Corredoira et al. 2018 [100]). Generation stops at that farthest detection.
    gas_ring_kpc=5.0, disk_edge_kpc=31.0,
    sun_radius_kpc=8.275,  # GRAVITY Collaboration 2022 [89]
    sun_height_pc=20.8,  # Bennett & Bovy 2019 [90]
    # CNS5: 5,908 stars and brown dwarfs in the 25 pc census sphere [88].
    local_stars_per_pc3=0.080,
    # Cepheids trace −0.06 dex/kpc (Luck & Lambert 2011); stars of one place scatter by ~0.2 dex
    # (Nordström et al. 2004), with little age–metallicity relation.
    metallicity_gradient_dex_per_kpc=-0.06, metallicity_scatter_dex=0.2,
    disk_age_gyr=10.0,
)


def stellar_profile(spec: GalaxySpec, radius_kpc: float, height_pc: float) -> float:
    disk = math.exp(-radius_kpc / spec.disk_scale_length_kpc) * math.exp(-abs(height_pc) / spec.disk_scale_height_pc)
    bulge = (spec.bulge_weight * math.exp(-radius_kpc / spec.bulge_scale_kpc)
             * math.exp(-abs(height_pc) / BULGE_SCALE_HEIGHT_PC))
    return disk + bulge * math.exp(-spec.sun_radius_kpc / spec.disk_scale_length_kpc)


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
    """Translate the XML catalog's legacy galactocentric frame to the current measured solar position."""
    x_kpc = x_ly / LY_PER_KPC + spec.sun_radius_kpc - LEGACY_CATALOG_SUN_RADIUS_KPC
    y_kpc = y_ly / LY_PER_KPC
    height_pc = z_ly * PC_PER_LY + spec.sun_height_pc - LEGACY_CATALOG_SUN_HEIGHT_PC
    return setting_at(math.hypot(x_kpc, y_kpc), math.degrees(math.atan2(y_kpc, x_kpc)), height_pc, spec)


def draw_setting(rng: SeededRandom, spec: GalaxySpec = MILKY_WAY) -> GalacticSetting:
    """A random disk star: R from the exponential surface density (R·e^(−R/h_R)), z from the
    vertical profile, azimuth uniform."""
    h = spec.disk_scale_length_kpc
    radius = min(spec.disk_edge_kpc, max(0.5, rng.expovariate(1 / h) + rng.expovariate(1 / h)))
    height = rng.expovariate(1 / spec.disk_scale_height_pc) * (1 if rng.uniform(0, 1) < 0.5 else -1)
    return setting_at(radius, rng.uniform(0, 360), height, spec)
