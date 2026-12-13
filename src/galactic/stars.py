"""The star layer: catalog stars plus deterministic procedural stars.

The disk is cut into cubic sectors. Each sector combines committed real stars with an unchanged
0.1 pc⁻³ procedural candidate stream: inside 25 pc only the CNS5 census survives; outside it candidates
are thinned to 0.080 pc⁻³ and each catalog star substitutes for a mass-matched generated star. Surviving
generated codes therefore never shift.

`StarRecord` carries the cheap generated properties. `RealStar` shares its interface and carries
measured stellar values, aliases, provenance and known planets. A star record is cheap; its planetary
system is the full generation cascade and is built only on demand.

Procedural masses follow the Kroupa (2001) IMF from the hydrogen-burning limit to 300 M☉. Their
main-sequence luminosity, radius, temperature and lifetime follow the documented mass relations.
Catalog values win for real stars; missing values are deterministically estimated and identified.
"""

from __future__ import annotations

import csv
import hashlib
import math
import re
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .galaxy import MILKY_WAY, GalaxySpec, stellar_density
from .model import Star
from .procgen import SeededRandom
from .stellar_history import RemnantHost, white_dwarf_state

M_SUN_KG = 1.989e30
R_SUN_KM = 695_700.0
SUN_TEFF_K = 5772.0
SECTOR_PC = 10.0
KROUPA_BREAK, KROUPA_LOW = 0.5, 0.08
KROUPA_HIGH = 300.0  # initial masses up to ≈300 M☉ in R136 [95, 96]
KROUPA_ALPHA_LOW, KROUPA_ALPHA_HIGH = 1.3, 2.3
CLASS_FLOOR_K = (("O", 30000.0), ("B", 10000.0), ("A", 7500.0), ("F", 6000.0), ("G", 5200.0), ("K", 3700.0))

REAL_STARS_CSV = Path(__file__).resolve().parents[2] / "data" / "real-stars.csv"
REAL_PLANETS_CSV = Path(__file__).resolve().parents[2] / "data" / "real-planets.csv"
REAL_CENSUS_RADIUS_PC = 25.0
PROCEDURAL_CANDIDATES_PER_PC3 = 0.1
M_EARTH_KG = 5.972e24
R_EARTH_KM = 6371.0
_TYPE_SPANS_K = {
    "O": (30000.0, 50000.0), "B": (10000.0, 30000.0), "A": (7500.0, 10000.0),
    "F": (6000.0, 7500.0), "G": (5200.0, 6000.0), "K": (3700.0, 5200.0),
    "M": (2400.0, 3700.0), "L": (1300.0, 2400.0), "T": (500.0, 1300.0),
    "Y": (250.0, 500.0),
}
_SPECTRAL_TYPE = re.compile(r"^\s*(?:sd)?([OBAFGKMLTY])\s*([0-9](?:\.[0-9])?)?", re.IGNORECASE)
_WHITE_DWARF = re.compile(r"^\s*D[A-Z]*", re.IGNORECASE)
_SUPERGIANT = re.compile(r"(?:^|[\d.\s:])(?:Ia|Iab|Ib)(?![IV])")
_BRIGHT_GIANT = re.compile(r"(?:^|[\d.\s:])II(?!I)")
_GIANT = re.compile(r"(?:^|[\d.\s:])III(?!I)")
_SUBGIANT = re.compile(r"(?:^|[\d.\s:])IV(?!I)")
BROWN_DWARF_RADIUS_SOLAR = 0.1  # Jupiter's size: degenerate interiors keep brown dwarfs near it at any mass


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




def _mass_for_luminosity(luminosity: float) -> float:
    low, high = 0.01, KROUPA_HIGH
    for _ in range(60):
        mid = math.sqrt(low * high)
        low, high = (mid, high) if luminosity_solar(mid) < luminosity else (low, mid)
    return math.sqrt(low * high)


def _temperature_from_type(value: str) -> float | None:
    match = _SPECTRAL_TYPE.match(value)
    if not match:
        return None
    floor, top = _TYPE_SPANS_K[match.group(1).upper()]
    subclass = min(9.9, float(match.group(2) or 5.0))
    return top * (floor / top) ** (subclass / 10)


def _temperature_from_bv(color_bv: float) -> float:
    """Ballesteros's B−V blackbody temperature fit [94]."""
    return 4600.0 * (1 / (0.92 * color_bv + 1.7) + 1 / (0.92 * color_bv + 0.62))


