"""Where a system sits in its galaxy, and what its night sky looks like as a result.

A Milky Way-like disk, normalized so the solar neighbourhood is 1:
* stars: thin disk ρ ∝ exp(−R/h_R)·exp(−|z|/h_z), h_R ≈ 2.6 kpc, h_z ≈ 0.3 kpc (Bland-Hawthorn &
  Gerhard 2016), plus a bulge inside ~1 kpc; the Sun is at R₀ ≈ 8.28 kpc, z₀ ≈ 20 pc;
* gas: concentrated in a molecular ring around 4–6 kpc, a thin layer (~0.1 kpc) and the spiral arms;
* arms: four logarithmic spirals with a ~12° pitch; young stars ionize HII emission nebulae there,
  while dusty inter-arm gas shows as reflection and dark nebulae.

The local star density also scales the comet and interstellar streams of the vagrant reservoir and the
passes of massive wanderers (bombardment.py).
"""

from __future__ import annotations

import math

from .model import GalacticSetting
from .procgen import SeededRandom

LY_PER_KPC = 3261.56
SUN_RADIUS_KPC = 27000 / LY_PER_KPC  # the catalog's Sol (galactocentric x = 27,000 ly)
SUN_HEIGHT_PC = 65 / 3.26156
DISK_SCALE_LENGTH_KPC = 2.6
DISK_SCALE_HEIGHT_PC = 300.0
GAS_SCALE_HEIGHT_PC = 100.0
BULGE_SCALE_KPC = 0.6
ARM_COUNT, ARM_PITCH_DEG, ARM_WIDTH_KPC = 4, 12.0, 0.4
ARM_REFERENCE_KPC, ARM_PHASE_DEG = 4.0, 20.0


def _stellar(radius_kpc: float, height_pc: float) -> float:
    disk = math.exp(-radius_kpc / DISK_SCALE_LENGTH_KPC) * math.exp(-abs(height_pc) / DISK_SCALE_HEIGHT_PC)
    bulge = 40 * math.exp(-radius_kpc / BULGE_SCALE_KPC) * math.exp(-abs(height_pc) / 600)
    return disk + bulge * math.exp(-SUN_RADIUS_KPC / DISK_SCALE_LENGTH_KPC)


def arm_proximity(radius_kpc: float, azimuth_deg: float) -> float:
    """Closeness to the nearest logarithmic spiral arm (Gaussian in perpendicular distance)."""
    pitch = math.radians(ARM_PITCH_DEG)
    arm_angle = math.log(max(radius_kpc, 0.5) / ARM_REFERENCE_KPC) / math.tan(pitch) + math.radians(ARM_PHASE_DEG)
    spacing = 2 * math.pi / ARM_COUNT
    offset = (math.radians(azimuth_deg) - arm_angle) % spacing
    angular = min(offset, spacing - offset)
    distance = radius_kpc * angular * math.sin(pitch)
    return math.exp(-((distance / ARM_WIDTH_KPC) ** 2))


def _gas(radius_kpc: float, height_pc: float, arms: float) -> float:
    ring = math.exp(-(((radius_kpc - 5.0) / 2.0) ** 2)) + 0.6 * math.exp(-radius_kpc / 7.0)
    return ring * math.exp(-abs(height_pc) / GAS_SCALE_HEIGHT_PC) * (0.3 + 0.7 * arms)


_SUN_STARS = _stellar(SUN_RADIUS_KPC, SUN_HEIGHT_PC)
_SUN_ARMS = arm_proximity(SUN_RADIUS_KPC, 0.0)
_SUN_GAS = _gas(SUN_RADIUS_KPC, SUN_HEIGHT_PC, _SUN_ARMS)


def setting_at(radius_kpc: float, azimuth_deg: float, height_pc: float) -> GalacticSetting:
    stars = _stellar(radius_kpc, height_pc) / _SUN_STARS
    arms = arm_proximity(radius_kpc, azimuth_deg)
    gas = _gas(radius_kpc, height_pc, arms) / _SUN_GAS
    star_formation = gas**1.4 * (0.3 + 0.7 * arms)  # Kennicutt–Schmidt: young stars ionize the gas
    return GalacticSetting(
        radius_kpc=radius_kpc, azimuth_deg=azimuth_deg % 360, height_pc=height_pc,
        stellar_density=stars, gas_density=gas, arm_proximity=arms,
        # Naked-eye stars are mostly nearby: their count grows with local density, sub-linearly.
        starfield_density=min(8.0, stars**0.5),
        nebula_strength=min(2.0, 0.35 * gas * (0.5 + arms)),
        emission_fraction=min(1.0, 0.25 * star_formation),
    )


def setting_from_catalog(x_ly: float, y_ly: float, z_ly: float) -> GalacticSetting:
    return setting_at(math.hypot(x_ly, y_ly) / LY_PER_KPC, math.degrees(math.atan2(y_ly, x_ly)), z_ly / 3.26156)


def draw_setting(rng: SeededRandom) -> GalacticSetting:
    """A random disk star: R from the exponential surface density (R·e^(−R/h_R)), z from the
    vertical profile, azimuth uniform."""
    radius = min(20.0, max(0.5, rng.expovariate(1 / DISK_SCALE_LENGTH_KPC) + rng.expovariate(1 / DISK_SCALE_LENGTH_KPC)))
    height = rng.expovariate(1 / DISK_SCALE_HEIGHT_PC) * (1 if rng.uniform(0, 1) < 0.5 else -1)
    return setting_at(radius, rng.uniform(0, 360), height)
