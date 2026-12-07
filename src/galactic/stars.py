"""The star layer: every main-sequence star in the galaxy, made on demand, cheaply.

The disk is cut into cubic sectors; each sector's stars follow from a seed derived from its coordinates,
so the same sector always holds the same stars and nothing is stored. A star record is microseconds of
work (position, mass, age, metallicity); its planetary system is the full cascade (~100 ms) and is only
built when something asks (generate.generate_system_around).

* Counts: the local main-sequence density (~0.1 pc⁻³ at the Sun) times the galaxy's density profile.
* Masses: Kroupa (2001) initial mass function, dN/dM ∝ M^-1.3 below 0.5 M☉ and M^-2.3 above, from the
  hydrogen-burning limit (0.08 M☉) to 300 M☉, the highest initial masses measured (R136, Brands et al. 2022;
  Shenar et al. 2023).
* Ages: uniform over the disk's star-forming history (a constant star formation rate).
* Metallicity: the disk's radial gradient plus local scatter.
* Main-sequence properties from mass: luminosity from the piecewise mass–luminosity relation (Duric 2004),
  radius from Demircan & Kahraman (1991), temperature from L = 4πR²σT⁴, lifetime ≈ 10 Gyr·M/L. A star
  older than its lifetime has left the main sequence: it is recorded as a remnant, with no system yet
  (giants, white dwarfs and binaries are TODO).
"""

from __future__ import annotations

import math
from collections.abc import Iterator
from dataclasses import dataclass

from .galaxy import MILKY_WAY, GalaxySpec, stellar_density
from .model import Star
from .procgen import SeededRandom

M_SUN_KG = 1.989e30
R_SUN_KM = 695_700.0
SUN_TEFF_K = 5772.0
SECTOR_PC = 10.0
KROUPA_BREAK, KROUPA_LOW = 0.5, 0.08
KROUPA_HIGH = 300.0  # initial masses up to ≈300 M☉ in R136 [95, 96]
KROUPA_ALPHA_LOW, KROUPA_ALPHA_HIGH = 1.3, 2.3
CLASS_FLOOR_K = (("O", 30000.0), ("B", 10000.0), ("A", 7500.0), ("F", 6000.0), ("G", 5200.0), ("K", 3700.0))


def luminosity_solar(mass_solar: float) -> float:
    m = mass_solar
    if m < 0.43:
        return 0.23 * m**2.3
    if m < 2.0:
        return m**4
    if m < 55.0:
        return 1.4 * m**3.5
    return 32000.0 * m


def radius_solar(mass_solar: float) -> float:
    return 1.06 * mass_solar**0.945 if mass_solar < 1.66 else 1.33 * mass_solar**0.555


def lifetime_gyr(mass_solar: float) -> float:
    return 10.0 * mass_solar / luminosity_solar(mass_solar)


def spectral_class(temperature_k: float) -> str:
    return next((cls for cls, floor in CLASS_FLOOR_K if temperature_k >= floor), "M")


def blackbody_rgb(temperature_k: float) -> tuple[float, float, float]:
    """Stellar chromaticity (Tanner Helland's blackbody fit), brightest channel normalized to 1."""
    t = temperature_k / 100
    if t <= 66:
        r, g = 255.0, 99.4708025861 * math.log(t) - 161.1195681661
        b = 0.0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * (t - 60) ** -0.1332047592
        g = 288.1221695283 * (t - 60) ** -0.0755148492
        b = 255.0
    rgb = [min(255.0, max(0.0, v)) / 255 for v in (r, g, b)]
    peak = max(rgb)
    return (rgb[0] / peak, rgb[1] / peak, rgb[2] / peak)


def temperature_k(mass_solar: float) -> float:
    return SUN_TEFF_K * (luminosity_solar(mass_solar) / radius_solar(mass_solar) ** 2) ** 0.25


def mass_for_temperature(temperature: float) -> float:
    """The main-sequence mass with this effective temperature (bisection; T rises with mass)."""
    low, high = KROUPA_LOW, KROUPA_HIGH
    for _ in range(60):
        mid = math.sqrt(low * high)
        low, high = (mid, high) if temperature_k(mid) < temperature else (low, mid)
    return math.sqrt(low * high)


def main_sequence_star(name: str, mass_solar: float) -> Star:
    """A main-sequence star of this mass: luminosity, radius, temperature and class follow."""
    lum, rad = luminosity_solar(mass_solar), radius_solar(mass_solar)
    temperature = temperature_k(mass_solar)
    return Star(name, spectral_class(temperature), temperature, mass_solar * M_SUN_KG, rad * R_SUN_KM, lum,
                blackbody_rgb(temperature))


