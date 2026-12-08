"""Where a system sits in its galaxy, and what its night sky looks like as a result.

Structure lives in one parameter record, `GalaxySpec`, so a procedural galaxy is a parameter draw
away; `MILKY_WAY` is the default, normalized so the solar neighbourhood is 1:
* stars: thin disk ρ ∝ exp(−R/h_R)·exp(−|z|/h_z), h_R ≈ 2.6 kpc, h_z ≈ 0.3 kpc (Bland-Hawthorn &
  Gerhard 2016), plus McMillan's (2017) flattened, tapered bulge at the fitted stellar mass share;
  the exponential disk runs without a cut to 31 kpc, the farthest disk stars
  detected (López-Corredoira et al. 2018); the Sun is at R₀ ≈ 8.28 kpc, z₀ ≈ 20 pc;
* gas: McMillan's separate neutral atomic and molecular radial profiles, with a shared thin
  layer and a simple arm enhancement;
* arms: finite log-spiral fits to Reid et al.'s (2019) maser data and tangency constraints.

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


def _bulge_shape(radius_kpc: float, core_kpc: float, cutoff_kpc: float, slope: float) -> float:
    u = radius_kpc / cutoff_kpc
    return math.exp(-u * u) / (1 + radius_kpc / core_kpc) ** slope


@dataclass(frozen=True, slots=True)
class SpiralArm:
    name: str
    beta_min_deg: float
    beta_max_deg: float
    beta_kink_deg: float
    radius_kink_kpc: float
    pitch_before_deg: float
    pitch_after_deg: float


@dataclass(frozen=True, slots=True)
class GasDisk:
    surface_scale: float  # M☉ pc⁻²
    scale_length_kpc: float
    hole_length_kpc: float

    def surface_density(self, radius_kpc: float) -> float:
        if radius_kpc == 0:
            return 0.0
        return self.surface_scale * math.exp(-self.hole_length_kpc / radius_kpc - radius_kpc / self.scale_length_kpc)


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
    spiral_arms: tuple[SpiralArm, ...]
    arm_width_kpc: float  # heuristic gas-enhancement e-folding width, not maser scatter
    gas_disks: tuple[GasDisk, ...]
    disk_edge_kpc: float  # stars are generated out to here
    sun_radius_kpc: float  # measured Galactic-centre distance; every density is normalized here
    sun_height_pc: float
    local_stars_per_pc3: float  # CNS5 star and brown-dwarf density at the reference position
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
    # Reid et al. (2019) [115], Table 2. Use the reported beta intervals, not schematic connections.
    spiral_arms=(
        SpiralArm("3-kpc (Near)", 15, 18, 15, 3.52, -4.2, -4.2),
        SpiralArm("Norma", 5, 54, 18, 4.46, -1.0, 19.5),
        SpiralArm("Scutum–Centaurus", 0, 104, 23, 4.91, 14.1, 12.1),
        SpiralArm("Sagittarius–Carina", 2, 97, 24, 6.04, 17.1, 1.0),
        SpiralArm("Local", -8, 34, 9, 8.26, 11.4, 11.4),
        SpiralArm("Perseus", -23, 115, 40, 8.87, 10.3, 8.7),
        SpiralArm("Outer", -16, 71, 18, 12.24, 3.0, 9.4),
    ),
    arm_width_kpc=0.4,
    # H I and H₂ respectively, McMillan (2017) §2.3, Eq. 4 and Table 1.
    gas_disks=(GasDisk(53.1, 7.0, 4.0), GasDisk(2180, 1.5, 12.0)),
    # No cut-off out to 20 kpc in Gaia DR2 (Chrobáková et al. 2020 [99]); disk stars detected beyond
    # 31 kpc (López-Corredoira et al. 2018 [100]). Generation stops at that farthest detection.
    disk_edge_kpc=31.0,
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
    disk = math.exp(-radius_kpc / spec.disk_scale_length_kpc - abs(height_pc) / spec.disk_scale_height_pc)
    bulge_radius = math.hypot(radius_kpc, height_pc / (1000 * spec.bulge_axis_ratio))
    return disk + spec.bulge_weight * _bulge_shape(
        bulge_radius, spec.bulge_core_kpc, spec.bulge_cutoff_kpc, spec.bulge_slope)


@lru_cache(maxsize=8)
def arm_paths(spec: GalaxySpec) -> tuple[tuple[tuple[float, float], ...], ...]:
    """Sample the fitted centrelines in native x/y kpc, including both sides of each kink."""
    paths = []
    for arm in spec.spiral_arms:
        points = []
        for start, end, pitch in (
            (arm.beta_min_deg, arm.beta_kink_deg, arm.pitch_before_deg),
            (arm.beta_kink_deg, arm.beta_max_deg, arm.pitch_after_deg),
        ):
            steps = math.ceil(end - start)  # at most one degree per chord
            if not steps:
                continue
            slope = math.tan(math.radians(pitch))
            first = 1 if points else 0  # include the fitted kink vertex once
            for i in range(first, steps + 1):
                beta_deg = start + (end - start) * i / steps
                radius = arm.radius_kink_kpc * math.exp(-math.radians(beta_deg - arm.beta_kink_deg) * slope)
                angle = -math.radians(beta_deg)  # beta advances with rotation, toward the project's -y
                points.append((radius * math.cos(angle), radius * math.sin(angle)))
        paths.append(tuple(points))
    return tuple(paths)


@lru_cache(maxsize=8)
def _arm_cells(spec: GalaxySpec) -> dict[tuple[int, int], list[tuple[float, float, float, float, float]]]:
    """Index each chord in the 1 kpc cells it can influence."""
    cells = {}
    reach = 4 * spec.arm_width_kpc
    for path in arm_paths(spec):
        for (x, y), (end_x, end_y) in zip(path, path[1:]):
            dx, dy = end_x - x, end_y - y
            chord = (x, y, dx, dy, 1 / (dx * dx + dy * dy))
            for i in range(math.floor(min(x, end_x) - reach), math.floor(max(x, end_x) + reach) + 1):
                for j in range(math.floor(min(y, end_y) - reach), math.floor(max(y, end_y) + reach) + 1):
                    cells.setdefault((i, j), []).append(chord)
    return cells


def _arm_at(x: float, y: float, spec: GalaxySpec) -> float:
    cutoff_sq = (4 * spec.arm_width_kpc) ** 2
    distance_sq = cutoff_sq
    for ax, ay, dx, dy, inv_length_sq in _arm_cells(spec).get((math.floor(x), math.floor(y)), ()):
        u, v = x - ax, y - ay
        t = max(0.0, min(1.0, (u * dx + v * dy) * inv_length_sq))
        u -= t * dx
        v -= t * dy
        distance_sq = min(distance_sq, u * u + v * v)
    return math.exp(-distance_sq / spec.arm_width_kpc**2) if distance_sq < cutoff_sq else 0.0


def arm_proximity(radius_kpc: float, azimuth_deg: float, spec: GalaxySpec = MILKY_WAY) -> float:
    """Gaussian closeness to the nearest finite spiral fit in the disk plane."""
    angle = math.radians(azimuth_deg)
    return _arm_at(radius_kpc * math.cos(angle), radius_kpc * math.sin(angle), spec)


def _gas_column(spec: GalaxySpec, radius_kpc: float, arms: float) -> float:
    return sum(disk.surface_density(radius_kpc) for disk in spec.gas_disks) * (0.3 + 0.7 * arms)


def _gas(spec: GalaxySpec, radius_kpc: float, height_pc: float, arms: float) -> float:
    return _gas_column(spec, radius_kpc, arms) * math.exp(-abs(height_pc) / spec.gas_scale_height_pc)


def gas_portrait(spec: GalaxySpec, size: int) -> tuple[bytes, float]:
    """Midplane gas texture (x fastest, row 0 at -y) and scale in smooth solar-circle units."""
    peak_bound = sum(disk.surface_density(math.sqrt(disk.hole_length_kpc * disk.scale_length_kpc))
                     for disk in spec.gas_disks)
    smooth_solar = sum(disk.surface_density(spec.sun_radius_kpc) for disk in spec.gas_disks)
    edge = spec.disk_edge_kpc
    coords = [(i + 0.5) * (2 * edge / size) - edge for i in range(size)]
    pixels = bytearray(size * size)
    scale = 255 / peak_bound
    for j, y in enumerate(coords):
        for i, x in enumerate(coords):
            r = math.hypot(x, y)
            if r < edge:
                pixels[j * size + i] = round(scale * _gas_column(spec, r, _arm_at(x, y, spec)))
    return bytes(pixels), peak_bound / smooth_solar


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
