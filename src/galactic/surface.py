"""Surfaces and giant atmospheres: what composition and climate look like from orbit."""

import math
from dataclasses import replace

from . import reflectance
from .bombardment import CraterRecord, max_basin_km
from .climate import OXIDIZING_ATMOSPHERES
from .model import Atmosphere, Climate, Composition, GiantAtmosphere, GiantStructure, GiantVortex, Sky, SudarskyClass, Surface
from .procgen import SeededRandom

EARTH_GRAVITY = 9.81
LUNA_MASS_KG = 7.342e22
JUPITER_MASS_KG = 1.898e27
IO_RADIUS_KM = 1821.6
IO_SEMI_MAJOR_AXIS_KM = 421_700.0

# Veneers that cover area on cold bodies, each scale set by one measured body, as sulfur is by Mars:
# * Tholins: Titan's organic plains and dunes cover 65% + 17% of it (Lopes et al. 2020, Nat. Astron. 4:228,
#   doi:10.1038/s41550-019-0917-6, Results), and its catalog carbon + organic haze is 0.9.
# * Water ice: Europa's surface is water ice but for hydrated salts modelled at up to 10% (King, Fletcher &
#   Ligier 2022, PSJ, doi:10.3847/PSJ/ac596d, abstract), so at least 90% ice, at catalog ice 0.8.
# Tholins coat first; ice shows through the rest; bare rock is what remains. No source relates either
# to bulk composition across bodies (Ceres hides its ice, Pluto's is patchy), so both are one-body scales.
THOLIN_AREA_PER_BULK = (0.65 + 0.17) / 0.9
ICE_AREA_PER_BULK = 0.9 / 0.8
# Sulfur and carbon are not patches but minerals mixed through the crust (surface.admixture).
# Sulfur: the catalog gives Mars bulk sulfur 0.1, and Mars soil holds 6.61 ± 0.08 wt% SO3, ≈2.64 wt% S
# (Gellert et al. 2006, JGR 111:E02S05, doi:10.1029/2005JE002555, Table 2, Gusev soil); the same scale
# puts the procedural range 0–0.2 at 0–5.3 wt% S, bracketing Mercury's 1.5–4 wt% (Nittler et al. 2011,
# Science 333:1847, doi:10.1126/science.1211567). Oxidising surfaces hold it as sulfate (Mars; gypsum's
# spectrum), reducing ones as sulfide (iron sulfide's; the Moon's sulfur sits in troilite, Mercury's host
# is unresolved).
SURFACE_SULFUR_PER_BULK = 0.0264 / 0.1
SULFUR_MASS_FRACTION = {"gypsum": 32.06 / 172.17, "iron_sulfide": 32.06 / 87.91}  # CaSO4·2H2O, FeS
# Carbon: the bulk carbon (and, on warm worlds, organic-haze) fraction is read as the crust's carbon mass
# fraction, as graphite (carbon-rich planets grow graphite-rich surfaces: Bond, O'Brien & Lauretta 2010,
# ApJ 715:1050, §4; Mercury's darkest terrain carries 1–3 wt% more carbon than its surroundings, inferred as
# graphite: Peplowski et al. 2016, Nat. Geosci. 9:273, doi:10.1038/ngeo2669). The library has no graphite:
# carbon black stands in.
VACUUM_ICE_STABLE_K = 150.0  # bare water ice survives sublimation over geologic time below this
# Liquid water reworks the crust: weathering into clay, and water-assisted remelting into granitoid (Hu,
# Ehlmann & Seager 2012 §V.4). How fast is unmeasured beyond Earth; this design choice lets a gigayear of
# liquid water rework the exposed crust fully, half into each.
REWORKING_GYR = 1.0


def tidal_heating_relative_to_io(parent_mass_kg: float, radius_km: float, semi_major_axis_km: float) -> float:
    """Tidal dissipation ∝ M_p^2.5 R^5 a^-7.5 (forced eccentricity assumed similar); Io = 1."""
    return (
        (parent_mass_kg / JUPITER_MASS_KG) ** 2.5
        * (radius_km / IO_RADIUS_KM) ** 5
        * (IO_SEMI_MAJOR_AXIS_KM / semi_major_axis_km) ** 7.5
    )