def _number(value: str | None) -> float | None:
    return float(value) if value not in (None, "") else None

def _positive(value: str | None) -> float | None:
    number = _number(value)
    return number if number is not None and number > 0 else None


def _integer(value: str | None) -> int | None:
    return int(value) if value not in (None, "") else None


def _stable_seed(value: str) -> int:
    return int(hashlib.md5(value.encode()).hexdigest(), 16) % 2**31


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
    code: str  # permanent atlas key: sector and list index for procedural stars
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
    def remnant_kind(self) -> str | None:
        """None on the main sequence, else what the star left behind (``remnant_fate``)."""
        return remnant_fate(self.mass_solar) if self.remnant else None

    @property
    def display_name(self) -> str:
        return self.code

    @property
    def radius_kpc(self) -> float:
        return math.hypot(self.x_pc, self.y_pc) / 1000

    @property
    def azimuth_deg(self) -> float:
        return math.degrees(math.atan2(self.y_pc, self.x_pc))

    def remnant_host(self) -> RemnantHost | None:
        """A white dwarf's progenitor, for its planets' histories; None for any other star."""
        if self.remnant_kind != "white_dwarf":
            return None
        return progenitor_host(self.mass_solar)

    def star(self) -> Star:
        host = self.remnant_host()
        if host is not None:
            return white_dwarf_star(self.code, host, self.age_gyr * 1e9)
        # Dark in the stellar-light model: neither pulsar emission nor accretion is modeled.
        kind = self.remnant_kind
        if kind == "neutron_star":
            return Star(self.code, "NS", 0.0, 1.4 * M_SUN_KG, 12.0, 0.0, (0.65, 0.75, 1.0))
        if kind == "black_hole":
            return Star(self.code, "BH", 0.0, 7.8 * M_SUN_KG, 2.953 * 7.8, 0.0, (0.5, 0.5, 0.5))
        return main_sequence_star(self.code, self.mass_solar)

    def distance_pc(self, point: tuple[float, float, float]) -> float:
        return math.dist((self.x_pc, self.y_pc, self.z_pc), point)


@dataclass(frozen=True, slots=True)
class KnownPlanet:
    name: str
    letter: str
    mass_earth: float | None
    mass_provenance: str
    radius_earth: float | None
    semi_major_axis_au: float | None
    period_days: float | None
    eccentricity: float | None
    inclination_deg: float | None
    discovery_method: str
    discovery_year: int | None


@dataclass(frozen=True, slots=True)
class RealStar(StarRecord):
    proper_name: str
    iau_name: str
    temperature_k_value: float
    radius_solar_value: float
    luminosity_solar_value: float
    spectral_type: str
    catalog_ids: tuple[tuple[str, str], ...]
    provenance: tuple[tuple[str, str], ...]
    estimated: tuple[str, ...]
    known_planets: tuple[KnownPlanet, ...]
    system_stars: int
    giant: bool
    white_dwarf: bool

    @property
    def remnant(self) -> bool:
        """Catalogue stars carry their measured state; a white dwarf's history comes from ``remnant_host``."""
        return False

    def remnant_host(self) -> RemnantHost | None:
        """Infer a single-star progenitor only where its fitted mass and lifetime permit one."""
        low, _, slope, intercept = IFMR[0]
        if not self.white_dwarf or self.mass_solar < slope * low + intercept:
            return None
        host = progenitor_host(initial_mass_for_white_dwarf(self.mass_solar), self.mass_solar)
        return host if host.main_sequence_years < self.age_gyr * 1e9 else None

    @property
    def display_name(self) -> str:
        return self.proper_name

    def star(self) -> Star:
        match = _SPECTRAL_TYPE.match(self.spectral_type)
        star_class = "D" if self.white_dwarf else match.group(1).upper() if match else spectral_class(
            self.temperature_k_value)
        return Star(
            self.proper_name, star_class, self.temperature_k_value, self.mass_solar * M_SUN_KG,
            self.radius_solar_value * R_SUN_KM, self.luminosity_solar_value,
            blackbody_rgb(self.temperature_k_value), source="catalog", estimated=self.estimated,
            catalog_ids=self.catalog_ids, provenance=self.provenance,
        )