def kroupa_mass(rng: SeededRandom) -> float:
    """A star mass (M☉) from the Kroupa IMF: a two-segment power law, continuous at 0.5 M☉."""
    a1, a2 = 1 - KROUPA_ALPHA_LOW, 1 - KROUPA_ALPHA_HIGH
    low = (KROUPA_BREAK**a1 - KROUPA_LOW**a1) / a1
    high = KROUPA_BREAK * (KROUPA_HIGH**a2 - KROUPA_BREAK**a2) / a2  # × 0.5 keeps the density continuous
    u = rng.uniform(0, 1) * (low + high)
    if u < low:
        return (KROUPA_LOW**a1 + a1 * u) ** (1 / a1)
    return (KROUPA_BREAK**a2 + a2 * (u - low) / KROUPA_BREAK) ** (1 / a2)


@dataclass(frozen=True, slots=True)
class StarRecord:
    code: str  # catalog code: sector indices and the star's number in it
    sector: tuple[int, int, int]
    x_pc: float  # galactocentric; the Sun sits on +x
    y_pc: float
    z_pc: float
    mass_solar: float
    age_gyr: float
    metallicity_dex: float  # [Fe/H]
    seed: int

    @property
    def remnant(self) -> bool:
        return self.age_gyr > lifetime_gyr(self.mass_solar)

    @property
    def radius_kpc(self) -> float:
        return math.hypot(self.x_pc, self.y_pc) / 1000

    @property
    def azimuth_deg(self) -> float:
        return math.degrees(math.atan2(self.y_pc, self.x_pc))

    def star(self) -> Star:
        return main_sequence_star(self.code, self.mass_solar)

    def distance_pc(self, point: tuple[float, float, float]) -> float:
        return math.dist((self.x_pc, self.y_pc, self.z_pc), point)


def sun_position_pc(spec: GalaxySpec = MILKY_WAY) -> tuple[float, float, float]:
    return (spec.sun_radius_kpc * 1000, 0.0, spec.sun_height_pc)


def sector_of(point_pc: tuple[float, float, float]) -> tuple[int, int, int]:
    return tuple(math.floor(c / SECTOR_PC) for c in point_pc)  # type: ignore[return-value]


def sector_code(sector: tuple[int, int, int]) -> str:
    ix, iy, iz = sector
    return f"GX {ix}{iy:+d}{iz:+d}"


def _poisson(rng: SeededRandom, mean: float) -> int:
    if mean > 30:
        return max(0, round(rng.gauss(mean, math.sqrt(mean))))
    limit, count, product = math.exp(-mean), 0, rng.uniform(0, 1)
    while product > limit:
        count += 1
        product *= rng.uniform(0, 1)
    return count


def sector_stars(sector: tuple[int, int, int], spec: GalaxySpec = MILKY_WAY) -> tuple[StarRecord, ...]:
    """Every star in one sector, the same every time."""
    ix, iy, iz = sector
    cx, cy, cz = ((i + 0.5) * SECTOR_PC for i in sector)
    radius_kpc = math.hypot(cx, cy) / 1000
    if radius_kpc > spec.disk_edge_kpc:
        return ()
    rng = SeededRandom(spec.seed, f"sector/{ix}/{iy}/{iz}")
    mean = spec.local_stars_per_pc3 * stellar_density(radius_kpc, cz, spec) * SECTOR_PC**3
    records = []
    code = sector_code(sector)
    for k in range(_poisson(rng, mean)):
        x, y, z = ((i + rng.uniform(0, 1)) * SECTOR_PC for i in sector)
        r_kpc = math.hypot(x, y) / 1000
        metallicity = (spec.metallicity_gradient_dex_per_kpc * (r_kpc - spec.sun_radius_kpc)
                       + rng.gauss(0, spec.metallicity_scatter_dex))
        records.append(StarRecord(
            code=f"{code}-{k}", sector=sector, x_pc=x, y_pc=y, z_pc=z, mass_solar=kroupa_mass(rng),
            age_gyr=rng.uniform(0.01, spec.disk_age_gyr), metallicity_dex=metallicity,
            seed=rng.randint(0, 2**31 - 1)))
    return tuple(records)


def sectors_by_distance(center_pc: tuple[float, float, float], radius_pc: float) -> Iterator[tuple[float, tuple[int, int, int]]]:
    """(distance to the sector's nearest point, sector) within radius_pc, nearest first."""
    reach = math.ceil(radius_pc / SECTOR_PC) + 1
    cx, cy, cz = sector_of(center_pc)
    found = []
    for ix in range(cx - reach, cx + reach + 1):
        for iy in range(cy - reach, cy + reach + 1):
            for iz in range(cz - reach, cz + reach + 1):
                nearest = [min(max(c, i * SECTOR_PC), (i + 1) * SECTOR_PC) for c, i in zip(center_pc, (ix, iy, iz))]
                d = math.dist(nearest, center_pc)
                if d <= radius_pc:
                    found.append((d, (ix, iy, iz)))
    found.sort()
    return iter(found)