def crust_rocks(*, molten: bool, tidal_heating_io: float, liquid_water_gyr: float, oxidizing: bool,
                exposed_core: bool) -> dict[str, float]:
    """Shares of the exposed crust by Hu, Ehlmann & Seager (2012)'s surface types. Secondary basaltic crust
    from partial melting of the mantle is the default (their §V.4; Mansfield et al. 2019, ApJ 886:141,
    §4.1.2, ~10% melt); a molten surface or Io-class tidal heating melts the mantle further (>30%) into
    ultramafic rock (Mansfield §4.1.2); time under liquid water reworks basalt into clay and granitoid; on an
    oxidising surface the basalt left unworked weathers to Hu's Fe-oxidized type (§V.4: Mars). A bare core
    fragment (a captured metallic body) shows metal. Bulk iron does not otherwise reach the surface: Mercury,
    with the largest core, has only 1–2 wt% surface iron (Weider et al. 2014, Icarus,
    doi:10.1016/j.icarus.2014.03.002), which its rocks already hold."""
    if exposed_core:
        return {"metal": 1.0}
    if molten or tidal_heating_io >= 1.0:
        return {"ultramafic": 1.0}
    reworked = min(1.0, max(0.0, liquid_water_gyr) / REWORKING_GYR)
    shares = {"fe_oxidized" if oxidizing else "basaltic": 1 - reworked, "clay": reworked / 2,
              "granitoid": reworked / 2}
    return {name: share for name, share in shares.items() if share > 0}


def admixture(composition: Composition, *, oxidizing: bool, cold: bool) -> dict[str, float]:
    """Mass fractions of sulfur- and carbon-bearing minerals mixed through the crust's rocks. On cold bodies
    carbon and organics lie on the surface as tholins instead (``cover_materials``)."""
    phase = "gypsum" if oxidizing else "iron_sulfide"
    sulfur = composition.sulfur * SURFACE_SULFUR_PER_BULK
    mix = {phase: sulfur / SULFUR_MASS_FRACTION[phase],
           "carbon_black": 0.0 if cold else composition.carbon + composition.organic_haze}
    return {name: fraction for name, fraction in mix.items() if fraction > 0}


def cover_materials(
    composition: Composition, *, oxidizing: bool, cold: bool, molten: bool, tidal_heating_io: float,
    liquid_water_gyr: float, exposed_core: bool,
) -> dict[str, float]:
    """Area fractions of surface materials: on cold bodies a tholin coat, then exposed water ice; Io-like
    volcanic sulfur; the crust's rocks over the rest."""
    tholins = min(1.0, (composition.carbon + composition.organic_haze) * THOLIN_AREA_PER_BULK) if cold else 0.0
    ice = (1 - tholins) * min(1.0, composition.ice * ICE_AREA_PER_BULK) if cold else 0.0
    # Tidal volcanism (Io) paints the surface with native sulfur and SO2 frost (Douté et al. 2001, PSS 49:1135,
    # doi:10.1016/S0032-0633(00)00133-4); how much of Io they cover is unmeasured, so Io-class heating covers
    # what the coats leave (a design choice).
    sulfur = (1 - tholins - ice) * min(tidal_heating_io, 1.0)
    rock = 1 - tholins - ice - sulfur
    areas = {"tholins": tholins, "water_ice": ice, "sulfur": sulfur}
    for name, share in crust_rocks(molten=molten, tidal_heating_io=tidal_heating_io,
                                   liquid_water_gyr=liquid_water_gyr, oxidizing=oxidizing,
                                   exposed_core=exposed_core).items():
        areas[name] = rock * share
    return {name: value for name, value in areas.items() if value > 1e-9}


def surface_materials(
    composition: Composition, climate: Climate, atmosphere: Atmosphere, tidal_heating_io: float, *,
    liquid_water_gyr: float, exposed_core: bool,
) -> tuple[dict[str, float], dict[str, float], bool]:
    """Area fractions of surface materials, the minerals mixed through their rock, and whether the surface
    chemistry is oxidizing."""
    oxidizing = atmosphere.kind in OXIDIZING_ATMOSPHERES or composition.water_coverage > 0.01
    cold = climate.surface_temperature_k < VACUUM_ICE_STABLE_K
    materials = cover_materials(composition, oxidizing=oxidizing, cold=cold, molten=climate.melt_fraction > 0,
                                tidal_heating_io=tidal_heating_io, liquid_water_gyr=liquid_water_gyr,
                                exposed_core=exposed_core)
    return materials, admixture(composition, oxidizing=oxidizing, cold=cold), oxidizing


ICE_TIDAL_RESPONSE = 50.0  # ice shells fracture and convect at ~2% of Io's heating (Europa ≈ 0.014 Io)