class ReplacedStar(LookupError):
    def __init__(self, code: str, replacement: RealStar):
        self.code = code
        self.replacement = replacement
        super().__init__(f"{code} was replaced by {replacement.display_name} ({replacement.code})")


def _table_rows(path: Path) -> tuple[dict[str, str], ...]:
    with path.open(encoding="utf-8", newline="") as source:
        return tuple(csv.DictReader(line for line in source if not line.startswith("#")))


@lru_cache(maxsize=1)
def known_planets() -> dict[str, tuple[KnownPlanet, ...]]:
    grouped: dict[str, list[KnownPlanet]] = {}
    for row in _table_rows(REAL_PLANETS_CSV):
        grouped.setdefault(row["host_code"], []).append(KnownPlanet(
            name=row["pl_name"], letter=row["pl_letter"], mass_earth=_number(row["pl_bmasse"]),
            mass_provenance=row["pl_bmassprov"], radius_earth=_number(row["pl_rade"]),
            semi_major_axis_au=_number(row["pl_orbsmax"]), period_days=_number(row["pl_orbper"]),
            eccentricity=_number(row["pl_orbeccen"]), inclination_deg=_number(row["pl_orbincl"]),
            discovery_method=row["discoverymethod"], discovery_year=_integer(row["disc_year"]),
        ))
    return {code: tuple(planets) for code, planets in grouped.items()}


def _estimated_star_values(row: dict[str, str], spec: GalaxySpec, radius_kpc: float) -> tuple[
    float, float | None, tuple[float, float], float, float, float, tuple[tuple[str, str], ...], tuple[str, ...],
    bool, bool
]:
    """Every value of a catalogue row, estimated where missing. The age stays None when unmeasured, with
    the bounds a draw must respect; `real_stars` settles ages system by system."""
    code = row["code"]
    seed = _stable_seed(code)
    spectral_type = row["spectral_type"]
    white_dwarf = bool(_WHITE_DWARF.match(spectral_type))
    giant = bool(_SUPERGIANT.search(spectral_type) or _BRIGHT_GIANT.search(spectral_type)
                 or _GIANT.search(spectral_type) or _SUBGIANT.search(spectral_type))
    brown_dwarf = spectral_type[:1].upper() in {"L", "T", "Y"}
    measured = {
        "temperature_k": _positive(row["temperature_k"]),
        "mass_solar": _positive(row["mass_solar"]),
        "radius_solar": _positive(row["radius_solar"]),
        "luminosity_solar": _positive(row["luminosity_solar"]),
        "age_gyr": _positive(row["age_gyr"]),
        "metallicity_dex": _number(row["metallicity_dex"]),
    }
    provenance: list[tuple[str, str]] = []
    estimated: list[str] = []
    for field, value in measured.items():
        if value is not None:
            provenance.append((field, row.get(f"{field.rsplit('_', 1)[0]}_src", "") or "catalog"))

    def estimate(field: str, method: str) -> None:
        estimated.append(field)
        provenance.append((field, f"estimated: {method}"))

    temperature = measured["temperature_k"]
    if temperature is None and spectral_type:
        temperature = _temperature_from_type(spectral_type)
        if temperature is not None:
            estimate("temperature_k", "spectral type")
    color_bv = _number(row["color_bv"])
    if temperature is None and color_bv is not None:
        temperature = _temperature_from_bv(color_bv)
        estimate("temperature_k", "B-V colour")

    distance = float(row["distance_pc"])
    luminosity = measured["luminosity_solar"]
    g_mag = _number(row["g_mag"])
    if luminosity is None and g_mag is not None and not brown_dwarf:  # brown dwarfs put little light in G
        absolute_g = g_mag - 5 * math.log10(distance / 10)
        luminosity = 10 ** ((4.67 - absolute_g) / 2.5)
        estimate("luminosity_solar", "absolute Gaia G magnitude")

    mass = measured["mass_solar"]
    if mass is None:
        if white_dwarf:
            mass, method = 0.6, "white-dwarf median"
        elif brown_dwarf:
            mass, method = 0.05, "brown-dwarf class"
        elif _SUPERGIANT.search(spectral_type):
            mass, method = 10.0, "supergiant luminosity class"
        elif _BRIGHT_GIANT.search(spectral_type):
            mass, method = 5.0, "bright-giant luminosity class"
        elif _GIANT.search(spectral_type):
            mass, method = 1.5, "giant luminosity class"
        elif _SUBGIANT.search(spectral_type):
            mass, method = 1.2, "subgiant luminosity class"
        elif temperature is not None:
            mass, method = mass_for_temperature(temperature), "main-sequence temperature"
        elif luminosity is not None:
            mass, method = _mass_for_luminosity(luminosity), "main-sequence luminosity"
        else:
            mass, method = kroupa_mass(SeededRandom(seed, "mass")), "Kroupa IMF"
        estimate("mass_solar", method)

    if temperature is None:
        temperature = 10000.0 if white_dwarf else temperature_k(max(KROUPA_LOW, mass))
        estimate("temperature_k", "stellar mass")

    radius = measured["radius_solar"]
    if luminosity is None:
        if radius is not None:
            luminosity = radius**2 * (temperature / SUN_TEFF_K) ** 4
            estimate("luminosity_solar", "radius and temperature")
        elif white_dwarf:
            radius = 0.012
            estimate("radius_solar", "white-dwarf median")
            luminosity = radius**2 * (temperature / SUN_TEFF_K) ** 4
            estimate("luminosity_solar", "radius and temperature")
        elif brown_dwarf:
            radius = BROWN_DWARF_RADIUS_SOLAR
            estimate("radius_solar", "brown-dwarf radius")
            luminosity = radius**2 * (temperature / SUN_TEFF_K) ** 4
            estimate("luminosity_solar", "radius and temperature")
        elif giant:
            radius = (100.0 if _SUPERGIANT.search(spectral_type) else 30.0 if _BRIGHT_GIANT.search(spectral_type)
                      else 10.0 if _GIANT.search(spectral_type) else 2.5)
            estimate("radius_solar", "luminosity class")
            luminosity = radius**2 * (temperature / SUN_TEFF_K) ** 4
            estimate("luminosity_solar", "radius and temperature")
        else:
            luminosity = luminosity_solar(mass)
            estimate("luminosity_solar", "main-sequence mass relation")
    if radius is None:
        radius = math.sqrt(luminosity) / (temperature / SUN_TEFF_K) ** 2
        estimate("radius_solar", "luminosity and temperature")

    age = measured["age_gyr"]
    oldest = spec.disk_age_gyr if giant or white_dwarf else min(
        spec.disk_age_gyr, max(0.02, 0.95 * lifetime_gyr(max(KROUPA_LOW, mass))))
    progenitor = progenitor_lifetime_gyr(mass) if white_dwarf else None
    youngest = min(progenitor, oldest) if progenitor is not None else 0.01

    metallicity = measured["metallicity_dex"]
    if metallicity is None:
        metallicity = (spec.metallicity_gradient_dex_per_kpc * (radius_kpc - spec.sun_radius_kpc)
                       + SeededRandom(seed, "metallicity").gauss(0, spec.metallicity_scatter_dex))
        estimate("metallicity_dex", "radial gradient and local scatter")
    return (mass, age, (youngest, oldest), metallicity, temperature, radius, tuple(provenance), tuple(estimated),
            giant, white_dwarf)


# Cummings et al.'s MIST-based semi-empirical initial–final mass relation [142], eqs. 4–6:
# M_final = slope · M_initial + intercept over each initial-mass range (M☉), with 0.06 M☉ scatter.
IFMR = ((0.83, 2.85, 0.080, 0.489), (2.85, 3.60, 0.187, 0.184), (3.60, 7.20, 0.107, 0.471))
IFMR_SCATTER = 0.06
# Heger et al. (2003), fig. 1 and §§II.1, III, IV.1. These are single-star model boundaries,
# simplified to mass alone; the actual outcome also depends on metallicity and mass loss.
WHITE_DWARF_MAX_INITIAL_MSUN = 9.0
BLACK_HOLE_MIN_INITIAL_MSUN = 25.0
WHITE_DWARF_MAX_MSUN = 1.3  # the heaviest Bédard et al. (2020) cooling sequence


def remnant_fate(initial_mass_solar: float) -> str:
    """What a single star leaves when its lifetime ends: white_dwarf, neutron_star or black_hole."""
    if initial_mass_solar < WHITE_DWARF_MAX_INITIAL_MSUN:
        return "white_dwarf"
    return "neutron_star" if initial_mass_solar < BLACK_HOLE_MIN_INITIAL_MSUN else "black_hole"