def resurfacing_rate(mass_kg: float, climate: Climate, tidal_heating_io: float, *, icy: bool) -> float:
    """Renewal, 0..1: tidal volcanism (or ice tectonics), molten surfaces, liquid-water erosion, and the
    internal heat of large planets (small bodies go quiet and keep their craters; Venus-sized ones keep
    repaving)."""
    internal = 1 - min(1.0, max(0.0, 1.3 - 0.35 * math.log10(mass_kg / LUNA_MASS_KG)))
    tidal = tidal_heating_io * (ICE_TIDAL_RESPONSE if icy else 1.0)
    return min(1.0, max(tidal, 2 * climate.melt_fraction, 0.6 * min(1.0, climate.ocean_fraction / 0.1), internal))


def derive_surface(
    rng: SeededRandom,
    *,
    radius_km: float,
    surface_gravity_m_s2: float,
    composition: Composition,
    atmosphere: Atmosphere,
    climate: Climate,
    tidal_heating_io: float,
    resurfacing: float,
    craters: CraterRecord,
    liquid_water_gyr: float,
    exposed_core: bool,
    biosphere: bool | None = None,
) -> Surface:
    """``biosphere`` comes from a volatile history's biosphere layer; without one (catalog bodies such as
    Earth), N2–O2 air over open water marks a biosphere. ``liquid_water_gyr`` is how long surface water has
    been liquid, which reworks the crust; ``exposed_core`` marks a bare metallic core fragment
    (``crust_rocks``)."""
    materials, admix, oxidizing = surface_materials(composition, climate, atmosphere, tidal_heating_io,
                                                    liquid_water_gyr=liquid_water_gyr, exposed_core=exposed_core)
    if composition.water_coverage > 0.01:
        basin = composition.water_coverage
    else:  # dry lowland maria; icy crusts relax their basins away
        basin = rng.uniform(0.1, 0.4) * (1 - materials.get("water_ice", 0.0))
    mixed = tuple(admix.items())
    return Surface(
        basin_fraction=basin,
        materials=materials,
        admixture=admix,
        colours={name: reflectance.surface_colour(name, mixed) for name in materials if name in reflectance.SURFACES},
        oxidizing=oxidizing,
        tidal_heating_io=tidal_heating_io,
        resurfacing=resurfacing,
        crater_density=craters.crater_density,
        relief_scale=min(3.0, max(0.5, (EARTH_GRAVITY / surface_gravity_m_s2) ** 0.35)),
        biosphere=(atmosphere.kind == "N2_O2" and climate.ocean_fraction > 0.01) if biosphere is None else biosphere,
        basins=craters.basins,
        max_basin_km=max_basin_km(radius_km),
        last_global_reset_myr=craters.last_global_reset_myr,
    )


# Sudarsky et al. (2000) giant-planet classes by equilibrium temperature.
SUDARSKY_CLASSES = ((150.0, "I", "ammonia", 1.0), (350.0, "II", "water", 1.0), (800.0, "III", "none", 0.0),
                    (1400.0, "IV", "none", 0.0), (math.inf, "V", "silicate", 1.0))


def _smooth(edge0: float, edge1: float, x: float) -> float:
    t = min(1.0, max(0.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3 - 2 * t)


# Giants still radiate heat of formation. Jupiter T_int ≈ 100 K at 4.6 Gyr; cooling models give
# roughly T_int ∝ M^0.3 · t^-0.3. The spread covers Uranus's anomalously cold interior (~0.6×)
# and Neptune's warm one (~1.3×).
JUPITER_INTERNAL_K = 100.0
ONE_BAR_OVER_EFFECTIVE = 1.33  # 1-bar temperature / T_eff for Sol's giants (1.22–1.41)

_BOLTZMANN = 1.380649e-23
_HYDROGEN_MASS = 1.6735575e-27
_GRAVITATIONAL = 6.67430e-11
_EARTH_MASS_KG = 5.972e24
_MU_GIANT = 2.3
_METALLIC_TRANSITION_PA = 1.5e11


def _n1_transition_fraction(central_pressure_pa: float, transition_pressure_pa: float) -> float:
    """Radius fraction where an n=1 polytrope reaches the requested pressure."""
    ratio = min(1.0, max(0.0, transition_pressure_pa / central_pressure_pa)) ** 0.5
    if ratio >= 1.0:
        return 0.0
    low, high = 1e-9, math.pi - 1e-9
    for _ in range(60):
        mid = (low + high) / 2
        if math.sin(mid) / mid > ratio:
            low = mid
        else:
            high = mid
    return (low + high) / (2 * math.pi)


def derive_giant_structure(
    *, type_code: str, mass_kg: float, radius_km: float, surface_gravity_m_s2: float,
    effective_temperature_k: float,
) -> GiantStructure:
    """Derive atmospheric and interior scales without random draws.

    The envelope uses an n=1 polytrope, P/Pc=(sin ξ/ξ)^2, with
    Pc=πGM²/(8R⁴). This gives a stable order-of-magnitude pressure profile.
    """
    if mass_kg <= 0 or radius_km <= 0 or surface_gravity_m_s2 <= 0 or effective_temperature_k <= 0:
        raise ValueError("giant structure inputs must be positive")
    scale_height_km = _BOLTZMANN * (effective_temperature_k * ONE_BAR_OVER_EFFECTIVE) / (
        _MU_GIANT * _HYDROGEN_MASS * surface_gravity_m_s2
    ) / 1000.0
    # Isothermal approximation from 1 bar to 1 microbar: Δz = H ln(10⁶).
    upper_atmosphere_km = scale_height_km * math.log(1e6)
    radius_m = radius_km * 1000.0
    if type_code == "IG":
        transition = "ionic_ocean"
        transition_fraction = 0.80
        transition_pressure_pa = 1.0e11
        core_mass_kg = 0.12 * mass_kg
        core_density = 5500.0  # silicate rock (Helled et al. 2020)
        core_material = "rock"
    else:
        transition = "metallic_hydrogen"
        transition_fraction = _n1_transition_fraction(
            math.pi * _GRAVITATIONAL * mass_kg**2 / (8.0 * radius_m**4), _METALLIC_TRANSITION_PA
        )
        transition_pressure_pa = _METALLIC_TRANSITION_PA
        # A compact-core prior: ~10 M⊕ for Jupiter, ~18 M⊕ for Saturn.
        core_mass_earth = min(18.0, max(10.0, 10.0 + 8.0 * (1.0 - mass_kg / JUPITER_MASS_KG)))
        core_mass_kg = core_mass_earth * _EARTH_MASS_KG
        core_density = 8000.0  # rock and iron under metallic-hydrogen pressure
        core_material = "rock_iron"
    core_radius_km = (3.0 * core_mass_kg / (4.0 * math.pi * core_density)) ** (1.0 / 3.0) / 1000.0
    # Core mass and density are priors; gravity data permit dilute cores.
    return GiantStructure(
        scale_height_km=scale_height_km,
        upper_atmosphere_km=upper_atmosphere_km,
        envelope_transition=transition,
        transition_depth_km=radius_km * (1.0 - transition_fraction),
        transition_pressure_gpa=transition_pressure_pa / 1e9,
        core_radius_km=core_radius_km,
        core_material=core_material,
    )


def derive_giant_weather(
    *, sudarsky_class: SudarskyClass, methane_absorption: float, chromophore_haze: float,
    thermal_glow: float, internal_temperature_k: float, effective_temperature_k: float,
    radius_km: float, rotation_period_hours: float, tidally_locked: bool, seed: int,
    structure: GiantStructure,
) -> GiantAtmosphere:
    """Rhines-scale morphology, not a circulation solver or predicted RGB spectrum.

    Rhines (1975), Showman et al. (2020): rotation, wind speed and forcing constrain
    flow scales, not the number/colour of visible storms. All sampled speeds, RGB
    swatches, belt widths and vortex probabilities below are explicit visual priors.
    Irwin et al. (2024): methane/aerosol worlds are pale blue-green, not neon blue.
    The separate seed stream preserves every existing architecture/thermal draw.
    """
    rng = SeededRandom(seed, "giant-weather")
    radius_m = radius_km * 1000
    omega = 2 * math.pi / (abs(rotation_period_hours) * 3600)
    heat = min(1.0, (internal_temperature_k / effective_temperature_k) ** 4)
    teq = max(0.0, effective_temperature_k**4 - internal_temperature_k**4) ** 0.25
    daynight = _smooth(400, 1400, teq) if tidally_locked else 0.0
    # Unresolved wind prior: tens/hundreds m/s for cool giants, km/s when hot and
    # locked. Not an empirical heat-to-wind calibration (Showman et al. 2020).
    wind = math.exp(rng.uniform(math.log(60), math.log(350))) * (1 + 7 * daynight)
    beta = 2 * omega * math.cos(math.pi / 4) / radius_m
    rhines = math.sqrt(wind / beta)
    bands = min(40.0, max(2.0, 2 * radius_m / rhines))
    contrast = rng.uniform(0.12, 0.75) * (0.45 + 0.55 * math.sqrt(heat))
    if sudarsky_class in ("III", "IV"):
        contrast *= 0.3
    waviness = rng.uniform(0.1, 0.65) * (1 + 0.4 * daynight)
    # Illustrative reflectance families, not measured RGB (Sudarsky 2000).
    swatches = {"I": (0.88, 0.82, 0.68), "II": (0.87, 0.90, 0.91),
                "III": (0.27, 0.43, 0.62), "IV": (0.25, 0.22, 0.20),
                "V": (0.62, 0.57, 0.52)}
    whiten = rng.uniform(0.0, 0.45)
    base = tuple(c * (1 - whiten) + 0.94 * whiten for c in swatches[sudarsky_class])
    methane, haze = methane_absorption, chromophore_haze
    tint = tuple(c * (1 - methane) + m * methane for c, m in zip(base, (0.48, 0.74, 0.77)))
    # Aerosol chemistry is not uniquely known: correlated warm tint, not random RGB.
    aerosol = rng.uniform(0.0, 0.4) * haze * (1 - methane)
    tint = tuple(c * (1 - aerosol) + m * aerosol for c, m in zip(tint, (0.72, 0.48, 0.27)))
    equatorial = daynight > 0.5 or rng.uniform(0, 1) < 0.35
    belt_lat = rng.uniform(-8, 8) if equatorial else rng.uniform(-55, 55)
    belt_width = rng.uniform(12, 28) if equatorial else rng.uniform(3, 10)
    belt_strength = rng.uniform(0.2, 0.85) if rng.uniform(0, 1) < 0.65 else 0.0
    vortices = []
    # Balanced vortices avoid the equator; equatorial whorls live in the belt.
    # Counts, shapes and visibility are priors, not a universal storm frequency law.
    count = rng.randint(0, 4) if rng.uniform(0, 1) < 0.7 * (1 - 0.6 * daynight) else 0
    for _ in range(count):
        latitude = (-1 if rng.uniform(0, 1) < 0.5 else 1) * rng.uniform(12, 62)
        radius = rng.uniform(2.5, min(10.0, 45 / math.sqrt(bands)))
        vortices.append(GiantVortex(
            latitude_deg=latitude, longitude_deg=rng.uniform(-180, 180),
            radius_deg=radius, aspect_ratio=rng.uniform(1.3, 2.8),
            strength=(-1 if latitude > 0 else 1) * rng.uniform(0.5, 1.0),
            chromophore=rng.uniform(0.1, 0.95),
        ))
    return GiantAtmosphere(
        sudarsky_class=sudarsky_class, methane_absorption=methane,
        chromophore_haze=haze, thermal_glow=thermal_glow,
        internal_temperature_k=internal_temperature_k, effective_temperature_k=effective_temperature_k,
        band_count=bands, band_contrast=contrast, band_waviness=waviness, cloud_tint_rgb=tint,
        belt_latitude_deg=belt_lat, belt_width_deg=belt_width, belt_strength=belt_strength,
        vortices=tuple(vortices), structure=structure,
    )


def derive_giant(
    rng: SeededRandom,
    type_code: str,
    equilibrium_temperature_k: float,
    composition: Composition,
    mass_kg: float,
    age_years: float,
    *,
    radius_km: float,
    rotation_period_hours: float,
    tidally_locked: bool,
    weather_seed: int,
) -> tuple[GiantAtmosphere, Sky]:
    teq = equilibrium_temperature_k
    _, cls, cloud, coverage = next(row for row in SUDARSKY_CLASSES if teq < row[0])
    # Methane absorbs red; it shows once the cloud deck sits deep enough (cold) — ice giants most.
    methane = (1.0 if composition.has_methane else 0.0) * _smooth(80, 40, teq) * (1.0 if type_code == "IG" else 0.6)
    internal = (JUPITER_INTERNAL_K * (mass_kg / JUPITER_MASS_KG) ** 0.3 * (age_years / 4.6e9) ** -0.3
                * rng.uniform(0.6, 1.35))
    effective = (teq**4 + internal**4) ** 0.25
    structure = derive_giant_structure(
        type_code=type_code, mass_kg=mass_kg, radius_km=radius_km,
        surface_gravity_m_s2=_GRAVITATIONAL * mass_kg / (radius_km * 1000.0) ** 2,
        effective_temperature_k=effective,
    )
    giant = derive_giant_weather(
        sudarsky_class=cls,
        methane_absorption=methane,
        chromophore_haze=min(1.0, 3 * (composition.organic_haze + composition.carbon)),
        thermal_glow=_smooth(900, 1800, teq),
        internal_temperature_k=internal,
        effective_temperature_k=effective,
        radius_km=radius_km, rotation_period_hours=rotation_period_hours,
        tidally_locked=tidally_locked, seed=weather_seed, structure=structure,
    )
    return giant, Sky(cloud_type=cloud, cloud_coverage=coverage)