def white_dwarf_mass(initial_mass_solar: float) -> float:
    """The white dwarf a star of this initial mass leaves (Cummings et al. [142], central relation). Below
    and above the fitted 0.83–7.2 M☉ the end segments extend, capped at the heaviest cooling sequence."""
    for _, high, slope, intercept in IFMR:
        if initial_mass_solar < high or high == IFMR[-1][1]:
            return min(WHITE_DWARF_MAX_MSUN, slope * initial_mass_solar + intercept)
    raise AssertionError("unreachable")


def initial_mass_for_white_dwarf(white_dwarf_mass_solar: float) -> float:
    """Invert the central relation, using the nearest endpoint in a gap between its segments."""
    if white_dwarf_mass_solar > IFMR[-1][2] * IFMR[-1][1] + IFMR[-1][3]:
        _, _, slope, intercept = IFMR[-1]
        return min(WHITE_DWARF_MAX_INITIAL_MSUN, (white_dwarf_mass_solar - intercept) / slope)
    candidates = []
    for low, high, slope, intercept in IFMR:
        mass = min(high, max(low, (white_dwarf_mass_solar - intercept) / slope))
        candidates.append((abs(slope * mass + intercept - white_dwarf_mass_solar), mass))
    return min(candidates)[1]


def progenitor_host(initial_mass_solar: float, white_dwarf_mass_solar: float | None = None) -> RemnantHost:
    """A white dwarf's main-sequence past: its progenitor's light and lifetime, and its own mass."""
    progenitor = main_sequence_star("progenitor", initial_mass_solar)
    final = white_dwarf_mass(initial_mass_solar) if white_dwarf_mass_solar is None else white_dwarf_mass_solar
    return RemnantHost(initial_mass_solar, progenitor.luminosity_solar, progenitor.temperature_k,
                       lifetime_gyr(initial_mass_solar) * 1e9, final)


def white_dwarf_star(name: str, host: RemnantHost, age_years: float) -> Star:
    """The white dwarf ``host`` leaves, cooled for the time since its progenitor's lifetime ended
    (Bédard et al. 2020 sequences, stellar_history.white_dwarf_state)."""
    log_l, temperature, radius = white_dwarf_state(host.remnant_mass_msun, age_years - host.main_sequence_years)
    return Star(name, "D", temperature, host.remnant_mass_msun * M_SUN_KG, radius * R_SUN_KM, 10**log_l,
                blackbody_rgb(temperature))


def progenitor_lifetime_gyr(white_dwarf_mass: float) -> float | None:
    """The main-sequence lifetime of the star that became this white dwarf: the youngest the white dwarf
    can be. The relation's scatter is taken in the white dwarf's favour (a heavier progenitor lives
    shorter). None below the relation's range (lighter white dwarfs come from binary evolution)."""
    mass = white_dwarf_mass + IFMR_SCATTER
    for low, high, slope, intercept in IFMR:
        initial = (mass - intercept) / slope
        if low <= initial <= high:
            return lifetime_gyr(initial)
    _, top, slope, intercept = IFMR[-1]
    return lifetime_gyr(top) if mass > slope * top + intercept else None


def _system_ages(rows: tuple[dict[str, str], ...], ages: list[float | None],
                 bounds: list[tuple[float, float]]) -> list[tuple[float, tuple[str, str] | None]]:
    """One age per system, since its stars formed together. A member's measured age goes to the members
    without one; otherwise one draw serves the whole system, inside every member's bounds (a main-sequence
    star's lifetime above, a white dwarf's progenitor lifetime below). Returns each row's age and the
    provenance it adds (None for its own measurement)."""
    systems: dict[str, list[int]] = {}
    for index, row in enumerate(rows):
        systems.setdefault(row["system"] or row["code"], []).append(index)
    settled: list[tuple[float, tuple[str, str] | None]] = [(0.0, None)] * len(rows)
    for key, members in systems.items():
        donor = next((i for i in members if ages[i] is not None), None)
        if donor is not None:
            source = f"companion {rows[donor]['code']} ({rows[donor]['age_src'] or 'catalog'})"
            for i in members:
                settled[i] = (ages[i], None) if ages[i] is not None else (ages[donor], ("age_gyr", source))
            continue
        youngest, oldest = max(bounds[i][0] for i in members), min(bounds[i][1] for i in members)
        seed = _stable_seed(rows[members[0]]["code"] if len(members) == 1 else key)
        age = SeededRandom(seed, "age").uniform(youngest, oldest) if youngest < oldest else oldest
        method = ("estimated: disk age prior" + (", shared by its system" if len(members) > 1 else "")
                  + (", no younger than a white dwarf's progenitor" if youngest > 0.01 else ""))
        for i in members:
            settled[i] = (age, ("age_gyr", method))
    return settled


@lru_cache(maxsize=4)
def real_stars(spec: GalaxySpec = MILKY_WAY) -> tuple[RealStar, ...]:
    planets = known_planets()
    sun_x, sun_y, sun_z = sun_position_pc(spec)
    result = []
    rows = _table_rows(REAL_STARS_CSV)
    # Binary components often share one catalog name (GJ 820 for 61 Cyg A and B); their letters keep
    # every system name, and the planet names built from it, distinct.
    base_names = [row["iau_name"] or row["name"] or row["host_name"] or row["code"] for row in rows]
    shared = {name for name, count in Counter(base_names).items() if count > 1}
    values = [None] * len(rows)
    for index, row in enumerate(rows):
        distance = float(row["distance_pc"])
        l_rad, b_rad = math.radians(float(row["l_deg"])), math.radians(float(row["b_deg"]))
        x = sun_x - distance * math.cos(b_rad) * math.cos(l_rad)
        y = sun_y - distance * math.cos(b_rad) * math.sin(l_rad)
        z = sun_z + distance * math.sin(b_rad)
        values[index] = ((x, y, z), _estimated_star_values(row, spec, math.hypot(x, y) / 1000))
    ages = _system_ages(rows, [v[1][1] for v in values], [v[1][2] for v in values])
    for row, base_name, ((x, y, z), estimates), (age, age_provenance) in zip(rows, base_names, values, ages):
        mass, _, _, metallicity, temperature, radius, provenance, estimated, giant, white_dwarf = estimates
        if age_provenance is not None:
            provenance = (*provenance, age_provenance)
            if age_provenance[1].startswith("estimated"):
                estimated = (*estimated, "age_gyr")
        luminosity = _positive(row["luminosity_solar"])
        if luminosity is None:
            luminosity = radius**2 * (temperature / SUN_TEFF_K) ** 4
        code = row["code"]
        ids = tuple((label, row[field]) for label, field in (
            ("HIP", "hip"), ("Gaia DR3", "gaia_dr3"), ("HD", "hd"), ("GJ", "gj"),
            ("CNS5", "cns5_id"), ("NASA host", "host_name"),
        ) if row[field])
        result.append(RealStar(
            code=code, sector=sector_of((x, y, z)), x_pc=x, y_pc=y, z_pc=z, mass_solar=mass,
            age_gyr=age, metallicity_dex=metallicity, seed=_stable_seed(code),
            proper_name=f"{base_name} {row['component']}" if base_name in shared and row["component"] else base_name,
            iau_name=row["iau_name"],
            temperature_k_value=temperature, radius_solar_value=radius,
            luminosity_solar_value=luminosity, spectral_type=row["spectral_type"], catalog_ids=ids,
            provenance=provenance, estimated=estimated, known_planets=planets.get(code, ()),
            system_stars=_integer(row["system_stars"]) or 1, giant=giant, white_dwarf=white_dwarf,
        ))
    return tuple(result)


@lru_cache(maxsize=4)
def real_stars_by_sector(spec: GalaxySpec = MILKY_WAY) -> dict[tuple[int, int, int], tuple[RealStar, ...]]:
    grouped: dict[tuple[int, int, int], list[RealStar]] = {}
    for star in real_stars(spec):
        grouped.setdefault(star.sector, []).append(star)
    return {sector: tuple(sorted(stars, key=lambda star: star.code)) for sector, stars in grouped.items()}


@lru_cache(maxsize=1)
def _real_star_aliases() -> dict[str, RealStar | None]:
    aliases: dict[str, RealStar | None] = {}
    for star in real_stars():
        for value in (star.code, star.proper_name, star.iau_name, *(value for _, value in star.catalog_ids)):
            key = " ".join(value.casefold().split())
            if not key:
                continue
            existing = aliases.get(key)
            aliases[key] = star if key not in aliases or existing == star else None
    return aliases


def real_star_by_key(value: str) -> RealStar | None:
    return _real_star_aliases().get(" ".join(value.casefold().split()))


StarLike = StarRecord | RealStar
_GENERATED_CODE = re.compile(r"GX (-?\d+)([+-]\d+)([+-]\d+)-(\d+)$")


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

@lru_cache(maxsize=16384)
def _procedural_sector_stars(
    sector: tuple[int, int, int], spec: GalaxySpec = MILKY_WAY,
) -> tuple[StarRecord, ...]:
    """The unchanged 0.1 pc⁻³ candidate draw; filtering below preserves every surviving code."""
    ix, iy, iz = sector
    cx, cy, cz = ((i + 0.5) * SECTOR_PC for i in sector)
    radius_kpc = math.hypot(cx, cy) / 1000
    if radius_kpc > spec.disk_edge_kpc:
        return ()
    rng = SeededRandom(spec.seed, f"sector/{ix}/{iy}/{iz}")
    mean = PROCEDURAL_CANDIDATES_PER_PC3 * stellar_density(radius_kpc, cz, spec) * SECTOR_PC**3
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


@lru_cache(maxsize=16384)
def _sector_layout(
    sector: tuple[int, int, int], spec: GalaxySpec = MILKY_WAY,
) -> tuple[tuple[StarLike, ...], tuple[tuple[str, RealStar], ...]]:
    sun = sun_position_pc(spec)
    keep_probability = min(1.0, spec.local_stars_per_pc3 / PROCEDURAL_CANDIDATES_PER_PC3)
    generated = [
        star for star in _procedural_sector_stars(sector, spec)
        if star.distance_pc(sun) > REAL_CENSUS_RADIUS_PC
        and SeededRandom(star.seed, "thin").uniform(0, 1) < keep_probability
    ]
    replacements = []
    catalogued = real_stars_by_sector(spec).get(sector, ())
    for real in catalogued:
        if real.distance_pc(sun) <= REAL_CENSUS_RADIUS_PC or not generated:
            continue
        replaced = min(generated, key=lambda star: abs(math.log(star.mass_solar / real.mass_solar)))
        generated.remove(replaced)
        replacements.append((replaced.code, real))
    return tuple([*generated, *catalogued]), tuple(replacements)


def sector_stars(
    sector: tuple[int, int, int], spec: GalaxySpec = MILKY_WAY,
) -> tuple[StarLike, ...]:
    """Real and procedural stars in one sector, deterministic and density-corrected."""
    return _sector_layout(sector, spec)[0]


def _nearest_real_star(record: StarRecord, spec: GalaxySpec) -> RealStar:
    grouped = real_stars_by_sector(spec)
    ix, iy, iz = record.sector
    nearby = [
        star
        for x in range(ix - 1, ix + 2)
        for y in range(iy - 1, iy + 2)
        for z in range(iz - 1, iz + 2)
        for star in grouped.get((x, y, z), ())
    ]
    candidates = nearby or list(real_stars(spec))
    return min(candidates, key=lambda star: star.distance_pc((record.x_pc, record.y_pc, record.z_pc)))


@lru_cache(maxsize=32768)
def replacement_for(code: str, spec: GalaxySpec = MILKY_WAY) -> RealStar | None:
    match = _GENERATED_CODE.fullmatch(code.strip())
    if not match:
        return None
    ix, iy, iz, _ = (int(value) for value in match.groups())
    sector = (ix, iy, iz)
    for replaced_code, real in _sector_layout(sector, spec)[1]:
        if replaced_code == code:
            return real
    original = next((star for star in _procedural_sector_stars(sector, spec) if star.code == code), None)
    if original is None or any(star.code == code for star in sector_stars(sector, spec)):
        return None
    return _nearest_real_star(original, spec)


def star_by_key(value: str, spec: GalaxySpec = MILKY_WAY) -> StarLike:
    real = real_star_by_key(value)
    if real is not None:
        return real
    match = _GENERATED_CODE.fullmatch(value.strip())
    if not match:
        raise ValueError(f"unknown star: {value!r}")
    ix, iy, iz, _ = (int(part) for part in match.groups())
    found = next((star for star in sector_stars((ix, iy, iz), spec) if star.code == value), None)
    if found is not None:
        return found
    replacement = replacement_for(value, spec)
    if replacement is not None:
        raise ReplacedStar(value, replacement)
    raise IndexError(f"{value}: no star has that code")


def sectors_by_distance(
    center_pc: tuple[float, float, float], radius_pc: float,
) -> Iterator[tuple[float, tuple[int, int, int]]]:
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
